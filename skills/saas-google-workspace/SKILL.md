---
name: saas-google-workspace
description: Use when an agent needs to inspect or change Google Workspace - confirm the domain and admin identity, read users, groups, org units or audit logs, call the Admin SDK API or the gwscli CLI, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Google Workspace

Google Workspace is the identity and collaboration suite for an organization's domain: users, groups, organizational units, roles and audit logs live behind the Admin SDK API. The official `gwscli` CLI covers user-facing Workspace services and directory search; directory administration uses the Admin SDK Directory and Reports APIs.

## When to use

- Confirm the Workspace domain, customer and admin identity behind the credentials.
- Read users, groups, group members, organizational units and admin or login audit logs.
- Create or update a user, group or group membership after review.
- Not for: deleting users or groups, changing super-admin roles or domain-wide delegation without a human owner.

## Preconditions

- Credentials come from `gwscli auth login` (OAuth) or an OAuth 2.0 access token for an admin with the Admin SDK scopes, or a service account with domain-wide delegation impersonating an admin. Never print tokens, service-account keys or user passwords.
- Confirm the domain and identity first: `gwscli auth status` and `GET https://admin.googleapis.com/admin/directory/v1/users?customer=my_customer&maxResults=1` (or `gwscli people get_user_profile`).
- Least privilege: grant only the read scopes the task needs (`admin.directory.user.readonly`, `admin.directory.group.readonly`, `admin.reports.audit.readonly`); use write scopes only for a reviewed change.
- CLI: Google Workspace CLI (`gwscli --version`). API: Admin SDK Directory API and Reports API (`https://admin.googleapis.com/admin/...`).

## Commands

### CLI

```bash
gwscli --version
gwscli auth login drive gmail --bundle=readonly
gwscli auth status
gwscli auth refresh
gwscli --help
gwscli people --help
gwscli people get_user_profile
gwscli skills install --dir <skills-dir>
```

### API

```bash
# Use an admin OAuth token with the Admin SDK scopes; never echo the token.
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/users?customer=my_customer&maxResults=20"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/users/<user-key>"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/groups?customer=my_customer&maxResults=20"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/groups/<group-key>/members"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/directory/v1/customer/<customer-id>/orgunits"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/login?maxResults=20"
curl -s -H "Authorization: Bearer $GOOGLE_ADMIN_TOKEN" \
  "https://admin.googleapis.com/admin/reports/v1/activity/users/all/applications/admin?maxResults=20"
```

## Safety rules

- Never print secrets: no OAuth token, service-account key, refresh token or user password in output or logs.
- Least privilege: grant only the Admin SDK scopes the task needs; prefer read-only for investigation; use domain-wide delegation only for a named admin and a reviewed scope list.
- Read before write: get the user, group or membership, then create or update. Show the domain, target and change and get approval before writing.
- Destructive calls (delete a user, delete a group, remove a member, suspend an account) need explicit confirmation and a named target.
- Never grant super-admin, change admin roles, alter domain-wide delegation or change org-wide security settings without a human owner.
- Treat audit-log exports and group membership changes as high-risk; keep audit evidence and redact personal data before quoting.

## Dirgha here

Dirgha gates each Workspace admin call before it runs, records a signed receipt of the allowed or denied action, and scans directory configuration for over-privileged admins, stale delegated scopes and missing audit coverage.
