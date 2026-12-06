import urllib.request
import urllib.parse

answers = [
    (1, 'B'),
    (2, 'B'),
    (3, 'Yes'),
    (4, 'No'),
    (5, 'C')
]

url = 'https://coiwr967ii.execute-api.us-east-1.amazonaws.com/RecordAnswers'

for qnum, ans in answers:
    data = urllib.parse.urlencode({'qnum': str(qnum), 'answer': ans}).encode('utf-8')
    req = urllib.request.Request(url, data=data, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Q{qnum} ({ans}): {resp.status} - {resp.read().decode('utf-8')}")
    except Exception as e:
        print(f"Q{qnum} error: {e}")
