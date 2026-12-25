---
name: saas-auth0
description: Use when an agent needs to inspect or change Auth0 - confirm the tenant and identity, read users, applications, actions, organizations or logs, call the Auth0 Management API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Auth0

Auth0 is an identity platform: tenants hold users, applications, connections, actions, organizations and logs behind the Auth0 Management API. The `auth0` CLI wraps the Management API for day-to-day reads and writes.

## When to use

- Confirm the Auth0 tenant and the identity behind the credentials.
- Read users, applications, connections, actions, organizations, roles and log events.
- Create or update a user, application or action after review.
- Not for: deleting tenants or applications, rotating signing keys or changing tenant-wide security settings without a human owner.

## Preconditions

- Credentials come from `auth0 login` (OAuth device flow) or a Management API token for a machine-to-machine application in the environment. Never print the token, client secret or user credentials.
- Confirm the tenant and identity first: `auth0 tenants list`, `auth0 tenants use <tenant>`, or `auth0 api get "tenants/settings"`.
- Least privilege: use a machine-to-machine application with only the scopes the task needs (for example `read:users`, `read:clients`, `read:logs`); prefer read-only for investigation.
- CLI: Auth0 CLI (`auth0 --version`). API: Auth0 Management API (`https://<tenant>.auth0.com/api/v2/...`).

## Commands

### CLI

```bash
auth0 --version
auth0 login
auth0 tenants list
auth0 tenants use <tenant>
auth0 api get "tenants/settings"
auth0 apps list
auth0 users search --query 'email:"<email>"' --json
auth0 users show <user-id>
auth0 api get "clients?per_page=20"
auth0 api get "actions/actions"
auth0 api get "organizations"
auth0 api get "logs?per_page=20"
# Writes: read the resource first, then PATCH the exact target id.
auth0 api patch "users/<user-id>" --data '{"app_metadata":{"team":"<team>"}}'
```

### API

```bash
# Use a Management API token with only the scopes the task needs; never echo it.
curl -s -H "Authorization: Bearer $AUTH0_TOKEN" -H "Accept: application/json" \
  "https://<tenant>.auth0.com/api/v2/users?per_page=20"
curl -s -H "Authorization: Bearer $AUTH0_TOKEN" -H "Accept: application/json" \
  "https://<tenant>.auth0.com/api/v2/clients?per_page=20"
curl -s -H "Authorization: Bearer $AUTH0_TOKEN" -H "Accept: application/json" \
  "https://<tenant>.auth0.com/api/v2/actions/actions"
curl -s -H "Authorization: Bearer $AUTH0_TOKEN" -H "Accept: application/json" \
  "https://<tenant>.auth0.com/api/v2/logs?per_page=20"
# Machine-to-machine token: keep the client secret in the environment, never in argv or logs.
curl -s -X POST "https://<tenant>.auth0.com/oauth/token" -H "Content-Type: application/json" \
  -d '{"client_id":"<client-id>","client_secret":"<client-secret>","audience":"https://<tenant>.auth0.com/api/v2/","grant_type":"client_credentials"}'
```

## Safety rules

- Never print secrets: no Management API token, client secret, signing key or user password in output or logs.
- Least privilege: use a machine-to-machine application with only the scopes the task needs; prefer read-only for investigation; never use a tenant admin's personal credentials for routine work.
- Read before write: list/get the user, application or action, then write. Show the target and the change and get approval before create, update or delete.
- Destructive calls (delete a user, delete an application, delete an action, remove a connection) need explicit confirmation and a named target.
- Never disable MFA, never weaken a sign-on or password policy, and never change tenant-wide security settings without a human owner.
- Treat log exports, connection changes and action deployments as high-risk; keep audit evidence.

## Dirgha here

Dirgha gates each Auth0 call before it runs, records a signed receipt of the allowed or denied action, and scans tenant configuration for over-privileged applications, stale credentials and weak sign-on policy.
