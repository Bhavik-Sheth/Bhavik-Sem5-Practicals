import boto3

ak = 'ASIA3LDOTFU73HD4SHHD'
sk = '+b4fkJwV6j6e6rMbGTWrK1OdLYbJbDoAoX+LB8nd'
st = 'IQoJb3JpZ2luX2VjENf//////////wEaCXVzLXdlc3QtMiJGMEQCIB3zJV2fprYmvXObi/5zKPxq7SqeYNuKOluKuSAy+/U7AiBiRNF3pQnWU59uaZttylKb3LdE/MAz2V5XvbWV7A1YvSq8Agig//////////8BEAAaDDc3OTc2ODUwNzcxMSIMkprYEoHo/b0Gd8MGKpACnFqo6DSYnA00rqkgknLEh6ggYx6QV96wjRyE79BvPxpmNmghmKxDRocqMJDPQ5rFHO4LwQXF0spg7cztycTi2g+MzIflf8Q4zaR6QSlUHSDcI+L1Uo+1UCSF2A0QJWmk15mGo+Cuy+h/PL2WQbFHO3oXeoz7i06/W8ZdKQ5+HpPkuD5zfsymri8iie1iHrfPTVBON3EVCovjRQiEpbRTg2ryST+E9F2WX0BQd/9RmRXazz/+MgwJQ0l+99myKlolamJAosO8L+6diNOvKAtB9TLiLmwlMgAMAVVSXD/rkXrh9zUxYwiJNw/hn8w8px8FvN1aHhBVxlpFDoKWuWBInKsfky55LoP11Fy29DiKjaAwoI251gY6ngFvw5t3vZ/H+lGruIso1EPULKjxruN9QdXFhKM871WlWNPBYlBizFc4l3fosQssQigeyumHtKu9k6AjnoWgynfEPI4Aszv/47WsLiF1Cpg/kiTi9hlcG6cCq9qgoPJF/nJ33JNs/jPB7YPUWBvIoW0vTW22Z03VAL5IioL4nzEhKsBR8aQmKNKLH4OyLizFHRVVrHALo2EbtSIXU9lbyw=='
bucket = 'c221278a5579573l17597495t1w779768507711-s3bucket-zyziwvgoifhp'
cf_domain = 'd14emqh3swzgn0.cloudfront.net'
pool_id = 'us-east-1_LxfUugFHI'
client_id = '3artvlf9slmqksf0fuq9nmc3uk'
domain_prefix = 'birdapp-310l9nmk'
identity_pool_id = 'us-east-1:6bea0bee-0217-4a26-8278-41dedcf0baf3'

s3 = boto3.client('s3', aws_access_key_id=ak, aws_secret_access_key=sk, aws_session_token=st, region_name='us-east-1')

config_content = f"""var CONFIG = {{}};
CONFIG.BASE_NODE_SERVER_STR = "https://{cf_domain}";
CONFIG.COGNITO_DOMAIN_STR = "{domain_prefix}";
CONFIG.COGNITO_USER_POOL_ID_STR = "{pool_id}";
CONFIG.COGNITO_USER_POOL_CLIENT_ID_STR = "{client_id}";
CONFIG.CLOUDFRONT_DISTRO_STR = "{cf_domain}";
CONFIG.COGNITO_IDENTITY_POOL_ID_STR = "{identity_pool_id}";
"""

s3.put_object(
    Bucket=bucket,
    Key='scripts/config.js',
    Body=config_content.encode('utf-8'),
    ContentType='application/javascript',
    CacheControl='max-age=0'
)
print('Uploaded scripts/config.js to S3')

auth_path = r'c:\College\Academics\Sem5\Bhavik-Sem5-Practicals\Cloud\CL_Automation\lab_code\website\scripts\auth.js'
with open(auth_path, 'r', encoding='utf-8') as f:
    auth_content = f.read()

auth_content_updated = auth_content.replace('<cognito-user-pool-id>', pool_id)

s3.put_object(
    Bucket=bucket,
    Key='scripts/auth.js',
    Body=auth_content_updated.encode('utf-8'),
    ContentType='application/javascript',
    CacheControl='max-age=0'
)
print('Uploaded scripts/auth.js to S3')
