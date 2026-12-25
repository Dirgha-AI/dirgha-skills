---
name: saas-entra-id
description: Use when an agent needs to inspect or change Microsoft Entra ID - confirm the tenant and signed-in principal, read users, groups, apps, service principals, role assignments or sign-in logs, call Microsoft Graph, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Entra ID

Microsoft Entra ID (formerly Azure AD) is the identity plane for Microsoft cloud and many enterprise apps. Users, groups, applications, service principals, role assignments and sign-in logs are exposed through Microsoft Graph; the `az` CLI wraps common directory calls.

## When to use

- Confirm the tenant and signed-in principal before any directory call.
- Read users, groups, applications, service principals, directory roles and sign-in or audit logs.
- Create or update a user, group, app registration or role assignment after review.
- Not for: tenant-wide consent grants, conditional access changes or deleting users without a human owner.

## Preconditions

- Credentials come from `az login`, a managed identity or a service principal configured in the environment. Never print client secrets, certificate private keys, access tokens or `az account get-access-token` output.
- Confirm the tenant and principal first: `az account show`, `az ad signed-in-user show`.
- Least privilege: use a role scoped to the task; prefer read-only Graph scopes (`User.Read.All`, `Group.Read.All`, `Application.Read.All`, `AuditLog.Read.All`) for reads.
- CLI: Azure CLI (`az version`). API: Microsoft Graph (`https://graph.microsoft.com/v1.0/...`) through `az rest` or an SDK.

## Commands

### CLI

```bash
az account show --query '{tenantId:tenantId,user:user.name}' --output json
az ad signed-in-user show --query '{id:id,userPrincipalName:userPrincipalName}' --output json
az ad user list --query '[].{DisplayName:displayName,UPN:userPrincipalName,Id:id}' --output table
az ad group list --query '[].{DisplayName:displayName,Id:id}' --output table
az ad app list --query '[].{DisplayName:displayName,AppId:appId}' --output table
az ad sp list --query '[].{DisplayName:displayName,AppId:appId}' --output table
az role assignment list --all --query '[].{Principal:principalName,Role:roleDefinitionName,Scope:scope}' --output table
```

### API

```bash
# Microsoft Graph through az rest uses the signed-in credential.
az rest --method get --url "https://graph.microsoft.com/v1.0/users?%24top=10"
az rest --method get --url "https://graph.microsoft.com/v1.0/groups?%24top=10"
az rest --method get --url "https://graph.microsoft.com/v1.0/applications?%24top=10"
az rest --method get --url "https://graph.microsoft.com/v1.0/auditLogs/signIns?%24top=10"
az rest --method get --url "https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies"
# For raw HTTPS, acquire a token through the SDK or managed identity; never echo it.
```

## Safety rules

- Never print secrets: no client secrets, certificate private keys, access tokens, or `az account get-access-token` output.
- Least privilege: read-only first; grant exact Graph scopes or directory roles; avoid `Global Administrator` and `Privileged Role Administrator`.
- Read before write: list/get the user, group, app or policy, then update. Show the target and the change and get approval before create, update or delete.
- Destructive calls (delete a user, group, app or service principal, remove a role assignment) need explicit confirmation and a named target.
- Never disable MFA or conditional access, never grant tenant-wide admin consent, and never add a new credential to an app registration without a human owner.
- Treat sign-in log export and role changes as high-risk; keep audit evidence.

## Dirgha here

Dirgha gates each Entra ID call before it runs, records a signed receipt of the allowed or denied action, and scans directory configuration for over-privileged roles, stale app credentials and weak conditional access.
