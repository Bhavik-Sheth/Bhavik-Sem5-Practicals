import os
import boto3

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIATNW5APTHX7DW6PDH'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'KLs92UhN8oYkR3D2FnK9nmFI7XQbPrBQxNelzwsr'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEB8aCXVzLXdlc3QtMiJHMEUCIQCqVWhk3p/gcVuZ9Xj2VDMcGr5py/by7UQpNCbWDE1uRwIgQxVoO82mmJsrkGG+aUOEfR9lFgzM1a7jT3ImybxWGVUqvQII6P//////////ARAAGgwyMzU2MTI5NjE5OTkiDK75XDlG/CYPMkhgoCqRAjCgkCnCZw37LayDTlVsiBAVaEYqV9tnXL1/sRUbpbwA8H1mq3q3S1f7IAhE1Dio0NZaxiwXrROlvAxvWxfEQuPOX85nxl2zvXt1AAEF1uFKQgl0CW34IGMuMuIyT4CxGNVmWl5WEiP4wXFyQOjpRoR2H+6PN+SGwZ5AreeRVoKNBlPHxsNsTzcfE5boClkILSMzc+5/PtsYSZ0R8w5HYe1rHNH8fV7O0zAIsgyd9yZ2DcD+1rj4ITwZX+r5hPvzuR8osIDRj/IAmteYAECpIhumqvrWk8F4c6NjY7ktUjWsltnBgZ/SiBBV8/TAf+yjXHi/nRGnthufL8yRmkyfD5k2RKmrQwA4Qy3Y02xuX6H0NTCG88jWBjqdAeCcjS1g2MZhXpyfQ8dg3WnWhOYb/5woc708CDY4ShDFpnNuP81I4vZVpZRsYXVObgibQChQ+if07LiqwC+hGBA3fhVmVBtAOJLJZ+U0eP1UYLNJyo6haB/TT+FIQVqt5oTlPDQb5e5pW9KCZa5yqgsdCaj8unaJsyM2VmfTCd/QSmh91+7DYpfnq10rS5F4N5diBx6yw9Yx8mDYgyU='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')

print("--- VPCs ---")
vpcs = ec2.describe_vpcs()['Vpcs']
for v in vpcs:
    print(v.get('VpcId'), [t['Value'] for t in v.get('Tags', []) if t['Key'] == 'Name'])

print("\n--- Subnets ---")
subnets = ec2.describe_subnets()['Subnets']
for s in subnets:
    name = [t['Value'] for t in s.get('Tags', []) if t['Key'] == 'Name']
    print(s['SubnetId'], s['VpcId'], s['AvailabilityZone'], s['CidrBlock'], name)

print("\n--- Route Tables ---")
rts = ec2.describe_route_tables()['RouteTables']
for r in rts:
    name = [t['Value'] for t in r.get('Tags', []) if t['Key'] == 'Name']
    print(r['RouteTableId'], name, [(a.get('SubnetId'), a.get('Main')) for a in r['Associations']])

print("\n--- NAT Gateways ---")
nats = ec2.describe_nat_gateways()['NatGateways']
for n in nats:
    name = [t['Value'] for t in n.get('Tags', []) if t['Key'] == 'Name']
    print(n['NatGatewayId'], n['SubnetId'], n['State'], name)

print("\n--- Security Groups ---")
sgs = ec2.describe_security_groups()['SecurityGroups']
for sg in sgs:
    print(sg['GroupId'], sg['GroupName'])

print("\n--- AMIs ---")
amis = ec2.describe_images(Owners=['self'])['Images']
for ami in amis:
    print(ami['ImageId'], ami.get('Name'))

print("\n--- Key Pairs ---")
keys = ec2.describe_key_pairs()['KeyPairs']
for k in keys:
    print(k['KeyName'])

print("\n--- IAM Roles / Instance Profiles ---")
iam = boto3.client('iam')
profiles = iam.list_instance_profiles()['InstanceProfiles']
for p in profiles:
    print(p['InstanceProfileName'], p['Arn'])
