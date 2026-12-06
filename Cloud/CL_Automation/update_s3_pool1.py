import boto3

session = boto3.Session(
    aws_access_key_id='ASIARX67UQBL773PBRKV',
    aws_secret_access_key='OIqAoplfn49D6r3zDgRwvtYURFRJ2KoPXDBZtM1g',
    aws_session_token='''IQoJb3JpZ2luX2VjEBcaCXVzLXdlc3QtMiJIMEYCIQC+fvspzemmSWwJAfOG2gwBaa+be7B7TRjTUL1V1JUqaAIhALgebLyNVQqM8TaNG3tLhIAQGsWi84zn4tdg9VuJIMHDKr0CCOD//////////wEQARoMMTIwMTkxMjIxODQ3IgwRN51RN2s/wF8KSRUqkQKNZjr81QRsgBH4DloX1sRtjIlOhGf4fJ2DukEvkOxBVBkeqj02VNdN/XOdgVLH7E9h3INUyxa/FYV0L7kqNivpGR7VNWlInbPmU3P0y8/2niySFBeootUvut5ZGG2zpuxwbyUPG5qx9tsw9KqJDKlcsF+HEXl5ds2qRDusC+Ca05s4/uZVGZyRpsiuUeGXQtZqF2QojQEHMALjXsea9Gm/XLJlx8S2yRJqe6p7D+t+N+9Gmrt3pyc0Oqk6S/wtTKJAbnNF1L09h/3WRIHWsB3/9NzKRt/9Mdh8z8LUEg7CpL95ugCPuIigVSagsB+7Tt4zwaTsAlwEIBPDi7I11JBwAh8nvzckSDFu+o6/+JfkLykwvp7H1gY6nAGC123p9Ef/q8y/Edrb7jsF90o2nPVjc64NRkWyEpENTiUYIpctPMwOtmsmFvbC1VeKDssxRK9TEl32Pg9EaNv3nJrfaNjxYXXbNEqFE/Q73i/mWQ3n7oRl4TgOfo73Y+UAtLB61jZfJYn69gBLJMmPfqPkIl6MrCdfekFQ7RyrcyCUd4ihHEtf2aTESms/lGGnwoRAQZkyin7t6iw=''',
    region_name='us-east-1'
)
s3 = session.client('s3')
bucket = 'c221278a5579573l17658196t1w120191221847-s3bucket-vowwpe8b3xtc'

cloudfront_domain = 'd2qh8fn0syinc.cloudfront.net'
cloudfront_prefix = 'd2qh8fn0syinc'
domain_prefix = 'bird-app-6t4sg830'
user_pool_id = 'us-east-1_RY89TMjoe'
app_client_id = '4skp1sm0qp709s196utfo15mbr'
identity_pool_id = 'us-east-1:47ee14d3-80d6-4e09-885b-128329a58d21'

# Update config.js
config_content = f'''var CONFIG = {{}};
CONFIG.BASE_NODE_SERVER_STR = "https://{cloudfront_domain}";
CONFIG.COGNITO_DOMAIN_STR = "{domain_prefix}";
CONFIG.COGNITO_USER_POOL_ID_STR = "{user_pool_id}";
CONFIG.COGNITO_USER_POOL_CLIENT_ID_STR = "{app_client_id}";
CONFIG.CLOUDFRONT_DISTRO_STR = "{cloudfront_prefix}";
CONFIG.COGNITO_IDENTITY_POOL_ID_STR = "{identity_pool_id}";
'''
s3.put_object(
    Bucket=bucket,
    Key='scripts/config.js',
    Body=config_content.encode('utf-8'),
    CacheControl='max-age=0',
    ContentType='application/javascript'
)

# Read fresh auth.js and replace user pool id
with open('cognito_code/website/scripts/auth.js', 'r', encoding='utf-8') as f:
    auth_lines = f.readlines()

new_auth_lines = []
for line in auth_lines:
    if 'cognito-idp.us-east-1.amazonaws.com/' in line:
        new_auth_lines.append(f'        		   "cognito-idp.us-east-1.amazonaws.com/{user_pool_id}": token_str_or_null\n')
    else:
        new_auth_lines.append(line)

auth_body = ''.join(new_auth_lines)
s3.put_object(
    Bucket=bucket,
    Key='scripts/auth.js',
    Body=auth_body.encode('utf-8'),
    CacheControl='max-age=0',
    ContentType='application/javascript'
)

print('S3 updated with Pool 1 config and auth!')
