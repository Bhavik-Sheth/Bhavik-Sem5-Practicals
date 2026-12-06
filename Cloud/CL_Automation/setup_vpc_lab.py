import boto3
import time

def setup_vpc_lab():
    region = 'us-east-1'
    ec2 = boto3.client('ec2', region_name=region)

    print("Step 1: Creating VPC 'Lab VPC' with CIDR 10.0.0.0/16...")
    vpc_res = ec2.create_vpc(
        CidrBlock='10.0.0.0/16',
        TagSpecifications=[
            {
                'ResourceType': 'vpc',
                'Tags': [{'Key': 'Name', 'Value': 'Lab VPC'}]
            }
        ]
    )
    vpc_id = vpc_res['Vpc']['VpcId']
    print(f"Created VPC: {vpc_id}")

    # Wait for VPC to become available
    waiter = ec2.get_waiter('vpc_available')
    waiter.wait(VpcIds=[vpc_id])

    # Enable DNS hostnames
    print("Enabling DNS hostnames on Lab VPC...")
    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={'Value': True})

    # Step 2: Creating subnets
    # First Availability Zone
    azs = ec2.describe_availability_zones()['AvailabilityZones']
    az1 = azs[0]['ZoneName']
    print(f"Using Availability Zone: {az1}")

    print("Creating Public Subnet (10.0.0.0/24)...")
    pub_sub_res = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock='10.0.0.0/24',
        AvailabilityZone=az1,
        TagSpecifications=[
            {
                'ResourceType': 'subnet',
                'Tags': [{'Key': 'Name', 'Value': 'Public Subnet'}]
            }
        ]
    )
    pub_sub_id = pub_sub_res['Subnet']['SubnetId']
    print(f"Created Public Subnet: {pub_sub_id}")

    print("Enabling auto-assign public IPv4 address on Public Subnet...")
    ec2.modify_subnet_attribute(SubnetId=pub_sub_id, MapPublicIpOnLaunch={'Value': True})

    print("Creating Private Subnet (10.0.2.0/23)...")
    priv_sub_res = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock='10.0.2.0/23',
        AvailabilityZone=az1,
        TagSpecifications=[
            {
                'ResourceType': 'subnet',
                'Tags': [{'Key': 'Name', 'Value': 'Private Subnet'}]
            }
        ]
    )
    priv_sub_id = priv_sub_res['Subnet']['SubnetId']
    print(f"Created Private Subnet: {priv_sub_id}")

    # Step 3: Creating Internet Gateway
    print("Creating Internet Gateway 'Lab IGW'...")
    igw_res = ec2.create_internet_gateway(
        TagSpecifications=[
            {
                'ResourceType': 'internet-gateway',
                'Tags': [{'Key': 'Name', 'Value': 'Lab IGW'}]
            }
        ]
    )
    igw_id = igw_res['InternetGateway']['InternetGatewayId']
    print(f"Created Internet Gateway: {igw_id}")

    print("Attaching Internet Gateway to Lab VPC...")
    ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)

    # Step 4: Route tables
    # Find default route table for Lab VPC and tag it 'Private Route Table'
    rts = ec2.describe_route_tables(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['RouteTables']
    main_rt_id = None
    for rt in rts:
        for assoc in rt.get('Associations', []):
            if assoc.get('Main'):
                main_rt_id = rt['RouteTableId']
                break
    
    if main_rt_id:
        print(f"Naming main route table ({main_rt_id}) to 'Private Route Table'...")
        ec2.create_tags(Resources=[main_rt_id], Tags=[{'Key': 'Name', 'Value': 'Private Route Table'}])

    print("Creating Public Route Table...")
    pub_rt_res = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=[
            {
                'ResourceType': 'route-table',
                'Tags': [{'Key': 'Name', 'Value': 'Public Route Table'}]
            }
        ]
    )
    pub_rt_id = pub_rt_res['RouteTable']['RouteTableId']
    print(f"Created Public Route Table: {pub_rt_id}")

    print("Adding default route 0.0.0.0/0 to Lab IGW...")
    ec2.create_route(
        RouteTableId=pub_rt_id,
        DestinationCidrBlock='0.0.0.0/0',
        GatewayId=igw_id
    )

    print("Associating Public Route Table with Public Subnet...")
    ec2.associate_route_table(RouteTableId=pub_rt_id, SubnetId=pub_sub_id)

    # Step 5: Security Group
    print("Creating Security Group 'App-SG'...")
    sg_res = ec2.create_security_group(
        GroupName='App-SG',
        Description='Allow HTTP traffic',
        VpcId=vpc_id,
        TagSpecifications=[
            {
                'ResourceType': 'security-group',
                'Tags': [{'Key': 'Name', 'Value': 'App-SG'}]
            }
        ]
    )
    sg_id = sg_res['GroupId']
    print(f"Created Security Group: {sg_id}")

    print("Authorizing HTTP inbound rule (0.0.0.0/0:80)...")
    ec2.authorize_security_group_ingress(
        GroupId=sg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'IpRanges': [
                    {
                        'CidrIp': '0.0.0.0/0',
                        'Description': 'Allow web access'
                    }
                ]
            }
        ]
    )

    # Step 6: Launch EC2 Instance
    user_data_script = """#!/bin/bash
# Install Apache Web Server and PHP
dnf install -y httpd wget php-fpm php-mysqli php-json php php-devel
dnf install -y mariadb105-server
# Download Lab files
wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/06-lab-mod7-guided-VPC/s3/scripts/al2023-inventory-app.zip -O inventory-app.zip
unzip inventory-app.zip -d /var/www/html/
# Download and install the AWS SDK for PHP
wget https://docs.aws.amazon.com/aws-sdk-php/v3/download/aws.zip
unzip aws.zip -d /var/www/html
# Turn on web server
systemctl enable httpd
systemctl start httpd
"""

    ami_id = 'ami-0ed59cbb87dfa8dba' # Amazon Linux 2023 AMI
    print(f"Launching App Server (t2.micro, {ami_id})...")
    instance_res = ec2.run_instances(
        ImageId=ami_id,
        InstanceType='t2.micro',
        KeyName='vockey',
        SubnetId=pub_sub_id,
        SecurityGroupIds=[sg_id],
        IamInstanceProfile={'Name': 'Inventory-App-Role'},
        UserData=user_data_script,
        MinCount=1,
        MaxCount=1,
        TagSpecifications=[
            {
                'ResourceType': 'instance',
                'Tags': [{'Key': 'Name', 'Value': 'App Server'}]
            }
        ]
    )
    instance_id = instance_res['Instances'][0]['InstanceId']
    print(f"Successfully launched instance: {instance_id}")

    print("Waiting for instance to be running...")
    instance_waiter = ec2.get_waiter('instance_running')
    instance_waiter.wait(InstanceIds=[instance_id])
    
    inst_desc = ec2.describe_instances(InstanceIds=[instance_id])['Reservations'][0]['Instances'][0]
    public_dns = inst_desc.get('PublicDnsName', '')
    public_ip = inst_desc.get('PublicIpAddress', '')
    print(f"Instance Running! Public IP: {public_ip}, Public DNS: {public_dns}")
    print("VPC Lab setup complete!")

if __name__ == '__main__':
    setup_vpc_lab()
