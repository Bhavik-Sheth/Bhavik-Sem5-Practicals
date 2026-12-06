import os
import boto3
import time
import urllib.request

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAUDUWET4OJ3BT5XYA'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'P32vaLwVbjHWqrAY35iNIaoOv6hcAwigdc5cBM3v'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIDL4ptpYUCNBLf7upqqQ2wElYYUkFsn6EvCTOHI+gdCRAiEA5iukcPVToXCdKwMxCC3AkfalBtb+miotXCbR+Y145oIqvAIIzv//////////ARAAGgwyODI3MDg5NzUzODgiDFB6FaLilYsdgv97RyqQAooenYLT+QtjN7Xij0TO51Y9QZWofovDKpQYZ+AKuTV2dE+jE0Bjb92ehWGnGOKcEU6J6mOhFkPncLG2hGU4qdLuF8WiKSrEFfNBrBINBJUy+A1xAaFA1NpnyOuxxkzugQmVe7obwiWhl7b1bCrutejj8Hx0eoaehB84RwpyNIdXFPfRdbph9XeN7IkTsnRWg1nJ/JcCaAoCFxulCFEFgi2DSWpfIrbGHYyPQ5worMSQVmE2hUV7ZJewtMCs25igA0Gu1I8KzdtzZVnXllX0RMfpE2uaWgtM1nZoRf+VCXQbnt5njzEPCCvRZT7WAKliSiL0WnHTI6qt2Z2fOtqaXKORikoiKpCAA/6+vxppy7MRMIGhw9YGOp0BKtTZ4KInUWFoiYFNYhuRJsZ5o+qNdMJErIoAHZ+bWVvSg63V9wjUbCqWu/2J8tgkapqVq2feJEwiSnRR/OECVIyLPKAcaNaK3ewyUhkWjHe1qfgoMDcd348vvr4ty6yLaNhy8qdpFEMu01m4sKYRk3IhHlqOjwKO+UR9nm591kikRX71kTUHbuio1CZZCVGwUBtNVUzH3valhiLNPA=='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

public_ip = '32.192.174.208'
print(f"Polling activation key from http://{public_ip}/?activationRegion=us-east-1 ...")

for i in range(30):
    try:
        url = f"http://{public_ip}/?activationRegion=us-east-1"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            body = response.read().decode('utf-8')
            print("Response:", body[:200])
            break
    except Exception as e:
        print(f"Attempt {i+1}: {e}")
        time.sleep(10)
