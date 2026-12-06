import boto3

ec2 = boto3.client('ec2', region_name='us-east-1')
sg = ec2.describe_security_groups(GroupIds=['sg-020eb2d1168a8a308'])
print("Security Group Rules:")
for perm in sg['SecurityGroups'][0]['IpPermissions']:
    print(perm)

inst = ec2.describe_instances(InstanceIds=['i-0c3480cb67f5b57b0'])['Reservations'][0]['Instances'][0]
print("\nSubnet ID:", inst.get('SubnetId'))
print("Vpc ID:", inst.get('VpcId'))
print("IAM Profile:", inst.get('IamInstanceProfile'))
