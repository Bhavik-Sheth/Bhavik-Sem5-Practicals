import boto3
import json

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

cc = session.client('codecommit')
repo_name = 'CFTemplatesRepo'
branch_info = cc.get_branch(repositoryName=repo_name, branchName='main')
commit_id = branch_info['branch']['commitId']
print("Commit ID:", commit_id)

differences = cc.get_differences(repositoryName=repo_name, afterCommitSpecifier=commit_id)
print("Differences:")
for diff in differences.get('differences', []):
    print(diff)

# Let's inspect files in repository
def list_files(path=""):
    res = cc.get_folder(repositoryName=repo_name, folderPath=path)
    for folder in res.get('subFolders', []):
        print("Folder:", folder['absolutePath'])
        list_files(folder['absolutePath'])
    for f in res.get('files', []):
        print("File:", f['absolutePath'])
        content = cc.get_file(repositoryName=repo_name, filePath=f['absolutePath'])
        print(f"--- Content of {f['absolutePath']} ---")
        print(content['fileContent'].decode('utf-8'))

list_files()
