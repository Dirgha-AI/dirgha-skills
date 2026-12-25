---
name: saas-drata
description: Use when an agent needs to inspect or operate Drata - confirm the workspace and API key, read controls, personnel, vendors, assets and evidence, call the Drata Public API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Drata

Drata is a compliance automation platform that tracks controls, monitoring tests, personnel, vendors, assets, policies and evidence against frameworks such as SOC 2, ISO 27001 and HIPAA. The Drata Public API exposes these resources over HTTPS with a workspace-scoped API key; Drata ships no first-party CLI.

## When to use

- Confirm the Drata workspace, region and API key permissions before any call.
- Read controls, monitoring tests, personnel, vendors, assets, policies and evidence.
- Read control ownership, test status and audit evidence for a review.
- Upload evidence, create a manual asset or update a control after review and explicit approval.
- Not for: deleting evidence or assets, changing workspace settings, or altering audit or access configuration without a human owner.

## Preconditions

- Credentials come from a Drata API key in `DRATA_API_KEY` (Bearer) or an OAuth 2.0 client credentials token, scoped to the workspace and permissions the task needs. Never print the API key, token or personnel data.
- Confirm the workspace and key first: `GET https://public-api.drata.com/public/controls?page=1&limit=1` (US) or the regional host `https://public-api.eu.drata.com/public/...` / `https://public-api.apac.drata.com/public/...`.
- Least privilege: use a key with read-only permissions for investigation and write permissions only for a reviewed change; never use an all-read-and-write key for routine reads.
- CLI: no first-party CLI; use `curl` or an HTTP client. API: Drata Public API (`https://public-api.drata.com/public/...`, v1 and v2 beta).

## Commands

### CLI

```bash
# No first-party Drata CLI: use curl or an HTTP client with a scoped key.
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/controls?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/personnel?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/vendors?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/assets?page=1&limit=10"
```

### API

```bash
# Use a workspace-scoped key; never echo it.
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/controls?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/controls/<control-id>"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/personnel?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/vendors?page=1&limit=10"
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Accept: application/json" \
  "https://public-api.drata.com/public/assets?page=1&limit=10"
# Writes: read the control, asset or vendor first; show the change and get approval.
curl -s -H "Authorization: Bearer $DRATA_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://public-api.drata.com/public/assets" \
  -d '{"name":"<asset-name>","description":"<description>"}'
```

## Safety rules

- Never print secrets: no API key, OAuth token or personnel data in output or logs.
- Least privilege: use a key with read-only permissions for investigation and write permissions only for a reviewed change; never use an all-read-and-write key for routine reads.
- Read before write: read the control, asset, vendor or evidence, then write. Show the resource, field, old value, new value and reason and get approval before writing.
- Destructive calls (delete evidence or an asset, change workspace settings, revoke an integration, change access permissions) need explicit confirmation and a named target.
- Respect the documented rate limit (500 requests per minute per source IP) and bound every list with `page` and `limit`; never export the full personnel or vendor list into a conversation or an unapproved file.
- Treat personnel, vendor and evidence data as confidential; mask or exclude it in output and never upload evidence that contains secrets or personal data without an owner.

## Dirgha here

Dirgha gates each Drata call before it runs, records a signed receipt of the allowed or denied action, and scans API key permissions and evidence uploads for over-broad access, missing control owners and documents without a review.
