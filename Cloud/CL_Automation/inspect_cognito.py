import boto3
import json

session = boto3.Session(
    aws_access_key_id='ASIARX67UQBL773PBRKV',
    aws_secret_access_key='OIqAoplfn49D6r3zDgRwvtYURFRJ2KoPXDBZtM1g',
    aws_session_token='IQoJb3JpZ2luX2VjEBcaCXVzLXdlc3QtMiJIMEYCIQC+fvspzemmSWwJAfOG2gwBaa+be7B7TRjTUL1V1JUqaAIhALgebLyNVQqM8TaNG3tLhIAQGsWi84zn4tdg9VuJIMHDKr0CCOD//////////wEQARoMMTIwMTkxMjIxODQ3IgwRN51RN2s/wF8KSRUqkQKNZjr81QRsgBH4DloX1sRtjIlOhGf4fJ2DukEvkOxBVBkeqj02VNdN/XOdgVLH7E9h3INUyxa/FYV0L7kqNivpGR7VNWlInbPmU3P0y8/2niySFBeootUvut5ZGG2zpuxwbyUPG5qx9tsw9KqJDKlcsF+HEXl5ds2qRDusC+Ca05s4/uZVGZyRpsiuUeGXQtZqF2QojQEHMALjXsea9Gm/XLJlx8S2yRJqe6p7D+t+N+9Gmrt3pyc0Oqk6S/wtTKJAbnNF1L09h/3WRIHWsB3/9NzKRt/9Mdh8z8LUEg7CpL95ugCPuIigVSagsB+7Tt4zwaTsAlwEIBPDi7I11JBwAh8nvzckSDFu+o6/+JfkLykwvp7H1gY6nAGC123p9Ef/q8y/Edrb7jsF90o2nPVjc64NRkWyEpENTiUYIpctPMwOtmsmFvbC1VeKDssxRK9TEl32Pg9EaNv3nJrfaNjxYXXbNEqFE/Q73i/mWQ3n7oRl4TgOfo73Y+UAtLB61jZfJYn69gBLJMmPfqPkIl6MrCdfekFQ7RyrcyCUd4ihHEtf2aTESms/lGGnwoRAQZkyin7t6iw=',
    region_name='us-east-1'
)

cf = session.client('cloudformation')
stacks = cf.describe_stacks()
for s in stacks['Stacks']:
    print('Stack:', s['StackName'])
    for out in s.get('Outputs', []):
        print(f"  {out['OutputKey']}: {out['OutputValue']}")

s3 = session.client('s3')
buckets = s3.list_buckets()
print('Buckets:', [b['Name'] for b in buckets['Buckets']])

cognito_id = session.client('cognito-identity')
pools = cognito_id.list_identity_pools(MaxResults=10)
print('Identity pools:', pools)

cf_client = session.client('cloudfront')
distros = cf_client.list_distributions()
print('CloudFront distros:', [d['DomainName'] for d in distros.get('DistributionList', {}).get('Items', [])])
