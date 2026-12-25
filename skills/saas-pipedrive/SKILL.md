---
name: saas-pipedrive
description: Use when an agent needs to inspect or operate Pipedrive - confirm the company domain and token scopes, read deals, persons, organizations and activities, call the Pipedrive API v2, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Pipedrive

Pipedrive exposes deals, persons, organizations, activities, pipelines, stages and users through its REST API v2 at `https://<company>.pipedrive.com/api/v2`. Pipedrive ships no first-party CLI; the API is called with `curl` or an HTTP client using an API token or OAuth 2.0.

## When to use

- Confirm the company domain, API version and token scopes before any call.
- Read and search deals, persons, organizations, activities, pipelines and stages.
- Create or update a deal, person, organization or activity after review and explicit approval.
- Not for: deleting records, changing pipeline or permission settings, or bulk-updating records without a human owner.

## Preconditions

- Credentials come from a Pipedrive API token in `PIPEDRIVE_API_TOKEN` (header `x-api-token`) or an OAuth 2.0 access token; the company domain is in `PIPEDRIVE_COMPANY_DOMAIN`. Never print the token, client secret or customer personal data.
- Confirm the company and token first: `GET https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/users/me`.
- Least privilege: use an OAuth token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- CLI: no first-party Pipedrive CLI; use `curl` or an HTTP client. API: Pipedrive API v2 (`https://<company>.pipedrive.com/api/v2/...`).

## Commands

### CLI

```bash
# No first-party Pipedrive CLI: use curl or an HTTP client with a scoped token.
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/users/me" | jq '.data | {id, name, email}'
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/deals?limit=10" | jq '.data[] | {id, title, status, value}'
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/persons?limit=10" | jq '.data[] | {id, name}'
```

### API

```bash
# Use a scoped token; never echo the token or customer data.
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/deals?limit=10"
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/deals/<deal-id>"
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/organizations?limit=10"
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" \
  "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/activities?limit=10"
# Writes: read the deal first; show the change and get approval.
curl -s -H "x-api-token: $PIPEDRIVE_API_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://$PIPEDRIVE_COMPANY_DOMAIN.pipedrive.com/api/v2/deals/<deal-id>" \
  -d '{"status":"won"}'
```

## Safety rules

- Never print secrets: no API token, OAuth token or customer personal data in output or logs.
- Least privilege: use an OAuth token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- Read before write: read the deal, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete a record, change pipeline or permission settings, bulk update) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and cursor pagination; never export the full CRM dataset into a conversation or an unapproved file.
- Treat customer data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Pipedrive call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes and record writes for over-broad access, bulk changes and updates without an owner.
