import os
import boto3
import urllib.request
import time

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAZ4CP2YHM72ATFG66'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'ooQZjoVdQC+hqqmmX6CISQbOCDGhjT8DNlNtyXZu'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEBkaCXVzLXdlc3QtMiJIMEYCIQDP1PX74gjuEBXntTpUC9U64lK/rIeXUPkKtJ4sKfxz+gIhAO5hSd5JyByFZzUMXPO+QBkbo5Vur2rxzGr6xuzlIQX9Kr0CCOL//////////wEQABoMNjc4NzcyMjYxMzM3IgzRhAj93PeKt7d1ThwqkQKLD+UrkDC97s3GPP9iUkbcmSBJ0beABO9zhbdMYGJFQns7cSJRVSTbnRJ8x3kf9CHO/afBjpNuCdjxKd5GStokrBD+r2FzKIeDPyZnUwCXCT1cbKys5pnD8BCKpyjGhZQbP6NSspRr8UzR5dXaycj3hU/2v5qH6zMyM7JYWkUOf41A6ARD5xpOHSuIr2yxCTUcVyVwPtlHKZRYtMUcPpSp8pi+DILV6pbb6/ZrkejBYUgBRncgbkPhM4uSh4Iy+XVDDC5oFvpv40Tyky/yRQ+jtp6/y/w0Hvx8gm2NHsbmRxVbbl5fKWgOaBv4cKcPj2PWxFO6nmNE0eWTasVYv3hvpnCG4L4XdjglAnB8aPVNcuEwur7H1gY6nAGif4WKNj2qcoQogQiHjy6TcDhsSZ4l5GX6i1QO7nvwfWmbG850Bn7n0JeWZ4rF3gWv1QHzDFow6qm7NqLrwEMv9H6NJGIRPFt1jHrWcppFASMKBUck0FHawDuGgXb9kEMx0ON+ucAxYZYCXHsmtiRCTC1p4YZzYavgN3Rm7iatK04c3oKHdjVQ6TWva71Yuf+o8Je3QgpLy73IHdg='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

elbv2 = boto3.client('elbv2')
asg = boto3.client('autoscaling')

tg_arn = elbv2.describe_target_groups(Names=['Inventory-App'])['TargetGroups'][0]['TargetGroupArn']
lb = elbv2.describe_load_balancers(Names=['Inventory-LB'])['LoadBalancers'][0]
dns = lb['DNSName']
print("ALB DNS:", dns)

print("Checking Target Group health...")
targets = elbv2.describe_target_health(TargetGroupArn=tg_arn)['TargetHealthDescriptions']
for t in targets:
    print(f"Target: {t['Target']['Id']}:{t['Target']['Port']}, Health: {t['TargetHealth']['State']}, Reason: {t['TargetHealth'].get('Reason')}")

print("\nTesting HTTP request to ALB...")
try:
    req = urllib.request.urlopen(f"http://{dns}", timeout=10)
    print("HTTP Response Code:", req.getcode())
    content = req.read().decode('utf-8')[:300]
    print("Content preview:", content)
except Exception as e:
    print("HTTP Request error:", e)
