import os
import boto3

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAUDUWET4OJ3BT5XYA'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'P32vaLwVbjHWqrAY35iNIaoOv6hcAwigdc5cBM3v'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIDL4ptpYUCNBLf7upqqQ2wElYYUkFsn6EvCTOHI+gdCRAiEA5iukcPVToXCdKwMxCC3AkfalBtb+miotXCbR+Y145oIqvAIIzv//////////ARAAGgwyODI3MDg5NzUzODgiDFB6FaLilYsdgv97RyqQAooenYLT+QtjN7Xij0TO51Y9QZWofovDKpQYZ+AKuTV2dE+jE0Bjb92ehWGnGOKcEU6J6mOhFkPncLG2hGU4qdLuF8WiKSrEFfNBrBINBJUy+A1xAaFA1NpnyOuxxkzugQmVe7obwiWhl7b1bCrutejj8Hx0eoaehB84RwpyNIdXFPfRdbph9XeN7IkTsnRWg1nJ/JcCaAoCFxulCFEFgi2DSWpfIrbGHYyPQ5worMSQVmE2hUV7ZJewtMCs25igA0Gu1I8KzdtzZVnXllX0RMfpE2uaWgtM1nZoRf+VCXQbnt5njzEPCCvRZT7WAKliSiL0WnHTI6qt2Z2fOtqaXKORikoiKpCAA/6+vxppy7MRMIGhw9YGOp0BKtTZ4KInUWFoiYFNYhuRJsZ5o+qNdMJErIoAHZ+bWVvSg63V9wjUbCqWu/2J8tgkapqVq2feJEwiSnRR/OECVIyLPKAcaNaK3ewyUhkWjHe1qfgoMDcd348vvr4ty6yLaNhy8qdpFEMu01m4sKYRk3IhHlqOjwKO+UR9nm591kikRX71kTUHbuio1CZZCVGwUBtNVUzH3valhiLNPA=='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ec2 = boto3.client('ec2')

# Find storage gateway AMI
images = ec2.describe_images(
    Owners=['amazon'],
    Filters=[
        {'Name': 'name', 'Values': ['aws-storage-gateway*']},
        {'Name': 'state', 'Values': ['available']}
    ]
)
# Sort by creation date
sorted_images = sorted(images['Images'], key=lambda x: x['CreationDate'], reverse=True)
print("Latest Storage Gateway AMIs:")
for img in sorted_images[:3]:
    print(img['ImageId'], img['Name'], img['CreationDate'])

instances = ec2.describe_instances()
for r in instances['Reservations']:
    for i in r['Instances']:
        print("Instance:", i['InstanceId'], i.get('PrivateIpAddress'), i.get('PublicIpAddress'), [t['Value'] for t in i.get('Tags', []) if t['Key']=='Name'])
