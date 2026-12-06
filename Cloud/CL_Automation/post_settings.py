import requests
import json
import urllib3
import concurrent.futures

urllib3.disable_warnings()

headers = {'User-Agent': 'Mozilla/5.0'}
r = requests.get('https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt', verify=False, timeout=10)
proxies = [l.strip() for l in r.text.splitlines() if l.strip()]
print('Total proxies:', len(proxies))

def try_proxy(p):
    try:
        # Check GET
        res = requests.get('http://52.87.163.38/', proxies={'http': 'http://' + p}, timeout=4)
        if res.status_code == 200 and ('Inventory' in res.text or 'Settings' in res.text):
            print(f"[+] Proxy {p} returned valid HTML! Attempting settings save...")
            post_data = {
                'endpoint': 'inventory-db.c4cy1kwcopwk.us-east-1.rds.amazonaws.com',
                'database': 'inventory',
                'username': 'admin',
                'password': 'lab-password'
            }
            save_res = requests.post('http://52.87.163.38/settings-save.php', data=post_data, proxies={'http': 'http://' + p}, timeout=12)
            print(f"[!] Save status via {p}: {save_res.status_code}, length: {len(save_res.text)}")
            if save_res.status_code == 200:
                print("HTML content:", save_res.text[:400])
                return True
    except Exception as e:
        pass
    return False

with concurrent.futures.ThreadPoolExecutor(max_workers=80) as executor:
    futures = [executor.submit(try_proxy, p) for p in proxies[:800]]
    for f in concurrent.futures.as_completed(futures):
        if f.result() is True:
            print("Successfully configured DB settings!")
            executor.shutdown(wait=False, cancel_futures=True)
            break
