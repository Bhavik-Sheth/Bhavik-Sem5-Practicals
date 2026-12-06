import urllib.request, urllib.parse

api_url = 'https://iofv05ds50.execute-api.us-east-1.amazonaws.com/RecordAnswers'
data = urllib.parse.urlencode({'qnum': '4', 'answer': 'No'}).encode('utf-8')
req = urllib.request.Request(api_url, data=data, method='POST')
with urllib.request.urlopen(req) as resp:
    print(resp.read().decode('utf-8')[:200])
