import boto3
import json

session = boto3.Session(
    aws_access_key_id='ASIA4F2O3CQQYJYFSRAN',
    aws_secret_access_key='GXOzEICYv77Zo8EhMzuGic9pH2g7YAqJNqYQZCOd',
    aws_session_token='''IQoJb3JpZ2luX2VjEBoaCXVzLXdlc3QtMiJIMEYCIQCKSzcS/dQUG9VgqGbgcah9urVeiZQheOOwNTb8ksgkmwIhAOOl2Wr+kudJQ0hjjQ8bHtpV/0fsaGj+L4GukkzonpG2Kr0CCOP//////////wEQABoMODM3MTQ3MTA0Mjg5IgxfN1or5jmhkqfEYIwqkQI9YPYTh4rFlgRbztMxSEVUxPpjXAK5JFfKmNqfrG41DByYUXMCK3r8kgqCHBydgc3bgojLALYw36Yie4ExX+jc2iH2C70qeIJZPhwuemwsrUad+5i5h5cHZXF12MQK3HMKbi7tkHAvNJAD0igHp8S5TzXP9Kmdfg7R7y+LJ4PAudJI8Ny4q2EHZW13pjBuRxSZODCporTL0uPI9pEEHvVQTCs62sU4T89NWkK+3Bqt1Rsh4mPNKw1j4p4LUgkRAe1fHszwdcEKuAr1nFfRBzfYw7rowab/D0TIgOL26OHs2IWXXArp1Xm8jc6jF+oIEZwraXrypvlahfzsjdsiH1cPv8KUkS4jOhI7QaOrP+SSVsMwvOrH1gY6nAEDwIyRru/P8us0L+A+vu6yYsPErp2W+5YH85GQtmhh+0iPA1aOFeY32FTrRVkkceThfytAA8k037ZrsdzQIRiEHBrp4WXClhUUx0xMWyl3uWJAlT8GgmqssxbwTlJ4bweioCr3KkAFYMB3E/quThtkS+lRGbutjkL5uXLJMFHjoodgwxJdXQ4tGjrDhwdpdzYi79W8AQcdLuLNNqI=''',
    region_name='us-east-1'
)

s3 = session.client('s3')
sns = session.client('sns')
sqs = session.client('sqs')

account_id = '837147104289'
phase1_bucket = 'c221278a5579587l17660737t1w8371471042-phase1bucket-j7gyfz98bbl7'
phase2_bucket = 'c221278a5579587l17660737t1w8371471042-phase2bucket-iao8hme0at6b'
client_ip = '103.207.59.158'

print('Configuring Phase 1 Bucket...')
s3.put_public_access_block(
    Bucket=phase1_bucket,
    PublicAccessBlockConfiguration={
        'BlockPublicAcls': False,
        'IgnorePublicAcls': False,
        'BlockPublicPolicy': False,
        'RestrictPublicBuckets': False
    }
)

policy1 = {
    'Version': '2012-10-17',
    'Statement': [
        {
            'Sid': 'PublicRead',
            'Effect': 'Allow',
            'Principal': '*',
            'Action': 's3:*',
            'Resource': f'arn:aws:s3:::{phase1_bucket}/*',
            'Condition': {
                'IpAddress': {
                    'aws:SourceIp': f'{client_ip}/32'
                }
            }
        }
    ]
}
s3.put_bucket_policy(Bucket=phase1_bucket, Policy=json.dumps(policy1))
print('Phase 1 Bucket configured.')

print('Creating SQS Queue ImageApp...')
queue_res = sqs.create_queue(QueueName='ImageApp')
queue_url = queue_res['QueueUrl']
queue_arn = sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=['QueueArn'])['Attributes']['QueueArn']
print(f'Queue URL: {queue_url}, ARN: {queue_arn}')

print('Creating SNS Topic uploadnotification...')
topic_res = sns.create_topic(Name='uploadnotification')
topic_arn = topic_res['TopicArn']
print(f'Topic ARN: {topic_arn}')

sns_policy = {
    'Version': '2012-10-17',
    'Id': 'S3UploadNotification',
    'Statement': [
        {
            'Sid': 'S3 SNS topic policy',
            'Effect': 'Allow',
            'Principal': {
                'Service': 's3.amazonaws.com'
            },
            'Action': ['SNS:Publish'],
            'Resource': topic_arn,
            'Condition': {
                'ArnLike': {
                    'aws:SourceArn': f'arn:aws:s3:*:*:{phase2_bucket}'
                },
                'StringEquals': {
                    'aws:SourceAccount': account_id
                }
            }
        }
    ]
}
sns.set_topic_attributes(
    TopicArn=topic_arn,
    AttributeName='Policy',
    AttributeValue=json.dumps(sns_policy)
)
print('SNS topic policy updated.')

print('Configuring Phase 2 Bucket...')
s3.put_public_access_block(
    Bucket=phase2_bucket,
    PublicAccessBlockConfiguration={
        'BlockPublicAcls': False,
        'IgnorePublicAcls': False,
        'BlockPublicPolicy': False,
        'RestrictPublicBuckets': False
    }
)

policy2 = {
    'Version': '2012-10-17',
    'Statement': [
        {
            'Sid': 'PublicRead',
            'Effect': 'Allow',
            'Principal': '*',
            'Action': 's3:*',
            'Resource': f'arn:aws:s3:::{phase2_bucket}/*',
            'Condition': {
                'IpAddress': {
                    'aws:SourceIp': f'{client_ip}/32'
                }
            }
        }
    ]
}
s3.put_bucket_policy(Bucket=phase2_bucket, Policy=json.dumps(policy2))

print('Configuring S3 Event Notification to SNS...')
s3.put_bucket_notification_configuration(
    Bucket=phase2_bucket,
    NotificationConfiguration={
        'TopicConfigurations': [
            {
                'Id': 'SendtoSns',
                'TopicArn': topic_arn,
                'Events': ['s3:ObjectCreated:*']
            }
        ]
    }
)
print('S3 Event notification configured.')

print('Subscribing SQS to SNS...')
sub_res = sns.subscribe(
    TopicArn=topic_arn,
    Protocol='sqs',
    Endpoint=queue_arn
)
print('SQS Subscription:', sub_res)

sqs_policy = {
    'Version': '2012-10-17',
    'Statement': [
        {
            'Sid': 'AllowSNStoSendMessage',
            'Effect': 'Allow',
            'Principal': '*',
            'Action': 'sqs:SendMessage',
            'Resource': queue_arn,
            'Condition': {
                'ArnEquals': {
                    'aws:SourceArn': topic_arn
                }
            }
        }
    ]
}
sqs.set_queue_attributes(
    QueueUrl=queue_url,
    Attributes={
        'Policy': json.dumps(sqs_policy)
    }
)
print('SQS Queue Policy updated to allow SNS.')

print('Creating email subscription...')
sns.subscribe(
    TopicArn=topic_arn,
    Protocol='email',
    Endpoint='samarthbhirud480@gmail.com'
)
print('Email subscription created.')
print('ALL AWS CONFIGURATION COMPLETED SUCCESSFULLY!')
