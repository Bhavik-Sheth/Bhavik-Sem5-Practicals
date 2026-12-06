import boto3
import os

aws_access_key_id = "ASIAYMI6MAYQIB3YV57A"
aws_secret_access_key = "Kc7v/v04lPF+pSZGM2QV/cW2HDawuKFm2nUP6lWU"
aws_session_token = "IQoJb3JpZ2luX2VjECAaCXVzLXdlc3QtMiJGMEQCIEzVt3snYfCTZ0fgpqB1g12iviIZMWJhYUmn6mnQuiuBAiAcGn5dtwZ5JGHwQgXgJWeVh5CmcohBmZu8BztX0Z7MUyq9Agjp//////////8BEAEaDDU3NjEyNjE5MTEzNiIMzIZJdME30fc6zFmJKpECfzCbevo6sjER+8UYnyBgZZGU7JkLFSd/PeZRBSgqFyrBZW4d78xCece8bo2A8+WpJ1kkVgCqxYgtIFBvVOzQx/UtAmv2MPHGeJSwsDmsyNsb3r/gvAeVoSlMTVYkkfER0Tu8OYSLv2mYweF8MQJ17ihAhSWDVXaF29FS7VHcBLLe2gYcEo9ApRTVV7KJ2rYTjwLviGUvQL26jba5lHfcJJkDZUNiubrxCRVj204dv9r2gpySeAn7TrBDmGbfySvPJTl/OD7UvGUUEUJ5AXMSfu8N8WNT+jRstb45hp9YtcAqQC9WVzdRwSvd0TaV30IBzSiHlSqJ/zweWcye9OIhhgcmJIsm4/GgMWvLz+21wQTPMOCaydYGOp4BnHih3giBHPA3lh7ABT/Fj6hK2SxBG3DunC9jxlnjHYXPQT+yuY/ziFs/4kFeYQkafClxG/sy0pFOoLEWMMQFsFYdkWDXDjtMLNLdvw7sfsZBSlv9MJi5tU+6Q8RBIgYVHxGFqD/zAI9gLmIyEEclvcmDLHaHil2QlX1EFr77I8ySRxVw9WsXTCs29M/n0dbpH97K/m1Neu25Xx9Wyuk="
region = "us-east-1"

aws_dir = os.path.expanduser("~/.aws")
os.makedirs(aws_dir, exist_ok=True)

with open(os.path.join(aws_dir, "credentials"), "w") as f:
    f.write(f"[default]\naws_access_key_id={aws_access_key_id}\naws_secret_access_key={aws_secret_access_key}\naws_session_token={aws_session_token}\n")

with open(os.path.join(aws_dir, "config"), "w") as f:
    f.write(f"[default]\nregion={region}\noutput=json\n")

print("AWS config & credentials written successfully!")
session = boto3.Session(
    aws_access_key_id=aws_access_key_id,
    aws_secret_access_key=aws_secret_access_key,
    aws_session_token=aws_session_token,
    region_name=region
)
sts = session.client('sts')
print("Identity:", sts.get_caller_identity())
