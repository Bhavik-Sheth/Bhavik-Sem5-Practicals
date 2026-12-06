import os
import boto3
import time

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIATNW5APTHX7DW6PDH'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'KLs92UhN8oYkR3D2FnK9nmFI7XQbPrBQxNelzwsr'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEB8aCXVzLXdlc3QtMiJHMEUCIQCqVWhk3p/gcVuZ9Xj2VDMcGr5py/by7UQpNCbWDE1uRwIgQxVoO82mmJsrkGG+aUOEfR9lFgzM1a7jT3ImybxWGVUqvQII6P//////////ARAAGgwyMzU2MTI5NjE5OTkiDK75XDlG/CYPMkhgoCqRAjCgkCnCZw37LayDTlVsiBAVaEYqV9tnXL1/sRUbpbwA8H1mq3q3S1f7IAhE1Dio0NZaxiwXrROlvAxvWxfEQuPOX85nxl2zvXt1AAEF1uFKQgl0CW34IGMuMuIyT4CxGNVmWl5WEiP4wXFyQOjpRoR2H+6PN+SGwZ5AreeRVoKNBlPHxsNsTzcfE5boClkILSMzc+5/PtsYSZ0R8w5HYe1rHNH8fV7O0zAIsgyd9yZ2DcD+1rj4ITwZX+r5hPvzuR8osIDRj/IAmteYAECpIhumqvrWk8F4c6NjY7ktUjWsltnBgZ/SiBBV8/TAf+yjXHi/nRGnthufL8yRmkyfD5k2RKmrQwA4Qy3Y02xuX6H0NTCG88jWBjqdAeCcjS1g2MZhXpyfQ8dg3WnWhOYb/5woc708CDY4ShDFpnNuP81I4vZVpZRsYXVObgibQChQ+if07LiqwC+hGBA3fhVmVBtAOJLJZ+U0eP1UYLNJyo6haB/TT+FIQVqt5oTlPDQb5e5pW9KCZa5yqgsdCaj8unaJsyM2VmfTCd/QSmh91+7DYpfnq10rS5F4N5diBx6yw9Yx8mDYgyU='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')
asg = boto3.client('autoscaling')
elbv2 = boto3.client('elbv2')

VPC_ID = 'vpc-04339ba89b9f78bee'
PUBLIC_SUBNET_1 = 'subnet-04c18ae37f5a38d5f'   # 10.0.0.0/24, us-east-1a
PUBLIC_SUBNET_2 = 'subnet-021c45545a74174e1'   # 10.0.1.0/24, us-east-1b
PRIVATE_SUBNET_1 = 'subnet-02646ffa598b5242b'  # 10.0.2.0/24, us-east-1a
PRIVATE_SUBNET_2 = 'subnet-087cb391f31e71fd9'  # 10.0.3.0/24, us-east-1b
PRIVATE_RT_2 = 'rtb-0b75e692c54e2567a'
AMI_ID = 'ami-0d722ed822c27b757'
CAFESG_ID = 'sg-092930eef865c0306'

print("=== STEP 2: Multi-AZ Network Configuration ===")
# 2.1 Allocate Elastic IP
print("Allocating Elastic IP for NAT Gateway 2...")
eip = ec2.allocate_address(
    Domain='vpc',
    TagSpecifications=[{'ResourceType': 'elastic-ip', 'Tags': [{'Key': 'Name', 'Value': 'NAT Gateway 2 EIP'}]}]
)
eip_alloc_id = eip['AllocationId']
print(f"Allocated EIP: {eip_alloc_id} ({eip.get('PublicIp')})")

# 2.2 Create NAT Gateway in Public Subnet 2
print("Creating NAT Gateway 2 in Public Subnet 2...")
nat_gw = ec2.create_nat_gateway(
    AllocationId=eip_alloc_id,
    SubnetId=PUBLIC_SUBNET_2,
    TagSpecifications=[{'ResourceType': 'natgateway', 'Tags': [{'Key': 'Name', 'Value': 'NAT Gateway 2'}]}]
)
nat_gw_id = nat_gw['NatGateway']['NatGatewayId']
print(f"Created NAT Gateway: {nat_gw_id}")

# 2.3 Wait for NAT Gateway to become available
print("Waiting for NAT Gateway 2 to become available...")
waiter = ec2.get_waiter('nat_gateway_available')
waiter.wait(NatGatewayIds=[nat_gw_id])
print("NAT Gateway 2 is available.")

# 2.4 Update Private Route Table 2 with default route to NAT Gateway 2
print(f"Adding 0.0.0.0/0 route via {nat_gw_id} to Private Route Table 2 ({PRIVATE_RT_2})...")
try:
    ec2.create_route(
        RouteTableId=PRIVATE_RT_2,
        DestinationCidrBlock='0.0.0.0/0',
        NatGatewayId=nat_gw_id
    )
    print("Route created successfully.")
except Exception as e:
    print(f"Route creation: {e}")

print("\n=== STEP 3: Launch Template Creation ===")
TEMPLATE_NAME = 'CafeTemplate'
print(f"Creating Launch Template {TEMPLATE_NAME}...")
try:
    lt_resp = ec2.create_launch_template(
        LaunchTemplateName=TEMPLATE_NAME,
        LaunchTemplateData={
            'ImageId': AMI_ID,
            'InstanceType': 't2.micro',
            'KeyName': 'CafeKey',
            'SecurityGroupIds': [CAFESG_ID],
            'IamInstanceProfile': {'Name': 'CafeRole'},
            'TagSpecifications': [
                {
                    'ResourceType': 'instance',
                    'Tags': [{'Key': 'Name', 'Value': 'webserver'}]
                }
            ]
        }
    )
    lt_id = lt_resp['LaunchTemplate']['LaunchTemplateId']
    print(f"Launch Template created: {lt_id}")
except Exception as e:
    print(f"Launch template: {e}")

print("\n=== STEP 4: Auto Scaling Group Creation ===")
ASG_NAME = 'CafeASG'
print(f"Creating Auto Scaling Group {ASG_NAME}...")
try:
    asg.create_auto_scaling_group(
        AutoScalingGroupName=ASG_NAME,
        LaunchTemplate={
            'LaunchTemplateName': TEMPLATE_NAME,
            'Version': '$Latest'
        },
        MinSize=2,
        MaxSize=6,
        DesiredCapacity=2,
        VPCZoneIdentifier=f"{PRIVATE_SUBNET_1},{PRIVATE_SUBNET_2}",
        Tags=[
            {
                'Key': 'Name',
                'Value': 'webserver',
                'PropagateAtLaunch': True
            }
        ]
    )
    print("Auto Scaling Group created.")
except Exception as e:
    print(f"ASG creation: {e}")

print("Adding Target Tracking Scaling Policy on CPU (25%)...")
try:
    asg.put_scaling_policy(
        AutoScalingGroupName=ASG_NAME,
        PolicyName='CafeTargetTrackingPolicy',
        PolicyType='TargetTrackingScaling',
        TargetTrackingConfiguration={
            'PredefinedMetricSpecification': {
                'PredefinedMetricType': 'ASGAverageCPUUtilization'
            },
            'TargetValue': 25.0
        },
        EstimatedInstanceWarmup=60
    )
    print("Target tracking policy attached.")
except Exception as e:
    print(f"Policy: {e}")

print("\n=== STEP 5: Application Load Balancer Creation ===")
# 5.1 Create Security Group for ALB
print("Creating Security Group for ALB (CafeLBSG)...")
try:
    sg_resp = ec2.create_security_group(
        GroupName='CafeLBSG',
        Description='Allow HTTP inbound traffic to ALB',
        VpcId=VPC_ID
    )
    alb_sg_id = sg_resp['GroupId']
    ec2.authorize_security_group_ingress(
        GroupId=alb_sg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
            }
        ]
    )
    print(f"Created CafeLBSG: {alb_sg_id}")
except Exception as e:
    print(f"ALB SG: {e}")
    alb_sg_id = ec2.describe_security_groups(
        Filters=[{'Name': 'group-name', 'Values': ['CafeLBSG']}]
    )['SecurityGroups'][0]['GroupId']
    print(f"Using existing CafeLBSG: {alb_sg_id}")

# 5.2 Create Target Group
print("Creating Target Group CafeTG...")
try:
    tg_resp = elbv2.create_target_group(
        Name='CafeTG',
        Protocol='HTTP',
        Port=80,
        VpcId=VPC_ID,
        TargetType='instance',
        HealthCheckProtocol='HTTP',
        HealthCheckPort='traffic-port',
        HealthCheckPath='/cafe/',
        HealthCheckIntervalSeconds=30,
        HealthCheckTimeoutSeconds=5,
        HealthyThresholdCount=2,
        UnhealthyThresholdCount=2
    )
    tg_arn = tg_resp['TargetGroups'][0]['TargetGroupArn']
    print(f"Created Target Group: {tg_arn}")
except Exception as e:
    print(f"Target Group: {e}")
    tg_arn = elbv2.describe_target_groups(Names=['CafeTG'])['TargetGroups'][0]['TargetGroupArn']

# 5.3 Create Application Load Balancer
print("Creating Application Load Balancer CafeALB...")
try:
    alb_resp = elbv2.create_load_balancer(
        Name='CafeALB',
        Subnets=[PUBLIC_SUBNET_1, PUBLIC_SUBNET_2],
        SecurityGroups=[alb_sg_id],
        Scheme='internet-facing',
        Type='application',
        IpAddressType='ipv4'
    )
    alb_arn = alb_resp['LoadBalancers'][0]['LoadBalancerArn']
    alb_dns = alb_resp['LoadBalancers'][0]['DNSName']
    print(f"Created ALB: {alb_arn}")
    print(f"ALB DNS: {alb_dns}")
except Exception as e:
    print(f"ALB: {e}")
    alb_desc = elbv2.describe_load_balancers(Names=['CafeALB'])['LoadBalancers'][0]
    alb_arn = alb_desc['LoadBalancerArn']
    alb_dns = alb_desc['DNSName']

# 5.4 Create Listener
print("Creating Listener on port 80 forwarding to CafeTG...")
try:
    elbv2.create_listener(
        LoadBalancerArn=alb_arn,
        Protocol='HTTP',
        Port=80,
        DefaultActions=[
            {
                'Type': 'forward',
                'TargetGroupArn': tg_arn
            }
        ]
    )
    print("Listener created.")
except Exception as e:
    print(f"Listener: {e}")

# 5.5 Attach Target Group to Auto Scaling Group
print("Attaching Target Group to Auto Scaling Group...")
try:
    asg.attach_load_balancer_target_groups(
        AutoScalingGroupName=ASG_NAME,
        TargetGroupARNs=[tg_arn]
    )
    print("Attached CafeTG to CafeASG successfully.")
except Exception as e:
    print(f"Attach target group: {e}")

print("\n=== Provisioning Complete. Waiting for ALB to become active ===")
alb_waiter = elbv2.get_waiter('load_balancer_available')
alb_waiter.wait(LoadBalancerArns=[alb_arn])
print(f"ALB {alb_dns} is active and ready!")
