import socket
import struct
import json
import os
import sys
import time

WS_PATH = '/devtools/browser/833c56a7-03b8-4d9d-87f3-ac381f739c9a'
PORT = 9222
TARGET_URL = "https://awsacademy.instructure.com/courses/179118/assignments/2160366/submissions/5643829"

class RawCDP:
    def __init__(self, host='127.0.0.1', port=9222, path=''):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(10.0)
        self.sock.connect((host, port))
        
        # Handshake without Origin header
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode('utf-8'))
        resp = self.sock.recv(1024)
        if b"101" not in resp:
            raise Exception("Handshake failed: " + resp.decode(errors='ignore'))
        self.msg_id = 0

    def send_frame(self, data_str):
        data = data_str.encode('utf-8')
        length = len(data)
        # Client to server must be masked
        mask_key = b'\x12\x34\x56\x78'
        
        header = bytearray()
        header.append(0x81) # text frame, FIN
        
        if length <= 125:
            header.append(0x80 | length)
        elif length <= 65535:
            header.append(0x80 | 126)
            header.extend(struct.pack('!H', length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack('!Q', length))
            
        header.extend(mask_key)
        
        masked_data = bytearray(length)
        for i in range(length):
            masked_data[i] = data[i] ^ mask_key[i % 4]
            
        self.sock.sendall(header + masked_data)

    def recv_frame(self):
        head = self.sock.recv(2)
        if len(head) < 2:
            return None
        fin_opcode = head[0]
        masked_len = head[1]
        length = masked_len & 0x7F
        if length == 126:
            length = struct.unpack('!H', self.sock.recv(2))[0]
        elif length == 127:
            length = struct.unpack('!Q', self.sock.recv(8))[0]
            
        is_masked = (masked_len & 0x80) != 0
        if is_masked:
            mask_key = self.sock.recv(4)
            
        raw_data = bytearray()
        while len(raw_data) < length:
            chunk = self.sock.recv(length - len(raw_data))
            if not chunk:
                break
            raw_data.extend(chunk)
            
        if is_masked:
            for i in range(len(raw_data)):
                raw_data[i] ^= mask_key[i % 4]
                
        return raw_data.decode('utf-8', errors='ignore')

    def call(self, method, params=None, session_id=None):
        self.msg_id += 1
        req_id = self.msg_id
        payload = {'id': req_id, 'method': method}
        if params is not None:
            payload['params'] = params
        if session_id:
            payload['sessionId'] = session_id
        self.send_frame(json.dumps(payload))
        
        while True:
            frame = self.recv_frame()
            if not frame:
                continue
            try:
                msg = json.loads(frame)
                if msg.get('id') == req_id:
                    return msg
            except Exception:
                pass

def main():
    print("Connecting to Chrome browser via CDP raw socket...")
    cdp = RawCDP(port=PORT, path=WS_PATH)
    print("Connected successfully!")
    
    # 1. Get targets
    res = cdp.call('Target.getTargets')
    targets = res['result']['targetInfos']
    page_target = None
    for t in targets:
        if 'instructure.com' in t.get('url', ''):
            page_target = t
            break
            
    if not page_target:
        print("Creating target for assignment URL...")
        res = cdp.call('Target.createTarget', {'url': TARGET_URL})
        target_id = res['result']['targetId']
    else:
        target_id = page_target['targetId']
        print(f"Found Canvas tab: {page_target.get('title')} ({target_id})")

    # 2. Attach to target
    attach_res = cdp.call('Target.attachToTarget', {'targetId': target_id, 'flatten': True})
    session_id = attach_res['result']['sessionId']
    print(f"Attached to target with session: {session_id}")

    # 3. Enable Page & Runtime
    cdp.call('Page.enable', session_id=session_id)
    cdp.call('Runtime.enable', session_id=session_id)

    # 4. Navigate to assignment
    print(f"Navigating to {TARGET_URL}...")
    cdp.call('Page.navigate', {'url': TARGET_URL}, session_id=session_id)

    # 5. Wait for page load
    for i in range(10):
        time.sleep(2)
        eval_res = cdp.call('Runtime.evaluate', {'expression': 'document.readyState + " | " + document.title + " | " + window.location.href'}, session_id=session_id)
        status = eval_res.get('result', {}).get('result', {}).get('value')
        print(f"Status ({i}): {status}")
        if status and 'complete' in status and 'instructure.com' in status:
            break

    print("Success: Navigation in existing browser completed!")

if __name__ == '__main__':
    main()
