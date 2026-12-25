---
name: saas-rippling
description: Use when an agent needs to inspect or operate Rippling - confirm the company, API version and token scopes, read workers, users, departments and leave requests, call the Rippling Platform API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Rippling

Rippling exposes workers, users, companies, departments, teams, leave requests and payroll data through the Rippling Platform REST API v2 at `https://rest.ripplingapis.com`. Rippling ships no first-party CLI; the API is called with `curl` or an HTTP client using a bearer API token or OAuth 2.0.

## When to use

- Confirm the company, API version and token scopes before any call.
- Read workers, users, departments, teams, leave requests and company metadata.
- Create or update a worker, user or leave request after review and explicit approval.
- Not for: terminating workers, running payroll, changing compensation or security settings without a human owner.

## Preconditions

- Credentials come from a Rippling API token in `RIPPLING_API_TOKEN` (Bearer) or an OAuth 2.0 access token; pin the API version with the `Rippling-Api-Version` header (`YYYY-MM-DD`). Never print the token, worker personal data, salary or health data.
- Confirm the company and token first: `GET https://rest.ripplingapis.com/workers/?limit=1` with `workers.read`.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- CLI: no first-party Rippling CLI; use `curl` or an HTTP client. API: Rippling Platform REST API v2 (`https://rest.ripplingapis.com/...`).

## Commands

### CLI

```bash
# No first-party Rippling CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/workers/?limit=10&expand=user" | jq '.results[] | {id, user, status}'
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/users/?limit=10" | jq '.results[] | {id, display_name, active}'
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/companies/?limit=10" | jq '.results[] | {id, name}'
```

### API

```bash
# Use a scoped token; never echo the token or worker data.
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/workers/?limit=10&expand=user"
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/workers/<worker-id>/"
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/departments/?limit=10"
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" \
  "https://rest.ripplingapis.com/leave-requests/?limit=10"
# Writes: read the worker first; show the change and get approval.
curl -s -H "Authorization: Bearer $RIPPLING_API_TOKEN" \
  -H "Rippling-Api-Version: 2025-08-01" -H "Content-Type: application/json" \
  -X PATCH "https://rest.ripplingapis.com/workers/<worker-id>/" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no API token, OAuth token, worker personal data, salary or health data in output or logs.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- Read before write: read the worker, user or leave request, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (terminate a worker, delete a record, change compensation or security settings) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and cursor pagination; never export the full worker roster into a conversation or an unapproved file.
- Treat worker data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Rippling call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes and worker writes for over-broad access, unmasked personal data and changes without an owner.
