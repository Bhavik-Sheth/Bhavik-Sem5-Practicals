import urllib.request, urllib.parse

api_url = 'https://2o7ktxbs83.execute-api.us-east-1.amazonaws.com/RecordAnswers'

answers = [
    ('1', 'B'),    # Port 80
    ('2', 'A'),    # Yes - If the instance has a public IP address, and the security group and network ACL allow it
    ('3', 'Yes'),  # Yes
    ('4', 'Yes'),  # Yes
    ('5', 'No'),   # No
    ('6', 'C')     # Cafe WebServer Image
]

for qnum, ans in answers:
    data = urllib.parse.urlencode({'qnum': qnum, 'answer': ans}).encode('utf-8')
    req = urllib.request.Request(api_url, data=data, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            content = resp.read().decode('utf-8')
            print(f'Q{qnum} ({ans}): {content[:200]}')
    except Exception as e:
        print(f'Q{qnum} failed: {e}')
