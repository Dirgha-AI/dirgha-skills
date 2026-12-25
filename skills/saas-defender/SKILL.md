---
name: saas-defender
description: Use when an agent needs to inspect or operate Microsoft Defender for Endpoint - confirm the tenant and API permissions, read machines, alerts and incidents, run advanced hunting, isolate a machine, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Defender for Endpoint

Microsoft Defender for Endpoint exposes machines, alerts, incidents, indicators and advanced hunting through the Defender API at `https://api.security.microsoft.com/api/` and Microsoft Graph security APIs; `mdatp` is the Linux and macOS agent CLI and `MpCmdRun.exe` is the Windows CLI. API auth uses a Microsoft Entra ID app with application permissions.

## When to use

- Confirm the tenant, app registration, permissions and machine before any call.
- Read machines, alerts, incidents, indicators and software inventory.
- Run a bounded advanced hunting KQL query.
- Isolate or release a machine, run a live response or a scan after review and explicit approval.
- Not for: wiping a machine, deleting alerts or indicators, changing prevention policies or isolating a production server without a human owner.

## Preconditions

- Credentials come from a Microsoft Entra ID app registration (`tenant_id`, `client_id`, `client_secret`) with the exact application permissions the task needs; tokens are short-lived. Never print client secrets, access tokens or machine personal data.
- Confirm the tenant and token first: `POST https://login.microsoftonline.com/<tenant-id>/oauth2/v2.0/token` and `GET https://api.security.microsoft.com/api/machines?$top=1`.
- Least privilege: use `Machine.Read.All` and `Alert.Read.All` for reads; use `Machine.Isolate` only for response; never use a Global Administrator for routine reads.
- CLI: `mdatp` on Linux and macOS (`mdatp health`, `mdatp scan custom --path <path>`, `mdatp threat list`) or `MpCmdRun.exe` on Windows (`-Scan -ScanType 1`, `-SignatureUpdate`). API: Microsoft Defender for Endpoint API (`https://api.security.microsoft.com/api/...`) and Microsoft Graph security API (`https://graph.microsoft.com/v1.0/security/...`).

## Commands

### CLI

```bash
mdatp health
mdatp health --field real_time_protection_enabled
mdatp scan custom --path <path>
mdatp threat list
mdatp connectivity test
# Windows: use MpCmdRun.exe from the Defender platform directory.
MpCmdRun.exe -Scan -ScanType 1
MpCmdRun.exe -SignatureUpdate
```

### API

```bash
# Entra ID token: use env vars; never echo the secret or token.
curl -s -X POST "https://login.microsoftonline.com/$DEFENDER_TENANT_ID/oauth2/v2.0/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$DEFENDER_CLIENT_ID&client_secret=$DEFENDER_CLIENT_SECRET&scope=https://api.security.microsoft.com/.default&grant_type=client_credentials" | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" \
  "https://api.security.microsoft.com/api/machines?\$top=10"
curl -s -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" \
  "https://api.security.microsoft.com/api/machines/<machine-id>"
curl -s -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" \
  "https://api.security.microsoft.com/api/alerts?\$top=10"
curl -s -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" \
  "https://api.security.microsoft.com/api/incidents?\$top=10"
# Advanced hunting: bounded KQL query.
curl -s -X POST -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Query":"DeviceInfo | take 10"}' \
  "https://api.security.microsoft.com/api/advancedqueries/run"
# Isolate a machine after reading it and getting approval; release with unisolate.
curl -s -X POST -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Comment":"<reason>","IsolationType":"Full"}' \
  "https://api.security.microsoft.com/api/machines/<machine-id>/isolate"
curl -s -X POST -H "Authorization: Bearer $DEFENDER_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Comment":"<reason>"}' \
  "https://api.security.microsoft.com/api/machines/<machine-id>/unisolate"
```

## Safety rules

- Never print secrets: no client secret, access token, machine personal data or alert contents in output or logs.
- Least privilege: use `Machine.Read.All` and `Alert.Read.All` for reads; use `Machine.Isolate` only for response; never use a Global Administrator for routine reads.
- Read before write: read the machine, alert or incident, then act. Show the machine, action, reason and expected impact and get approval before isolation, live response or a scan.
- Destructive calls (isolate, unisolate, live response, run antivirus scan, offboard, delete an indicator) need explicit confirmation and a named target.
- Bound every query with `$top`, a filter and a timeout; never export the full machine inventory or alert data into a conversation or an unapproved file.
- Treat machine and alert data as personal data; log only machine IDs and status codes, redact before sharing and never isolate a production server without a human owner.

## Dirgha here

Dirgha gates each Defender for Endpoint call before it runs, records a signed receipt of the allowed or denied action, and scans app permissions, isolation actions and hunting queries for over-broad access, unapproved containment and machine data leaving the boundary.
