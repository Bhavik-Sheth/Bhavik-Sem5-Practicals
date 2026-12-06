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
cluster_name = 'mb-ecs-cluster'

def get_or_create_tg(name):
    try:
        tgs = elbv2.describe_target_groups(Names=[name])
        if tgs['TargetGroups']:
            print(f"Target group {name} exists: {tgs['TargetGroups'][0]['TargetGroupArn']}")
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

def deploy():
    print("=== Creating Target Groups for Microservices ===")
    users_tg_arn = get_or_create_tg('mb-users-target')
    posts_tg_arn = get_or_create_tg('mb-posts-target')
    threads_tg_arn = get_or_create_tg('mb-threads-target')

    # Get Listener on port 80
    lbs = elbv2.describe_load_balancers(Names=['mb-load-balancer'])['LoadBalancers']
    lb_arn = lbs[0]['LoadBalancerArn']
    dns_name = lbs[0]['DNSName']
    listeners = elbv2.describe_listeners(LoadBalancerArn=lb_arn)['Listeners']
    listener_80 = next(l for l in listeners if l['Port'] == 80)
    listener_arn = listener_80['ListenerArn']
    print(f"Listener ARN: {listener_arn}")

    print("\n=== Configuring Listener Rules ===")
    rules = elbv2.describe_rules(ListenerArn=listener_arn)['Rules']
    existing_paths = {}
    for r in rules:
        for c in r.get('Conditions', []):
            if c.get('Field') == 'path-pattern':
                for val in c.get('Values', []):
                    existing_paths[val] = r['RuleArn']

    # Rule 1: /api/users* -> mb-users-target
    if '/api/users*' not in existing_paths:
        r1 = elbv2.create_rule(
            ListenerArn=listener_arn,
            Priority=1,
            Conditions=[{'Field': 'path-pattern', 'Values': ['/api/users*']}],
            Actions=[{'Type': 'forward', 'TargetGroupArn': users_tg_arn}]
        )
        print("Created Rule 1: /api/users* -> mb-users-target")
    else:
        print("Rule 1 already exists")

    # Rule 2: /api/posts* -> mb-posts-target
    if '/api/posts*' not in existing_paths:
        r2 = elbv2.create_rule(
            ListenerArn=listener_arn,
            Priority=2,
            Conditions=[{'Field': 'path-pattern', 'Values': ['/api/posts*']}],
            Actions=[{'Type': 'forward', 'TargetGroupArn': posts_tg_arn}]
        )
        print("Created Rule 2: /api/posts* -> mb-posts-target")
    else:
        print("Rule 2 already exists")

    # Rule 3: /api/threads* -> mb-threads-target
    if '/api/threads*' not in existing_paths:
        r3 = elbv2.create_rule(
            ListenerArn=listener_arn,
            Priority=3,
            Conditions=[{'Field': 'path-pattern', 'Values': ['/api/threads*']}],
            Actions=[{'Type': 'forward', 'TargetGroupArn': threads_tg_arn}]
        )
        print("Created Rule 3: /api/threads* -> mb-threads-target")
    else:
        print("Rule 3 already exists")

    # Modify Default rule to forward to mb-users-target
    default_rule = next(r for r in rules if r['IsDefault'])
    elbv2.modify_listener(
        ListenerArn=listener_arn,
        DefaultActions=[{'Type': 'forward', 'TargetGroupArn': users_tg_arn}]
    )
    print("Modified Default Action to forward to mb-users-target")

    print("\n=== Creating ECS Microservices ===")
    services_to_create = [
        {
            'name': 'mb-users-service',
            'task': 'mb-users-task',
            'container': 'mb-users-container',
            'tg': users_tg_arn
        },
        {
            'name': 'mb-posts-service',
            'task': 'mb-posts-task',
            'container': 'mb-posts-container',
            'tg': posts_tg_arn
        },
        {
            'name': 'mb-threads-service',
            'task': 'mb-threads-task',
            'container': 'mb-threads-container',
            'tg': threads_tg_arn
        }
    ]

    for s in services_to_create:
        existing = ecs.describe_services(cluster=cluster_name, services=[s['name']])['services']
        valid = [srv for srv in existing if srv['status'] != 'INACTIVE']
        if not valid:
            ecs.create_service(
                cluster=cluster_name,
                serviceName=s['name'],
                taskDefinition=s['task'],
                loadBalancers=[{
                    'targetGroupArn': s['tg'],
                    'containerName': s['container'],
                    'containerPort': 3000
                }],
                desiredCount=1,
                launchType='EC2'
            )
            print(f"Created ECS Service {s['name']}")
        else:
            print(f"Service {s['name']} already exists")

    print("\n=== Updating mb-ecs-service desiredCount to 0 ===")
    ecs.update_service(
        cluster=cluster_name,
        service='mb-ecs-service',
        desiredCount=0
    )
    print("Updated mb-ecs-service desiredCount=0")

    print(f"\nAll microservices deployed! Testing endpoints against http://{dns_name} ...")

if __name__ == '__main__':
    deploy()
