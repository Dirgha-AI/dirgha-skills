---
name: saas-microsoft-sentinel
description: Use when an agent needs to inspect or operate Microsoft Sentinel - confirm the workspace and tenant, read incidents, alert rules, data connectors or watchlists, run az sentinel or REST calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Sentinel

Microsoft Sentinel is a cloud-native SIEM on a Log Analytics workspace. Incidents, alert rules, data connectors, watchlists and bookmarks are exposed through the `az sentinel` CLI extension and the Azure Resource Manager REST API; log queries run through the Log Analytics query API. An agent confirms the tenant, subscription, resource group and workspace before any call.

## When to use

- Confirm the tenant, subscription, resource group and workspace before any call.
- Read incidents, alerts, alert rules, data connectors, watchlists and bookmarks.
- Run a bounded KQL query against the workspace for an investigation.
- Update an incident's status, severity or owner after review and approval.
- Not for: deleting workspaces or data connectors, changing retention, or editing RBAC or analytics rules without a human owner.

## Preconditions

- Credentials come from `az login` or a service principal in the environment (`AZURE_*`); never print the client secret, access token or query results containing personal data.
- Confirm the workspace and identity first: `az account show`, `az sentinel incident list --resource-group <rg> --workspace-name <workspace> --top 5`.
- Least privilege: use a role scoped to the workspace and the actions needed (Microsoft Sentinel Reader for reads); prefer read-only for investigation.
- CLI: `az` with the `sentinel` extension (`az sentinel --help`). API: Azure Resource Manager (`https://management.azure.com/.../providers/Microsoft.SecurityInsights/...?api-version=2025-09-01`) and the Log Analytics query API (`https://api.loganalytics.io/v1/workspaces/<workspace-id>/query`).

## Commands

### CLI

```bash
az account show
az sentinel incident list --resource-group <rg> --workspace-name <workspace> --top 10
az sentinel incident show --resource-group <rg> --workspace-name <workspace> --incident-id <incident-id>
az sentinel alert-rule list --resource-group <rg> --workspace-name <workspace>
az sentinel data-connector list --resource-group <rg> --workspace-name <workspace>
az sentinel watchlist list --resource-group <rg> --workspace-name <workspace>
az sentinel bookmark list --resource-group <rg> --workspace-name <workspace>
az monitor log-analytics query --workspace <workspace-id> \
  --analytics-query "SecurityIncident | take 10"
# Writes: read the incident first; show the update and get approval.
az sentinel incident update --resource-group <rg> --workspace-name <workspace> \
  --incident-id <incident-id> --status Closed --severity Medium
```

### API

```bash
# ARM: list incidents and read one incident; bearer token from az account get-access-token.
curl -s -H "Authorization: Bearer $ARM_TOKEN" \
  "https://management.azure.com/subscriptions/<subscription-id>/resourceGroups/<rg>/providers/Microsoft.OperationalInsights/workspaces/<workspace>/providers/Microsoft.SecurityInsights/incidents?api-version=2025-09-01"
curl -s -H "Authorization: Bearer $ARM_TOKEN" \
  "https://management.azure.com/subscriptions/<subscription-id>/resourceGroups/<rg>/providers/Microsoft.OperationalInsights/workspaces/<workspace>/providers/Microsoft.SecurityInsights/incidents/<incident-id>?api-version=2025-09-01"
# Log Analytics query API: bounded KQL with a time range.
curl -s -H "Authorization: Bearer $LOG_ANALYTICS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.loganalytics.io/v1/workspaces/<workspace-id>/query" \
  -d '{"query":"SecurityIncident | where TimeGenerated > ago(1h) | take 10"}'
```

## Safety rules

- Never print secrets: no client secret, access token, connection string or query results containing personal data in output or logs.
- Least privilege: use a role scoped to the workspace and actions needed; prefer read-only for investigation; never use subscription owner for routine work.
- Read before write: list/show, then show the incident, rule or connector change and get approval before update, create or delete.
- Destructive calls (delete incident, alert rule, data connector or watchlist, change retention or RBAC) need explicit confirmation and a named target.
- Bound every KQL query with `ago()`, `take` or `limit`; never run an unbounded query over a long window on production.
- Treat incident and log data as sensitive; redact personal data and tokens before quoting.

## Dirgha here

Dirgha gates each Microsoft Sentinel call before it runs, records a signed receipt of the allowed or denied action, and scans analytics rules, data connectors and RBAC for over-broad access, missing coverage and exposed secrets.
