import boto3

session = boto3.Session(
    aws_access_key_id='ASIARX67UQBL773PBRKV',
    aws_secret_access_key='OIqAoplfn49D6r3zDgRwvtYURFRJ2KoPXDBZtM1g',
    aws_session_token='''IQoJb3JpZ2luX2VjEBcaCXVzLXdlc3QtMiJIMEYCIQC+fvspzemmSWwJAfOG2gwBaa+be7B7TRjTUL1V1JUqaAIhALgebLyNVQqM8TaNG3tLhIAQGsWi84zn4tdg9VuJIMHDKr0CCOD//////////wEQARoMMTIwMTkxMjIxODQ3IgwRN51RN2s/wF8KSRUqkQKNZjr81QRsgBH4DloX1sRtjIlOhGf4fJ2DukEvkOxBVBkeqj02VNdN/XOdgVLH7E9h3INUyxa/FYV0L7kqNivpGR7VNWlInbPmU3P0y8/2niySFBeootUvut5ZGG2zpuxwbyUPG5qx9tsw9KqJDKlcsF+HEXl5ds2qRDusC+Ca05s4/uZVGZyRpsiuUeGXQtZqF2QojQEHMALjXsea9Gm/XLJlx8S2yRJqe6p7D+t+N+9Gmrt3pyc0Oqk6S/wtTKJAbnNF1L09h/3WRIHWsB3/9NzKRt/9Mdh8z8LUEg7CpL95ugCPuIigVSagsB+7Tt4zwaTsAlwEIBPDi7I11JBwAh8nvzckSDFu+o6/+JfkLykwvp7H1gY6nAGC123p9Ef/q8y/Edrb7jsF90o2nPVjc64NRkWyEpENTiUYIpctPMwOtmsmFvbC1VeKDssxRK9TEl32Pg9EaNv3nJrfaNjxYXXbNEqFE/Q73i/mWQ3n7oRl4TgOfo73Y+UAtLB61jZfJYn69gBLJMmPfqPkIl6MrCdfekFQ7RyrcyCUd4ihHEtf2aTESms/lGGnwoRAQZkyin7t6iw=''',
    region_name='us-east-1'
)

idp = session.client('cognito-idp')
cognito_identity = session.client('cognito-identity')

user_pool_id = 'us-east-1_UsD7keWSr'
app_client_id = '7cr574a2lkleo8ip5nkd9acmqi'
domain_prefix = 'bird-app-r26liik5'
identity_pool_id = 'us-east-1:47ee14d3-80d6-4e09-885b-128329a58d21'

# Delete testuser if created, to recreate with temporary password
for u in ['testuser', 'admin']:
    try:
        idp.admin_delete_user(UserPoolId=user_pool_id, Username=u)
        print(f"Deleted {u}")
    except Exception as e:
        print(f"Delete {u} note:", e)

# Create testuser with TemporaryPassword
temp_pass_test = 'TempPass123$'
print("Creating testuser...")
idp.admin_create_user(
    UserPoolId=user_pool_id,
    Username='testuser',
    TemporaryPassword=temp_pass_test,
    UserAttributes=[
        {'Name': 'email', 'Value': 'testuser@example.com'},
        {'Name': 'email_verified', 'Value': 'true'}
    ],
    MessageAction='SUPPRESS'
)

# Authenticate and respond to NEW_PASSWORD_REQUIRED
print("Setting permanent password for testuser...")
auth_resp = idp.initiate_auth(
    ClientId=app_client_id,
    AuthFlow='USER_PASSWORD_AUTH',
    AuthParameters={
        'USERNAME': 'testuser',
        'PASSWORD': temp_pass_test
    }
)
print("Auth challenge:", auth_resp.get('ChallengeName'))
if auth_resp.get('ChallengeName') == 'NEW_PASSWORD_REQUIRED':
    chal_resp = idp.respond_to_auth_challenge(
        ClientId=app_client_id,
        ChallengeName='NEW_PASSWORD_REQUIRED',
        Session=auth_resp['Session'],
        ChallengeResponses={
            'USERNAME': 'testuser',
            'NEW_PASSWORD': 'Lab-password1$'
        }
    )
    print("testuser password confirmed successfully!")

# Create admin with TemporaryPassword
temp_pass_admin = 'TempPass123$'
print("Creating admin...")
idp.admin_create_user(
    UserPoolId=user_pool_id,
    Username='admin',
    TemporaryPassword=temp_pass_admin,
    UserAttributes=[
        {'Name': 'email', 'Value': 'admin@example.com'},
        {'Name': 'email_verified', 'Value': 'true'}
    ],
    MessageAction='SUPPRESS'
)

# Authenticate and respond to NEW_PASSWORD_REQUIRED
print("Setting permanent password for admin...")
auth_resp = idp.initiate_auth(
    ClientId=app_client_id,
    AuthFlow='USER_PASSWORD_AUTH',
    AuthParameters={
        'USERNAME': 'admin',
        'PASSWORD': temp_pass_admin
    }
)
print("Auth challenge:", auth_resp.get('ChallengeName'))
if auth_resp.get('ChallengeName') == 'NEW_PASSWORD_REQUIRED':
    chal_resp = idp.respond_to_auth_challenge(
        ClientId=app_client_id,
        ChallengeName='NEW_PASSWORD_REQUIRED',
        Session=auth_resp['Session'],
        ChallengeResponses={
            'USERNAME': 'admin',
            'NEW_PASSWORD': 'Admin123$'
        }
    )
    print("admin password confirmed successfully!")

# Add admin to Administrators group
idp.admin_add_user_to_group(
    UserPoolId=user_pool_id,
    Username='admin',
    GroupName='Administrators'
)
print("admin added to Administrators group successfully!")

# Configure Identity Pool with Cognito User Pool Provider
print("Linking User Pool to Identity Pool bird_app_id_pool...")
id_pool = cognito_identity.describe_identity_pool(IdentityPoolId=identity_pool_id)
cognito_provider = f"cognito-idp.us-east-1.amazonaws.com/{user_pool_id}"
providers = id_pool.get('CognitoIdentityProviders', [])
# Avoid duplicate
if not any(p.get('ProviderName') == cognito_provider for p in providers):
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
print("Identity Pool linked successfully!")
