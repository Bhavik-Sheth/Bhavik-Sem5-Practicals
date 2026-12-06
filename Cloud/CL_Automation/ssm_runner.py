import boto3
import time

ssm = boto3.client('ssm', region_name='us-east-1')

def run_command_ssm(instance_id, commands):
    resp = ssm.send_command(
        InstanceIds=[instance_id],
        DocumentName="AWS-RunShellScript",
        Parameters={'commands': commands}
    )
    cmd_id = resp['Command']['CommandId']
    print(f"Sent command {cmd_id}, waiting...")
    for _ in range(60):
        time.sleep(2)
        res = ssm.get_command_invocation(CommandId=cmd_id, InstanceId=instance_id)
        status = res['Status']
        if status in ['Success', 'Failed', 'Cancelled', 'TimedOut']:
            print(f"Status: {status}")
            print("Stdout:", res.get('StandardOutputContent'))
            print("Stderr:", res.get('StandardErrorContent'))
            return status, res.get('StandardOutputContent'), res.get('StandardErrorContent')
    print("Timed out waiting for command.")
    return None, None, None

if __name__ == '__main__':
    run_command_ssm('i-0c3480cb67f5b57b0', ['whoami', 'hostname', 'pwd'])
