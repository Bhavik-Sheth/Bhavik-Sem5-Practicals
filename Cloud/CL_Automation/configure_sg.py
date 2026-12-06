import boto3
import time

ec2 = boto3.client('ec2', region_name='us-east-1')

# 1. Check if LambdaSG already exists
vpcs = ec2.describe_vpcs()
lab_vpc = [v['VpcId'] for v in vpcs['Vpcs'] if any(t['Value']=='Lab VPC' for t in v.get('Tags', []))][0]
print(f"Lab VPC ID: {lab_vpc}")

existing_sgs = ec2.describe_security_groups(
    Filters=[
        {'Name': 'vpc-id', 'Values': [lab_vpc]},
        {'Name': 'group-name', 'Values': ['LambdaSG']}
    ]
)['SecurityGroups']

if existing_sgs:
    lambda_sg_id = existing_sgs[0]['GroupId']
    print(f"LambdaSG already exists: {lambda_sg_id}")
else:
    res = ec2.create_security_group(
        GroupName='LambdaSG',
        Description='Security group for Lambda function to access RDS',
        VpcId=lab_vpc,
        TagSpecifications=[
            {
                'ResourceType': 'security-group',
                'Tags': [{'Key': 'Name', 'Value': 'LambdaSG'}]
            }
        ]
    )
    lambda_sg_id = res['GroupId']
    print(f"Created LambdaSG: {lambda_sg_id}")

# In EC2, a newly created security group by default has outbound all traffic to 0.0.0.0/0.
# Let's verify outbound rules on LambdaSG:
sg_info = ec2.describe_security_groups(GroupIds=[lambda_sg_id])['SecurityGroups'][0]
print("LambdaSG Egress:", sg_info['IpPermissionsEgress'])

# 2. Update DatabaseSG (sg-0901d1149439c4a64)
# Add inbound rule: MYSQL/Aurora (port 3306) from LambdaSG
db_sg_id = 'sg-0901d1149439c4a64'
db_sg_info = ec2.describe_security_groups(GroupIds=[db_sg_id])['SecurityGroups'][0]
has_rule = False
for rule in db_sg_info['IpPermissions']:
    if rule.get('FromPort') == 3306 and rule.get('ToPort') == 3306:
        for pair in rule.get('UserIdGroupPairs', []):
            if pair.get('GroupId') == lambda_sg_id:
                has_rule = True
                break

if not has_rule:
    ec2.authorize_security_group_ingress(
        GroupId=db_sg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 3306,
                'ToPort': 3306,
                'UserIdGroupPairs': [{'GroupId': lambda_sg_id}]
            }
        ]
    )
    print(f"Added inbound rule to DatabaseSG {db_sg_id} for source {lambda_sg_id}")
else:
    print(f"Inbound rule to DatabaseSG for {lambda_sg_id} already exists.")
