import boto3
import time

session = boto3.Session(
    aws_access_key_id='ASIA4F2O3CQQYJYFSRAN',
    aws_secret_access_key='GXOzEICYv77Zo8EhMzuGic9pH2g7YAqJNqYQZCOd',
    aws_session_token='''IQoJb3JpZ2luX2VjEBoaCXVzLXdlc3QtMiJIMEYCIQCKSzcS/dQUG9VgqGbgcah9urVeiZQheOOwNTb8ksgkmwIhAOOl2Wr+kudJQ0hjjQ8bHtpV/0fsaGj+L4GukkzonpG2Kr0CCOP//////////wEQABoMODM3MTQ3MTA0Mjg5IgxfN1or5jmhkqfEYIwqkQI9YPYTh4rFlgRbztMxSEVUxPpjXAK5JFfKmNqfrG41DByYUXMCK3r8kgqCHBydgc3bgojLALYw36Yie4ExX+jc2iH2C70qeIJZPhwuemwsrUad+5i5h5cHZXF12MQK3HMKbi7tkHAvNJAD0igHp8S5TzXP9Kmdfg7R7y+LJ4PAudJI8Ny4q2EHZW13pjBuRxSZODCporTL0uPI9pEEHvVQTCs62sU4T89NWkK+3Bqt1Rsh4mPNKw1j4p4LUgkRAe1fHszwdcEKuAr1nFfRBzfYw7rowab/D0TIgOL26OHs2IWXXArp1Xm8jc6jF+oIEZwraXrypvlahfzsjdsiH1cPv8KUkS4jOhI7QaOrP+SSVsMwvOrH1gY6nAEDwIyRru/P8us0L+A+vu6yYsPErp2W+5YH85GQtmhh+0iPA1aOFeY32FTrRVkkceThfytAA8k037ZrsdzQIRiEHBrp4WXClhUUx0xMWyl3uWJAlT8GgmqssxbwTlJ4bweioCr3KkAFYMB3E/quThtkS+lRGbutjkL5uXLJMFHjoodgwxJdXQ4tGjrDhwdpdzYi79W8AQcdLuLNNqI=''',
    region_name='us-east-1'
)

ssm = session.client('ssm')
instance_id = 'i-026bd068119fc843e'
ec2_ip = '52.22.243.145'
phase1_bucket = 'c221278a5579587l17660737t1w8371471042-phase1bucket-j7gyfz98bbl7'
phase2_bucket = 'c221278a5579587l17660737t1w8371471042-phase2bucket-iao8hme0at6b'
sqs_url = 'https://sqs.us-east-1.amazonaws.com/837147104289/ImageApp'

commands = [
    'su - ec2-user -c "mkdir -p /home/ec2-user/environment"',
    'su - ec2-user -c "cd /home/ec2-user/environment && wget -q https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-200-ACACAD-3-113230/17-lab-mod13-guided-SQS/code.zip -O code.zip && unzip -o code.zip"',
    
    # Phase 1 npm install
    'su - ec2-user -c "cd /home/ec2-user/environment/phase_1/web_server_1 && npm install"',
    'su - ec2-user -c "cd /home/ec2-user/environment/phase_1/app_server_1 && npm install"',
    
    # Phase 1 configure files
    # web_server_1/static/js/config.js:
    # CONFIG.FULL_URL_STR: http://[EC2IP]:8008/upload
    # CONFIG.FULL_IMAGE_PATH_STR: https://[Phase1bucket].s3.amazonaws.com
    # CONFIG.FULL_IMAGE_URL_STR: http://[EC2IP]:8008/get-image-urls
    f'su - ec2-user -c "sed -i \\"s|\\[EC2IP\\]|{ec2_ip}|g\\" /home/ec2-user/environment/phase_1/web_server_1/static/js/config.js"',
    f'su - ec2-user -c "sed -i \\"s|\\[Phase1bucket\\]|{phase1_bucket}|g\\" /home/ec2-user/environment/phase_1/web_server_1/static/js/config.js"',
    
    # web_server_1/libs/config.js:
    # CONFIG.PROCESSING_URL_STR: http://[EC2IP]::8009/process
    # CONFIG.S3.IMAGE_BUCKET_NAME_STR: [Phase1bucket]
    f'su - ec2-user -c "sed -i \\"s|\\[EC2IP\\]|{ec2_ip}|g\\" /home/ec2-user/environment/phase_1/web_server_1/libs/config.js"',
    f'su - ec2-user -c "sed -i \\"s|\\[Phase1bucket\\]|{phase1_bucket}|g\\" /home/ec2-user/environment/phase_1/web_server_1/libs/config.js"',

    # app_server_1/libs/config.js:
    # CONFIG.S3.IMAGE_BUCKET_NAME_STR: [Phase1bucket]
    f'su - ec2-user -c "sed -i \\"s|\\[Phase1bucket\\]|{phase1_bucket}|g\\" /home/ec2-user/environment/phase_1/app_server_1/libs/config.js"',

    # Phase 2 npm install
    'su - ec2-user -c "cd /home/ec2-user/environment/phase_2/web_server_2 && npm install"',
    'su - ec2-user -c "cd /home/ec2-user/environment/phase_2/app_server_2 && npm install"',

    # Phase 2 configure files
    # web_server_2/static/js/config.js:
    # CONFIG.FULL_IMAGE_URL_STR: http://[EC2IP]:8007/get-image-urls
    # CONFIG.FULL_IMAGE_PATH_STR: https://[Phase2bucket].s3.amazonaws.com
    # CONFIG.ARN_TRUNC_URL_STR: [Phase2bucket]
    # CONFIG.APP_SERVER_URL_STR: http://[EC2IP]:8010
    # CONFIG.WEB_SERVER_URL_STR: http://[EC2IP]:8007
    f'su - ec2-user -c "sed -i \\"s|\\[EC2IP\\]|{ec2_ip}|g\\" /home/ec2-user/environment/phase_2/web_server_2/static/js/config.js"',
    f'su - ec2-user -c "sed -i \\"s|\\[Phase2bucket\\]|{phase2_bucket}|g\\" /home/ec2-user/environment/phase_2/web_server_2/static/js/config.js"',

    # web_server_2/libs/config.js:
    # CONFIG.S3.IMAGE_BUCKET_NAME_STR: [Phase2bucket]
    f'su - ec2-user -c "sed -i \\"s|\\[Phase2bucket\\]|{phase2_bucket}|g\\" /home/ec2-user/environment/phase_2/web_server_2/libs/config.js"',

    # app_server_2/libs/config.js:
    # CONFIG.S3.IMAGE_BUCKET_NAME_STR: [Phase2bucket]
    # CONFIG.SQS.HTTPS_URL_STR: [Phase2 SQS URL]
    f'su - ec2-user -c "sed -i \\"s|\\[Phase2bucket\\]|{phase2_bucket}|g\\" /home/ec2-user/environment/phase_2/app_server_2/libs/config.js"',
    f'su - ec2-user -c "sed -i \\"s|\\[Phase2 SQS URL\\]|{sqs_url}|g\\" /home/ec2-user/environment/phase_2/app_server_2/libs/config.js"'
]

print("Sending SSM command...")
res = ssm.send_command(
    InstanceIds=[instance_id],
    DocumentName='AWS-RunShellScript',
    Parameters={'commands': commands}
)

command_id = res['Command']['CommandId']
print(f"Command ID: {command_id}")

while True:
    time.sleep(3)
    inv = ssm.get_command_invocation(
        CommandId=command_id,
        InstanceId=instance_id
    )
    status = inv['Status']
    print(f"Status: {status}")
    if status in ['Success', 'Failed', 'Cancelled', 'TimedOut']:
        print("Output:\n", inv.get('StandardOutputContent', ''))
        print("Error:\n", inv.get('StandardErrorContent', ''))
        break
