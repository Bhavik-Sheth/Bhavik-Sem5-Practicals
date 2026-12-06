import boto3
import time

AWS_ACCESS_KEY_ID = "ASIAQZQCUDH3AV6B65C2"
AWS_SECRET_ACCESS_KEY = "YftDEj6LSUVBV+Xy9GqdjHbJ68pAEhQ18gXtvZUx"
AWS_SESSION_TOKEN = "IQoJb3JpZ2luX2VjECAaCXVzLXdlc3QtMiJHMEUCIQCP9eAiAYpG3aT4frkuJiVWFEROTlUipcvh7V6DdpRNZwIgKvkp09HJz5I+1JYiXQ2PW725SdbY0qIfYtMm5gQ/fSUqvQII6f//////////ARABGgwwNTQ3NjYzNDQ2OTQiDL8Y+Aa9eP7FDuKVySqRAkzOThxY+sv6nyqHoHpiLqNHHpDrJWt5RaeMPdIsaZXKNtBiYthx0KDy5+Fv8s1a9UurKzzxhE4lp+QqD2ZDzenHcfD2xUd9MwmwTKH3mxyvEl1qGB0hhpXUsOjjTxOeO4qFY+sAMdniUKFlEMF44noQ6U9xBxuLYFLZZ3b7mqaWuEvPARS4AQ8++raK9ZAmL3fnhZF2Q4d2SxnU4D6d2juR2ZT1GbKXmU1D26a3jMgzC5OHL4P9u6ONT0El94GLA3WvDWmir40nFuv0tXgjCl8Bpy/GtatUnB4hspavR8OMxoUmsK52zn1tdMM/TUFME4G4EI9lkIVRB/8rcfjVbseAoZunwI0RCFvLpFpgWFBZyzC4isnWBjqdASTrY1A+0pAcwrssa6QHf+HkUy02+UtcyNWnU31Ov2HxX/z9nGMBR5T19drwxl25Jb0lygWKoXlhem3/zfRZcj6ULkhvxAC3jL9LsWnNSkPlKqUCwD/olIFJ4Egcfg5Q2n6iJtBf/b7g5XUiUc400exO+oSM2PXiauZMRtpiTYDwzZmCf88V8AcLrYFHNTUz7lJDjh7iUapYR8wtKSw="

session_east = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name='us-east-1'
)

session_west = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name='us-west-2'
)

# Step 1: Create EC2 key pair cafe-oregon in us-west-2
ec2_west = session_west.client('ec2')
try:
    print("Creating key pair cafe-oregon in us-west-2...")
    ec2_west.create_key_pair(KeyName='cafe-oregon')
    print("Created key pair cafe-oregon!")
except Exception as e:
    print("Key pair exists or error:", e)

# Step 2: Read cafe-network.yaml and cafe-app.yaml from CodeCommit
cc = session_east.client('codecommit')
network_file = cc.get_file(repositoryName='CFTemplatesRepo', filePath='templates/cafe-network.yaml')
cafe_network_yaml = network_file['fileContent'].decode('utf-8')

app_file = cc.get_file(repositoryName='CFTemplatesRepo', filePath='templates/cafe-app.yaml')
cafe_app_yaml = app_file['fileContent'].decode('utf-8')

# Step 3: Copy cafe-app.yaml to repobucket in S3
s3_east = session_east.client('s3')
buckets = s3_east.list_buckets()['Buckets']
repo_bucket = None
for b in buckets:
    if 'repobucket' in b['Name']:
        repo_bucket = b['Name']
        break
print("Found repo bucket:", repo_bucket)

if repo_bucket:
    print(f"Uploading cafe-app.yaml to s3://{repo_bucket}/templates/cafe-app.yaml...")
    s3_east.put_object(
        Bucket=repo_bucket,
        Key='templates/cafe-app.yaml',
        Body=cafe_app_yaml.encode('utf-8'),
        ACL='public-read'
    )
    s3_east.put_object(
        Bucket=repo_bucket,
        Key='cafe-app.yaml',
        Body=cafe_app_yaml.encode('utf-8'),
        ACL='public-read'
    )
    print("Uploaded templates to repo bucket!")

# Step 4: Deploy update-cafe-network in us-west-2
cf_west = session_west.client('cloudformation')
print("Deploying update-cafe-network stack in us-west-2...")
try:
    cf_west.create_stack(
        StackName='update-cafe-network',
        TemplateBody=cafe_network_yaml
    )
    print("Waiting for update-cafe-network in us-west-2...")
    waiter = cf_west.get_waiter('stack_create_complete')
    waiter.wait(StackName='update-cafe-network')
    print("update-cafe-network created in us-west-2!")
except Exception as e:
    print("Network stack status/error:", e)

# Step 5: Deploy update-cafe-app in us-west-2 with InstanceType=t3.micro
print("Deploying update-cafe-app in us-west-2...")
try:
    cf_west.create_stack(
        StackName='update-cafe-app',
        TemplateBody=cafe_app_yaml,
        Parameters=[
            {
                'ParameterKey': 'InstanceType',
                'ParameterValue': 't3.micro'
            }
        ],
        Capabilities=['CAPABILITY_IAM', 'CAPABILITY_NAMED_IAM']
    )
    print("Waiting for update-cafe-app in us-west-2...")
    waiter = cf_west.get_waiter('stack_create_complete')
    waiter.wait(StackName='update-cafe-app')
    print("update-cafe-app created in us-west-2!")
except Exception as e:
    print("App stack status/error:", e)

desc = cf_west.describe_stacks(StackName='update-cafe-app')
print("us-west-2 App Outputs:", desc['Stacks'][0].get('Outputs'))
