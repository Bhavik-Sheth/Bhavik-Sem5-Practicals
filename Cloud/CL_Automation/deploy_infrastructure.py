import boto3
import time
import requests

session = boto3.Session(
    aws_access_key_id='ASIASZ34IQYGFTPFZDWP',
    aws_secret_access_key='8aMPGKlQHpRAcYuLTVr0ibU185uNNpt0V8kfPQ0Y',
    aws_session_token='''IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIQDu639OZo30cu5cPRmvcbDHLz0dL43vsi4ZcsLNiDTy8wIgY6nyTzmcVIcy9RJiUEEQnyVCZ5eXfwYQHRMYJ4XgvcAqvAIIzv//////////ARAAGgwxOTI5OTcyNjI4NjAiDIa2WE0CNpyD8Gqk4yqQAhq1p/p1tYrH/92e1wfxNZy5/X7lMDB0QigZr1YdMweUcRVhfMgXQ2LxlE/uhHYJWjRJ0+2P3OynC3kmFDSl2MMbXSOWHnnRnxBe7egtFpeIAFZmuHlCrgAdT048EvZ1x6E3p2lQTK/o9tweKMtkHI7asDZ7JBfDRLxduTHsUHUGeSQfO80cofp+lYK0OZTyY4hmy2zeHFtUyqIM+TMS8ACQAoqUVXm7qPY/zt/2mDwClVoiH3zKoHmQoNOqFcdsgFM7ShRDZqjZLkQ7R9cIxUJT301Yb4j/XJIJW5Sxs5mqNZhY4LBv2c7gNYL/rjtrsz3gqREVfddmO0N0hdZS+1Hiw82ocojcEKVqxb+yhoyeMPuPw9YGOp0B5iUySl8r/JRY52u2kJlKaNhs5seEjnDcGO0AN2aGxZ7w0q3PxdSiApeD/+BR34vnB5qbMwgLVHgNUro9LfkrO5UI8bpOdonZBdyW/zDwyJYx2cppCh898b/A346sUTjCniy1ax3iLB2PPTMGlucJU8gujbxL8GsueHr5BFDkgARJtukbQ7ehuYs9jS0GA0wuQYevUajpT98vthVToQ==''',
    region_name='us-east-1'
)

elbv2 = session.client('elbv2')
ecs = session.client('ecs')

vpc_id = 'vpc-09836eaa7048693d6'
subnets = [
    'subnet-00f86abb7431380a9',
    'subnet-017280a564744cca1',
    'subnet-0b83c047e316d30e2'
]
security_group = 'sg-0bd480f8832271c2c'
cluster_name = 'mb-ecs-cluster'

def create_target_group(name):
    # Check if exists
    try:
        tgs = elbv2.describe_target_groups(Names=[name])
        if tgs['TargetGroups']:
            print(f"Target group {name} already exists: {tgs['TargetGroups'][0]['TargetGroupArn']}")
            return tgs['TargetGroups'][0]['TargetGroupArn']
    except elbv2.exceptions.TargetGroupNotFoundException:
        pass

    resp = elbv2.create_target_group(
        Name=name,
        Protocol='HTTP',
        Port=80,
        VpcId=vpc_id,
        TargetType='instance',
        HealthCheckProtocol='HTTP',
        HealthCheckPort='traffic-port',
        HealthCheckPath='/',
        HealthCheckIntervalSeconds=30,
        HealthCheckTimeoutSeconds=5,
        HealthyThresholdCount=2,
        UnhealthyThresholdCount=2
    )
    arn = resp['TargetGroups'][0]['TargetGroupArn']
    print(f"Created target group {name}: {arn}")
    return arn

def deploy_monolith():
    print("\n=== STEP 1: Creating ALB mb-load-balancer ===")
    try:
        lbs = elbv2.describe_load_balancers(Names=['mb-load-balancer'])
        lb_arn = lbs['LoadBalancers'][0]['LoadBalancerArn']
        dns_name = lbs['LoadBalancers'][0]['DNSName']
        print(f"ALB already exists: {dns_name}")
    except elbv2.exceptions.LoadBalancerNotFoundException:
        resp = elbv2.create_load_balancer(
            Name='mb-load-balancer',
            Subnets=subnets,
            SecurityGroups=[security_group],
            Scheme='internet-facing',
            Type='application',
            IpAddressType='ipv4'
        )
        lb_arn = resp['LoadBalancers'][0]['LoadBalancerArn']
        dns_name = resp['LoadBalancers'][0]['DNSName']
        print(f"Created ALB mb-load-balancer: {dns_name}")

    print("\n=== STEP 2: Creating Target Group mb-target ===")
    mb_target_arn = create_target_group('mb-target')

    print("\n=== STEP 3: Creating Listener on port 80 ===")
    listeners = elbv2.describe_listeners(LoadBalancerArn=lb_arn)['Listeners']
    listener_80 = next((l for l in listeners if l['Port'] == 80), None)
    if not listener_80:
        listener_resp = elbv2.create_listener(
            LoadBalancerArn=lb_arn,
            Protocol='HTTP',
            Port=80,
            DefaultActions=[{'Type': 'forward', 'TargetGroupArn': mb_target_arn}]
        )
        listener_arn = listener_resp['Listeners'][0]['ListenerArn']
        print(f"Created listener on port 80: {listener_arn}")
    else:
        listener_arn = listener_80['ListenerArn']
        print(f"Listener already exists: {listener_arn}")

    print("\n=== STEP 4: Creating ECS Service mb-ecs-service ===")
    existing_services = ecs.describe_services(cluster=cluster_name, services=['mb-ecs-service'])['services']
    valid_existing = [s for s in existing_services if s['status'] != 'INACTIVE']
    if not valid_existing:
        svc_resp = ecs.create_service(
            cluster=cluster_name,
            serviceName='mb-ecs-service',
            taskDefinition='mb-task',
            loadBalancers=[{
                'targetGroupArn': mb_target_arn,
                'containerName': 'mb-container',
                'containerPort': 3000
            }],
            desiredCount=1,
            launchType='EC2',
            deploymentConfiguration={
                'maximumPercent': 200,
                'minimumHealthyPercent': 50
            }
        )
        print(f"Created ECS Service mb-ecs-service")
    else:
        print(f"ECS Service mb-ecs-service already exists")

    print("\n=== Waiting for mb-ecs-service task to run and ALB to become active ===")
    while True:
        lb = elbv2.describe_load_balancers(LoadBalancerArns=[lb_arn])['LoadBalancers'][0]
        state = lb['State']['Code']
        print(f"ALB State: {state}")
        if state == 'active':
            break
        time.sleep(10)

    print(f"ALB DNS: http://{dns_name}")
    return lb_arn, listener_arn, mb_target_arn, dns_name

if __name__ == '__main__':
    deploy_monolith()
