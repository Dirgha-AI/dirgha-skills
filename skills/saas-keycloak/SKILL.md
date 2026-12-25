---
name: saas-keycloak
description: Use when an agent needs to inspect or change Keycloak - confirm the realm and admin identity, read users, clients, roles, groups or events, call the Keycloak Admin REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Keycloak

Keycloak is an open-source identity and access management server: realms hold users, clients, roles, groups, identity providers and events behind the Admin REST API. The `kcadm.sh` Admin CLI is the supported command-line client for that API.

## When to use

- Confirm the Keycloak server, realm and admin identity behind the credentials.
- Read users, clients, roles, groups, identity providers and login events.
- Create or update a user, group or client after review.
- Not for: deleting realms or clients, changing authentication flows or disabling MFA without a human owner.

## Preconditions

- Credentials come from `kcadm.sh config credentials` (admin user and password) or a confidential service-account client with client credentials. Never print the admin password, client secret or access token.
- Confirm the server and realm first: `kcadm.sh config credentials --server https://<keycloak-host> --realm master --user <admin>`, then `kcadm.sh get realms`.
- Least privilege: use a dedicated service account with only the realm-management roles the task needs (for example `view-users`, `query-users`, `view-clients`); never use the bootstrap admin for routine work.
- CLI: Keycloak Admin CLI (`kcadm.sh` from the Keycloak distribution). API: Keycloak Admin REST API (`https://<keycloak-host>/admin/realms/<realm>/...`).

## Commands

### CLI

```bash
kcadm.sh config credentials --server https://<keycloak-host> --realm master --user <admin>
kcadm.sh get realms
kcadm.sh get users -r <realm> -q max=20
kcadm.sh get users -r <realm> -q username=<username>
kcadm.sh get clients -r <realm> -q clientId=<client-id>
kcadm.sh get roles -r <realm>
kcadm.sh get groups -r <realm>
kcadm.sh get events -r <realm> -q max=20
kcadm.sh get identity-providers -r <realm>
# Writes: read the resource first, then create/update with the exact id.
kcadm.sh create users -r <realm> -s username=<username> -s enabled=true
kcadm.sh update users/<user-id> -r <realm> -s enabled=false
kcadm.sh config logout
```

### API

```bash
# Get an admin token from a confidential client; never echo the token or client secret.
curl -s -X POST "https://<keycloak-host>/realms/master/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=<client-id>&client_secret=$KEYCLOAK_CLIENT_SECRET"
curl -s -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  "https://<keycloak-host>/admin/realms/<realm>/users?max=20"
curl -s -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  "https://<keycloak-host>/admin/realms/<realm>/clients?max=20"
curl -s -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  "https://<keycloak-host>/admin/realms/<realm>/roles"
curl -s -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  "https://<keycloak-host>/admin/realms/<realm>/groups"
curl -s -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  "https://<keycloak-host>/admin/realms/<realm>/events?max=20"
```

## Safety rules

- Never print secrets: no admin password, client secret, access token or user credentials in output or logs.
- Least privilege: use a dedicated service account with only the realm-management roles the task needs; prefer read-only for investigation; never use the bootstrap admin for routine work.
- Read before write: get the user, client or group, then create or update. Show the realm, target and change and get approval before writing.
- Destructive calls (delete a user, client, group or realm, remove a role mapping) need explicit confirmation and a named target.
- Never disable authentication flows, MFA or brute-force protection, and never change realm-wide settings without a human owner.
- Treat client secret rotation, identity-provider changes and event configuration as high-risk; keep audit evidence.

## Dirgha here

Dirgha gates each Keycloak call before it runs, records a signed receipt of the allowed or denied action, and scans realms for over-privileged service accounts, public clients and weak authentication flows.
