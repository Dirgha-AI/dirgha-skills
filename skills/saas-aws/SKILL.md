---
name: saas-aws
description: Use when an agent needs to inspect or change AWS - confirm the caller and region, read IAM, EC2, S3, CloudWatch or CloudTrail state, run AWS CLI or SigV4 API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# AWS

AWS is the cloud control plane an enterprise agent most often holds credentials for: identity (IAM, STS), compute (EC2, ECS, EKS, Lambda), storage (S3), logging (CloudWatch, CloudTrail) and infrastructure (CloudFormation). The CLI is a SigV4 signer over the same public APIs an SDK calls.

## When to use

- Identify which account, role and region a command will hit before changing anything.
- Read inventory or logs: instances, buckets, roles, trails, metrics, events.
- Apply a scoped change through CloudFormation or a single API call after review.
- Not for: console-only workflows, root-account actions, or anything needing a human to approve an IAM policy change.

## Preconditions

- Credentials come from the environment: `AWS_PROFILE`, an assumed role (`AWS_ROLE_ARN`), or workload identity. Never ask for or print `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` or account passwords.
- Confirm the caller and region first: `aws sts get-caller-identity` and `aws configure list`.
- Least privilege: use a role scoped to the task; do not assume administrator access to make a call succeed.
- CLI: AWS CLI v2 (`aws --version`). API: AWS SDK or SigV4-signed HTTPS; the CLI is the safe signer for one-off calls.

## Commands

### CLI

```bash
aws sts get-caller-identity
aws configure list
aws ec2 describe-instances --region "$AWS_REGION" \
  --query 'Reservations[].Instances[].{Id:InstanceId,State:State.Name,Type:InstanceType}' --output table
aws s3 ls "s3://<bucket>/" --region "$AWS_REGION"
aws iam list-roles --query 'Roles[].{Name:RoleName,Arn:Arn}' --output table
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=RunInstances --max-results 10
aws cloudformation describe-stacks --region "$AWS_REGION" --query 'Stacks[].{Name:StackName,Status:StackStatus}' --output table
aws logs filter-log-events --log-group-name "<log-group>" --region "$AWS_REGION" --limit 20
```

### API

```bash
# The CLI signs every call with SigV4; use --output json for machine-readable results.
aws iam list-attached-role-policies --role-name "<role>" --output json
aws s3api get-bucket-policy --bucket "<bucket>" --output json
aws ec2 describe-security-groups --query 'SecurityGroups[].{Name:GroupName,Ingress:IpPermissions}' --output json
# Raw HTTPS calls need SigV4; use the SDK or CLI rather than hand-rolling signatures.
```

## Safety rules

- Never print secrets: no `env`, `printenv`, `aws configure get`, or reading `~/.aws/credentials`; redact tokens from output and logs.
- Least privilege: read-only first; scope IAM policies to exact actions and resource ARNs; never attach `*` actions or `iam:*`.
- Read before write: describe/list/get, then plan, then apply. Show the change set and get approval before create, update or delete.
- Destructive calls (`terminate-instances`, `delete-*`, `put-bucket-policy`) need explicit confirmation and a named target.
- Never use root credentials, never disable CloudTrail or logging, and never open a security group to `0.0.0.0/0`.
- Prefer `--dry-run` where supported; pass `--region` explicitly so a command cannot hit the wrong region.

## Dirgha here

Dirgha gates each AWS call before it runs, records a signed receipt of the allowed or denied action, and scans the target for exposed credentials and risky IAM or network configuration.
