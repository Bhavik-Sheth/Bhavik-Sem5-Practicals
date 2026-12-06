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

tg_names = ['mb-users-target', 'mb-posts-target', 'mb-threads-target']

print("=== Checking Target Health for All Microservices ===")
for attempt in range(1, 20):
    all_healthy = True
    print(f"\n--- Check {attempt} ---")
    for tg_name in tg_names:
        tg = elbv2.describe_target_groups(Names=[tg_name])['TargetGroups'][0]
        health = elbv2.describe_target_health(TargetGroupArn=tg['TargetGroupArn'])['TargetHealthDescriptions']
        status_list = [(h['Target']['Id'], h['Target']['Port'], h['TargetHealth']['State']) for h in health]
        print(f"  {tg_name}: {status_list}")
        if not any(h['TargetHealth']['State'] == 'healthy' for h in health):
            all_healthy = False
    if all_healthy:
        print("\nAll microservices targets are HEALTHY!")
        break
    time.sleep(6)

dns = 'mb-load-balancer-1955420109.us-east-1.elb.amazonaws.com'
print(f"\n=== Testing Endpoints on http://{dns} ===")
test_paths = [
    ('/', 'Root'),
    ('/api', 'API ready'),
    ('/api/users', 'Users list'),
    ('/api/users/2', 'User 2 details'),
    ('/api/threads', 'Threads list'),
    ('/api/posts/in-thread/2', 'Thread 2 posts'),
    ('/xxx', 'Invalid request')
]

for path, desc in test_paths:
    url = f"http://{dns}{path}"
    try:
        r = requests.get(url, timeout=5)
        print(f"[{desc}] GET {path} -> {r.status_code} : {r.text[:80]}")
    except Exception as e:
        print(f"[{desc}] GET {path} -> ERROR: {e}")
