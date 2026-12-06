import os
import boto3

os.environ['AWS_ACCESS_KEY_ID'] = 'ASIAZ4CP2YHM72ATFG66'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'ooQZjoVdQC+hqqmmX6CISQbOCDGhjT8DNlNtyXZu'
os.environ['AWS_SESSION_TOKEN'] = 'IQoJb3JpZ2luX2VjEBkaCXVzLXdlc3QtMiJIMEYCIQDP1PX74gjuEBXntTpUC9U64lK/rIeXUPkKtJ4sKfxz+gIhAO5hSd5JyByFZzUMXPO+QBkbo5Vur2rxzGr6xuzlIQX9Kr0CCOL//////////wEQABoMNjc4NzcyMjYxMzM3IgzRhAj93PeKt7d1ThwqkQKLD+UrkDC97s3GPP9iUkbcmSBJ0beABO9zhbdMYGJFQns7cSJRVSTbnRJ8x3kf9CHO/afBjpNuCdjxKd5GStokrBD+r2FzKIeDPyZnUwCXCT1cbKys5pnD8BCKpyjGhZQbP6NSspRr8UzR5dXaycj3hU/2v5qH6zMyM7JYWkUOf41A6ARD5xpOHSuIr2yxCTUcVyVwPtlHKZRYtMUcPpSp8pi+DILV6pbb6/ZrkejBYUgBRncgbkPhM4uSh4Iy+XVDDC5oFvpv40Tyky/yRQ+jtp6/y/w0Hvx8gm2NHsbmRxVbbl5fKWgOaBv4cKcPj2PWxFO6nmNE0eWTasVYv3hvpnCG4L4XdjglAnB8aPVNcuEwur7H1gY6nAGif4WKNj2qcoQogQiHjy6TcDhsSZ4l5GX6i1QO7nvwfWmbG850Bn7n0JeWZ4rF3gWv1QHzDFow6qm7NqLrwEMv9H6NJGIRPFt1jHrWcppFASMKBUck0FHawDuGgXb9kEMx0ON+ucAxYZYCXHsmtiRCTC1p4YZzYavgN3Rm7iatK04c3oKHdjVQ6TWva71Yuf+o8Je3QgpLy73IHdg='
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

rds = boto3.client('rds')
dbs = rds.describe_db_instances()['DBInstances']
for db in dbs:
    print(f"DB: {db['DBInstanceIdentifier']}, MultiAZ: {db['MultiAZ']}, Class: {db['DBInstanceClass']}, Storage: {db['AllocatedStorage']}, Status: {db['DBInstanceStatus']}")

iam = boto3.client('iam')
profiles = iam.list_instance_profiles()['InstanceProfiles']
for p in profiles:
    print(f"Instance Profile: {p['InstanceProfileName']}, ARN: {p['Arn']}")
