import boto3
import os
import time

AWS_ACCESS_KEY_ID = "ASIA2YXYSVWVO6PZROOE"
AWS_SECRET_ACCESS_KEY = "qXKZtrs6+t5xUXXC59V93J3SLHAYdcBauCJviNgU"
AWS_SESSION_TOKEN = "IQoJb3JpZ2luX2VjEBoaCXVzLXdlc3QtMiJHMEUCIDZPck/ZdQZshlxFgusehWfef8MwW8kF+uNTdi1qHTCwAiEA185Lhsmf0gxeRlBJ7INkO4hy2nlETZpWKyYUxlHOsDcqvQII4///////////ARACGgw3NDAzMjk0MzQ1MzgiDDvk9GucB8X4npMbrSqRArxjctDZZHCZtQMncX/WbsGH5dLNT5e5rVPsBFKeFdw9TgmE+101w/lSYEy/TQ1To41PfkCQwnqdv8PYZ1uJ6U4AAoawK+b2azKOpfwzDTEXQHFS6Dvde+I9CVL8bEKQKSDhUMJMcfPg0GYShegauh7zEj0KfZYhw9CgVCS0HO9vrp9XxYVTEiD5yty/u5+QPRR2tM3Wq82IzV/0bf7wqva+cCrc86gTNHC7r/EHLw9e0je4QabT1HtlsoicNezjmhZwON3uhik5+VLPYc5E1zLKVRjfGhHQarTu5gE5JShgNEIhFj9K/xGlNSTk9Elab6tfiJhBE+xFRXHF/mcS+v62vZOhp8r5tj6nW4V1qWtLNjDd5cfWBjqdASHDvrClZNhzxRnC3sZbSQ29Q0o2gtTY0WlOdwcv8w8W+U5FO1BntbYtYKFFGq985AIp5h0p4ujMalRnQ9/cbYl7qDcKJ0p+hsVGkRi9kzQ8qIUOT+3SoL4NaKBLwo8p4yY2eyssxamrsy3ZOHjW2mGxd3xKIaljmfDyAVON4c74RcEluCW2WgDsCMSsl2tFoQqpzZHUrHhqF80xKIE="
REGION = "us-east-1"

session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name=REGION
)

s3 = session.client('s3')
ec2 = session.client('ec2')
kms = session.client('kms')
iam = session.client('iam')
sts = session.client('sts')

caller = sts.get_caller_identity()
print(f"Caller Identity: {caller}")
account_id = caller['Account']

# 1. S3 Tasks: Upload clock.png with public-read and SSE-S3
buckets = s3.list_buckets()['Buckets']
image_bucket = None
for b in buckets:
    if 'imagebucket' in b['Name']:
        image_bucket = b['Name']
        break
print(f"Found image bucket: {image_bucket}")

if image_bucket:
    clock_file = 'clock.png'
    with open(clock_file, 'rb') as f:
        s3.put_object(
            Bucket=image_bucket,
            Key='clock.png',
            Body=f,
            ACL='public-read',
            ServerSideEncryption='AES256'
        )
    print("Uploaded clock.png to S3 with public-read and AES256.")

# 2. KMS Key creation
# Alias: alias/MyKMSKey
# Check if key already exists
existing_aliases = kms.list_aliases()['Aliases']
target_alias = 'alias/MyKMSKey'
existing_key_id = None
for a in existing_aliases:
    if a['AliasName'] == target_alias:
        existing_key_id = a.get('TargetKeyId')
        break

policy = f'''{{
  "Version": "2012-10-17",
  "Id": "key-default-1",
  "Statement": [
    {{
      "Sid": "Enable IAM User Permissions",
      "Effect": "Allow",
      "Principal": {{
        "AWS": "arn:aws:iam::{account_id}:root"
      }},
      "Action": "kms:*",
      "Resource": "*"
    }},
    {{
      "Sid": "Allow access for Key Administrators",
      "Effect": "Allow",
      "Principal": {{
        "AWS": "arn:aws:iam::{account_id}:role/voclabs"
      }},
      "Action": [
        "kms:Create*",
        "kms:Describe*",
        "kms:Enable*",
        "kms:List*",
        "kms:Put*",
        "kms:Update*",
        "kms:Revoke*",
        "kms:Disable*",
        "kms:Get*",
        "kms:Delete*",
        "kms:TagResource",
        "kms:UntagResource",
        "kms:ScheduleKeyDeletion",
        "kms:CancelKeyDeletion"
      ],
      "Resource": "*"
    }},
    {{
      "Sid": "Allow use of the key",
      "Effect": "Allow",
      "Principal": {{
        "AWS": "arn:aws:iam::{account_id}:role/voclabs"
      }},
      "Action": [
        "kms:Encrypt",
        "kms:Decrypt",
        "kms:ReEncrypt*",
        "kms:GenerateDataKey*",
        "kms:DescribeKey"
      ],
      "Resource": "*"
    }},
    {{
      "Sid": "Allow attachment of persistent resources",
      "Effect": "Allow",
      "Principal": {{
        "AWS": "arn:aws:iam::{account_id}:role/voclabs"
      }},
      "Action": [
        "kms:CreateGrant",
        "kms:ListGrants",
        "kms:RevokeGrant"
      ],
      "Resource": "*",
      "Condition": {{
        "Bool": {{
          "kms:GrantIsForAWSResource": "true"
        }}
      }}
    }}
  ]
}}'''

if existing_key_id:
    key_id = existing_key_id
    print(f"Existing KMS Key found: {key_id}")
    # make sure it is enabled
    try:
        kms.enable_key(KeyId=key_id)
    except Exception as e:
        print(f"Enable key: {e}")
else:
    create_res = kms.create_key(
        Policy=policy,
        Description='Lab KMS Key',
        KeyUsage='ENCRYPT_DECRYPT',
        CustomerMasterKeySpec='SYMMETRIC_DEFAULT'
    )
    key_id = create_res['KeyMetadata']['KeyId']
    print(f"Created KMS Key: {key_id}")
    kms.create_alias(
        AliasName=target_alias,
        TargetKeyId=key_id
    )
    print(f"Created Alias {target_alias} for {key_id}")

# Enable automatic key rotation
kms.enable_key_rotation(KeyId=key_id)
print("Enabled key rotation.")

# 3. Find LabInstance
instances = ec2.describe_instances(
    Filters=[{'Name': 'tag:Name', 'Values': ['LabInstance']}]
)
lab_instance = None
for r in instances['Reservations']:
    for inst in r['Instances']:
        if inst['State']['Name'] in ['running', 'pending', 'stopped']:
            lab_instance = inst
            break

if not lab_instance:
    # fallback to any running instance
    instances = ec2.describe_instances()
    for r in instances['Reservations']:
        for inst in r['Instances']:
            if inst['State']['Name'] in ['running', 'pending']:
                lab_instance = inst
                break

instance_id = lab_instance['InstanceId']
az = lab_instance['Placement']['AvailabilityZone']
print(f"LabInstance ID: {instance_id}, AZ: {az}")

# 4. Check for existing volume or create 1 GiB encrypted EBS volume
vols = ec2.describe_volumes(
    Filters=[
        {'Name': 'availability-zone', 'Values': [az]},
        {'Name': 'size', 'Values': ['1']}
    ]
)['Volumes']

vol_id = None
for v in vols:
    if v['Encrypted'] and v.get('KmsKeyId') == kms.describe_key(KeyId=key_id)['KeyMetadata']['Arn']:
        vol_id = v['VolumeId']
        print(f"Found existing matching volume: {vol_id}")
        break

if not vol_id:
    vol_res = ec2.create_volume(
        AvailabilityZone=az,
        Encrypted=True,
        KmsKeyId=key_id,
        Size=1,
        VolumeType='gp2'
    )
    vol_id = vol_res['VolumeId']
    print(f"Created encrypted volume: {vol_id}")
    waiter = ec2.get_waiter('volume_available')
    waiter.wait(VolumeIds=[vol_id])
    print(f"Volume {vol_id} is available.")

# Check attachment
vol_info = ec2.describe_volumes(VolumeIds=[vol_id])['Volumes'][0]
attachments = vol_info.get('Attachments', [])

# Initial attach
if not attachments:
    print(f"Attaching volume {vol_id} to {instance_id} at /dev/sdf...")
    ec2.attach_volume(
        Device='/dev/sdf',
        InstanceId=instance_id,
        VolumeId=vol_id
    )
    ec2.get_waiter('volume_in_use').wait(VolumeIds=[vol_id])
    print("Volume attached successfully.")

# Perform Task 4 steps to generate CloudTrail audit events:
# Disable key -> Detach volume -> Attempt attach (fails) -> Enable key -> Re-attach volume
print("Performing Task 4 CloudTrail event simulation...")
print("Disabling KMS Key...")
kms.disable_key(KeyId=key_id)
print("Key disabled.")

print("Detaching volume...")
ec2.detach_volume(
    Device='/dev/sdf',
    InstanceId=instance_id,
    VolumeId=vol_id
)
ec2.get_waiter('volume_available').wait(VolumeIds=[vol_id])
print("Volume detached.")

# Attempt attach while disabled
print("Attempting to attach volume while KMS key is disabled (expecting error/event)...")
try:
    ec2.attach_volume(
        Device='/dev/sdf',
        InstanceId=instance_id,
        VolumeId=vol_id
    )
    print("Attach returned without error immediately, waiting...")
    time.sleep(5)
except Exception as e:
    print(f"Expected failure caught: {e}")

print("Re-enabling KMS key...")
kms.enable_key(KeyId=key_id)
print("KMS key re-enabled.")

# Ensure volume is attached in the final state
time.sleep(2)
vol_status = ec2.describe_volumes(VolumeIds=[vol_id])['Volumes'][0]
if not vol_status.get('Attachments'):
    print(f"Re-attaching volume {vol_id} to {instance_id} at /dev/sdf...")
    ec2.attach_volume(
        Device='/dev/sdf',
        InstanceId=instance_id,
        VolumeId=vol_id
    )
    ec2.get_waiter('volume_in_use').wait(VolumeIds=[vol_id])
    print("Volume successfully re-attached in final state.")
else:
    print("Volume is currently attached.")

print("All Lab tasks completed successfully!")
