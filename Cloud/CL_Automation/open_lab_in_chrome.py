import asyncio, websockets, json, sys, time

WS_URI = 'ws://127.0.0.1:9222/devtools/browser/833c56a7-03b8-4d9d-87f3-ac381f739c9a'
TARGET_URL = "https://awsacademy.instructure.com/courses/179118/assignments/2160366/submissions/5643829"

class CDPClient:
    def __init__(self, ws):
        self.ws = ws
        self.msg_id = 0

    async def send(self, method, params=None, session_id=None):
        self.msg_id += 1
        current_id = self.msg_id
        req = {'id': current_id, 'method': method}
        if params:
            req['params'] = params
        if session_id:
            req['sessionId'] = session_id
        await self.ws.send(json.dumps(req))
        while True:
            raw = await self.ws.recv()
            resp = json.loads(raw)
            if resp.get('id') == current_id:
                return resp

async def run():
    print(f"Connecting to Chrome at {WS_URI}...")
    async with websockets.connect(WS_URI, ping_interval=None) as ws:
        client = CDPClient(ws)
        
        # 1. Get targets
        res = await client.send('Target.getTargets')
        targets = res['result']['targetInfos']
        page_target = None
        for t in targets:
            if 'instructure.com' in t.get('url', ''):
                page_target = t
                break
        
        if not page_target:
            print("No existing instructure.com target found. Looking for any page...")
            for t in targets:
                if t.get('type') == 'page' and not t.get('url', '').startswith('chrome://'):
                    page_target = t
                    break
        
        if not page_target:
            print("Creating a new page target...")
            res = await client.send('Target.createTarget', {'url': TARGET_URL})
            target_id = res['result']['targetId']
        else:
            target_id = page_target['targetId']
            print(f"Using target {target_id}: {page_target.get('title')}")

        # 2. Attach to target
        attach_res = await client.send('Target.attachToTarget', {'targetId': target_id, 'flatten': True})
        session_id = attach_res['result']['sessionId']
        print(f"Attached with sessionId: {session_id}")

        # 3. Enable Page & Runtime
        await client.send('Page.enable', session_id=session_id)
        await client.send('Runtime.enable', session_id=session_id)

        # 4. Navigate to assignment
        print(f"Navigating to {TARGET_URL}...")
        await client.send('Page.navigate', {'url': TARGET_URL}, session_id=session_id)

        # 5. Wait for page load
        for i in range(10):
            await asyncio.sleep(2)
            eval_res = await client.send('Runtime.evaluate', {'expression': 'document.readyState + " | " + document.title + " | " + window.location.href'}, session_id=session_id)
            status = eval_res.get('result', {}).get('result', {}).get('value')
            print(f"Status ({i}): {status}")
            if status and 'complete' in status and 'instructure.com' in status:
                break

        print("Navigation complete!")

asyncio.run(run())
