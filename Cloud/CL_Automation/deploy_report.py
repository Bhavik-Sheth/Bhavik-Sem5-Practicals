import boto3
import time

lambda_client = boto3.client('lambda', region_name='us-east-1')

func_name = 'salesAnalysisReport'
role_arn = 'arn:aws:iam::576126191136:role/salesAnalysisReportRole'
with open('topic_arn.txt') as f:
    topic_arn = f.read().strip()

with open('salesAnalysisReport.zip', 'rb') as f:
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
        Handler='salesAnalysisReport.lambda_handler',
        Description='Lambda function to generate and send the daily sales report',
        Timeout=30,
        MemorySize=128,
        Environment={
            'Variables': {
                'topicARN': topic_arn
            }
        }
    )
    print(f"Updated {func_name} successfully.")
except lambda_client.exceptions.ResourceNotFoundException:
    print(f"Creating function {func_name}...")
    resp = lambda_client.create_function(
        FunctionName=func_name,
        Runtime='python3.11',
        Role=role_arn,
        Handler='salesAnalysisReport.lambda_handler',
        Code={'ZipFile': zip_bytes},
        Description='Lambda function to generate and send the daily sales report',
        Timeout=30,
        MemorySize=128,
        Environment={
            'Variables': {
                'topicARN': topic_arn
            }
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
    time.sleep(2)
