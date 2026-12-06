import sqlite3, os, base64, json, win32crypt, shutil, tempfile
from Crypto.Cipher import AES

def get_master_key():
    local_state_path = r'C:\Users\Bhavik Sheth\AppData\Local\Google\Chrome\User Data\Local State'
    with open(local_state_path, 'r', encoding='utf-8') as f:
        local_state = json.loads(f.read())
    encrypted_key = base64.b64decode(local_state['os_crypt']['encrypted_key'])[5:]
    return win32crypt.CryptUnprotectData(encrypted_key, None, None, None, 0)[1]

def decrypt_val(buff, master_key):
    try:
        iv = buff[3:15]
        payload = buff[15:]
        cipher = AES.new(master_key, AES.MODE_GCM, iv)
        decrypted = cipher.decrypt(payload)
        return decrypted[:-16].decode('utf-8', errors='ignore')
    except Exception as e:
        return ""

master_key = get_master_key()

for prof in ['Profile 2', 'Profile 4', 'Default']:
    cookie_path = rf'C:\Users\Bhavik Sheth\AppData\Local\Google\Chrome\User Data\{prof}\Network\Cookies'
    if not os.path.exists(cookie_path):
        continue
    tmp = tempfile.mktemp()
    try:
        # Use robocopy / command or open with sharing to read even if locked
        os.system(f'copy "{cookie_path}" "{tmp}" >nul 2>&1')
        if not os.path.exists(tmp):
            continue
        con = sqlite3.connect(tmp)
        cur = con.cursor()
        cur.execute("SELECT host_key, name, encrypted_value FROM cookies WHERE host_key LIKE '%instructure.com%'")
        rows = cur.fetchall()
        print(f"=== {prof}: {len(rows)} cookies ===")
        canvas_session = None
        for host, name, enc_val in rows:
            val = decrypt_val(enc_val, master_key)
            if name == 'canvas_session':
                canvas_session = val
            print(f"  {name} = {val[:15]}...")
        con.close()
        os.remove(tmp)
    except Exception as e:
        print(prof, e)
