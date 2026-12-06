import boto3

session = boto3.Session(
    aws_access_key_id='ASIASZ34IQYGFTPFZDWP',
    aws_secret_access_key='8aMPGKlQHpRAcYuLTVr0ibU185uNNpt0V8kfPQ0Y',
    aws_session_token='''IQoJb3JpZ2luX2VjEAUaCXVzLXdlc3QtMiJHMEUCIQDu639OZo30cu5cPRmvcbDHLz0dL43vsi4ZcsLNiDTy8wIgY6nyTzmcVIcy9RJiUEEQnyVCZ5eXfwYQHRMYJ4XgvcAqvAIIzv//////////ARAAGgwxOTI5OTcyNjI4NjAiDIa2WE0CNpyD8Gqk4yqQAhq1p/p1tYrH/92e1wfxNZy5/X7lMDB0QigZr1YdMweUcRVhfMgXQ2LxlE/uhHYJWjRJ0+2P3OynC3kmFDSl2MMbXSOWHnnRnxBe7egtFpeIAFZmuHlCrgAdT048EvZ1x6E3p2lQTK/o9tweKMtkHI7asDZ7JBfDRLxduTHsUHUGeSQfO80cofp+lYK0OZTyY4hmy2zeHFtUyqIM+TMS8ACQAoqUVXm7qPY/zt/2mDwClVoiH3zKoHmQoNOqFcdsgFM7ShRDZqjZLkQ7R9cIxUJT301Yb4j/XJIJW5Sxs5mqNZhY4LBv2c7gNYL/rjtrsz3gqREVfddmO0N0hdZS+1Hiw82ocojcEKVqxb+yhoyeMPuPw9YGOp0B5iUySl8r/JRY52u2kJlKaNhs5seEjnDcGO0AN2aGxZ7w0q3PxdSiApeD/+BR34vnB5qbMwgLVHgNUro9LfkrO5UI8bpOdonZBdyW/zDwyJYx2cppCh898b/A346sUTjCniy1ax3iLB2PPTMGlucJU8gujbxL8GsueHr5BFDkgARJtukbQ7ehuYs9jS0GA0wuQYevUajpT98vthVToQ==''',
    region_name='us-east-1'
)

ecs = session.client('ecs')
account_id = '192997262860'
execution_role = f'arn:aws:iam::{account_id}:role/ecsTaskExecutionRole'

tasks = [
    {
        'family': 'mb-task',
        'container_name': 'mb-container',
        'image': f'{account_id}.dkr.ecr.us-east-1.amazonaws.com/mb-repo:latest'
    },
    {
        'family': 'mb-users-task',
        'container_name': 'mb-users-container',
        'image': f'{account_id}.dkr.ecr.us-east-1.amazonaws.com/mb-users-repo:latest'
    },
    {
        'family': 'mb-posts-task',
        'container_name': 'mb-posts-container',
        'image': f'{account_id}.dkr.ecr.us-east-1.amazonaws.com/mb-posts-repo:latest'
    },
    {
        'family': 'mb-threads-task',
        'container_name': 'mb-threads-container',
        'image': f'{account_id}.dkr.ecr.us-east-1.amazonaws.com/mb-threads-repo:latest'
    }
]

for t in tasks:
    resp = ecs.register_task_definition(
        family=t['family'],
        executionRoleArn=execution_role,
        networkMode='bridge',
        containerDefinitions=[
            {
                'name': t['container_name'],
                'image': t['image'],
                'cpu': 512,
                'memory': 1024,
                'essential': True,
                'portMappings': [
                    {
                        'containerPort': 3000,
                        'hostPort': 0,
                        'protocol': 'tcp'
                    }
                ],
                'logConfiguration': {
                    'logDriver': 'awslogs',
                    'options': {
                        'awslogs-group': f"/ecs/{t['family']}",
                        'awslogs-region': 'us-east-1',
                        'awslogs-stream-prefix': 'ecs',
                        'awslogs-create-group': 'true'
                    }
                }
            }
        ],
        requiresCompatibilities=['EC2'],
        cpu='512',
        memory='1024'
    )
    td = resp['taskDefinition']
    print(f"Registered {td['family']}:{td['revision']} -> {td['taskDefinitionArn']}")
