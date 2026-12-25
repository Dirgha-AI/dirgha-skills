---
name: saas-cloudformation
description: Use when an agent needs to inspect or change AWS CloudFormation - confirm the account and region, read stacks, resources, events and drift, create a change set, execute an approved change set, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# AWS CloudFormation

AWS CloudFormation provisions AWS resources from templates and exposes stacks, resources, events, drift and change sets through the AWS CLI and the CloudFormation Query API. The change set is the review artifact: an agent creates it, reads it, and executes only the change set a human approved.

## When to use

- Confirm the account, role and region before any call.
- Read stacks, resources, outputs, exports, events and drift status.
- Validate a template and create a change set for review.
- Execute an approved change set, or roll back a failed stack after approval.
- Not for: deleting stacks, updating a stack directly without a change set, or changing stack policies without a human owner.

## Preconditions

- Credentials come from `AWS_PROFILE`, an assumed role or workload identity; never print `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` or template parameter values marked `NoEcho`.
- Confirm the caller and region first: `aws sts get-caller-identity` and `aws configure list`.
- Least privilege: use a role scoped to the stack and the actions needed; prefer read-only for investigation; never use administrator access for routine reads.
- CLI: AWS CLI v2 (`aws --version`), `cfn-lint` and `cfn-guard`. API: CloudFormation Query API (`https://cloudformation.<region>.amazonaws.com/`) signed with SigV4, or the SDK.

## Commands

### CLI

```bash
aws sts get-caller-identity
aws cloudformation list-stacks --region "$AWS_REGION" \
  --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --query 'StackSummaries[].{Name:StackName,Status:StackStatus}' --output table
aws cloudformation describe-stacks --stack-name <stack> --region "$AWS_REGION"
aws cloudformation describe-stack-resources --stack-name <stack> --region "$AWS_REGION"
aws cloudformation describe-stack-events --stack-name <stack> --region "$AWS_REGION" --max-items 20
aws cloudformation get-template --stack-name <stack> --region "$AWS_REGION"
aws cloudformation list-exports --region "$AWS_REGION"
aws cloudformation detect-stack-drift --stack-name <stack> --region "$AWS_REGION"
cfn-lint template.yaml
cfn-guard validate --data template.yaml --rules rules.guard
```

### API

```bash
# Validate and create a change set; read it before executing.
aws cloudformation validate-template --template-body file://template.yaml --region "$AWS_REGION"
aws cloudformation create-change-set --stack-name <stack> --change-set-name <change-set> \
  --template-body file://template.yaml --capabilities CAPABILITY_IAM --region "$AWS_REGION"
aws cloudformation describe-change-set --stack-name <stack> --change-set-name <change-set> --region "$AWS_REGION"
# Execute only the change set that was reviewed and approved.
aws cloudformation execute-change-set --stack-name <stack> --change-set-name <change-set> --region "$AWS_REGION"
# The Query API uses Action=... form posts signed with SigV4; use the CLI or SDK rather than hand-rolling signatures.
# Example: Action=DescribeStacks&StackName=<stack>&Version=2010-05-15
```

## Safety rules

- Never print secrets: no `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `NoEcho` parameter value or template secret in output or logs.
- Least privilege: use a role scoped to the stack and actions needed; prefer read-only for investigation; never use administrator access for routine work.
- Read before write: validate, create a change set, read the change set, then execute only after approval. Show the resource changes and get approval.
- Destructive calls (delete stack, rollback stack, cancel update, delete change set) need explicit confirmation and a named target.
- Never use `--capabilities CAPABILITY_NAMED_IAM` or wildcard IAM policies without review; never disable termination protection on production stacks.
- Pass `--region` explicitly so a command cannot hit the wrong region; prefer change sets over direct `update-stack`.

## Dirgha here

Dirgha gates CloudFormation change sets and stack actions before they run, records a signed receipt of the approved change set, and scans templates and stack policies for exposed secrets, wildcard IAM and public exposure.
