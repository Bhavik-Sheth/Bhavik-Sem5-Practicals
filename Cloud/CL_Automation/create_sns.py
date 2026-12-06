import boto3
import time

sns = boto3.client('sns', region_name='us-east-1')

topic_name = 'SalesReportTopic'
display_name = 'Sales Report Topic'

# Check if topic already exists
topics = sns.list_topics()['Topics']
existing_arn = None
for t in topics:
    if topic_name in t['TopicArn']:
        existing_arn = t['TopicArn']
        break

if existing_arn:
    topic_arn = existing_arn
    print(f"Topic already exists: {topic_arn}")
else:
    res = sns.create_topic(
        Name=topic_name,
        Attributes={
            'DisplayName': display_name
        }
    )
    topic_arn = res['TopicArn']
    print(f"Created Topic: {topic_arn}")

# Ensure DisplayName is set
sns.set_topic_attributes(
    TopicArn=topic_arn,
    AttributeName='DisplayName',
    AttributeValue=display_name
)

# Create email subscription as requested in Task 5
email = "samarthbhirud480@gmail.com"
print(f"Subscribing {email} to {topic_arn}...")
sub_res = sns.subscribe(
    TopicArn=topic_arn,
    Protocol='email',
    Endpoint=email,
    ReturnSubscriptionArn=True
)
print(f"Subscription result: {sub_res.get('SubscriptionArn')}")

# Save topic ARN to a local file for subsequent steps
with open("topic_arn.txt", "w") as f:
    f.write(topic_arn)
