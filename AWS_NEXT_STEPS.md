# Pixora AWS integration — next implementation stage

Region: `ap-southeast-2`

## What this package contains

- Existing Stage 1 DynamoDB connection helper and read-only table checker.
- EC2 trust policy for an instance role (`iam/ec2-trust-policy.json`).
- Least-privilege policy template for the eight existing Pixora tables, a
  dedicated SNS topic, and `/pixora/*` CloudWatch log groups
  (`iam/pixora-ec2-policy-template.json`).
- Optional SNS publisher (`aws_sns.py`) for non-personal booking event alerts.

## Before attaching the IAM policy

1. In AWS IAM, create an EC2 role trusted by `ec2.amazonaws.com` using
   `iam/ec2-trust-policy.json`.
2. Replace `ACCOUNT_ID` in `iam/pixora-ec2-policy-template.json` with your
   12-digit AWS account ID. Do not change the region or table names unless
   your AWS resources use different names.
3. Create a customer-managed policy from that template and attach it to the
   EC2 role. Attach the role to the EC2 instance through an instance profile.
4. Do not create access keys for the EC2 application. Boto3 will obtain
   temporary credentials from the attached instance role.

## SNS privacy note

A standard SNS topic broadcasts each message to every subscriber. Therefore,
`aws_sns.py` intentionally publishes only a minimal event type, booking
reference, and status. Never put customer names, email addresses, phone
numbers, event addresses, or private booking notes in this shared topic.
Customer-specific email delivery should use a recipient-targeted design (for
example, Amazon SES) or a carefully isolated per-recipient channel. SMS should
only be enabled after consent and account-level SMS settings are configured.

## Current application migration status

The supplied `app.py` still uses SQLite for live application routes. The
DynamoDB helper currently checks the eight tables but does not migrate the
application's CRUD operations. Keep the SQLite database and backups intact.
Do not describe the application as DynamoDB-integrated or deploy it as a
DynamoDB-only application until the route-by-route repository migration,
key-schema validation, and regression tests are completed.

## Local AWS connection check

From the `Pixora` directory, install dependencies and configure an AWS CLI
profile on your own computer. Then run:

```powershell
python -m pip install -r requirements.txt
aws configure --profile pixora
$env:AWS_PROFILE="pixora"
$env:AWS_REGION="ap-southeast-2"
python check_dynamodb.py
```

Never paste AWS access keys, secret keys, session tokens, or `.env` contents
into chat or commit them to Git.
