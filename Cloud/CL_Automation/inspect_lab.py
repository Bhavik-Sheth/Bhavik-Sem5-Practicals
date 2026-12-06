import os
import boto3

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAZ4CP2YHM72ATFG66'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'ooQZjoVdQC+hqqmmX6CISQbOCDGhjT8DNlNtyXZu'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEBkaCXVzLXdlc3QtMiJIMEYCIQDP1PX74gjuEBXntTpUC9U64lK/rIeXUPkKtJ4sKfxz+gIhAO5hSd5JyByFZzUMXPO+QBkbo5Vur2rxzGr6xuzlIQX9Kr0CCOL//////////wEQABoMNjc4NzcyMjYxMzM3IgzRhAj93PeKt7d1ThwqkQKLD+UrkDC97s3GPP9iUkbcmSBJ0beABO9zhbdMYGJFQns7cSJRVSTbnRJ8x3kf9CHO/afBjpNuCdjxKd5GStokrBD+r2FzKIeDPyZnUwCXCT1cbKys5pnD8BCKpyjGhZQbP6NSspRr8UzR5dXaycj3hU/2v5qH6zMyM7JYWkUOf41A6ARD5xpOHSuIr2yxCTUcVyVwPtlHKZRYtMUcPpSp8pi+DILV6pbb6/ZrkejBYUgBRncgbkPhM4uSh4Iy+XVDDC5oFvpv40Tyky/yRQ+jtp6/y/w0Hvx8gm2NHsbmRxVbbl5fKWgOaBv4cKcPj2PWxFO6nmNE0eWTasVYv3hvpnCG4L4XdjglAnB8aPVNcuEwur7H1gY6nAGif4WKNj2qcoQogQiHjy6TcDhsSZ4l5GX6i1QO7nvwfWmbG850Bn7n0JeWZ4rF3gWv1QHzDFow6qm7NqLrwEMv9H6NJGIRPFt1jHrWcppFASMKBUck0FHawDuGgXb9kEMx0ON+ucAxYZYCXHsmtiRCTC1p4YZzYavgN3Rm7iatK04c3oKHdjVQ6TWva71Yuf+o8Je3QgpLy73IHdg='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')

# 1. Discover VPC
vpcs = ec2.describe_vpcs(Filters=[{'Name': 'tag:Name', 'Values': ['Lab VPC']}])['Vpcs']
if not vpcs:
    vpcs = ec2.describe_vpcs()['Vpcs']
    for v in vpcs:
        print("VPC:", v['VpcId'], v.get('Tags'))
else:
    print("Lab VPC:", vpcs[0]['VpcId'])

vpc_id = vpcs[0]['VpcId']

# 2. Discover Subnets
subnets = ec2.describe_subnets(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['Subnets']
for s in subnets:
    name = [t['Value'] for t in s.get('Tags', []) if t['Key'] == 'Name']
    print(f"Subnet: {s['SubnetId']}, CIDR: {s['CidrBlock']}, AZ: {s['AvailabilityZone']}, Name: {name}")

# 3. Discover Security Groups
sgs = ec2.describe_security_groups(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['SecurityGroups']
for sg in sgs:
    print(f"SG: {sg['GroupId']}, Name: {sg['GroupName']}")

# 4. Discover Instances
instances = ec2.describe_instances(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['Reservations']
for r in instances:
    for inst in r['Instances']:
        name = [t['Value'] for t in inst.get('Tags', []) if t['Key'] == 'Name']
        print(f"Instance: {inst['InstanceId']}, State: {inst['State']['Name']}, Name: {name}, ImageId: {inst['ImageId']}")
