import boto3
import time

session = boto3.Session(
    aws_access_key_id='ASIAQ5EZAAJK2MZ7A64I',
    aws_secret_access_key='6OLaio0ab5rOKj6VdSQUu3Tm++VJUhv1o+QNAFUN',
    aws_session_token='''IQoJb3JpZ2luX2VjENj//////////wEaCXVzLXdlc3QtMiJGMEQCIBvQGWhYjpUBSDbm9abVYFJGPz8Abn32kP2sVuDj6rjnAiAyBHNOixVrt2o1gJQTTrWNNz1Vh/eue3GuWWxwwMqlfSq8Agih//////////8BEAAaDDA2MjU5Nzg5MDY0NSIMLFf7Sk6S+2zRt6PEKpACkytFkImvkxbb59NZTTRpU+dnS8GBNjQUuO3ARTvJ3pnTVP3Z5GDKXoABC7eT1l5/WdXrdwboHCDjHxos0my/yFrxl+yqhPxbxKfrer4ge1+xkE9kBlmg28jD1P5boPaIyfh3xM4rIx2hM13pynurZXqegz7XiO7JOT55US9JSBBlQ758C9RfdGVOvJ6nzWxbgQixr9BOo53w4WN4LU9AIbKtxZJBP7QBXXcl2FPOi8oJNGDJJO07c2IvO4IcCp3fCjRowpa8BWFUfaVpDx3ML7CW/o8+37F/2XkJdW5ufo1sK/+v8PHT4p1NRprSlUQYLZlypw22c1ASJkApLZRxUbt5hqfLIZW4y9j8I3u2bggw0a651gY6ngHXx2jzAEAjq9cphDPrhTOXq3G90r2CE1/g3hjWAeZrKbV7KAi8w0+iAI9yb03qPw09VYyO4tDscMWSg06/xyeuZZuUvj3X/zbH25Jg08MLgeTMYpTyyCsan/N8OdBNPLWRZinPil2slsZbb0BNHS11wBRXloaDpao4tu29kQ7YnotRNBTKbQn83DkxUqWHukOshCErqzLcaSrGgyNaGQ==''',
    region_name='us-east-1'
)
ssm = session.client('ssm')

shell_script = """#!/bin/bash
set -e
cat /home/ec2-user/environment/config.sh || true
head -n 25 /home/ec2-user/environment/phase_1/web_server_1/static/js/config.js || true
head -n 25 /home/ec2-user/environment/phase_2/web_server_2/static/js/config.js || true
head -n 25 /home/ec2-user/environment/phase_2/app_server_2/libs/config.js || true
"""

cmd = ssm.send_command(
    InstanceIds=['i-061167cbcd28ad7ed'],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': [shell_script]}
)
cmd_id = cmd['Command']['CommandId']

for _ in range(20):
    time.sleep(2)
    res = ssm.get_command_invocation(CommandId=cmd_id, InstanceId='i-061167cbcd28ad7ed')
    status = res['Status']
    if status in ['Success', 'Failed', 'Cancelled', 'TimedOut']:
        print('Output:\n', res.get('StandardOutputContent'))
        break
