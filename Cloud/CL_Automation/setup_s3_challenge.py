import boto3
import urllib.request
import zipfile
import io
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

cf = session.client('cloudformation')
s3 = session.client('s3')

s3_template_initial = """AWSTemplateFormatVersion: "2010-09-09"
Description: cafe S3 template
Resources:
  S3Bucket:
    Type: AWS::S3::Bucket
"""

print("Creating stack CreateBucket...")
res = cf.create_stack(
    StackName='CreateBucket',
    TemplateBody=s3_template_initial
)
stack_id = res['StackId']
print("Stack ID:", stack_id)

waiter = cf.get_waiter('stack_create_complete')
print("Waiting for stack create complete...")
waiter.wait(StackName='CreateBucket')
print("Stack created successfully!")

# Get physical bucket name
desc = cf.describe_stack_resources(StackName='CreateBucket')
bucket_name = None
for r in desc['StackResources']:
    if r['LogicalResourceId'] == 'S3Bucket':
        bucket_name = r['PhysicalResourceId']
        break
print("Bucket name:", bucket_name)

# Set ownership controls
print("Setting ownership controls...")
s3.put_bucket_ownership_controls(
    Bucket=bucket_name,
    OwnershipControls={
        'Rules': [{'ObjectOwnership': 'BucketOwnerPreferred'}]
    }
)

# Set public access block
print("Setting public access block...")
s3.put_public_access_block(
    Bucket=bucket_name,
    PublicAccessBlockConfiguration={
        'BlockPublicAcls': False,
        'IgnorePublicAcls': False,
        'BlockPublicPolicy': False,
        'RestrictPublicBuckets': False
    }
)

# Download and upload static website files
url = "https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/15-lab-mod11-challenge-CFn/s3/static-website.zip"
print("Downloading website files from", url)
req = urllib.request.urlopen(url)
zip_data = req.read()
z = zipfile.ZipFile(io.BytesIO(zip_data))

content_types = {
    '.html': 'text/html',
    '.css': 'text/css',
    '.js': 'application/javascript',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.ico': 'image/x-icon'
}

for filename in z.namelist():
    if not filename.endswith('/'):
        file_bytes = z.read(filename)
        ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
        ct = content_types.get(ext, 'application/octet-stream')
        s3.put_object(
            Bucket=bucket_name,
            Key=filename,
            Body=file_bytes,
            ACL='public-read',
            ContentType=ct
        )
        print(f"Uploaded {filename}")

# Update stack with DeletionPolicy, WebsiteConfiguration, and Outputs
s3_template_updated = """AWSTemplateFormatVersion: "2010-09-09"
Description: cafe S3 template
Resources:
  S3Bucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
    Properties:
      WebsiteConfiguration:
        IndexDocument: index.html

Outputs:
  WebsiteURL:
    Value: !GetAtt S3Bucket.WebsiteURL
    Description: URL for website hosted on S3
"""

print("Updating stack CreateBucket...")
cf.update_stack(
    StackName='CreateBucket',
    TemplateBody=s3_template_updated
)

waiter_update = cf.get_waiter('stack_update_complete')
print("Waiting for stack update complete...")
waiter_update.wait(StackName='CreateBucket')
print("Stack updated successfully!")

stack_info = cf.describe_stacks(StackName='CreateBucket')
print("Outputs:", stack_info['Stacks'][0].get('Outputs'))
