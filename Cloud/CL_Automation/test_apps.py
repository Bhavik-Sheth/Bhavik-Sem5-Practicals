import urllib.request
import urllib.parse
import json
import time

ec2_ip = '52.22.243.145'

# 1. Phase 1 test
print("Testing Phase 1 (Port 8008)...")
try:
    req = urllib.request.urlopen(f"http://{ec2_ip}:8008/", timeout=5)
    print("Phase 1 Web Server reachable, status:", req.status)
except Exception as e:
    print("Phase 1 Web Server error:", e)

# 2. Phase 2 test
print("Testing Phase 2 (Port 8007)...")
try:
    req = urllib.request.urlopen(f"http://{ec2_ip}:8007/", timeout=5)
    print("Phase 2 Web Server reachable, status:", req.status)
except Exception as e:
    print("Phase 2 Web Server error:", e)

# 3. Test Phase 2 upload & polling
# Let's create a minimal test image and upload it to Phase 2 web server
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="image"; filename="test.png"\r\n'
    f'Content-Type: image/png\r\n\r\n'
    f'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\rIDATx\x9cc`\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82\r\n'
    f'--{boundary}--\r\n'
).encode('latin1')

req = urllib.request.Request(
    f"http://{ec2_ip}:8007/upload",
    data=body,
    headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}'
    }
)

try:
    res = urllib.request.urlopen(req, timeout=10)
    print("Phase 2 upload response:", res.status, res.read().decode('utf-8'))
except Exception as e:
    print("Phase 2 upload error:", e)

# Trigger SQS poll via Phase 2 app server (Port 8010)
print("Triggering Poll on App Server (Port 8010)...")
try:
    poll_req = urllib.request.urlopen(f"http://{ec2_ip}:8010/poll", timeout=10)
    print("App server poll response:", poll_req.status, poll_req.read().decode('utf-8'))
except Exception as e:
    print("App server poll error:", e)

print("Verification complete!")
