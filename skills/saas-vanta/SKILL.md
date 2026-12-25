---
name: saas-vanta
description: Use when an agent needs to inspect or operate Vanta - confirm the tenant and OAuth app, read controls, tests, evidence, people and vendors, call the Manage Vanta API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Vanta

Vanta is a compliance automation platform that tracks controls, tests, evidence, documents, people, vendors and issues against frameworks such as SOC 2, ISO 27001 and HIPAA. The Manage Vanta API exposes these resources over HTTPS with OAuth 2.0 client credentials; Vanta ships no first-party CLI.

## When to use

- Confirm the Vanta tenant, environment and OAuth app scopes before any call.
- Read frameworks, controls, tests, evidence, documents, people, vendors and issues.
- Read control ownership and test status for an audit or a review.
- Upload evidence, update a control owner or create a vendor after review and explicit approval.
- Not for: deleting evidence or documents, changing framework scope, or altering audit or access settings without a human owner.

## Preconditions

- Credentials come from a Manage Vanta OAuth application (`client_id` and `client_secret`) exchanged at `POST https://api.vanta.com/oauth/token` for a short-lived bearer token. Never print the client secret, access token or personnel data.
- Confirm the tenant and scopes first: `POST https://api.vanta.com/oauth/token` with `scope: vanta-api.all:read`, then `GET https://api.vanta.com/v1/frameworks`.
- Least privilege: request read scopes (`vanta-api.all:read` or resource-specific read scopes) for investigation; request write scopes only for a reviewed change; never use a write-all token for routine reads.
- CLI: no first-party CLI; use `curl` or an HTTP client. API: Manage Vanta API (`https://api.vanta.com/v1/...`; Gov tenants use `https://api.vanta-gov.com/v1/...`).

## Commands

### CLI

```bash
# No first-party Vanta CLI: use curl or an HTTP client with a scoped token.
curl -s -X POST "https://api.vanta.com/oauth/token" -H "Content-Type: application/json" \
  -d "{\"client_id\":\"$VANTA_CLIENT_ID\",\"client_secret\":\"$VANTA_CLIENT_SECRET\",\"scope\":\"vanta-api.all:read\",\"grant_type\":\"client_credentials\"}"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/frameworks?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/controls?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/tests?pageSize=10"
```

### API

```bash
# Use a read-scoped token; never echo the client secret or token.
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/frameworks"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/controls?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/tests?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/people?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/vendors?pageSize=10"
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.vanta.com/v1/documents?pageSize=10"
# Writes: read the resource first; show the change and get approval.
curl -s -H "Authorization: Bearer $VANTA_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://api.vanta.com/v1/integrations/<integration-id>/resource-kinds/<resource-kind>/resources/<resource-id>" \
  -d '{"ownerId":"<owner-id>","description":"<description>"}'
```

## Safety rules

- Never print secrets: no client secret, access token or personnel data in output or logs.
- Least privilege: request read scopes for investigation and write scopes only for a reviewed change; never use a write-all token for routine reads.
- Read before write: read the control, test, vendor or document, then write. Show the resource, field, old value, new value and reason and get approval before writing.
- Destructive calls (delete evidence or a document, change framework scope, revoke an integration, change access settings) need explicit confirmation and a named target.
- Bound every list with `pageSize` and pagination; never export the full personnel or vendor list into a conversation or an unapproved file.
- Treat personnel, vendor and evidence data as confidential; mask or exclude it in output and never upload evidence that contains secrets or personal data without an owner.

## Dirgha here

Dirgha gates each Vanta call before it runs, records a signed receipt of the allowed or denied action, and scans OAuth scopes and evidence uploads for over-broad access, missing control owners and documents without a review.
