import boto3

ak = 'ASIA3LDOTFU73HD4SHHD'
sk = '+b4fkJwV6j6e6rMbGTWrK1OdLYbJbDoAoX+LB8nd'
st = 'IQoJb3JpZ2luX2VjENf//////////wEaCXVzLXdlc3QtMiJGMEQCIB3zJV2fprYmvXObi/5zKPxq7SqeYNuKOluKuSAy+/U7AiBiRNF3pQnWU59uaZttylKb3LdE/MAz2V5XvbWV7A1YvSq8Agig//////////8BEAAaDDc3OTc2ODUwNzcxMSIMkprYEoHo/b0Gd8MGKpACnFqo6DSYnA00rqkgknLEh6ggYx6QV96wjRyE79BvPxpmNmghmKxDRocqMJDPQ5rFHO4LwQXF0spg7cztycTi2g+MzIflf8Q4zaR6QSlUHSDcI+L1Uo+1UCSF2A0QJWmk15mGo+Cuy+h/PL2WQbFHO3oXeoz7i06/W8ZdKQ5+HpPkuD5zfsymri8iie1iHrfPTVBON3EVCovjRQiEpbRTg2ryST+E9F2WX0BQd/9RmRXazz/+MgwJQ0l+99myKlolamJAosO8L+6diNOvKAtB9TLiLmwlMgAMAVVSXD/rkXrh9zUxYwiJNw/hn8w8px8FvN1aHhBVxlpFDoKWuWBInKsfky55LoP11Fy29DiKjaAwoI251gY6ngFvw5t3vZ/H+lGruIso1EPULKjxruN9QdXFhKM871WlWNPBYlBizFc4l3fosQssQigeyumHtKu9k6AjnoWgynfEPI4Aszv/47WsLiF1Cpg/kiTi9hlcG6cCq9qgoPJF/nJ33JNs/jPB7YPUWBvIoW0vTW22Z03VAL5IioL4nzEhKsBR8aQmKNKLH4OyLizFHRVVrHALo2EbtSIXU9lbyw=='

session = boto3.Session(
    aws_access_key_id=ak,
    aws_secret_access_key=sk,
    aws_session_token=st,
    region_name='us-east-1'
)

cf = session.client('cloudfront')
s3 = session.client('s3')
cognito_idp = session.client('cognito-idp')
cognito_identity = session.client('cognito-identity')

# 1. CloudFront Distributions
dists = cf.list_distributions().get('DistributionList', {}).get('Items', [])
print("CloudFront Distributions:")
for d in dists:
    print(f"  ID: {d['Id']}, Domain: {d['DomainName']}, Status: {d['Status']}")

# 2. S3 Buckets
buckets = s3.list_buckets().get('Buckets', [])
print("\nS3 Buckets:")
for b in buckets:
    print(f"  {b['Name']}")

# 3. Cognito User Pools
pools = cognito_idp.list_user_pools(MaxResults=10).get('UserPools', [])
print("\nCognito User Pools:")
for p in pools:
    print(f"  ID: {p['Id']}, Name: {p['Name']}")

# 4. Cognito Identity Pools
id_pools = cognito_identity.list_identity_pools(MaxResults=10).get('IdentityPools', [])
print("\nCognito Identity Pools:")
for ip in id_pools:
    print(f"  ID: {ip['IdentityPoolId']}, Name: {ip['IdentityPoolName']}")
