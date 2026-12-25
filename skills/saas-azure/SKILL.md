---
name: saas-azure
description: Use when an agent needs to inspect or change Microsoft Azure - confirm the subscription and tenant, read resource groups, VMs, AKS, storage, role assignments or activity logs, run az CLI or ARM REST calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Azure

Azure exposes subscriptions, resource groups, compute, storage, AKS, role assignments and activity logs through the `az` CLI and Azure Resource Manager (ARM) REST APIs. Microsoft Entra ID (formerly Azure AD) is the identity plane; Microsoft Graph is its API.

## When to use

- Confirm which subscription, tenant and signed-in principal a command will hit.
- Read inventory or logs: resource groups, VMs, AKS clusters, storage accounts, role assignments, activity log.
- Apply a scoped change after review, or read a resource through ARM or Microsoft Graph.
- Not for: billing changes, tenant-wide policy edits, or consent grants without a human owner.

## Preconditions

- Credentials come from `az login`, a managed identity, or a service principal configured in the environment. Never print or paste client secrets, certificates, access tokens or `az account get-access-token` output.
- Confirm identity and subscription first: `az account show`, `az account list --output table`.
- Least privilege: use a role scoped to the task; do not assign `Owner` or `User Access Administrator` at subscription scope to make a call succeed.
- CLI: Azure CLI (`az version`). API: ARM REST (`https://management.azure.com`) or Microsoft Graph (`https://graph.microsoft.com`), called through `az rest` or an SDK.

## Commands

### CLI

```bash
az account show --query '{name:name,id:id,tenantId:tenantId,user:user.name}' --output json
az account list --output table
az group list --query '[].{Name:name,Location:location}' --output table
az vm list -d --query '[].{Name:name,ResourceGroup:resourceGroup,PowerState:powerState}' --output table
az aks list --query '[].{Name:name,ResourceGroup:resourceGroup,Version:kubernetesVersion}' --output table
az storage account list --query '[].{Name:name,ResourceGroup:resourceGroup,AllowBlobPublicAccess:allowBlobPublicAccess}' --output table
az role assignment list --all --query '[].{Principal:principalName,Role:roleDefinitionName,Scope:scope}' --output table
az monitor activity-log list --max-events 20 --output table
```

### API

```bash
# ARM and Microsoft Graph calls through az rest use the signed-in credential.
az rest --method get \
  --url "https://management.azure.com/subscriptions/<subscription-id>/resourcegroups?api-version=2021-04-01"
az rest --method get \
  --url "https://graph.microsoft.com/v1.0/users?%24top=10"
# For raw HTTPS, acquire a token through the SDK or managed identity; never echo it.
```

## Safety rules

- Never print secrets: no client secrets, certificate private keys, `az account get-access-token` output, or Key Vault secret values (`az keyvault secret show` is off-limits; list names only).
- Least privilege: read-only first; assign exact roles at the narrowest scope; avoid `Owner` and `User Access Administrator`.
- Read before write: list/show/get, then a what-if or plan, then apply. Show the change and get approval before create, update or delete.
- Destructive calls (`az group delete`, `az vm delete`, `az storage account delete`) need explicit confirmation and a named target.
- Never disable activity logging, never open a storage account or network security group to the public internet, and never change conditional access or consent grants without a human owner.
- Pass `--subscription` explicitly; never rely on an inherited default.

## Dirgha here

Dirgha gates each Azure call before it runs, records a signed receipt of the allowed or denied action, and scans the target for exposed credentials and risky role, storage or network configuration.
