---
name: saas-deel
description: Use when an agent needs to inspect or operate Deel - confirm the organization and token scopes, read people, contracts, payroll and invoices, call the Deel REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Deel

Deel exposes organizations, people, contracts, payroll, invoices, timesheets and compliance data through its REST API at `https://api.letsdeel.com/rest`. Deel ships no first-party CLI; the API is called with `curl` or an HTTP client using a bearer API token or OAuth 2.0.

## When to use

- Confirm the organization, environment (production or sandbox) and token scopes before any call.
- Read organizations, people, contracts, payroll, invoices and timesheets.
- Create or update a contract, person or timesheet after review and explicit approval.
- Not for: terminating contracts, running payroll, moving money or changing compliance settings without a human owner.

## Preconditions

- Credentials come from a Deel API token in `DEEL_API_TOKEN` (Bearer) or an OAuth 2.0 access token; sandbox tokens use `https://api-staging.letsdeel.com/rest`. Never print the token, worker personal data, salary or bank details.
- Confirm the organization and token first: `GET https://api.letsdeel.com/rest/organizations` (production) or `GET https://api-staging.letsdeel.com/rest/organizations` (sandbox).
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an organization-wide full-access token for routine reads.
- CLI: no first-party Deel CLI; use `curl` or an HTTP client. API: Deel REST API (`https://api.letsdeel.com/rest/...`).

## Commands

### CLI

```bash
# No first-party Deel CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/organizations" | jq '.data[] | {id, name}'
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/people?limit=10" | jq '.data[] | {id, first_name, last_name}'
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/contracts?limit=10" | jq '.data[] | {id, status, type}'
```

### API

```bash
# Use a scoped token; never echo the token or worker data.
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/organizations"
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/people?limit=10"
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/people/<hris-profile-id>"
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" \
  "https://api.letsdeel.com/rest/contracts?limit=10"
# Writes: read the contract or person first; show the change and get approval.
curl -s -H "Authorization: Bearer $DEEL_API_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.letsdeel.com/rest/contracts" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no API token, OAuth token, worker personal data, salary or bank details in output or logs.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an organization-wide full-access token for routine reads.
- Read before write: read the contract, person or timesheet, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (terminate a contract, delete a record, run payroll, move money) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and cursor pagination; never export the full worker roster into a conversation or an unapproved file.
- Treat worker, contract and payroll data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Deel call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes and contract writes for over-broad access, unmasked personal data and changes without an owner.
