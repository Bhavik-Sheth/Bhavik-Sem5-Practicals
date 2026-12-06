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
su - ec2-user -c "cd /home/ec2-user/environment/phase_1/web_server_1 && nohup npm start > web1.log 2>&1 &"
su - ec2-user -c "cd /home/ec2-user/environment/phase_1/app_server_1 && nohup npm start > app1.log 2>&1 &"
su - ec2-user -c "cd /home/ec2-user/environment/phase_2/web_server_2 && nohup npm start > web2.log 2>&1 &"
su - ec2-user -c "cd /home/ec2-user/environment/phase_2/app_server_2 && nohup npm start > app2.log 2>&1 &"
sleep 5
ss -tuln
"""

res = ssm.send_command(
    InstanceIds=[instance_id],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': [script]}
)

cid = res['Command']['CommandId']
print("Command ID:", cid)
time.sleep(8)
inv = ssm.get_command_invocation(CommandId=cid, InstanceId=instance_id)
print('Status:', inv['Status'])
print('Output:\n', inv.get('StandardOutputContent', ''))
