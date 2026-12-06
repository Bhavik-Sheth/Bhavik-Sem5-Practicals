import boto3
import zipfile
import io
import time
import urllib.request

AWS_ACCESS_KEY_ID = "ASIAXKTBAWIIK7VOWSHI"
AWS_SECRET_ACCESS_KEY = "nogXrF0rZgrVo/60PBryKwMYnfMuKukJ2KNTn/Ip"
AWS_SESSION_TOKEN = "IQoJb3JpZ2luX2VjEBoaCXVzLXdlc3QtMiJIMEYCIQCwwTd6l+Qpz7lO5NOY29KPu8D0ePHZcewRNkEX+HjQAwIhAPyElO+DOHh0nBcC3zvYglHIdkCgGg9UXAYkroJzs27JKr0CCOP//////////wEQABoMNTAzNzg4Mzg0Nzg0Igx3NCqQleYSTeSK0f4qkQKwfS4tyBuUlt6xqcVuycLLGA/L4s654ijJcwmcx40l9tsRTVBiNUAkuK/eFVWYwWV6X1vojSwO8D2Go1I8zh7bveWgq/x6qZqiUMCR657mPWZm+Ow+C5NwqtKJze+mNHAfUKIz53V550HylnWR2B6byJA5XNm9o8LXf9AS5DToF/4BtjKyzWvcV3AePVG4Nzw/TltarseiQ2rSWz5ECKyaNGMY9JtsTp4TFgEdRnELgKCzJfrtxCoaT3q24uNmwhB/GLD7oxVYxuWKB7ES2uuqa6G+hxbEd/LRwtJ6ciMOyowLE0H6W9Rfw3R/J2J+XOlSjC1a6zRtEXLoH2lsFAJvPihB90zVpte+tEqej52QahcwsvHH1gY6nAHTQiqLtgT1XgRdMD/4iKzUrNFhXR1mVodQUgtSgJhy1NTmJojXbLzeTrr0JudXiAhsV/RCZpMZF4ncFRSCdt5cewcykWXKCZfwpSdSYt8aIqrXYGbVUd+VPjBFxUQz6gU6IAfYWBN/f6XvmjpNPnytr8p360UduZY2V2w8/uai1J//GBT9j7saOhGg+GB9NJZ1/wmogsVAEjAeNOE="
REGION = "us-east-1"

session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name=REGION
)

iam = session.client('iam')
lambda_client = session.client('lambda')
s3 = session.client('s3')
dynamodb = session.client('dynamodb')
sns = session.client('sns')

print("Fetching roles...")
roles = iam.list_roles()['Roles']
load_inv_role = next(r['Arn'] for r in roles if 'Lambda-Load-Inventory-Role' in r['RoleName'])
check_stock_role = next(r['Arn'] for r in roles if 'Lambda-Check-Stock-Role' in r['RoleName'])
print("Load-Inventory Role ARN:", load_inv_role)
print("Check-Stock Role ARN:", check_stock_role)

# 1. Create Load-Inventory Lambda
load_inventory_code = """# Load-Inventory Lambda function
#
# This function is invoked by an object being created in an Amazon S3 bucket.
# The file is downloaded and each line is inserted into a DynamoDB table.
import json, urllib, boto3, csv

# Connect to S3 and DynamoDB
s3 = boto3.resource('s3')
dynamodb = boto3.resource('dynamodb')

# Connect to the DynamoDB tables
inventoryTable = dynamodb.Table('Inventory');

# This handler is run every time the Lambda function is invoked
def lambda_handler(event, context):

  # Show the incoming event in the debug log
  print("Event received by Lambda function: " + json.dumps(event, indent=2))

  # Get the bucket and object key from the Event
  bucket = event['Records'][0]['s3']['bucket']['name']
  key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'])
  localFilename = '/tmp/inventory.txt'

  # Download the file from S3 to the local filesystem
  try:
    s3.meta.client.download_file(bucket, key, localFilename)
  except Exception as e:
    print(e)
    print('Error getting object {} from bucket {}. Make sure they exist and your bucket is in the same region as this function.'.format(key, bucket))
    raise e

  # Read the Inventory CSV file
  with open(localFilename) as csvfile:
    reader = csv.DictReader(csvfile, delimiter=',')

    # Read each row in the file
    rowCount = 0
    for row in reader:
      rowCount += 1

      # Show the row in the debug log
      print(row['store'], row['item'], row['count'])

      try:
        # Insert Store, Item and Count into the Inventory table
        inventoryTable.put_item(
          Item={
            'Store':  row['store'],
            'Item':   row['item'],
            'Count':  int(row['count'])})
      except Exception as e:
         print(e)
         print("Unable to insert data into DynamoDB table".format(e))

    # Finished!
    return "%d counts inserted" % rowCount
"""

def create_zip(filename, code_str):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(filename, code_str)
    return buf.getvalue()

zip_load_inv = create_zip('lambda_function.py', load_inventory_code)

try:
    print("Creating Load-Inventory function...")
    res = lambda_client.create_function(
        FunctionName='Load-Inventory',
        Runtime='python3.8',
        Role=load_inv_role,
        Handler='lambda_function.lambda_handler',
        Code={'ZipFile': zip_load_inv},
        Description='Load-Inventory Lambda function',
        Timeout=30,
        MemorySize=128
    )
    print("Created Load-Inventory:", res['FunctionArn'])
except lambda_client.exceptions.ResourceConflictException:
    print("Load-Inventory exists, updating code...")
    lambda_client.update_function_code(
        FunctionName='Load-Inventory',
        ZipFile=zip_load_inv
    )

# 2. Create S3 Bucket & Event Notification
import random
bucket_num = random.randint(100000, 999999)
bucket_name = f"inventory-{bucket_num}"
print(f"Creating S3 Bucket: {bucket_name}")

s3.create_bucket(Bucket=bucket_name)

# Add permission to Lambda for S3 invocation
load_inv_arn = lambda_client.get_function(FunctionName='Load-Inventory')['Configuration']['FunctionArn']

try:
    lambda_client.add_permission(
        FunctionName='Load-Inventory',
        StatementId='s3-invoke-load-inventory',
        Action='lambda:InvokeFunction',
        Principal='s3.amazonaws.com',
        SourceArn=f"arn:aws:s3:::{bucket_name}"
    )
    print("Added permission for S3 to invoke Load-Inventory")
except lambda_client.exceptions.ResourceConflictException:
    print("Permission already exists")

# Configure bucket notification
print("Configuring S3 notification...")
s3.put_bucket_notification_configuration(
    Bucket=bucket_name,
    NotificationConfiguration={
        'LambdaFunctionConfigurations': [
            {
                'Id': 'Load-Inventory',
                'LambdaFunctionArn': load_inv_arn,
                'Events': ['s3:ObjectCreated:*']
            }
        ]
    }
)
print("S3 notification configured!")

# 3. Create SNS Topic NoStock and Subscription
print("Creating SNS Topic NoStock...")
topic_res = sns.create_topic(Name='NoStock')
topic_arn = topic_res['TopicArn']
print(f"Topic ARN: {topic_arn}")

# Subscribe email
sns.subscribe(
    TopicArn=topic_arn,
    Protocol='email',
    Endpoint='samarthbhirud480@gmail.com'
)
print("Subscribed email to NoStock topic")

# 4. Create Check-Stock Lambda function
check_stock_code = """# Stock Check Lambda function
#
# This function is invoked when values are inserted into the Inventory DynamoDB table.
# Inventory counts are checked and if an item is out of stock, a notification is sent to an SNS Topic.
import json, boto3

# This handler is run every time the Lambda function is invoked
def lambda_handler(event, context):

  # Show the incoming event in the debug log
  print("Event received by Lambda function: " + json.dumps(event, indent=2))

  # For each inventory item added, check if the count is zero

  for record in event['Records']:
    newImage = record['dynamodb'].get('NewImage', None)

    if newImage:
      count = int(record['dynamodb']['NewImage']['Count']['N'])

      if count == 0:
        store = record['dynamodb']['NewImage']['Store']['S']
        item  = record['dynamodb']['NewImage']['Item']['S']

        # Construct message to be sent
        message = store + ' is out of stock of ' + item
        print(message)

        # Connect to SNS
        sns = boto3.client('sns')
        alertTopic = 'NoStock'
        snsTopicArn = [t['TopicArn'] for t in sns.list_topics()['Topics']
                        if t['TopicArn'].lower().endswith(':' + alertTopic.lower())][0]

        # Send message to SNS
        sns.publish(
            TopicArn=snsTopicArn,
            Message=message,
            Subject='Inventory Alert!',
            MessageStructure='raw'
        )

  # Finished!
  return 'Successfully processed {} records.'.format(len(event['Records']))
"""

zip_check_stock = create_zip('lambda_function.py', check_stock_code)

try:
    print("Creating Check-Stock function...")
    res = lambda_client.create_function(
        FunctionName='Check-Stock',
        Runtime='python3.8',
        Role=check_stock_role,
        Handler='lambda_function.lambda_handler',
        Code={'ZipFile': zip_check_stock},
        Description='Stock Check Lambda function',
        Timeout=30,
        MemorySize=128
    )
    print("Created Check-Stock:", res['FunctionArn'])
except lambda_client.exceptions.ResourceConflictException:
    print("Check-Stock exists, updating code...")
    lambda_client.update_function_code(
        FunctionName='Check-Stock',
        ZipFile=zip_check_stock
    )

# 5. Enable DynamoDB stream on Inventory table (if not enabled) and add trigger to Check-Stock
print("Checking Inventory DynamoDB table stream...")
table_desc = dynamodb.describe_table(TableName='Inventory')['Table']
stream_spec = table_desc.get('StreamSpecification')
stream_arn = table_desc.get('LatestStreamArn')

if not stream_spec or not stream_spec.get('StreamEnabled'):
    print("Enabling DynamoDB Stream (NEW_AND_OLD_IMAGES)...")
    res = dynamodb.update_table(
        TableName='Inventory',
        StreamSpecification={
            'StreamEnabled': True,
            'StreamViewType': 'NEW_AND_OLD_IMAGES'
        }
    )
    stream_arn = res['TableDescription']['LatestStreamArn']
    time.sleep(5)

print(f"DynamoDB Stream ARN: {stream_arn}")

# Add event source mapping for Check-Stock
event_sources = lambda_client.list_event_source_mappings(FunctionName='Check-Stock')['EventSourceMappings']
existing_mapping = next((m for m in event_sources if m['EventSourceArn'] == stream_arn), None)

if not existing_mapping:
    print("Adding DynamoDB trigger to Check-Stock...")
    lambda_client.create_event_source_mapping(
        EventSourceArn=stream_arn,
        FunctionName='Check-Stock',
        StartingPosition='LATEST',
        BatchSize=100
    )
    print("Trigger added!")
else:
    print(f"Trigger mapping already exists (state: {existing_mapping['State']})")

# 6. Upload test inventory files to S3 bucket to trigger the full pipeline!
print("Downloading and uploading test inventory files...")
files = [
    ('inventory-berlin.csv', 'https://labs.vocareum.com/web/5240598/5579589.0/ASNLIB/public/scripts/inventory-berlin.csv'),
    ('inventory-calcutta.csv', 'https://labs.vocareum.com/web/5240598/5579589.0/ASNLIB/public/scripts/inventory-calcutta.csv')
]

for fname, url in files:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as resp:
            content = resp.read()
    except Exception as e:
        print(f"Failed to fetch {url}: {e}, using fallback sample content")
        content = b"store,item,count\nBerlin,Echo Dot,12\nBerlin,Echo (2nd Gen),19\nBerlin,Echo Show,18\nBerlin,Echo Plus,0\nBerlin,Echo Look,10\nBerlin,Amazon Tap,15\n"
    
    print(f"Uploading {fname} to {bucket_name}...")
    s3.put_object(Bucket=bucket_name, Key=fname, Body=content)
    print(f"Uploaded {fname}")

print("Waiting 10 seconds for Lambda and DynamoDB execution...")
time.sleep(10)

# Check DynamoDB items
items = dynamodb.scan(TableName='Inventory')['Items']
print(f"DynamoDB scan found {len(items)} items:")
for it in items[:5]:
    print(it)

print("SUCCESS: All tasks configured and executed!")
