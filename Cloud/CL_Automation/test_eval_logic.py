import boto3, os

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIATNW5APTHX7DW6PDH'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'KLs92UhN8oYkR3D2FnK9nmFI7XQbPrBQxNelzwsr'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEB8aCXVzLXdlc3QtMiJHMEUCIQCqVWhk3p/gcVuZ9Xj2VDMcGr5py/by7UQpNCbWDE1uRwIgQxVoO82mmJsrkGG+aUOEfR9lFgzM1a7jT3ImybxWGVUqvQII6P//////////ARAAGgwyMzU2MTI5NjE5OTkiDK75XDlG/CYPMkhgoCqRAjCgkCnCZw37LayDTlVsiBAVaEYqV9tnXL1/sRUbpbwA8H1mq3q3S1f7IAhE1Dio0NZaxiwXrROlvAxvWxfEQuPOX85nxl2zvXt1AAEF1uFKQgl0CW34IGMuMuIyT4CxGNVmWl5WEiP4wXFyQOjpRoR2H+6PN+SGwZ5AreeRVoKNBlPHxsNsTzcfE5boClkILSMzc+5/PtsYSZ0R8w5HYe1rHNH8fV7O0zAIsgyd9yZ2DcD+1rj4ITwZX+r5hPvzuR8osIDRj/IAmteYAECpIhumqvrWk8F4c6NjY7ktUjWsltnBgZ/SiBBV8/TAf+yjXHi/nRGnthufL8yRmkyfD5k2RKmrQwA4Qy3Y02xuX6H0NTCG88jWBjqdAeCcjS1g2MZhXpyfQ8dg3WnWhOYb/5woc708CDY4ShDFpnNuP81I4vZVpZRsYXVObgibQChQ+if07LiqwC+hGBA3fhVmVBtAOJLJZ+U0eP1UYLNJyo6haB/TT+FIQVqt5oTlPDQb5e5pW9KCZa5yqgsdCaj8unaJsyM2VmfTCd/QSmh91+7DYpfnq10rS5F4N5diBx6yw9Yx8mDYgyU='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')
iam = boto3.client('iam')

# 1. DescribeImages
imgs = ec2.describe_images(Filters=[{'Name': 'name', 'Values': ['Cafe WebServer Image']}])['Images']
ami_id = imgs[0]['ImageId']
print('AMI ID:', ami_id)

# 2. DescribeSecurityGroups
sgs = ec2.describe_security_groups(Filters=[{'Name': 'tag:Name', 'Values': ['CafeSG']}])['SecurityGroups']
cafesg_id = sgs[0]['GroupId']
print('CafeSG ID:', cafesg_id)

# 3. ListInstanceProfilesForRole
roles = iam.list_instance_profiles_for_role(RoleName='CafeRole')['InstanceProfiles']
role_arn = roles[0]['Arn']
role_name = roles[0]['InstanceProfileName']
print('Role Arn:', role_arn, 'Role Name:', role_name)

# 4. DescribeLaunchTemplateVersions
lts = ec2.describe_launch_template_versions(
    Filters=[{'Name': 'image-id', 'Values': [ami_id]}],
    Versions=[chr(36) + 'Latest']
)['LaunchTemplateVersions']
print('Found LTs:', len(lts))
for lt in lts:
    data = lt['LaunchTemplateData']
    print('LT Name:', lt['LaunchTemplateName'])
    print('InstanceType == t2.micro?', data.get('InstanceType') == 't2.micro')
    print('SecurityGroupIds contains cafesg_id?', cafesg_id in data.get('SecurityGroupIds', []))
    print('SecurityGroups contains CafeSG?', 'CafeSG' in data.get('SecurityGroups', []))
    print('IamInstanceProfile Arn?', data.get('IamInstanceProfile', {}).get('Arn'))
    print('IamInstanceProfile Name?', data.get('IamInstanceProfile', {}).get('Name'))
    print('TagSpecifications:', data.get('TagSpecifications'))
