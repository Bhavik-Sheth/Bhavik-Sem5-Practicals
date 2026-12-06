import boto3, os

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIATNW5APTHX7DW6PDH'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'KLs92UhN8oYkR3D2FnK9nmFI7XQbPrBQxNelzwsr'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEB8aCXVzLXdlc3QtMiJHMEUCIQCqVWhk3p/gcVuZ9Xj2VDMcGr5py/by7UQpNCbWDE1uRwIgQxVoO82mmJsrkGG+aUOEfR9lFgzM1a7jT3ImybxWGVUqvQII6P//////////ARAAGgwyMzU2MTI5NjE5OTkiDK75XDlG/CYPMkhgoCqRAjCgkCnCZw37LayDTlVsiBAVaEYqV9tnXL1/sRUbpbwA8H1mq3q3S1f7IAhE1Dio0NZaxiwXrROlvAxvWxfEQuPOX85nxl2zvXt1AAEF1uFKQgl0CW34IGMuMuIyT4CxGNVmWl5WEiP4wXFyQOjpRoR2H+6PN+SGwZ5AreeRVoKNBlPHxsNsTzcfE5boClkILSMzc+5/PtsYSZ0R8w5HYe1rHNH8fV7O0zAIsgyd9yZ2DcD+1rj4ITwZX+r5hPvzuR8osIDRj/IAmteYAECpIhumqvrWk8F4c6NjY7ktUjWsltnBgZ/SiBBV8/TAf+yjXHi/nRGnthufL8yRmkyfD5k2RKmrQwA4Qy3Y02xuX6H0NTCG88jWBjqdAeCcjS1g2MZhXpyfQ8dg3WnWhOYb/5woc708CDY4ShDFpnNuP81I4vZVpZRsYXVObgibQChQ+if07LiqwC+hGBA3fhVmVBtAOJLJZ+U0eP1UYLNJyo6haB/TT+FIQVqt5oTlPDQb5e5pW9KCZa5yqgsdCaj8unaJsyM2VmfTCd/QSmh91+7DYpfnq10rS5F4N5diBx6yw9Yx8mDYgyU='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')
iam = boto3.client('iam')

imgs = ec2.describe_images(Filters=[{'Name': 'name', 'Values': ['Cafe WebServer Image']}])['Images']
ami_id = imgs[0]['ImageId']
sgs = ec2.describe_security_groups(Filters=[{'Name': 'tag:Name', 'Values': ['CafeSG']}])['SecurityGroups']
cafesg_id = sgs[0]['GroupId']
roles = iam.list_instance_profiles_for_role(RoleName='CafeRole')['InstanceProfiles']
role_arn = roles[0]['Arn']
role_name = roles[0]['InstanceProfileName']

lts = ec2.describe_launch_template_versions(
    Filters=[{'Name': 'image-id', 'Values': [ami_id]}],
    Versions=[chr(36) + 'Latest']
)['LaunchTemplateVersions']

for lt in lts:
    d = lt['LaunchTemplateData']
    print('KeyName:', d.get('KeyName'))
    print('IamInstanceProfile Name check:', d['IamInstanceProfile']['Name'] == role_name)
    print('SecurityGroup check:', cafesg_id in d.get('SecurityGroupIds', []))
    tag_specs = d.get('TagSpecifications', [])
    found_tag = False
    for ts in tag_specs:
        if ts.get('ResourceType') == 'instance':
            for t in ts.get('Tags', []):
                if t.get('Key') == 'Name' and t.get('Value') == 'webserver':
                    found_tag = True
    print('Found tag webserver on instance?', found_tag)
