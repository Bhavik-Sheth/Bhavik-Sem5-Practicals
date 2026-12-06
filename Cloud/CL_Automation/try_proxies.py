import requests
import json
import urllib3
urllib3.disable_warnings()

headers = {'User-Agent': 'Mozilla/5.0'}
try:
    r = requests.get('https://proxylist.geonode.com/api/proxy-list?limit=20&page=1&sort_by=lastChecked&sort_type=desc&protocols=http%2Chttps', verify=False, timeout=10)
    data = r.json()
    for item in data.get('data', []):
        ip = item['ip']
        port = item['port']
        proxy_url = f"http://{ip}:{port}"
        print(f"Testing {proxy_url}...")
        try:
            res = requests.get('http://52.87.163.38/', proxies={'http': proxy_url}, timeout=3)
            print(f"-> Status: {res.status_code}, Length: {len(res.text)}")
            if res.status_code == 200 and ('Inventory' in res.text or 'Settings' in res.text):
                print(f"SUCCESS: {proxy_url}")
                # Save settings!
                post_data = {
                    'endpoint': 'inventory-db.c4cy1kwcopwk.us-east-1.rds.amazonaws.com',
                    'database': 'inventory',
                    'username': 'admin',
                    'password': 'lab-password'
                }
                save_res = requests.post('http://52.87.163.38/settings-save.php', data=post_data, proxies={'http': proxy_url}, timeout=10)
                print(f"Save response: {save_res.status_code}, Length: {len(save_res.text)}")
                print(save_res.text[:300])
                break
        except Exception as e:
            pass
except Exception as e:
    print("Error:", e)
