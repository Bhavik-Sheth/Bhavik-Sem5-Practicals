import boto3
import time

session = boto3.Session(
    aws_access_key_id='ASIAQ5EZAAJK2MZ7A64I',
    aws_secret_access_key='6OLaio0ab5rOKj6VdSQUu3Tm++VJUhv1o+QNAFUN',
    aws_session_token='''IQoJb3JpZ2luX2VjENj//////////wEaCXVzLXdlc3QtMiJGMEQCIBvQGWhYjpUBSDbm9abVYFJGPz8Abn32kP2sVuDj6rjnAiAyBHNOixVrt2o1gJQTTrWNNz1Vh/eue3GuWWxwwMqlfSq8Agih//////////8BEAAaDDA2MjU5Nzg5MDY0NSIMLFf7Sk6S+2zRt6PEKpACkytFkImvkxbb59NZTTRpU+dnS8GBNjQUuO3ARTvJ3pnTVP3Z5GDKXoABC7eT1l5/WdXrdwboHCDjHxos0my/yFrxl+yqhPxbxKfrer4ge1+xkE9kBlmg28jD1P5boPaIyfh3xM4rIx2hM13pynurZXqegz7XiO7JOT55US9JSBBlQ758C9RfdGVOvJ6nzWxbgQixr9BOo53w4WN4LU9AIbKtxZJBP7QBXXcl2FPOi8oJNGDJJO07c2IvO4IcCp3fCjRowpa8BWFUfaVpDx3ML7CW/o8+37F/2XkJdW5ufo1sK/+v8PHT4p1NRprSlUQYLZlypw22c1ASJkApLZRxUbt5hqfLIZW4y9j8I3u2bggw0a651gY6ngHXx2jzAEAjq9cphDPrhTOXq3G90r2CE1/g3hjWAeZrKbV7KAi8w0+iAI9yb03qPw09VYyO4tDscMWSg06/xyeuZZuUvj3X/zbH25Jg08MLgeTMYpTyyCsan/N8OdBNPLWRZinPil2slsZbb0BNHS11wBRXloaDpao4tu29kQ7YnotRNBTKbQn83DkxUqWHukOshCErqzLcaSrGgyNaGQ==''',
    region_name='us-east-1'
)
ssm = session.client('ssm')

cmds = [
    'cd /home/ec2-user/environment',
    'find . -type f -name "*.js" -exec sed -i "s/\\[EC2IP\\]/34.196.210.146/g" {} +',
    'find . -type f -name "*.js" -exec sed -i "s/\\[Public IPv4 address of Phase1 EC2\\]/34.196.210.146/gI" {} +',
    'find . -type f -name "*.js" -exec sed -i "s/\\[Public IPv4 address of Phase2 EC2\\]/34.196.210.146/gI" {} +',
    'find . -type f -name "*.js" -exec sed -i "s/\\[Phase1bucket\\]/c221278a5579587l17309351t1w0625978906-phase1bucket-brjx5rtyse4w/g" {} +',
    'find . -type f -name "*.js" -exec sed -i "s/\\[Phase2bucket\\]/c221278a5579587l17309351t1w0625978906-phase2bucket-gqnun2bsurm5/g" {} +',
    'find . -type f -name "*.js" -exec sed -i "s|\\[Phase2 SQS URL\\]|https://sqs.us-east-1.amazonaws.com/062597890645/ImageApp|g" {} +',
    'find . -type f -name "*.js" -exec sed -i "s/::8009/:8009/g" {} +',
    'pkill -f node || true',
    'cd /home/ec2-user/environment/phase_1/web_server_1 && nohup npm start > /home/ec2-user/web_server_1.log 2>&1 &',
    'cd /home/ec2-user/environment/phase_1/app_server_1 && nohup npm start > /home/ec2-user/app_server_1.log 2>&1 &',
    'cd /home/ec2-user/environment/phase_2/web_server_2 && nohup npm start > /home/ec2-user/web_server_2.log 2>&1 &',
    'cd /home/ec2-user/environment/phase_2/app_server_2 && nohup npm start > /home/ec2-user/app_server_2.log 2>&1 &',
    'sleep 3',
    'ps aux | grep node'
]

cmd = ssm.send_command(
    InstanceIds=['i-061167cbcd28ad7ed'],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': cmds}
)
cmd_id = cmd['Command']['CommandId']

for _ in range(20):
    time.sleep(2)
    res = ssm.get_command_invocation(CommandId=cmd_id, InstanceId='i-061167cbcd28ad7ed')
    status = res['Status']
    if status in ['Success', 'Failed', 'Cancelled', 'TimedOut']:
        print('Output:\n', res.get('StandardOutputContent'))
        print('Error:\n', res.get('StandardErrorContent'))
        break
