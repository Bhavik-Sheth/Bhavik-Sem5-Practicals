import boto3
import random
import string
import time

session = boto3.Session(
    aws_access_key_id='ASIARX67UQBL773PBRKV',
    aws_secret_access_key='OIqAoplfn49D6r3zDgRwvtYURFRJ2KoPXDBZtM1g',
    aws_session_token='''IQoJb3JpZ2luX2VjEBcaCXVzLXdlc3QtMiJIMEYCIQC+fvspzemmSWwJAfOG2gwBaa+be7B7TRjTUL1V1JUqaAIhALgebLyNVQqM8TaNG3tLhIAQGsWi84zn4tdg9VuJIMHDKr0CCOD//////////wEQARoMMTIwMTkxMjIxODQ3IgwRN51RN2s/wF8KSRUqkQKNZjr81QRsgBH4DloX1sRtjIlOhGf4fJ2DukEvkOxBVBkeqj02VNdN/XOdgVLH7E9h3INUyxa/FYV0L7kqNivpGR7VNWlInbPmU3P0y8/2niySFBeootUvut5ZGG2zpuxwbyUPG5qx9tsw9KqJDKlcsF+HEXl5ds2qRDusC+Ca05s4/uZVGZyRpsiuUeGXQtZqF2QojQEHMALjXsea9Gm/XLJlx8S2yRJqe6p7D+t+N+9Gmrt3pyc0Oqk6S/wtTKJAbnNF1L09h/3WRIHWsB3/9NzKRt/9Mdh8z8LUEg7CpL95ugCPuIigVSagsB+7Tt4zwaTsAlwEIBPDi7I11JBwAh8nvzckSDFu+o6/+JfkLykwvp7H1gY6nAGC123p9Ef/q8y/Edrb7jsF90o2nPVjc64NRkWyEpENTiUYIpctPMwOtmsmFvbC1VeKDssxRK9TEl32Pg9EaNv3nJrfaNjxYXXbNEqFE/Q73i/mWQ3n7oRl4TgOfo73Y+UAtLB61jZfJYn69gBLJMmPfqPkIl6MrCdfekFQ7RyrcyCUd4ihHEtf2aTESms/lGGnwoRAQZkyin7t6iw=''',
    region_name='us-east-1'
)

idp = session.client('cognito-idp')
cognito_identity = session.client('cognito-identity')
s3 = session.client('s3')

cloudfront_domain = 'd2qh8fn0syinc.cloudfront.net'
cloudfront_prefix = 'd2qh8fn0syinc'
website_bucket = 'c221278a5579573l17658196t1w120191221847-s3bucket-vowwpe8b3xtc'
identity_pool_id = 'us-east-1:47ee14d3-80d6-4e09-885b-128329a58d21'

# 1. Create User Pool
print("Creating user pool bird_app...")
pool_resp = idp.create_user_pool(
    PoolName='bird_app',
    AutoVerifiedAttributes=['email'],
    UsernameAttributes=[], # Username based
    Schema=[
        {
            'Name': 'email',
            'AttributeDataType': 'String',
            'Required': True,
            'Mutable': True
        }
    ]
)
user_pool_id = pool_resp['UserPool']['Id']
print(f"Created User Pool: {user_pool_id}")

# 2. Create Domain Prefix
rand_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
domain_prefix = f"bird-app-{rand_suffix}"
print(f"Setting domain prefix: {domain_prefix}...")
idp.create_user_pool_domain(
    Domain=domain_prefix,
    UserPoolId=user_pool_id
)
print("Domain prefix created successfully.")

# 3. Create App Client
callback_url = f"https://{cloudfront_domain}/callback.html"
print(f"Creating app client bird_app_client with callback {callback_url}...")
client_resp = idp.create_user_pool_client(
    UserPoolId=user_pool_id,
    ClientName='bird_app_client',
    GenerateSecret=False,
    ExplicitAuthFlows=['ALLOW_USER_PASSWORD_AUTH'],
    SupportedIdentityProviders=['COGNITO'],
    CallbackURLs=[callback_url],
    AllowedOAuthFlows=['code', 'implicit'],
    AllowedOAuthScopes=['openid', 'email'],
    AllowedOAuthFlowsUserPoolClient=True
)
app_client_id = client_resp['UserPoolClient']['ClientId']
print(f"Created App Client: {app_client_id}")

# 4. Create Group Administrators
print("Creating Administrators group...")
idp.create_group(
    GroupName='Administrators',
    UserPoolId=user_pool_id,
    Description='Administrators group for bird app'
)

# 5. Create users: testuser and admin
print("Creating testuser and admin...")
# testuser
idp.admin_create_user(
    UserPoolId=user_pool_id,
    Username='testuser',
    UserAttributes=[
        {'Name': 'email', 'Value': 'testuser@example.com'},
        {'Name': 'email_verified', 'Value': 'true'}
    ],
    MessageAction='SUPPRESS'
)
idp.admin_set_user_password(
    UserPoolId=user_pool_id,
    Username='testuser',
    Password='Lab-password1$',
    Permanent=True
)

# admin
idp.admin_create_user(
    UserPoolId=user_pool_id,
    Username='admin',
    UserAttributes=[
        {'Name': 'email', 'Value': 'admin@example.com'},
        {'Name': 'email_verified', 'Value': 'true'}
    ],
    MessageAction='SUPPRESS'
)
idp.admin_set_user_password(
    UserPoolId=user_pool_id,
    Username='admin',
    Password='Admin123$',
    Permanent=True
)

# Add admin to Administrators group
idp.admin_add_user_to_group(
    UserPoolId=user_pool_id,
    Username='admin',
    GroupName='Administrators'
)
print("Users and groups created and configured.")

# 6. Configure Identity Pool with Cognito User Pool Provider
print("Linking User Pool to Identity Pool bird_app_id_pool...")
id_pool = cognito_identity.describe_identity_pool(IdentityPoolId=identity_pool_id)
cognito_provider = f"cognito-idp.us-east-1.amazonaws.com/{user_pool_id}"
providers = id_pool.get('CognitoIdentityProviders', [])
providers.append({
    'ProviderName': cognito_provider,
    'ClientId': app_client_id,
    'ServerSideTokenCheck': False
})

cognito_identity.update_identity_pool(
    IdentityPoolId=identity_pool_id,
    IdentityPoolName=id_pool['IdentityPoolName'],
    AllowUnauthenticatedIdentities=id_pool['AllowUnauthenticatedIdentities'],
    SupportedLoginProviders=id_pool.get('SupportedLoginProviders', {}),
    DeveloperProviderName=id_pool.get('DeveloperProviderName', ''),
    OpenIdConnectProviderARNs=id_pool.get('OpenIdConnectProviderARNs', []),
    CognitoIdentityProviders=providers,
    SamlProviderARNs=id_pool.get('SamlProviderARNs', [])
)
print("Identity Pool updated.")

print("\n--- Summary of Created Resources ---")
print(f"S3 Bucket: {website_bucket}")
print(f"CloudFront Domain: {cloudfront_domain}")
print(f"User Pool ID: {user_pool_id}")
print(f"App Client ID: {app_client_id}")
print(f"Domain Prefix: {domain_prefix}")
print(f"Identity Pool ID: {identity_pool_id}")
