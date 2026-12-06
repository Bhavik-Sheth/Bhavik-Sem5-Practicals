import os
import boto3
import time

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAUDUWET4OJ3BT5XYA'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'P32vaLwVbjHWqrAY35iNIaoOv6hcAwigdc5cBM3v'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIDL4ptpYUCNBLf7upqqQ2wElYYUkFsn6EvCTOHI+gdCRAiEA5iukcPVToXCdKwMxCC3AkfalBtb+miotXCbR+Y145oIqvAIIzv//////////ARAAGgwyODI3MDg5NzUzODgiDFB6FaLilYsdgv97RyqQAooenYLT+QtjN7Xij0TO51Y9QZWofovDKpQYZ+AKuTV2dE+jE0Bjb92ehWGnGOKcEU6J6mOhFkPncLG2hGU4qdLuF8WiKSrEFfNBrBINBJUy+A1xAaFA1NpnyOuxxkzugQmVe7obwiWhl7b1bCrutejj8Hx0eoaehB84RwpyNIdXFPfRdbph9XeN7IkTsnRWg1nJ/JcCaAoCFxulCFEFgi2DSWpfIrbGHYyPQ5worMSQVmE2hUV7ZJewtMCs25igA0Gu1I8KzdtzZVnXllX0RMfpE2uaWgtM1nZoRf+VCXQbnt5njzEPCCvRZT7WAKliSiL0WnHTI6qt2Z2fOtqaXKORikoiKpCAA/6+vxppy7MRMIGhw9YGOp0BKtTZ4KInUWFoiYFNYhuRJsZ5o+qNdMJErIoAHZ+bWVvSg63V9wjUbCqWu/2J8tgkapqVq2feJEwiSnRR/OECVIyLPKAcaNaK3ewyUhkWjHe1qfgoMDcd348vvr4ty6yLaNhy8qdpFEMu01m4sKYRk3IhHlqOjwKO+UR9nm591kikRX71kTUHbuio1CZZCVGwUBtNVUzH3valhiLNPA=='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')

# Find AMI ami-08ace451ee3252737
ami_id = 'ami-08ace451ee3252737'

# Find On-Prem-Subnet
subnets = ec2.describe_subnets(
    Filters=[{'Name': 'tag:Name', 'Values': ['On-Prem-Subnet']}]
)['Subnets']
subnet_id = subnets[0]['SubnetId']
print("Subnet ID:", subnet_id)

# Find Security Groups: FileGatewayAccess and OnPremSshAccess
sgs = ec2.describe_security_groups()['SecurityGroups']
sg_ids = []
for sg in sgs:
    name = sg['GroupName']
    if 'FileGatewayAccess' in name or 'OnPremSshAccess' in name:
        print(f"Found SG: {name} ({sg['GroupId']})")
        sg_ids.append(sg['GroupId'])

# Check key pair vockey
key_pairs = ec2.describe_key_pairs(KeyNames=['vockey'])['KeyPairs']
print("Key pair:", key_pairs[0]['KeyName'])

# Block device mapping:
# Root volume (80GB gp3)
# Additional EBS volume for cache: 150GB gp3 (or gp2)
# Let's inspect AMI block device mapping first
ami_info = ec2.describe_images(ImageIds=[ami_id])['Images'][0]
root_device_name = ami_info['RootDeviceName']
print("Root device:", root_device_name)

block_device_mappings = [
    {
        'DeviceName': root_device_name,
        'Ebs': {
            'VolumeSize': 80,
            'VolumeType': 'gp3',
            'DeleteOnTermination': True
        }
    },
    {
        'DeviceName': '/dev/sdb',
        'Ebs': {
            'VolumeSize': 150,
            'VolumeType': 'gp3',
            'DeleteOnTermination': True
        }
    }
]

print("Launching File Gateway Appliance instance...")
res = ec2.run_instances(
    ImageId=ami_id,
    InstanceType='m5.xlarge',
    KeyName='vockey',
    MinCount=1,
    MaxCount=1,
    SubnetId=subnet_id,
    SecurityGroupIds=sg_ids,
    BlockDeviceMappings=block_device_mappings,
    TagSpecifications=[
        {
            'ResourceType': 'instance',
            'Tags': [{'Key': 'Name', 'Value': 'File Gateway Appliance'}]
        }
    ]
)

instance_id = res['Instances'][0]['InstanceId']
print(f"Launched instance: {instance_id}")

print("Waiting for instance to be running...")
waiter = ec2.get_waiter('instance_running')
waiter.wait(InstanceIds=[instance_id])

inst_desc = ec2.describe_instances(InstanceIds=[instance_id])['Reservations'][0]['Instances'][0]
public_ip = inst_desc.get('PublicIpAddress')
private_ip = inst_desc.get('PrivateIpAddress')
print(f"Instance is running! Public IP: {public_ip}, Private IP: {private_ip}")
