import boto3

ec2 = boto3.client('ec2', region_name='us-east-1')
res = ec2.describe_instances()
for r in res['Reservations']:
    for i in r['Instances']:
        name = next((t['Value'] for t in i.get('Tags', []) if t['Key'] == 'Name'), 'Unknown')
        sgs = [sg['GroupId'] for sg in i['SecurityGroups']]
        print(f"{name} | {i['InstanceId']} | {i['State']['Name']} | {i.get('PublicIpAddress')} | SG: {sgs}")
