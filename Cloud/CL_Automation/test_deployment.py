import boto3
import requests
import time

session = boto3.Session(
    aws_access_key_id='ASIASZ34IQYGFTPFZDWP',
    aws_secret_access_key='8aMPGKlQHpRAcYuLTVr0ibU185uNNpt0V8kfPQ0Y',
    aws_session_token='''IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIQDu639OZo30cu5cPRmvcbDHLz0dL43vsi4ZcsLNiDTy8wIgY6nyTzmcVIcy9RJiUEEQnyVCZ5eXfwYQHRMYJ4XgvcAqvAIIzv//////////ARAAGgwxOTI5OTcyNjI4NjAiDIa2WE0CNpyD8Gqk4yqQAhq1p/p1tYrH/92e1wfxNZy5/X7lMDB0QigZr1YdMweUcRVhfMgXQ2LxlE/uhHYJWjRJ0+2P3OynC3kmFDSl2MMbXSOWHnnRnxBe7egtFpeIAFZmuHlCrgAdT048EvZ1x6E3p2lQTK/o9tweKMtkHI7asDZ7JBfDRLxduTHsUHUGeSQfO80cofp+lYK0OZTyY4hmy2zeHFtUyqIM+TMS8ACQAoqUVXm7qPY/zt/2mDwClVoiH3zKoHmQoNOqFcdsgFM7ShRDZqjZLkQ7R9cIxUJT301Yb4j/XJIJW5Sxs5mqNZhY4LBv2c7gNYL/rjtrsz3gqREVfddmO0N0hdZS+1Hiw82ocojcEKVqxb+yhoyeMPuPw9YGOp0B5iUySl8r/JRY52u2kJlKaNhs5seEjnDcGO0AN2aGxZ7w0q3PxdSiApeD/+BR34vnB5qbMwgLVHgNUro9LfkrO5UI8bpOdonZBdyW/zDwyJYx2cppCh898b/A346sUTjCniy1ax3iLB2PPTMGlucJU8gujbxL8GsueHr5BFDkgARJtukbQ7ehuYs9jS0GA0wuQYevUajpT98vthVToQ==''',
    region_name='us-east-1'
)

elbv2 = session.client('elbv2')
ecs = session.client('ecs')

def check():
    tgs = elbv2.describe_target_groups(Names=['mb-target'])['TargetGroups']
    tg_arn = tgs[0]['TargetGroupArn']
    
    for i in range(15):
        th = elbv2.describe_target_health(TargetGroupArn=tg_arn)['TargetHealthDescriptions']
        targets = [(t['Target']['Id'], t['Target']['Port'], t['TargetHealth']['State']) for t in th]
        print(f"Check {i+1}: Targets in mb-target: {targets}")
        if any(t['TargetHealth']['State'] == 'healthy' for t in th):
            print("Found healthy target!")
            break
        time.sleep(5)

    stopped = ecs.list_tasks(cluster='mb-ecs-cluster', desiredStatus='STOPPED')['taskArns']
    if stopped:
        td = ecs.describe_tasks(cluster='mb-ecs-cluster', tasks=stopped[:5])
        print("\n--- Recent Stopped Tasks ---")
        for t in td['tasks']:
            print(f"Task {t['taskDefinitionArn'].split('/')[-1]} : {t.get('stopCode')} : {t.get('stoppedReason')}")

if __name__ == '__main__':
    check()

