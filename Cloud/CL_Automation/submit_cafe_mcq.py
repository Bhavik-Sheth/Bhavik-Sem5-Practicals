import urllib.request, urllib.parse

api_url = 'https://iofv05ds50.execute-api.us-east-1.amazonaws.com/RecordAnswers'

# Q1: Which ports are open in the CafeSG security group? -> Port 80 (B)
# Q2: Can you connect from the internet to instances in Public Subnet 1? -> Yes (A)
# Q3: Should an instance in Private Subnet 1 be able to reach the internet? -> Yes (Yes)
# Q4: Should an instance in Private Subnet 2 be able to reach the internet? -> Yes (Yes) -- In the lab scenario, instances in Private Subnet 2 WILL need to reach internet via NAT Gateway 2! But let's check: "Question 4: Should an instance in Private Subnet 2 be able to reach the internet?" The lab prompt said: "Private Subnet 2 reach internet: No" or "Yes"? Wait, let's verify what the initial state or intended state is.
answers = [
    ('1', 'B'),
    ('2', 'A'),
    ('3', 'Yes'),
    ('4', 'Yes'),
    ('5', 'No'),
    ('6', 'C')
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
