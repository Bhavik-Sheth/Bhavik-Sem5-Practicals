import os
import json
import time
import mimetypes
import boto3

ACCOUNT_ID = '458250487682'
SOURCE_BUCKET = f'cafe-website-{ACCOUNT_ID}'
DEST_BUCKET = f'cafe-website-backup-{ACCOUNT_ID}'
ROLE_ARN = f'arn:aws:iam::{ACCOUNT_ID}:role/CafeRole'

session = boto3.Session()
s3_east = session.client('s3', region_name='us-east-1')
s3_west = session.client('s3', region_name='us-west-2')

print(f"Source bucket: {SOURCE_BUCKET}")
print(f"Destination bucket: {DEST_BUCKET}")

# Task 2: Create source bucket in us-east-1
print("\n--- Task 2: Creating Source Bucket ---")
try:
    s3_east.create_bucket(Bucket=SOURCE_BUCKET)
    print(f"Created {SOURCE_BUCKET}")
except s3_east.exceptions.BucketAlreadyOwnedByYou:
    print(f"Bucket {SOURCE_BUCKET} already exists")

# Enable ACLs
s3_east.put_bucket_ownership_controls(
    Bucket=SOURCE_BUCKET,
    OwnershipControls={'Rules': [{'ObjectOwnership': 'BucketOwnerPreferred'}]}
)

# Clear Block Public Access
s3_east.put_public_access_block(
    Bucket=SOURCE_BUCKET,
    PublicAccessBlockConfiguration={
        'BlockPublicAcls': False,
        'IgnorePublicAcls': False,
        'BlockPublicPolicy': False,
        'RestrictPublicBuckets': False
    }
)

# Enable Static Website Hosting
s3_east.put_bucket_website(
    Bucket=SOURCE_BUCKET,
    WebsiteConfiguration={
        'IndexDocument': {'Suffix': 'index.html'}
    }
)
print("Configured static website hosting on source bucket.")

# Task 3: Upload files (version 1)
print("\n--- Task 3: Uploading content (Version 1) ---")
base_dir = r"c:\College\Academics\Sem5\Bhavik-Sem5-Practicals\Cloud\CL_Automation"

def upload_directory_or_file(local_path, s3_key):
    ct, _ = mimetypes.guess_type(local_path)
    if not ct:
        ct = 'application/octet-stream'
    with open(local_path, 'rb') as f:
        s3_east.put_object(
            Bucket=SOURCE_BUCKET,
            Key=s3_key,
            Body=f.read(),
            ContentType=ct
        )
    print(f"Uploaded {s3_key} ({ct})")

# Upload original index.html (ensure it has aquamarine / orange / aquamarine)
with open("index.html", "r", encoding="utf-8") as f:
    orig_html = f.read()

s3_east.put_object(
    Bucket=SOURCE_BUCKET,
    Key="index.html",
    Body=orig_html.encode('utf-8'),
    ContentType='text/html'
)
print("Uploaded initial index.html")

# Upload css and images
for root, dirs, files in os.walk(os.path.join(base_dir, "css")):
    for file in files:
        full_path = os.path.join(root, file)
        rel_path = os.path.relpath(full_path, base_dir).replace("\\", "/")
        upload_directory_or_file(full_path, rel_path)

for root, dirs, files in os.walk(os.path.join(base_dir, "images")):
    for file in files:
        full_path = os.path.join(root, file)
        rel_path = os.path.relpath(full_path, base_dir).replace("\\", "/")
        upload_directory_or_file(full_path, rel_path)

# Task 4: Creating bucket policy
print("\n--- Task 4: Creating Public Read Bucket Policy ---")
policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": f"arn:aws:s3:::{SOURCE_BUCKET}/*"
        }
    ]
}
s3_east.put_bucket_policy(
    Bucket=SOURCE_BUCKET,
    Policy=json.dumps(policy)
)
print("Attached public read bucket policy.")

# Task 5: Enable versioning on source bucket
print("\n--- Task 5: Enabling Versioning on Source Bucket ---")
s3_east.put_bucket_versioning(
    Bucket=SOURCE_BUCKET,
    VersioningConfiguration={'Status': 'Enabled'}
)
print("Versioning enabled on source bucket.")

# Modify index.html and upload Version 2
print("Updating index.html with new background colors...")
# 1st aquamarine -> gainsboro
# orange -> cornsilk
# 2nd aquamarine -> gainsboro
v2_html = orig_html.replace('bgcolor="aquamarine"', 'bgcolor="gainsboro"').replace('bgcolor="orange"', 'bgcolor="cornsilk"')
with open("index_v2.html", "w", encoding="utf-8") as f:
    f.write(v2_html)

s3_east.put_object(
    Bucket=SOURCE_BUCKET,
    Key="index.html",
    Body=v2_html.encode('utf-8'),
    ContentType='text/html'
)
print("Uploaded index.html (Version 2)")

# Task 6: Setting Lifecycle Policies (Two separate rules!)
print("\n--- Task 6: Setting Lifecycle Configuration ---")
# Rule 1: Move previous versions of all source bucket objects to S3 Standard-IA after 30 days
# Rule 2: Delete previous versions of the objects after 365 days
lifecycle_config = {
    'Rules': [
        {
            'ID': 'MovePreviousVersionsToStandardIA',
            'Status': 'Enabled',
            'Filter': {'Prefix': ''},
            'NoncurrentVersionTransitions': [
                {
                    'NoncurrentDays': 30,
                    'StorageClass': 'STANDARD_IA'
                }
            ]
        },
        {
            'ID': 'ExpirePreviousVersions',
            'Status': 'Enabled',
            'Filter': {'Prefix': ''},
            'NoncurrentVersionExpiration': {
                'NoncurrentDays': 365
            }
        }
    ]
}

s3_east.put_bucket_lifecycle_configuration(
    Bucket=SOURCE_BUCKET,
    LifecycleConfiguration=lifecycle_config
)
print("Configured lifecycle policies with 2 separate rules.")

# Task 7: Destination Bucket & Cross-Region Replication
print("\n--- Task 7: Cross-Region Replication ---")
try:
    s3_west.create_bucket(
        Bucket=DEST_BUCKET,
        CreateBucketConfiguration={'LocationConstraint': 'us-west-2'}
    )
    print(f"Created destination bucket {DEST_BUCKET} in us-west-2")
except s3_west.exceptions.BucketAlreadyOwnedByYou:
    print(f"Destination bucket {DEST_BUCKET} already exists")

# Enable versioning on destination bucket (Required for CRR)
s3_west.put_bucket_versioning(
    Bucket=DEST_BUCKET,
    VersioningConfiguration={'Status': 'Enabled'}
)
print("Versioning enabled on destination bucket.")

# Enable Cross-Region Replication on source bucket
replication_config = {
    'Role': ROLE_ARN,
    'Rules': [
        {
            'ID': 'ReplicateAllObjects',
            'Priority': 1,
            'Status': 'Enabled',
            'Filter': {'Prefix': ''},
            'Destination': {
                'Bucket': f'arn:aws:s3:::{DEST_BUCKET}'
            },
            'DeleteMarkerReplication': {'Status': 'Disabled'}
        }
    ]
}

s3_east.put_bucket_replication(
    Bucket=SOURCE_BUCKET,
    ReplicationConfiguration=replication_config
)
print("Replication configuration applied to source bucket.")

# Upload a third version of index.html to trigger replication
print("Uploading Version 3 of index.html to trigger replication...")
v3_html = v2_html.replace("Welcome to the Caf&eacute;!", "Welcome to Frank and Martha's Caf&eacute;!")
s3_east.put_object(
    Bucket=SOURCE_BUCKET,
    Key="index.html",
    Body=v3_html.encode('utf-8'),
    ContentType='text/html'
)
print("Uploaded index.html Version 3.")

# Check source versions
versions = s3_east.list_object_versions(Bucket=SOURCE_BUCKET, Prefix="index.html")
print(f"Source index.html versions count: {len(versions.get('Versions', []))}")
latest_version_id = versions['Versions'][0]['VersionId']
print(f"Latest version ID: {latest_version_id}")

# In Task 7 instructions:
# "Go to your source bucket, and delete the latest version of the object."
# Let's delete the latest version ID from source bucket as instructed in Task 7
print(f"Deleting latest version {latest_version_id} from source bucket...")
s3_east.delete_object(
    Bucket=SOURCE_BUCKET,
    Key="index.html",
    VersionId=latest_version_id
)
print("Deleted latest version from source bucket.")

# Re-check source versions (should be 2 versions now)
versions_after = s3_east.list_object_versions(Bucket=SOURCE_BUCKET, Prefix="index.html")
print(f"Source index.html versions count after deletion: {len(versions_after.get('Versions', []))}")

# Test website endpoint
endpoint_url = f"http://{SOURCE_BUCKET}.s3-website-us-east-1.amazonaws.com"
print(f"\nWebsite Endpoint URL: {endpoint_url}")
import urllib.request
try:
    resp = urllib.request.urlopen(endpoint_url)
    print(f"Endpoint test response: {resp.status} OK")
except Exception as e:
    print(f"Endpoint test error: {e}")

print("\n--- ALL LAB TASKS COMPLETED SUCCESSFULLY ---")
