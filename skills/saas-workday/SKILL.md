---
name: saas-workday
description: Use when an agent needs to inspect or operate Workday - confirm the tenant and environment, read workers, organizations and reports, call the Workday REST or SOAP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Workday

Workday exposes workers, organizations, compensation, absence and business processes through Workday REST APIs, SOAP APIs and Reports-as-a-Service (RaaS). Workday ships no first-party CLI; the official APIs are called with `curl` or an SDK using OAuth 2.0 tokens.

## When to use

- Confirm the tenant, environment (implementation, sandbox or production) and integration user before any call.
- Read workers, organizations, job requisitions, absence balances and reports.
- Run a saved report through RaaS in JSON or CSV.
- Submit a reviewed business process or update a worker record after explicit approval.
- Not for: terminating or hiring workers, changing compensation or security configuration, or running payroll without a human owner.

## Preconditions

- Credentials come from a Workday API client (OAuth 2.0) with a refresh token or client credentials in the environment. Never print the access token, refresh token, client secret or worker personal data.
- Confirm the tenant and environment first: `GET https://<host>/ccx/api/v1/<tenant>/workers?limit=1` or the equivalent SOAP `Get_Workers` call.
- Least privilege: use an integration system user (ISU) with a security group scoped to the exact domain and operations the task needs; prefer read-only for investigation.
- CLI: no first-party CLI; use `curl` or the official Workday SDKs. API: Workday REST API (`https://<host>/ccx/api/v1/<tenant>/...`), Workday SOAP API and RaaS (`https://<host>/ccx/service/customreport2/<tenant>/<owner>/<report>?format=json`).

## Commands

### CLI

```bash
# No first-party Workday CLI: use curl or the official SDKs with a scoped token.
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/workers?limit=10"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/workers/<worker-id>"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/organizations?limit=10"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/service/customreport2/<tenant>/<owner>/<report>?format=json"
```

### API

```bash
# OAuth 2.0 token exchange: use the tenant token endpoint; never echo the secret.
curl -s -X POST "https://<host>/ccx/oauth2/<tenant>/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token&refresh_token=$WORKDAY_REFRESH_TOKEN&client_id=$WORKDAY_CLIENT_ID&client_secret=$WORKDAY_CLIENT_SECRET"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/workers?limit=10"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/workers/<worker-id>"
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<host>/ccx/api/v1/<tenant>/organizations?limit=10"
# Writes: read the worker or business process first; show the change and get approval.
curl -s -H "Authorization: Bearer $WORKDAY_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://<host>/ccx/api/v1/<tenant>/workers/<worker-id>" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no access token, refresh token, client secret, integration password or worker personal data in output or logs.
- Least privilege: use an integration system user with a security group scoped to the exact domain and operations the task needs; prefer read-only for investigation.
- Read before write: read the worker, business process or report, then write. Show the worker, field, old value, new value and reason and get approval before writing.
- Destructive calls (terminate a worker, change compensation, start a hire or termination business process, change security configuration) need explicit confirmation and a named target.
- Bound every list and report with `limit`, a date range and a page size; never export the full worker population into a conversation or an unapproved file.
- Treat worker, compensation, health and absence data as highly sensitive personal data; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Workday call before it runs, records a signed receipt of the allowed or denied action, and scans integration users and report access for over-broad security groups, unmasked worker data and business-process changes without an owner.
