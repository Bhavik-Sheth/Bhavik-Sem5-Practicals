import boto3, os

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIATNW5APTHX7DW6PDH'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'KLs92UhN8oYkR3D2FnK9nmFI7XQbPrBQxNelzwsr'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEB8aCXVzLXdlc3QtMiJHMEUCIQCqVWhk3p/gcVuZ9Xj2VDMcGr5py/by7UQpNCbWDE1uRwIgQxVoO82mmJsrkGG+aUOEfR9lFgzM1a7jT3ImybxWGVUqvQII6P//////////ARAAGgwyMzU2MTI5NjE5OTkiDK75XDlG/CYPMkhgoCqRAjCgkCnCZw37LayDTlVsiBAVaEYqV9tnXL1/sRUbpbwA8H1mq3q3S1f7IAhE1Dio0NZaxiwXrROlvAxvWxfEQuPOX85nxl2zvXt1AAEF1uFKQgl0CW34IGMuMuIyT4CxGNVmWl5WEiP4wXFyQOjpRoR2H+6PN+SGwZ5AreeRVoKNBlPHxsNsTzcfE5boClkILSMzc+5/PtsYSZ0R8w5HYe1rHNH8fV7O0zAIsgyd9yZ2DcD+1rj4ITwZX+r5hPvzuR8osIDRj/IAmteYAECpIhumqvrWk8F4c6NjY7ktUjWsltnBgZ/SiBBV8/TAf+yjXHi/nRGnthufL8yRmkyfD5k2RKmrQwA4Qy3Y02xuX6H0NTCG88jWBjqdAeCcjS1g2MZhXpyfQ8dg3WnWhOYb/5woc708CDY4ShDFpnNuP81I4vZVpZRsYXVObgibQChQ+if07LiqwC+hGBA3fhVmVBtAOJLJZ+U0eP1UYLNJyo6haB/TT+FIQVqt5oTlPDQb5e5pW9KCZa5yqgsdCaj8unaJsyM2VmfTCd/QSmh91+7DYpfnq10rS5F4N5diBx6yw9Yx8mDYgyU='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')
asg = boto3.client('autoscaling')

# Create new version with Arn in IamInstanceProfile
resp = ec2.create_launch_template_version(
    LaunchTemplateName='CafeTemplate',
    LaunchTemplateData={
        'ImageId': 'ami-0d722ed822c27b757',
        'InstanceType': 't2.micro',
        'KeyName': 'CafeKey',
        'SecurityGroupIds': ['sg-092930eef865c0306'],
        'IamInstanceProfile': {'Arn': 'arn:aws:iam::235612961999:instance-profile/CafeRole', 'Name': 'CafeRole'},
        'TagSpecifications': [{'ResourceType': 'instance', 'Tags': [{'Key': 'Name', 'Value': 'webserver'}]}]
    }
)
new_ver = str(resp['LaunchTemplateVersion']['VersionNumber'])
print('Created version:', new_ver)

ec2.modify_launch_template(
    LaunchTemplateName='CafeTemplate',
    DefaultVersion=new_ver
)
print('Set default version to:', new_ver)
