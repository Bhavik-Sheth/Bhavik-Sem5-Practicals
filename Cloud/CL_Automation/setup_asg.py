import boto3

asg = boto3.client('autoscaling')

# Create ASG
res = asg.create_auto_scaling_group(
    AutoScalingGroupName='CafeASG',
    LaunchTemplate={
        'LaunchTemplateName': 'CafeTemplate',
        'Version': '$Default'
    },
    MinSize=2,
    MaxSize=6,
    DesiredCapacity=2,
    VPCZoneIdentifier='subnet-0d7c4a43ba802a782,subnet-0588b5bfe44914f5a'
)
print('ASG created successfully')

# Put Scaling Policy
policy = asg.put_scaling_policy(
    AutoScalingGroupName='CafeASG',
    PolicyName='CafeTargetTrackingPolicy',
    PolicyType='TargetTrackingScaling',
    TargetTrackingConfiguration={
        'PredefinedMetricSpecification': {
            'PredefinedMetricType': 'ASGAverageCPUUtilization'
        },
        'TargetValue': 25.0
    },
    EstimatedInstanceWarmup=60
)
print('Scaling Policy created successfully:', policy['PolicyARN'])
