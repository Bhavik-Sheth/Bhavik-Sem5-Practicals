import urllib.request, urllib.parse

answers = {
    '1': 'Yes',
    '2': 'Yes',
    '3': 'C',
    '4': 'Yes',
    '5': 'OptionalNot',
    '6': 'C',
    '7': 'Yes'
}

url = 'https://nsmipjx326.execute-api.us-east-1.amazonaws.com/RecordAnswers'

for qnum, ans in answers.items():
    data = urllib.parse.urlencode({'qnum': qnum, 'answer': ans}).encode('utf-8')
    req = urllib.request.Request(url, data=data, method='POST')
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8', errors='ignore')
            print(f'Q{qnum}: {ans} -> Status {resp.status}, Body: {body[:100]}')
    except Exception as e:
        print(f'Q{qnum} failed:', e)
