import os
import boto3
import base64
import time

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAZ4CP2YHM72ATFG66'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'ooQZjoVdQC+hqqmmX6CISQbOCDGhjT8DNlNtyXZu'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEBkaCXVzLXdlc3QtMiJIMEYCIQDP1PX74gjuEBXntTpUC9U64lK/rIeXUPkKtJ4sKfxz+gIhAO5hSd5JyByFZzUMXPO+QBkbo5Vur2rxzGr6xuzlIQX9Kr0CCOL//////////wEQABoMNjc4NzcyMjYxMzM3IgzRhAj93PeKt7d1ThwqkQKLD+UrkDC97s3GPP9iUkbcmSBJ0beABO9zhbdMYGJFQns7cSJRVSTbnRJ8x3kf9CHO/afBjpNuCdjxKd5GStokrBD+r2FzKIeDPyZnUwCXCT1cbKys5pnD8BCKpyjGhZQbP6NSspRr8UzR5dXaycj3hU/2v5qH6zMyM7JYWkUOf41A6ARD5xpOHSuIr2yxCTUcVyVwPtlHKZRYtMUcPpSp8pi+DILV6pbb6/ZrkejBYUgBRncgbkPhM4uSh4Iy+XVDDC5oFvpv40Tyky/yRQ+jtp6/y/w0Hvx8gm2NHsbmRxVbbl5fKWgOaBv4cKcPj2PWxFO6nmNE0eWTasVYv3hvpnCG4L4XdjglAnB8aPVNcuEwur7H1gY6nAGif4WKNj2qcoQogQiHjy6TcDhsSZ4l5GX6i1QO7nvwfWmbG850Bn7n0JeWZ4rF3gWv1QHzDFow6qm7NqLrwEMv9H6NJGIRPFt1jHrWcppFASMKBUck0FHawDuGgXb9kEMx0ON+ucAxYZYCXHsmtiRCTC1p4YZzYavgN3Rm7iatK04c3oKHdjVQ6TWva71Yuf+o8Je3QgpLy73IHdg='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')
elbv2 = boto3.client('elbv2')
asg = boto3.client('autoscaling')
rds = boto3.client('rds')

print("--- Starting Automation for High Availability Lab ---")

# Step 1: Discover VPC and Subnets
vpc_id = ec2.describe_vpcs(Filters=[{'Name': 'tag:Name', 'Values': ['Lab VPC']}])['Vpcs'][0]['VpcId']
subnets = ec2.describe_subnets(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['Subnets']

subnet_map = {}
for s in subnets:
    name = [t['Value'] for t in s.get('Tags', []) if t['Key'] == 'Name'][0]
    subnet_map[name] = s['SubnetId']
print("Subnet Map:", subnet_map)

# Step 2: Create Security Group Inventory-LB
existing_sgs = ec2.describe_security_groups(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['SecurityGroups']
sg_map = {sg['GroupName']: sg['GroupId'] for sg in existing_sgs}

if 'Inventory-LB' not in sg_map:
    print("Creating Security Group Inventory-LB...")
    res = ec2.create_security_group(
        GroupName='Inventory-LB',
        Description='Enable web access to load balancer',
        VpcId=vpc_id,
        TagSpecifications=[{'ResourceType': 'security-group', 'Tags': [{'Key': 'Name', 'Value': 'Inventory-LB'}]}]
    )
    lb_sg_id = res['GroupId']
    # Authorize HTTP and HTTPS inbound
    ec2.authorize_security_group_ingress(
        GroupId=lb_sg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'IpRanges': [{'CidrIp': '0.0.0.0/0', 'Description': 'HTTP'}]
            },
            {
                'IpProtocol': 'tcp',
                'FromPort': 443,
                'ToPort': 443,
                'IpRanges': [{'CidrIp': '0.0.0.0/0', 'Description': 'HTTPS'}]
            }
        ]
    )
    sg_map['Inventory-LB'] = lb_sg_id
    print(f"Created Inventory-LB SG: {lb_sg_id}")
else:
    lb_sg_id = sg_map['Inventory-LB']
    print(f"Inventory-LB SG exists: {lb_sg_id}")

# Step 3: Create Target Group Inventory-App
existing_tgs = elbv2.describe_target_groups(Names=['Inventory-App'])['TargetGroups'] if 'Inventory-App' in [tg['TargetGroupName'] for tg in elbv2.describe_target_groups().get('TargetGroups', [])] else []
if not existing_tgs:
    print("Creating Target Group Inventory-App...")
    tg_res = elbv2.create_target_group(
        Name='Inventory-App',
        Protocol='HTTP',
        Port=80,
        VpcId=vpc_id,
        HealthCheckProtocol='HTTP',
        HealthCheckPort='traffic-port',
        HealthCheckPath='/',
        HealthCheckIntervalSeconds=10,
        HealthCheckTimeoutSeconds=5,
        HealthyThresholdCount=2,
        UnhealthyThresholdCount=2,
        TargetType='instance'
    )
    tg_arn = tg_res['TargetGroups'][0]['TargetGroupArn']
    print(f"Created Target Group: {tg_arn}")
else:
    tg_arn = existing_tgs[0]['TargetGroupArn']
    print(f"Target Group exists: {tg_arn}")

# Step 4: Create Application Load Balancer Inventory-LB
existing_lbs = elbv2.describe_load_balancers(Names=['Inventory-LB'])['LoadBalancers'] if 'Inventory-LB' in [lb['LoadBalancerName'] for lb in elbv2.describe_load_balancers().get('LoadBalancers', [])] else []
if not existing_lbs:
    print("Creating ALB Inventory-LB...")
    lb_res = elbv2.create_load_balancer(
        Name='Inventory-LB',
        Subnets=[subnet_map['Public Subnet 1'], subnet_map['Public Subnet 2']],
        SecurityGroups=[lb_sg_id],
        Scheme='internet-facing',
        Type='application',
        IpAddressType='ipv4'
    )
    lb_arn = lb_res['LoadBalancers'][0]['LoadBalancerArn']
    lb_dns = lb_res['LoadBalancers'][0]['DNSName']
    print(f"Created ALB: {lb_arn}, DNS: {lb_dns}")
    
    # Create Listener on HTTP:80 forwarding to Inventory-App
    print("Creating Listener...")
    elbv2.create_listener(
        LoadBalancerArn=lb_arn,
        Protocol='HTTP',
        Port=80,
        DefaultActions=[{'Type': 'forward', 'TargetGroupArn': tg_arn}]
    )
else:
    lb_arn = existing_lbs[0]['LoadBalancerArn']
    lb_dns = existing_lbs[0]['DNSName']
    print(f"ALB exists: {lb_arn}, DNS: {lb_dns}")

# Step 5: Create AMI from Web Server 1
inst_res = ec2.describe_instances(Filters=[{'Name': 'tag:Name', 'Values': ['Web Server 1']}, {'Name': 'instance-state-name', 'Values': ['running']}])['Reservations']
web_server_id = inst_res[0]['Instances'][0]['InstanceId']
print(f"Found Web Server 1: {web_server_id}")

existing_amis = ec2.describe_images(Owners=['self'], Filters=[{'Name': 'name', 'Values': ['Web Server AMI']}])['Images']
if not existing_amis:
    print(f"Creating AMI Web Server AMI from {web_server_id}...")
    ami_res = ec2.create_image(
        InstanceId=web_server_id,
        Name='Web Server AMI',
        Description='Lab AMI for Web Server',
        NoReboot=True
    )
    ami_id = ami_res['ImageId']
    print(f"Creating AMI: {ami_id}. Waiting for it to become available...")
    waiter = ec2.get_waiter('image_available')
    waiter.wait(ImageIds=[ami_id])
    print(f"AMI {ami_id} is available!")
else:
    ami_id = existing_amis[0]['ImageId']
    print(f"AMI exists: {ami_id}, State: {existing_amis[0]['State']}")
    if existing_amis[0]['State'] != 'available':
        print(f"Waiting for AMI {ami_id}...")
        waiter = ec2.get_waiter('image_available')
        waiter.wait(ImageIds=[ami_id])

# Step 6: Create Launch Template Inventory-LT
user_data_script = """#!/bin/bash
# Install Apache Web Server and PHP
yum install -y httpd mysql
amazon-linux-extras install -y php7.2
# Download Lab files
wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/12-lab-mod10-guided-Scaling/s3/scripts/inventory-app.zip
unzip inventory-app.zip -d /var/www/html/
# Download and install the AWS SDK for PHP
wget https://github.com/aws/aws-sdk-php/releases/download/3.62.3/aws.zip
unzip aws -d /var/www/html
# Turn on web server
chkconfig httpd on
service httpd start
"""
user_data_b64 = base64.b64encode(user_data_script.encode('utf-8')).decode('utf-8')

app_sg_id = sg_map['Inventory-App']

try:
    existing_lts = ec2.describe_launch_templates(LaunchTemplateNames=['Inventory-LT']).get('LaunchTemplates', [])
except Exception:
    existing_lts = []
if not existing_lts:
    print("Creating Launch Template Inventory-LT...")
    lt_res = ec2.create_launch_template(
        LaunchTemplateName='Inventory-LT',
        LaunchTemplateData={
            'ImageId': ami_id,
            'InstanceType': 't2.micro',
            'KeyName': 'vockey',
            'SecurityGroupIds': [app_sg_id],
            'UserData': user_data_b64,
            'IamInstanceProfile': {'Name': 'Inventory-App-Role'},
            'Monitoring': {'Enabled': True},
            'TagSpecifications': [
                {
                    'ResourceType': 'instance',
                    'Tags': [{'Key': 'Name', 'Value': 'Inventory-App'}]
                }
            ]
        }
    )
    print("Created Launch Template Inventory-LT")
else:
    print("Launch Template Inventory-LT already exists")

# Step 7: Create Auto Scaling Group Inventory-ASG
existing_asgs = asg.describe_auto_scaling_groups(AutoScalingGroupNames=['Inventory-ASG'])['AutoScalingGroups']
if not existing_asgs:
    print("Creating Auto Scaling Group Inventory-ASG...")
    asg.create_auto_scaling_group(
        AutoScalingGroupName='Inventory-ASG',
        LaunchTemplate={
            'LaunchTemplateName': 'Inventory-LT',
            'Version': '$Latest'
        },
        MinSize=2,
        MaxSize=2,
        DesiredCapacity=2,
        VPCZoneIdentifier=f"{subnet_map['Private Subnet 1']},{subnet_map['Private Subnet 2']}",
        TargetGroupARNs=[tg_arn],
        HealthCheckType='ELB',
        HealthCheckGracePeriod=90,
        Tags=[
            {
                'Key': 'Name',
                'Value': 'Inventory-App',
                'PropagateAtLaunch': True
            }
        ]
    )
    asg.enable_metrics_collection(
        AutoScalingGroupName='Inventory-ASG',
        Granularity='1Minute'
    )
    print("Created Auto Scaling Group Inventory-ASG")
else:
    print("Auto Scaling Group Inventory-ASG already exists")

# Step 8: Update Security Groups
# 8.1 Inventory-App: Inbound HTTP 80 from Inventory-LB
print("Updating Inventory-App Security Group...")
app_rules = ec2.describe_security_groups(GroupIds=[app_sg_id])['SecurityGroups'][0]['IpPermissions']
has_lb_rule = any(
    rule.get('FromPort') == 80 and any(pair.get('GroupId') == lb_sg_id for pair in rule.get('UserIdGroupPairs', []))
    for rule in app_rules
)
if not has_lb_rule:
    ec2.authorize_security_group_ingress(
        GroupId=app_sg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'UserIdGroupPairs': [{'GroupId': lb_sg_id, 'Description': 'Traffic from load balancer'}]
            }
        ]
    )
    print(f"Added rule to Inventory-App allowing HTTP from {lb_sg_id}")

# 8.2 Inventory-DB: Inbound MySQL 3306 from Inventory-App, remove old 10.0.0.0/16 rule
db_sg_id = sg_map['Inventory-DB']
print("Updating Inventory-DB Security Group...")
db_rules = ec2.describe_security_groups(GroupIds=[db_sg_id])['SecurityGroups'][0]['IpPermissions']
# Revoke existing rules if any
if db_rules:
    try:
        ec2.revoke_security_group_ingress(GroupId=db_sg_id, IpPermissions=db_rules)
        print("Revoked old rules in Inventory-DB")
    except Exception as e:
        print("Error revoking old rules:", e)

ec2.authorize_security_group_ingress(
    GroupId=db_sg_id,
    IpPermissions=[
        {
            'IpProtocol': 'tcp',
            'FromPort': 3306,
            'ToPort': 3306,
            'UserIdGroupPairs': [{'GroupId': app_sg_id, 'Description': 'Traffic from application servers'}]
        }
    ]
)
print(f"Added rule to Inventory-DB allowing 3306 from {app_sg_id}")

# Step 9: Optional Task 1 - RDS Multi-AZ and DB Class
print("Configuring RDS Multi-AZ...")
try:
    rds.modify_db_instance(
        DBInstanceIdentifier='inventory-db',
        MultiAZ=True,
        DBInstanceClass='db.t3.small',
        AllocatedStorage=20,
        ApplyImmediately=True
    )
    print("RDS modification initiated (Multi-AZ=True, Class=db.t3.small, AllocatedStorage=20)")
except Exception as e:
    print("RDS modification error/note:", e)

# Step 10: Optional Task 2 - High Availability NAT Gateway
print("Configuring NAT Gateway 2...")
existing_nats = ec2.describe_nat_gateways(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}, {'Name': 'state', 'Values': ['available', 'pending']}])['NatGateways']
nat2 = None
for n in existing_nats:
    names = [t['Value'] for t in n.get('Tags', []) if t['Key'] == 'Name']
    if 'NatGateway2' in names or n['SubnetId'] == subnet_map['Public Subnet 2']:
        nat2 = n
        break

if not nat2:
    print("Allocating Elastic IP for NatGateway2...")
    eip = ec2.allocate_address(Domain='vpc', TagSpecifications=[{'ResourceType': 'elastic-ip', 'Tags': [{'Key': 'Name', 'Value': 'NatGateway2-EIP'}]}])
    eip_alloc_id = eip['AllocationId']
    print(f"Allocated EIP: {eip_alloc_id}")
    
    print("Creating NatGateway2 in Public Subnet 2...")
    nat_res = ec2.create_nat_gateway(
        SubnetId=subnet_map['Public Subnet 2'],
        AllocationId=eip_alloc_id,
        TagSpecifications=[{'ResourceType': 'natgateway', 'Tags': [{'Key': 'Name', 'Value': 'NatGateway2'}]}]
    )
    nat2_id = nat_res['NatGateway']['NatGatewayId']
    print(f"Created NatGateway2: {nat2_id}")
else:
    nat2_id = nat2['NatGatewayId']
    print(f"NatGateway2 exists: {nat2_id}")

# Create Private Route Table 2
rts = ec2.describe_route_tables(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['RouteTables']
rt2 = None
for r in rts:
    names = [t['Value'] for t in r.get('Tags', []) if t['Key'] == 'Name']
    if 'Private Route Table 2' in names:
        rt2 = r
        break

if not rt2:
    print("Creating Private Route Table 2...")
    rt_res = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=[{'ResourceType': 'route-table', 'Tags': [{'Key': 'Name', 'Value': 'Private Route Table 2'}]}]
    )
    rt2_id = rt_res['RouteTable']['RouteTableId']
    print(f"Created Private Route Table 2: {rt2_id}")
else:
    rt2_id = rt2['RouteTableId']
    print(f"Private Route Table 2 exists: {rt2_id}")

# Associate with Private Subnet 2
sub2_id = subnet_map['Private Subnet 2']
# Check current association of Private Subnet 2
sub2_assoc = None
for r in rts:
    for a in r.get('Associations', []):
        if a.get('SubnetId') == sub2_id:
            sub2_assoc = a['RouteTableAssociationId']
            break

if sub2_assoc:
    print(f"Replacing route table association for Private Subnet 2 to {rt2_id}...")
    try:
        ec2.replace_route_table_association(AssociationId=sub2_assoc, RouteTableId=rt2_id)
        print("Associated Private Subnet 2 with Private Route Table 2")
    except Exception as e:
        print("Subnet association replace note:", e)
else:
    try:
        ec2.associate_route_table(RouteTableId=rt2_id, SubnetId=sub2_id)
        print("Associated Private Subnet 2 with Private Route Table 2")
    except Exception as e:
        print("Subnet association note:", e)

# Add route 0.0.0.0/0 -> NatGateway2 (wait if nat2 is pending)
print("Checking route 0.0.0.0/0 -> NatGateway2...")
rt2_routes = ec2.describe_route_tables(RouteTableIds=[rt2_id])['RouteTables'][0]['Routes']
has_nat_route = any(route.get('DestinationCidrBlock') == '0.0.0.0/0' for route in rt2_routes)
if not has_nat_route:
    # Wait until NAT is available
    print(f"Waiting for NatGateway2 {nat2_id} to be available...")
    while True:
        nat_desc = ec2.describe_nat_gateways(NatGatewayIds=[nat2_id])['NatGateways'][0]
        state = nat_desc['State']
        print(f"NatGateway2 state: {state}")
        if state == 'available':
            break
        time.sleep(10)
    ec2.create_route(
        RouteTableId=rt2_id,
        DestinationCidrBlock='0.0.0.0/0',
        NatGatewayId=nat2_id
    )
    print("Added route 0.0.0.0/0 -> NatGateway2 to Private Route Table 2")
else:
    print("Route 0.0.0.0/0 already exists in Private Route Table 2")

print("\n--- All configuration tasks successfully executed! ---")
