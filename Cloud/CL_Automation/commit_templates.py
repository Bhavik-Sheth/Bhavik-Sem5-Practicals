import boto3
import time

AWS_ACCESS_KEY_ID = "ASIAQZQCUDH3AV6B65C2"
AWS_SECRET_ACCESS_KEY = "YftDEj6LSUVBV+Xy9GqdjHbJ68pAEhQ18gXtvZUx"
AWS_SESSION_TOKEN = "IQoJb3JpZ2luX2VjECAaCXVzLXdlc3QtMiJHMEUCIQCP9eAiAYpG3aT4frkuJiVWFEROTlUipcvh7V6DdpRNZwIgKvkp09HJz5I+1JYiXQ2PW725SdbY0qIfYtMm5gQ/fSUqvQII6f//////////ARABGgwwNTQ3NjYzNDQ2OTQiDL8Y+Aa9eP7FDuKVySqRAkzOThxY+sv6nyqHoHpiLqNHHpDrJWt5RaeMPdIsaZXKNtBiYthx0KDy5+Fv8s1a9UurKzzxhE4lp+QqD2ZDzenHcfD2xUd9MwmwTKH3mxyvEl1qGB0hhpXUsOjjTxOeO4qFY+sAMdniUKFlEMF44noQ6U9xBxuLYFLZZ3b7mqaWuEvPARS4AQ8++raK9ZAmL3fnhZF2Q4d2SxnU4D6d2juR2ZT1GbKXmU1D26a3jMgzC5OHL4P9u6ONT0El94GLA3WvDWmir40nFuv0tXgjCl8Bpy/GtatUnB4hspavR8OMxoUmsK52zn1tdMM/TUFME4G4EI9lkIVRB/8rcfjVbseAoZunwI0RCFvLpFpgWFBZyzC4isnWBjqdASTrY1A+0pAcwrssa6QHf+HkUy02+UtcyNWnU31Ov2HxX/z9nGMBR5T19drwxl25Jb0lygWKoXlhem3/zfRZcj6ULkhvxAC3jL9LsWnNSkPlKqUCwD/olIFJ4Egcfg5Q2n6iJtBf/b7g5XUiUc400exO+oSM2PXiauZMRtpiTYDwzZmCf88V8AcLrYFHNTUz7lJDjh7iUapYR8wtKSw="
REGION = "us-east-1"

session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name=REGION
)

cc = session.client('codecommit')
repo_name = 'CFTemplatesRepo'

# cafe-network.yaml content (with Outputs for SubnetID and VpcID)
cafe_network_yaml = """AWSTemplateFormatVersion: 2010-09-09
Description: Network layer for the cafe

Resources:
  VPC:
    Type: AWS::EC2::VPC
    Properties:
      CidrBlock: 10.0.0.0/16
      EnableDnsSupport: true
      EnableDnsHostnames: true
      Tags:
        - Key: Name
          Value: Cafe VPC

  IGW:
    Type: AWS::EC2::InternetGateway
    Properties:
      Tags:
        - Key: Name
          Value: Cafe IGW

  VPCtoIGWConnection:
    Type: AWS::EC2::VPCGatewayAttachment
    DependsOn:
      - IGW
      - VPC
    Properties:
      InternetGatewayId: !Ref IGW
      VpcId: !Ref VPC

  PublicRouteTable:
    Type: AWS::EC2::RouteTable
    DependsOn: VPC
    Properties:
      VpcId: !Ref VPC
      Tags:
        - Key: Name
          Value: Cafe Public Route Table

  PublicRoute:
    Type: AWS::EC2::Route
    DependsOn:
      - PublicRouteTable
      - VPCtoIGWConnection
    Properties:
      DestinationCidrBlock: 0.0.0.0/0
      GatewayId: !Ref IGW
      RouteTableId: !Ref PublicRouteTable

  PublicSubnet:
    Type: AWS::EC2::Subnet
    DependsOn: VPC
    Properties:
      VpcId: !Ref VPC
      MapPublicIpOnLaunch: true
      CidrBlock: 10.0.0.0/24
      AvailabilityZone: !Select
        - 0
        - !GetAZs
          Ref: AWS::Region
      Tags:
        - Key: Name
          Value: Cafe Public Subnet

  PublicRouteTableAssociation:
    Type: AWS::EC2::SubnetRouteTableAssociation
    DependsOn:
      - PublicRouteTable
      - PublicSubnet
    Properties:
      RouteTableId: !Ref PublicRouteTable
      SubnetId: !Ref PublicSubnet

Outputs:
  PublicSubnet:
    Description: The subnet ID to use for public web servers
    Value:
      Ref: PublicSubnet
    Export:
      Name:
        'Fn::Sub': '${AWS::StackName}-SubnetID'
  VpcId:
    Description: The VPC ID
    Value:
      Ref: VPC
    Export:
      Name:
        'Fn::Sub': '${AWS::StackName}-VpcID'
"""

# Get parent commit
branch = cc.get_branch(repositoryName=repo_name, branchName='main')
parent_commit_id = branch['branch']['commitId']
print("Current main commit ID:", parent_commit_id)

# Put cafe-network.yaml
print("Committing templates/cafe-network.yaml to CodeCommit...")
res1 = cc.put_file(
    repositoryName=repo_name,
    branchName='main',
    fileContent=cafe_network_yaml.encode('utf-8'),
    filePath='templates/cafe-network.yaml',
    parentCommitId=parent_commit_id,
    commitMessage='initial commit of network template with exports',
    name='Sofia',
    email='sofia@example.com'
)
print("Commit 1 ID:", res1['commitId'])

# Now cafe-app.yaml content
cafe_app_yaml = """AWSTemplateFormatVersion: 2010-09-09
Description: Cafe application

Parameters:

  LatestAmiId:
    Type: 'AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>'
    Default: '/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2'

  CafeNetworkParameter:
    Type: String
    Default: update-cafe-network

  InstanceType:
    Type: String
    Default: t2.small
    AllowedValues:
      - t2.micro
      - t2.small
      - t3.micro
      - t3.small
    Description: Choose between t2.micro, t2.small, t3.micro, or t3.small.

Mappings:

  RegionMap:
    us-east-1:
      "keypair": "vockey"
    us-west-2:
      "keypair": "cafe-oregon"

Resources:

  CafeSG:
    Type: 'AWS::EC2::SecurityGroup'
    Properties:
      GroupDescription: Enable SSH, HTTP access
      VpcId: !ImportValue
        'Fn::Sub': '${CafeNetworkParameter}-VpcID'
      Tags:
        - Key: Name
          Value: CafeSG
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: '80'
          ToPort: '80'
          CidrIp: 0.0.0.0/0
        - IpProtocol: tcp
          FromPort: '22'
          ToPort: '22'
          CidrIp: 0.0.0.0/0

  CafeInstance:
    Type: AWS::EC2::Instance
    Properties:
      ImageId: !Ref LatestAmiId
      InstanceType: !Ref InstanceType
      KeyName: !FindInMap [RegionMap, !Ref "AWS::Region", keypair]
      IamInstanceProfile: CafeRole
      NetworkInterfaces:
        - DeviceIndex: '0'
          AssociatePublicIpAddress: 'true'
          SubnetId: !ImportValue
            'Fn::Sub': '${CafeNetworkParameter}-SubnetID'
          GroupSet:
            - !Ref CafeSG
      Tags:
        - Key: Name
          Value: Cafe Web Server
      UserData:
        Fn::Base64:
          !Sub |
            #!/bin/bash
            yum -y update
            yum install -y httpd mariadb-server wget
            amazon-linux-extras install -y lamp-mariadb10.2-php7.2 php7.2
            systemctl enable httpd
            systemctl start httpd
            systemctl enable mariadb
            systemctl start mariadb
            wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/15-lab-mod11-challenge-CFn/s3/cafe-app.sh
            chmod +x cafe-app.sh
            ./cafe-app.sh

Outputs:
  WebServerPublicIP:
    Value: !GetAtt 'CafeInstance.PublicIp'
"""

print("Committing templates/cafe-app.yaml to CodeCommit...")
res2 = cc.put_file(
    repositoryName=repo_name,
    branchName='main',
    fileContent=cafe_app_yaml.encode('utf-8'),
    filePath='templates/cafe-app.yaml',
    parentCommitId=res1['commitId'],
    commitMessage='add cafe-app template',
    name='Sofia',
    email='sofia@example.com'
)
print("Commit 2 ID:", res2['commitId'])
print("Both templates successfully committed to main branch!")
