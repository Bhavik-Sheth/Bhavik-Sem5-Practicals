import os
import boto3

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAUDUWET4OJ3BT5XYA'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'P32vaLwVbjHWqrAY35iNIaoOv6hcAwigdc5cBM3v'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIDL4ptpYUCNBLf7upqqQ2wElYYUkFsn6EvCTOHI+gdCRAiEA5iukcPVToXCdKwMxCC3AkfalBtb+miotXCbR+Y145oIqvAIIzv//////////ARAAGgwyODI3MDg5NzUzODgiDFB6FaLilYsdgv97RyqQAooenYLT+QtjN7Xij0TO51Y9QZWofovDKpQYZ+AKuTV2dE+jE0Bjb92ehWGnGOKcEU6J6mOhFkPncLG2hGU4qdLuF8WiKSrEFfNBrBINBJUy+A1xAaFA1NpnyOuxxkzugQmVe7obwiWhl7b1bCrutejj8Hx0eoaehB84RwpyNIdXFPfRdbph9XeN7IkTsnRWg1nJ/JcCaAoCFxulCFEFgi2DSWpfIrbGHYyPQ5worMSQVmE2hUV7ZJewtMCs25igA0Gu1I8KzdtzZVnXllX0RMfpE2uaWgtM1nZoRf+VCXQbnt5njzEPCCvRZT7WAKliSiL0WnHTI6qt2Z2fOtqaXKORikoiKpCAA/6+vxppy7MRMIGhw9YGOp0BKtTZ4KInUWFoiYFNYhuRJsZ5o+qNdMJErIoAHZ+bWVvSg63V9wjUbCqWu/2J8tgkapqVq2feJEwiSnRR/OECVIyLPKAcaNaK3ewyUhkWjHe1qfgoMDcd348vvr4ty6yLaNhy8qdpFEMu01m4sKYRk3IhHlqOjwKO+UR9nm591kikRX71kTUHbuio1CZZCVGwUBtNVUzH3valhiLNPA=='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

s3_east = boto3.client('s3', region_name='us-east-1')
s3_west = boto3.client('s3', region_name='us-west-2')

account_id = boto3.client('sts').get_caller_identity()['Account']

source_bucket = f"lab-source-bucket-{account_id}"
dest_bucket = f"lab-dest-bucket-{account_id}"

print(f"Creating source bucket: {source_bucket} in us-east-1...")
try:
    s3_east.create_bucket(Bucket=source_bucket)
except Exception as e:
    print(f"Source bucket creation: {e}")

print(f"Enabling versioning on {source_bucket}...")
s3_east.put_bucket_versioning(
    Bucket=source_bucket,
    VersioningConfiguration={'Status': 'Enabled'}
)

print(f"Creating dest bucket: {dest_bucket} in us-west-2...")
try:
    s3_west.create_bucket(
        Bucket=dest_bucket,
        CreateBucketConfiguration={'LocationConstraint': 'us-west-2'}
    )
except Exception as e:
    print(f"Dest bucket creation: {e}")

print(f"Enabling versioning on {dest_bucket}...")
s3_west.put_bucket_versioning(
    Bucket=dest_bucket,
    VersioningConfiguration={'Status': 'Enabled'}
)

# IAM role for CRR
iam = boto3.client('iam')
roles = iam.list_roles()['Roles']
crr_role_arn = None
for r in roles:
    if r['RoleName'] == 'S3-CRR-Role':
        crr_role_arn = r['Arn']
        break
print(f"S3-CRR-Role ARN: {crr_role_arn}")

# Create replication rule
print("Configuring replication rule...")
replication_config = {
    'Role': crr_role_arn,
    'Rules': [
        {
            'ID': 'crr-full-bucket',
            'Priority': 1,
            'Status': 'Enabled',
            'Filter': {},
            'Destination': {
                'Bucket': f'arn:aws:s3:::{dest_bucket}'
            },
            'DeleteMarkerReplication': {'Status': 'Disabled'}
        }
    ]
}

s3_east.put_bucket_replication(
    Bucket=source_bucket,
    ReplicationConfiguration=replication_config
)
print("Replication rule created successfully!")

# Upload test file to verify replication
print("Uploading test file...")
s3_east.put_object(
    Bucket=source_bucket,
    Key='test-sample.txt',
    Body=b'Hybrid cloud storage test file'
)
print("Test file uploaded to source bucket!")
