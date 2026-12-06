import boto3
import json

session = boto3.Session(
    aws_access_key_id='ASIASZ34IQYGFTPFZDWP',
    aws_secret_access_key='8aMPGKlQHpRAcYuLTVr0ibU185uNNpt0V8kfPQ0Y',
    aws_session_token='''IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIQDu639OZo30cu5cPRmvcbDHLz0dL43vsi4ZcsLNiDTy8wIgY6nyTzmcVIcy9RJiUEEQnyVCZ5eXfwYQHRMYJ4XgvcAqvAIIzv//////////ARAAGgwxOTI5OTcyNjI4NjAiDIa2WE0CNpyD8Gqk4yqQAhq1p/p1tYrH/92e1wfxNZy5/X7lMDB0QigZr1YdMweUcRVhfMgXQ2LxlE/uhHYJWjRJ0+2P3OynC3kmFDSl2MMbXSOWHnnRnxBe7egtFpeIAFZmuHlCrgAdT048EvZ1x6E3p2lQTK/o9tweKMtkHI7asDZ7JBfDRLxduTHsUHUGeSQfO80cofp+lYK0OZTyY4hmy2zeHFtUyqIM+TMS8ACQAoqUVXm7qPY/zt/2mDwClVoiH3zKoHmQoNOqFcdsgFM7ShRDZqjZLkQ7R9cIxUJT301Yb4j/XJIJW5Sxs5mqNZhY4LBv2c7gNYL/rjtrsz3gqREVfddmO0N0hdZS+1Hiw82ocojcEKVqxb+yhoyeMPuPw9YGOp0B5iUySl8r/JRY52u2kJlKaNhs5seEjnDcGO0AN2aGxZ7w0q3PxdSiApeD/+BR34vnB5qbMwgLVHgNUro9LfkrO5UI8bpOdonZBdyW/zDwyJYx2cppCh898b/A346sUTjCniy1ax3iLB2PPTMGlucJU8gujbxL8GsueHr5BFDkgARJtukbQ7ehuYs9jS0GA0wuQYevUajpT98vthVToQ==''',
    region_name='us-east-1'
)

def inspect_resources():
    ec2 = session.client('ec2')
    instances = ec2.describe_instances()
    print("--- EC2 Instances ---")
    for r in instances['Reservations']:
        for i in r['Instances']:
            name = next((t['Value'] for t in i.get('Tags', []) if t['Key'] == 'Name'), 'No Name')
            print(f"{i['InstanceId']} | {name} | {i['State']['Name']} | {i.get('PublicIpAddress')} | {i.get('PrivateIpAddress')}")

    vpcs = ec2.describe_vpcs()
    print("\n--- VPCs ---")
    for v in vpcs['Vpcs']:
        name = next((t['Value'] for t in v.get('Tags', []) if t['Key'] == 'Name'), 'No Name')
        print(f"{v['VpcId']} | {name} | {v['CidrBlock']}")

    subnets = ec2.describe_subnets()
    print("\n--- Subnets ---")
    for s in subnets['Subnets']:
        name = next((t['Value'] for t in s.get('Tags', []) if t['Key'] == 'Name'), 'No Name')
        print(f"{s['SubnetId']} | {name} | {s['VpcId']} | {s['AvailabilityZone']}")

    sgs = ec2.describe_security_groups()
    print("\n--- Security Groups ---")
    for sg in sgs['SecurityGroups']:
        print(f"{sg['GroupId']} | {sg['GroupName']} | {sg['VpcId']}")

    iam = session.client('iam')
    roles = iam.list_roles()
    print("\n--- IAM Roles ---")
    for r in roles['Roles']:
        if any(keyword in r['RoleName'].lower() for keyword in ['ecs', 'task', 'lab']):
            print(f"{r['RoleName']} | {r['Arn']}")

    cf = session.client('cloudformation')
    stacks = cf.describe_stacks()
    print("\n--- CloudFormation Stacks ---")
    for s in stacks['Stacks']:
        if 'ECS' in s['StackName']:
            print(f"{s['StackName']} : {s['StackStatus']}")

    ecs = session.client('ecs')
    clusters = ecs.describe_clusters(clusters=['mb-ecs-cluster'])
    print("\n--- ECS Clusters ---")
    for c in clusters['clusters']:
        print(f"Cluster: {c['clusterName']} : {c['status']} : registeredInstances={c['registeredContainerInstancesCount']}")

    svcs = ecs.describe_services(cluster='mb-ecs-cluster', services=['mb-ecs-service'])
    if svcs['services']:
        s = svcs['services'][0]
        print(f"\n--- Service: {s['serviceName']} ({s['status']}) ---")
        print(f"Running: {s['runningCount']}, Desired: {s['desiredCount']}, Pending: {s['pendingCount']}")
        print("Deployments:")
        for d in s['deployments']:
            print(f"  {d['id']} : {d['taskDefinition'].split('/')[-1]} : status={d['status']} desired={d['desiredCount']} running={d['runningCount']} pending={d['pendingCount']}")
        print("Events:")
        for e in s['events'][:10]:
            print(f"  {e['createdAt']} : {e['message']}")


    tasks = ecs.list_tasks(cluster='mb-ecs-cluster')
    if tasks['taskArns']:
        td = ecs.describe_tasks(cluster='mb-ecs-cluster', tasks=tasks['taskArns'])
        print("\n--- Tasks ---")
        for t in td['tasks']:
            print(f"Task {t['taskDefinitionArn'].split('/')[-1]} : {t['lastStatus']} : {t.get('stoppedReason', 'running')}")

if __name__ == '__main__':
    inspect_resources()


