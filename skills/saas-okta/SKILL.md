---
name: saas-okta
description: Use when an agent needs to inspect or change Okta - confirm the org and admin identity, read users, groups, apps, policies or system logs, call the Okta Management API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Okta

Okta is an identity provider: users, groups, applications, authenticators, policies and system logs live behind the Okta Management API. The `okta` CLI covers app registration and login; day-to-day administration uses the API with a scoped OAuth 2.0 token or an API token.

## When to use

- Confirm the Okta org and the admin identity behind a token.
- Read users, groups, applications, policy rules and system log events.
- Create or update a user, group or app assignment after review.
- Not for: deleting users, changing org-wide policy or rotating signing keys without a human owner.

## Preconditions

- Credentials come from a scoped OAuth 2.0 access token or an Okta API token in the environment. Never print the token, `SSWS` header value or user credentials.
- Confirm the org and identity first: `okta login` (for the CLI) or `GET /api/v1/users/me` with the API token.
- Least privilege: prefer a scoped OAuth 2.0 service app over an unscoped API token; grant only the scopes the task needs.
- CLI: Okta CLI (`okta --version`) for app registration and login. API: Okta Management API (`https://<your-okta-domain>/api/v1/...`).

## Commands

### CLI

```bash
okta --version
okta login
okta apps create
```

### API

```bash
# Use a scoped OAuth 2.0 bearer token; never echo the token or the SSWS header.
curl -s -H "Authorization: Bearer $OKTA_TOKEN" -H "Accept: application/json" \
  "https://<your-okta-domain>/api/v1/users?limit=20"
curl -s -H "Authorization: Bearer $OKTA_TOKEN" -H "Accept: application/json" \
  "https://<your-okta-domain>/api/v1/groups?limit=20"
curl -s -H "Authorization: Bearer $OKTA_TOKEN" -H "Accept: application/json" \
  "https://<your-okta-domain>/api/v1/apps?limit=20"
curl -s -H "Authorization: Bearer $OKTA_TOKEN" -H "Accept: application/json" \
  "https://<your-okta-domain>/api/v1/logs?limit=20"
# Writes: read the resource first, then POST/PUT with the exact target id.
curl -s -H "Authorization: Bearer $OKTA_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<your-okta-domain>/api/v1/users" \
  -d '{"profile":{"firstName":"<first>","lastName":"<last>","email":"<email>","login":"<email>"}}'
```

## Safety rules

- Never print secrets: no API token, OAuth access token, `SSWS` header, password or recovery factor in output or logs.
- Least privilege: prefer scoped OAuth 2.0 tokens; never create an unscoped API token when a scoped one works; grant admin roles to the fewest people.
- Read before write: list/get the user, group or app, then update. Show the target and the change and get approval before create, update, deactivate or delete.
- Destructive calls (deactivate or delete a user, remove an app assignment, delete a policy rule) need explicit confirmation and a named target.
- Never disable MFA, never weaken a sign-on or password policy, and never change org-wide settings without a human owner.
- Treat system log export and admin role changes as high-risk; keep audit evidence.

## Dirgha here

Dirgha gates each Okta call before it runs, records a signed receipt of the allowed or denied action, and scans identity configuration for over-privileged roles, stale credentials and weak sign-on policy.
