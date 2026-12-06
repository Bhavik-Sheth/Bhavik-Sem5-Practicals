import boto3
import time

session = boto3.Session(
    aws_access_key_id='ASIA4F2O3CQQYJYFSRAN',
    aws_secret_access_key='GXOzEICYv77Zo8EhMzuGic9pH2g7YAqJNqYQZCOd',
    aws_session_token='''IQoJb3JpZ2luX2VjEBoaCXVzLXdlc3QtMiJIMEYCIQCKSzcS/dQUG9VgqGbgcah9urVeiZQheOOwNTb8ksgkmwIhAOOl2Wr+kudJQ0hjjQ8bHtpV/0fsaGj+L4GukkzonpG2Kr0CCOP//////////wEQABoMODM3MTQ3MTA0Mjg5IgxfN1or5jmhkqfEYIwqkQI9YPYTh4rFlgRbztMxSEVUxPpjXAK5JFfKmNqfrG41DByYUXMCK3r8kgqCHBydgc3bgojLALYw36Yie4ExX+jc2iH2C70qeIJZPhwuemwsrUad+5i5h5cHZXF12MQK3HMKbi7tkHAvNJAD0igHp8S5TzXP9Kmdfg7R7y+LJ4PAudJI8Ny4q2EHZW13pjBuRxSZODCporTL0uPI9pEEHvVQTCs62sU4T89NWkK+3Bqt1Rsh4mPNKw1j4p4LUgkRAe1fHszwdcEKuAr1nFfRBzfYw7rowab/D0TIgOL26OHs2IWXXArp1Xm8jc6jF+oIEZwraXrypvlahfzsjdsiH1cPv8KUkS4jOhI7QaOrP+SSVsMwvOrH1gY6nAEDwIyRru/P8us0L+A+vu6yYsPErp2W+5YH85GQtmhh+0iPA1aOFeY32FTrRVkkceThfytAA8k037ZrsdzQIRiEHBrp4WXClhUUx0xMWyl3uWJAlT8GgmqssxbwTlJ4bweioCr3KkAFYMB3E/quThtkS+lRGbutjkL5uXLJMFHjoodgwxJdXQ4tGjrDhwdpdzYi79W8AQcdLuLNNqI=''',
    region_name='us-east-1'
)
ssm = session.client('ssm')
instance_id = 'i-026bd068119fc843e'

script = """
su - ec2-user -c "
cd /home/ec2-user/environment
cat << 'EOF' > test_flow.py
import urllib.request
import urllib.parse
import json
import time

print('Uploading image to Phase 1...')
try:
    boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
    body = (
        f'--{boundary}\\r\\n'
        f'Content-Disposition: form-data; name=\"image\"; filename=\"test1.png\"\\r\\n'
        f'Content-Type: image/png\\r\\n\\r\\n'
        f'\\x89PNG\\r\\n\\x1a\\n\\x00\\x00\\x00\\rIHDR\\x00\\x00\\x00\\x01\\x00\\x00\\x00\\x01\\x08\\x06\\x00\\x00\\x00\\x1f\\x15c4\\x00\\x00\\x00\\rIDATx\\x9cc`\\x00\\x00\\x00\\x02\\x00\\x01H\\xaf\\xa4q\\x00\\x00\\x00\\x00IEND\\xaeB`\\x82\\r\\n'
        f'--{boundary}--\\r\\n'
    ).encode('latin1')
    req = urllib.request.Request(
        'http://localhost:8008/upload',
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    res = urllib.request.urlopen(req, timeout=10)
    print('Phase 1 upload:', res.status, res.read().decode('utf-8'))
except Exception as e:
    print('Phase 1 upload error:', e)

print('Uploading image to Phase 2...')
try:
    req2 = urllib.request.Request(
        'http://localhost:8007/upload',
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    res2 = urllib.request.urlopen(req2, timeout=10)
    print('Phase 2 upload:', res2.status, res2.read().decode('utf-8'))
except Exception as e:
    print('Phase 2 upload error:', e)

time.sleep(3)

print('Polling SQS via Phase 2 App Server...')
try:
    poll_res = urllib.request.urlopen('http://localhost:8010/poll', timeout=10)
    print('Phase 2 poll:', poll_res.status, poll_res.read().decode('utf-8'))
except Exception as e:
    print('Phase 2 poll error:', e)

EOF
python3 test_flow.py
"
"""

res = ssm.send_command(
    InstanceIds=[instance_id],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': [script]}
)

cid = res['Command']['CommandId']
time.sleep(8)
inv = ssm.get_command_invocation(CommandId=cid, InstanceId=instance_id)
print('Output:\n', inv.get('StandardOutputContent', ''))
