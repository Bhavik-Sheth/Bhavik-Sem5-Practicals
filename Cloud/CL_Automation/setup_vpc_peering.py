import os
import boto3
import requests
import time

access_key = "ASIAVRZVMV63K7PPMTSC"
secret_key = "m4wq2dre4GZ0Y0q1XcGq2908tyrij7khpWNBpIVn"
session_token = """IQoJb3JpZ2luX2VjEBgaCXVzLXdlc3QtMiJIMEYCIQDBoaGr33xDDqBURqcXRluDknxN62aScTiZQE7+F7J63gIhAOEEprDoFG5AIJaGbYiOAbiT++GOyvnCs9+wrSDl0vLlKr0CCOH//////////wEQAhoMMzgxODI3MTk4OTAyIgz6SgMygNAlYiEpnSwqkQKNrh07H1nMwcEBiTRPumG858utldYLnpyFTFykMuWEKoHKuKvwo1n2FlnSWUJlGUFDLNS/yjnHi7r6d16UCd0w6DMAP0koS3O71nnwp1E0PAlkXiRCtOIFahM3JF2ACvM1diqFETZrCODpJHMAeLFO7bZTrUvo+Xbg++u6QRqjoOS9o5bZG+ecVuNLkOUiDt9atajzwRBTV+bFBDOFVXcH+VcwqvJIBKeR5GbDXaeNuyQBrIsOuNUtcnU0O5WBvMsPnnOdhJsa9qDQA84vcEFMXH337gSrtSGHIQcwysan3ZXcFLMyYwSp14rkUDlf6OIhIb9EnpwxelHgYuF/kj/MM9ZLwrQsOyLLPjOvI/09zWAwmrDH1gY6nAEy1fHGeV2yxr+U7dTlL4VoCVUkFiPnWj4oJ0de5G8fes1zlmDBmu+LXx3z37iT4GR4XmAh77VSKVi5NwvcwuCpiydXIYW2krdtfZ3qctdgCbnWESSelnKRMzU/8KiKEiZLhjL+FHdctcW49iukXQNTnJbjIDL+f8M1zAy8nTjstSK9DeDtOv6hW03+SRvsVzttPq6efndonrJ8QaU=""".strip()
region = "us-east-1"

session = boto3.Session(
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    aws_session_token=session_token,
    region_name=region
)

ec2 = session.client('ec2')
logs = session.client('logs')
iam = session.client('iam')

print("1. Identifying VPCs...")
vpcs = ec2.describe_vpcs()['Vpcs']
lab_vpc_id = None
shared_vpc_id = None
for v in vpcs:
    tags = {t['Key']: t['Value'] for t in v.get('Tags', [])}
    name = tags.get('Name', '')
    print(f"VPC: {v['VpcId']} ({name}) - CIDR: {v['CidrBlock']}")
    if name == 'Lab VPC':
        lab_vpc_id = v['VpcId']
        lab_cidr = v['CidrBlock']
    elif name == 'Shared VPC':
        shared_vpc_id = v['VpcId']
        shared_cidr = v['CidrBlock']

print(f"Lab VPC: {lab_vpc_id} ({lab_cidr}), Shared VPC: {shared_vpc_id} ({shared_cidr})")

# Check if peering connection already exists
peering_conns = ec2.describe_vpc_peering_connections(
    Filters=[{'Name': 'tag:Name', 'Values': ['Lab-Peer']}]
)['VpcPeeringConnections']

if peering_conns:
    pcx_id = peering_conns[0]['VpcPeeringConnectionId']
    print(f"Found existing peering connection: {pcx_id}")
else:
    print("Creating peering connection 'Lab-Peer'...")
    pcx = ec2.create_vpc_peering_connection(
        VpcId=lab_vpc_id,
        PeerVpcId=shared_vpc_id,
        TagSpecifications=[{
            'ResourceType': 'vpc-peering-connection',
            'Tags': [{'Key': 'Name', 'Value': 'Lab-Peer'}]
        }]
    )
    pcx_id = pcx['VpcPeeringConnection']['VpcPeeringConnectionId']
    print(f"Created peering connection: {pcx_id}")

# Check status and accept if pending-acceptance
pcx_desc = ec2.describe_vpc_peering_connections(VpcPeeringConnectionIds=[pcx_id])['VpcPeeringConnections'][0]
status = pcx_desc['Status']['Code']
print(f"Peering connection status: {status}")
if status == 'pending-acceptance':
    print("Accepting peering connection...")
    ec2.accept_vpc_peering_connection(VpcPeeringConnectionId=pcx_id)
    print("Accepted peering connection.")

# Configure Route Tables
print("\n2. Configuring Route Tables...")
# Task 2: Lab Public Route Table -> destination 10.5.0.0/16 target pcx
# Shared-VPC Route Table -> destination 10.0.0.0/16 target pcx
rts = ec2.describe_route_tables()['RouteTables']
for rt in rts:
    tags = {t['Key']: t['Value'] for t in rt.get('Tags', [])}
    name = tags.get('Name', '')
    rt_id = rt['RouteTableId']
    vpc_id = rt['VpcId']
    print(f"Route Table: {rt_id} ({name}) in {vpc_id}")

    if name == 'Lab Public Route Table' or (vpc_id == lab_vpc_id and 'public' in name.lower()):
        # Check if route to shared_cidr exists
        existing_route = any(r.get('DestinationCidrBlock') == shared_cidr for r in rt['Routes'])
        if not existing_route:
            print(f"Adding route to {shared_cidr} via {pcx_id} in {rt_id} ({name})")
            ec2.create_route(
                RouteTableId=rt_id,
                DestinationCidrBlock=shared_cidr,
                VpcPeeringConnectionId=pcx_id
            )
        else:
            print(f"Route to {shared_cidr} already exists in {rt_id}")

    if name == 'Shared-VPC Route Table' or (vpc_id == shared_vpc_id):
        # Check if route to lab_cidr exists
        existing_route = any(r.get('DestinationCidrBlock') == lab_cidr for r in rt['Routes'])
        if not existing_route:
            print(f"Adding route to {lab_cidr} via {pcx_id} in {rt_id} ({name})")
            ec2.create_route(
                RouteTableId=rt_id,
                DestinationCidrBlock=lab_cidr,
                VpcPeeringConnectionId=pcx_id
            )
        else:
            print(f"Route to {lab_cidr} already exists in {rt_id}")

# Task 3: Enabling VPC Flow Logs
print("\n3. Configuring VPC Flow Logs on Shared VPC...")
# Name: SharedVPCLogs
# Aggregation interval: 60s (1 min)
# Destination: CloudWatch Logs -> Log group ShareVPCFlowLogs
# IAM Role: vpc-flow-logs-Role
# Find role ARN for vpc-flow-logs-Role
role_arn = None
try:
    role = iam.get_role(RoleName='vpc-flow-logs-Role')
    role_arn = role['Role']['Arn']
    print(f"Found IAM role: {role_arn}")
except Exception as e:
    print(f"Error fetching role: {e}")

# Check if log group exists, create if not
try:
    logs.create_log_group(logGroupName='ShareVPCFlowLogs')
    print("Created CloudWatch log group 'ShareVPCFlowLogs'")
except logs.exceptions.ResourceAlreadyExistsException:
    print("CloudWatch log group 'ShareVPCFlowLogs' already exists")

# Check existing flow logs for Shared VPC
existing_fl = ec2.describe_flow_logs(
    Filters=[{'Name': 'resource-id', 'Values': [shared_vpc_id]}]
)['FlowLogs']

if not existing_fl:
    print(f"Creating Flow Log for {shared_vpc_id}...")
    res = ec2.create_flow_logs(
        ResourceIds=[shared_vpc_id],
        ResourceType='VPC',
        TrafficType='ALL',
        LogDestinationType='cloud-watch-logs',
        LogGroupName='ShareVPCFlowLogs',
        DeliverLogsPermissionArn=role_arn,
        MaxAggregationInterval=60,
        TagSpecifications=[{
            'ResourceType': 'vpc-flow-log',
            'Tags': [{'Key': 'Name', 'Value': 'SharedVPCLogs'}]
        }]
    )
    print("Flow log created:", res)
else:
    print("Existing flow logs found:", [fl['FlowLogId'] for fl in existing_fl])

print("\nSetup automated successfully!")
