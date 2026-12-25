---
name: saas-auditboard
description: Use when an agent needs to inspect or operate AuditBoard - confirm the subdomain and API token scopes, read users, teams, entities and audit data, call the AuditBoard API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# AuditBoard

AuditBoard is a governance, risk and compliance platform for audit, risk, controls and SOX programs. Its API is available on the AuditBoard developer portal with a bearer token (or an OAuth 2.0 client where your tenant supports it), scoped to the customer subdomain at `https://<subdomain>.auditboardapp.com/api/v1`.

## When to use

- Confirm the AuditBoard subdomain, API client scopes and environment before any call.
- Read users, roles, teams, entities, auditable entities and audit data.
- Read control ownership and evidence status for an audit or a review.
- Create or update a record after review and explicit approval.
- Not for: deleting records, changing framework scope, or altering roles and access settings without a human owner.

## Preconditions

- Credentials come from a bearer token issued in the AuditBoard developer portal in `AUDITBOARD_ACCESS_TOKEN` (or an OAuth 2.0 client in `AUDITBOARD_CLIENT_ID` and `AUDITBOARD_CLIENT_SECRET` where your tenant supports it); the subdomain is in `AUDITBOARD_SUBDOMAIN`. Confirm the exact API host in your AuditBoard developer portal; tenants use `<subdomain>.auditboardapp.com` and some use `app.auditboard.com`. Never print the client secret, access token or audit and personnel data.
- Confirm the subdomain and token first: `GET https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/me`.
- Least privilege: request only the scopes your developer portal assigns (for example a view-only scope for reads); prefer read-only for investigation; never use an administrator token for routine reads.
- CLI: no first-party AuditBoard CLI; use `curl` or an HTTP client. API: AuditBoard API (`https://<subdomain>.auditboardapp.com/api/v1/...`).

## Commands

### CLI

```bash
# No first-party AuditBoard CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/me" | jq '{id, email, name}'
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/users?limit=10" | jq '.users[] | {id, full_name, email}'
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/entities?limit=10" | jq '.entities[] | {id, name}'
```

### API

```bash
# Use a scoped token; never echo the token or audit data.
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/me"
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/users?limit=10"
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/entities?limit=10"
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/auditable_entities?limit=10"
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $AUDITBOARD_ACCESS_TOKEN" -H "Content-Type: application/json" -H "Accept: application/json" \
  -X POST "https://$AUDITBOARD_SUBDOMAIN.auditboardapp.com/api/v1/issues" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no client secret, access token, audit data or personnel data in output or logs.
- Least privilege: request only the scopes your developer portal assigns; prefer read-only for investigation; never use an administrator token for routine reads.
- Read before write: read the record, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete a record, change framework scope, revoke a token, change roles) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and pagination; never export the full audit or personnel dataset into a conversation or an unapproved file.
- Treat audit, risk and personnel data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each AuditBoard call before it runs, records a signed receipt of the allowed or denied action, and scans API token scopes and record writes for over-broad access, unreviewed changes and exports without an owner.
