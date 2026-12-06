import boto3
import time

lambda_client = boto3.client('lambda', region_name='us-east-1')

func_name = 'salesAnalysisReportDataExtractor'
role_arn = 'arn:aws:iam::576126191136:role/salesAnalysisReportDERole'
subnet_ids = ['subnet-0cd6918e307e92c65', 'subnet-02d0ddf8289f583ba'] # Private subnet 1, Private subnet 2
security_group_ids = ['sg-07f14cb5d03c45b78'] # LambdaSG

with open('salesAnalysisReportDataExtractor.zip', 'rb') as f:
    zip_bytes = f.read()

try:
    print(f"Checking if {func_name} exists...")
    lambda_client.get_function(FunctionName=func_name)
    print(f"Function {func_name} already exists. Updating code and configuration...")
    lambda_client.update_function_code(
        FunctionName=func_name,
        ZipFile=zip_bytes
    )
    time.sleep(5)
    lambda_client.update_function_configuration(
        FunctionName=func_name,
        Role=role_arn,
        Handler='salesAnalysisReportDataExtractor.lambda_handler',
        Description='Lambda function to extract data from database',
        Timeout=30,
        MemorySize=128,
        VpcConfig={
            'SubnetIds': subnet_ids,
            'SecurityGroupIds': security_group_ids
        }
    )
    print(f"Updated {func_name} successfully.")
except lambda_client.exceptions.ResourceNotFoundException:
    print(f"Creating function {func_name}...")
    resp = lambda_client.create_function(
        FunctionName=func_name,
        Runtime='python3.11',
        Role=role_arn,
        Handler='salesAnalysisReportDataExtractor.lambda_handler',
        Code={'ZipFile': zip_bytes},
        Description='Lambda function to extract data from database',
        Timeout=30,
        MemorySize=128,
        VpcConfig={
            'SubnetIds': subnet_ids,
            'SecurityGroupIds': security_group_ids
        }
    )
    print(f"Created {func_name}: {resp['FunctionArn']}")

# Wait until function is active
print("Waiting for function to become Active...")
for _ in range(60):
    func_info = lambda_client.get_function(FunctionName=func_name)
    state = func_info['Configuration'].get('State')
    status = func_info['Configuration'].get('LastUpdateStatus')
    print(f"Current state: {state}, update status: {status}")
    if state == 'Active' and status in ['Successful', None]:
        print("Function is Active and ready!")
        break
    time.sleep(5)
