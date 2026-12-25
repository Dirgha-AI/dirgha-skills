---
name: saas-terraform
description: Use when an agent needs to inspect or change infrastructure with Terraform - init and validate a configuration, produce and read a plan, apply an approved plan, inspect state, call the HCP Terraform API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Terraform

Terraform plans and applies infrastructure changes through providers and a state backend. The plan is the review artifact: an agent reads the plan, shows the change set, and applies only the exact plan a human approved.

## When to use

- Validate a configuration and produce a plan for review.
- Read state, outputs, providers and workspaces.
- Apply an approved saved plan, or inspect a run in HCP Terraform / Terraform Enterprise.
- Not for: `terraform destroy`, state surgery, or provider credential changes without a human owner.

## Preconditions

- Credentials come from the provider environment (for example `AWS_PROFILE`, `GOOGLE_APPLICATION_CREDENTIALS`, `ARM_*`) or a remote backend. Never print provider secrets, backend credentials or state files.
- Confirm the working directory, workspace and backend first: `terraform version`, `terraform workspace show`, `terraform init -input=false`.
- Least privilege: use a provider role scoped to the resources in the configuration; never use an administrator role to make a plan pass.
- CLI: `terraform version`. API: HCP Terraform / Terraform Enterprise API, or the provider APIs the configuration manages.

## Commands

### CLI

```bash
terraform version
terraform init -input=false
terraform validate
terraform fmt -check -recursive
terraform plan -input=false -out=tfplan
terraform show -json tfplan | jq '.resource_changes[] | {address, actions: .change.actions}'
terraform state list
terraform state show "<resource-address>"
terraform output
terraform providers
terraform workspace list
```

### API

```bash
# HCP Terraform / Terraform Enterprise API; use a team token in the environment.
curl -s -H "Authorization: Bearer $TFC_TOKEN" \
  "https://app.terraform.io/api/v2/organizations/<org>/workspaces"
curl -s -H "Authorization: Bearer $TFC_TOKEN" \
  -H "Content-Type: application/vnd.api+json" \
  -X POST "https://app.terraform.io/api/v2/runs" \
  -d '{"data":{"type":"runs","attributes":{"message":"<reason>"},"relationships":{"workspace":{"data":{"type":"workspaces","id":"<workspace-id>"}}}}}'
# Apply only the saved plan that was reviewed and approved.
terraform apply -input=false tfplan
```

## Safety rules

- Never print secrets: no `terraform output -json` or `-raw` on sensitive outputs (both print values unredacted), no `terraform show` of sensitive outputs, no state files or `*.tfvars` with credentials in git.
- Least privilege: scope provider credentials to the configuration; use remote state with encryption and locking; never share state between unrelated environments.
- Read before write: init, validate, plan, read the plan, then apply the exact saved plan. Show the resource changes and get approval before apply.
- Never run `terraform destroy` or `terraform state rm` without explicit confirmation and a named target; never use `-auto-approve` on production.
- Never edit state by hand; never commit state or plan files that contain secrets; pin provider and module versions.
- Treat a plan that changes IAM, networking or data stores as high-risk and require a human review.

## Dirgha here

Dirgha gates Terraform plan and apply before they run, records a signed receipt of the approved change set, and scans configuration and state for exposed secrets and public exposure.
