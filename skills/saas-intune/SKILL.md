---
name: saas-intune
description: Use when an agent needs to inspect or operate Microsoft Intune - confirm the tenant and app permissions, read managed devices, compliance and configuration policies, call Microsoft Graph, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Intune

Microsoft Intune manages device enrollment, compliance, configuration profiles, apps and remote actions through Microsoft Graph (`/deviceManagement/...`). The `az` CLI can call Graph with `az rest`; the Microsoft Graph PowerShell SDK and `mgc` CLI cover the same endpoints.

## When to use

- Confirm the tenant, signed-in principal and Graph permissions before any call.
- Read managed devices, compliance policies, configuration profiles, app installs and enrollment configurations.
- Read device compliance status, hardware inventory and detected apps.
- Retire, wipe or run a remote action on a device, or assign a policy, after review and explicit approval.
- Not for: wiping or retiring devices, deleting policies, changing conditional access or role assignments without a human owner.

## Preconditions

- Credentials come from `az login` (device or service principal), the Microsoft Graph PowerShell SDK (`Connect-MgGraph`) or a Graph app registration with application permissions. Never print the access token, client secret or device user personal data.
- Confirm the tenant and principal first: `az account show` and `GET https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?$top=1`.
- Least privilege: use a Graph app with the exact application permissions the task needs (for example `DeviceManagementManagedDevices.Read.All` for reads); prefer read-only for investigation; never use a Global Administrator for routine reads.
- CLI: Azure CLI (`az --version`) with `az rest`, or Microsoft Graph PowerShell SDK. API: Microsoft Graph v1.0 (`https://graph.microsoft.com/v1.0/deviceManagement/...`).

## Commands

### CLI

```bash
az --version
az account show
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?\$top=10"
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/deviceCompliancePolicies"
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/deviceConfigurations"
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/configurationPolicies"
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices/<device-id>"
az rest --method GET --url "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices/<device-id>/deviceCompliancePolicyStates"
```

### API

```bash
# Use a scoped Graph token; never echo it.
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" \
  "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?\$top=10"
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" \
  "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices/<device-id>"
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" \
  "https://graph.microsoft.com/v1.0/deviceManagement/deviceCompliancePolicies"
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" \
  "https://graph.microsoft.com/v1.0/deviceManagement/deviceConfigurations"
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" \
  "https://graph.microsoft.com/v1.0/deviceManagement/configurationPolicies"
# Writes: read the device or policy first; show the action and get approval.
curl -s -H "Authorization: Bearer $GRAPH_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices/<device-id>/retire"
```

## Safety rules

- Never print secrets: no access token, client secret, device serial number or user personal data in output or logs.
- Least privilege: use a Graph app with the exact application permissions the task needs; prefer read-only for investigation; never use a Global Administrator for routine reads.
- Read before write: read the device, compliance state and policy, then act. Show the device name, user, action and reason and get approval before any remote action or policy change.
- Destructive calls (wipe, retire, delete a device, delete a policy, reset a passcode) erase or lock a person's device; they need explicit confirmation and a named target.
- Bound every list with `$top` and `$select`; never export the full device inventory or user data into a conversation or an unapproved file.
- Treat device inventory, user and location data as personal data; mask or exclude it in output and never change conditional access or role assignments without a human owner.

## Dirgha here

Dirgha gates each Intune call before it runs, records a signed receipt of the allowed or denied action, and scans Graph permissions and device actions for over-broad access, unapproved wipes and policies without an owner.
