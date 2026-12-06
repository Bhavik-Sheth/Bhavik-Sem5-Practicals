import os
import boto3
import time

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAUDUWET4OJ3BT5XYA'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'P32vaLwVbjHWqrAY35iNIaoOv6hcAwigdc5cBM3v'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIDL4ptpYUCNBLf7upqqQ2wElYYUkFsn6EvCTOHI+gdCRAiEA5iukcPVToXCdKwMxCC3AkfalBtb+miotXCbR+Y145oIqvAIIzv//////////ARAAGgwyODI3MDg5NzUzODgiDFB6FaLilYsdgv97RyqQAooenYLT+QtjN7Xij0TO51Y9QZWofovDKpQYZ+AKuTV2dE+jE0Bjb92ehWGnGOKcEU6J6mOhFkPncLG2hGU4qdLuF8WiKSrEFfNBrBINBJUy+A1xAaFA1NpnyOuxxkzugQmVe7obwiWhl7b1bCrutejj8Hx0eoaehB84RwpyNIdXFPfRdbph9XeN7IkTsnRWg1nJ/JcCaAoCFxulCFEFgi2DSWpfIrbGHYyPQ5worMSQVmE2hUV7ZJewtMCs25igA0Gu1I8KzdtzZVnXllX0RMfpE2uaWgtM1nZoRf+VCXQbnt5njzEPCCvRZT7WAKliSiL0WnHTI6qt2Z2fOtqaXKORikoiKpCAA/6+vxppy7MRMIGhw9YGOp0BKtTZ4KInUWFoiYFNYhuRJsZ5o+qNdMJErIoAHZ+bWVvSg63V9wjUbCqWu/2J8tgkapqVq2feJEwiSnRR/OECVIyLPKAcaNaK3ewyUhkWjHe1qfgoMDcd348vvr4ty6yLaNhy8qdpFEMu01m4sKYRk3IhHlqOjwKO+UR9nm591kikRX71kTUHbuio1CZZCVGwUBtNVUzH3valhiLNPA=='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

ssm = boto3.client('ssm')
instance_id = 'i-04d7c3482a11382b5'

commands = [
    'sudo su -l ec2-user -c "ls -la /media/data"',
    'sudo mkdir -p /mnt/nfs/s3',
    'sudo mount -t nfs -o nolock,hard 10.10.1.238:/lab-source-bucket-282708975388 /mnt/nfs/s3',
    'df -h',
    'cp -v /media/data/*.png /mnt/nfs/s3',
    'ls -la /mnt/nfs/s3'
]

print("Sending commands to On-Prem Linux Server via SSM Run Command...")
response = ssm.send_command(
    InstanceIds=[instance_id],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': commands}
)

command_id = response['Command']['CommandId']
print(f"Command sent: {command_id}. Waiting for completion...")

time.sleep(5)
for i in range(20):
    try:
        output = ssm.get_command_invocation(
            CommandId=command_id,
            InstanceId=instance_id
        )
        status = output['Status']
        print(f"Status: {status}")
        if status in ['Success', 'Failed', 'TimedOut', 'Cancelled']:
            print("=== STDOUT ===")
            print(output['StandardOutputContent'])
            print("=== STDERR ===")
            print(output['StandardErrorContent'])
            break
    except Exception as e:
        print(f"Waiting... ({e})")
    time.sleep(5)
