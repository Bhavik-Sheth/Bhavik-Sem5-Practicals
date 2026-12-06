import urllib.request
import re

url = "http://32.192.174.208/?activationRegion=us-east-1"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as response:
    body = response.read().decode('utf-8')
    print("Full response length:", len(body))
    print(body)
