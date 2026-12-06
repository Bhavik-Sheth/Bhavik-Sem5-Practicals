import boto3
import os

AWS_ACCESS_KEY_ID = "ASIAQZQCUDH3AV6B65C2"
AWS_SECRET_ACCESS_KEY = "YftDEj6LSUVBV+Xy9GqdjHbJ68pAEhQ18gXtvZUx"
AWS_SESSION_TOKEN = "IQoJb3JpZ2luX2VjECAaCXVzLXdlc3QtMiJHMEUCIQCP9eAiAYpG3aT4frkuJiVWFEROTlUipcvh7V6DdpRNZwIgKvkp09HJz5I+1JYiXQ2PW725SdbY0qIfYtMm5gQ/fSUqvQII6f//////////ARABGgwwNTQ3NjYzNDQ2OTQiDL8Y+Aa9eP7FDuKVySqRAkzOThxY+sv6nyqHoHpiLqNHHpDrJWt5RaeMPdIsaZXKNtBiYthx0KDy5+Fv8s1a9UurKzzxhE4lp+QqD2ZDzenHcfD2xUd9MwmwTKH3mxyvEl1qGB0hhpXUsOjjTxOeO4qFY+sAMdniUKFlEMF44noQ6U9xBxuLYFLZZ3b7mqaWuEvPARS4AQ8++raK9ZAmL3fnhZF2Q4d2SxnU4D6d2juR2ZT1GbKXmU1D26a3jMgzC5OHL4P9u6ONT0El94GLA3WvDWmir40nFuv0tXgjCl8Bpy/GtatUnB4hspavR8OMxoUmsK52zn1tdMM/TUFME4G4EI9lkIVRB/8rcfjVbseAoZunwI0RCFvLpFpgWFBZyzC4isnWBjqdASTrY1A+0pAcwrssa6QHf+HkUy02+UtcyNWnU31Ov2HxX/z9nGMBR5T19drwxl25Jb0lygWKoXlhem3/zfRZcj6ULkhvxAC3jL9LsWnNSkPlKqUCwD/olIFJ4Egcfg5Q2n6iJtBf/b7g5XUiUc400exO+oSM2PXiauZMRtpiTYDwzZmCf88V8AcLrYFHNTUz7lJDjh7iUapYR8wtKSw="
REGION = "us-east-1"

session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    aws_session_token=AWS_SESSION_TOKEN,
    region_name=REGION
)

# Test STS
sts = session.client('sts')
caller = sts.get_caller_identity()
print("Authenticated as:", caller['Arn'])

# Check CodeCommit
cc = session.client('codecommit')
repos = cc.list_repositories()
print("Repositories:", repos)

# Check CodePipeline
cp = session.client('codepipeline')
pipelines = cp.list_pipelines()
print("Pipelines:", [p['name'] for p in pipelines.get('pipelines', [])])

# Check S3 buckets
s3 = session.client('s3')
buckets = s3.list_buckets()
print("Buckets:", [b['Name'] for b in buckets.get('Buckets', [])])
