import urllib.request
import urllib.parse

answers = [
    (1, 'No'),
    (2, 'B'),
    (3, 'No'),
    (4, 'No')
]
url = 'https://qda5tro07c.execute-api.us-east-1.amazonaws.com/RecordAnswers'

for qnum, ans in answers:
    data = urllib.parse.urlencode({'qnum': qnum, 'answer': ans}).encode('utf-8')
    req = urllib.request.Request(url, data=data, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            print(f'Q{qnum} ({ans}): {resp.status} - {body.strip()}')
    except Exception as e:
        print(f'Q{qnum} error: {e}')
