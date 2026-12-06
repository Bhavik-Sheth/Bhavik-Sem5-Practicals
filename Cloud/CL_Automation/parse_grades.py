import urllib.request
import re

url = 'https://labs.vocareum.com/main/main.php?m=grades_review&modalMode=1&asnId=5579572&stepid=5579573&userid=5240598&vockey=e4ff1c292398215e4cbc8f70ed99602df173be8fc883fcf17abf194c39c0b5a7'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

# Save full html for analysis
with open('grades_review.html', 'w', encoding='utf-8') as f:
    f.write(html)

for match in re.finditer(r'\[Task \d+\][^<]+', html):
    print(match.group(0))

# Also search for submission output / feedback / comments
feedback = re.findall(r'<div[^>]*class="[^"]*(?:feedback|comment|submission|output)[^"]*"[^>]*>(.*?)</div>', html, re.DOTALL | re.IGNORECASE)
for fb in feedback:
    print("FB:", ' '.join(re.sub(r'<[^>]+>', ' ', fb).split()))
