import boto3
from botocore.exceptions import ClientError
from getpass import getpass

iam = boto3.client('iam')

def create_group_if_not_exists(group_name):
    try:
        iam.get_group(GroupName=group_name)
        print(f"[INFO] Group '{group_name}' already exists.")
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            iam.create_group(GroupName=group_name)
            print(f"[OK] Group '{group_name}' created successfully.")
        else:
            raise e

def attach_policies_to_group(group_name, policy_names):
    for policy_name in policy_names:
        policy_arn = f"arn:aws:iam::aws:policy/{policy_name}"
        try:
            iam.attach_group_policy(GroupName=group_name, PolicyArn=policy_arn)
            print(f"[OK] Attached policy '{policy_name}' to group '{group_name}'.")
        except Exception as e:
            print(f"[ERROR] Couldn't attach policy '{policy_name}': {e}")

def create_iam_user(username, enable_console_login, password, group_name):
    try:
        iam.create_user(UserName=username)
        print(f"[OK] User '{username}' created successfully.")
    except ClientError as e:
        if e.response['Error']['Code'] != 'EntityAlreadyExists':
            raise e
        print(f"[INFO] User '{username}' already exists. Continuing...")

    # Console login optional
    if enable_console_login.lower() == "yes":
        try:
            iam.create_login_profile(
                UserName=username,
                Password=password,
                PasswordResetRequired=True
            )
            print(f"[OK] Console login enabled for '{username}'.")
        except ClientError as e:
            if e.response['Error']['Code'] != 'EntityAlreadyExists':
                raise e
            print("[INFO] Console login already exists. Continuing...")
    else:
        print("[INFO] Console login disabled. (CLI/Programmatic access only)")

    # Add to group
    iam.add_user_to_group(GroupName=group_name, UserName=username)
    print(f"[OK] Added '{username}' to group '{group_name}'.")

    # Create access key (always created)
    response = iam.create_access_key(UserName=username)
    key = response['AccessKey']
    print("\n[OK] Access Key Created (Copy and Store Securely):")
    print(f"Access Key ID: {key['AccessKeyId']}")
    print(f"Secret Access Key: {key['SecretAccessKey']}")

# ---------------------------
# Input Section
# ---------------------------

username = input("Enter new IAM username: ")

enable_console_login = input("Enable console login? (yes/no): ").strip().lower()
password = None
if enable_console_login == "yes":
    password = getpass("Enter temporary password (must follow AWS password policy): ")

group_name = input("Enter group name to assign user to: ")

policy_input = input("Enter AWS policy names (comma separated): ")
policy_names = [p.strip() for p in policy_input.split(",")]

create_group_if_not_exists(group_name)
attach_policies_to_group(group_name, policy_names)
create_iam_user(username, enable_console_login, password, group_name)
