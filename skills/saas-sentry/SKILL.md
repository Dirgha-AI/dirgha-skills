---
name: saas-sentry
description: Use when an agent needs to inspect or change Sentry - confirm the organization and project, list issues, events and releases, upload sourcemaps, call the Sentry API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Sentry

Sentry captures errors, traces and releases for an organization and its projects. The `sentry` CLI (v4) lists issues and releases and uploads sourcemaps; the Sentry API exposes issues, events, releases and projects over HTTPS.

## When to use

- Confirm the organization, project and identity behind the credentials.
- List and read issues, events, releases and project settings.
- Create a release, upload sourcemaps or update an issue after review.
- Not for: deleting issues or releases, changing org-wide retention or billing, or resolving incidents without a human owner.

## Preconditions

- Credentials come from `sentry auth login` (OAuth) or an auth token in `SENTRY_AUTH_TOKEN`. Never print the auth token, DSN key or user data from events.
- Confirm the organization and project first: `sentry auth status`, `sentry info`, or `GET https://sentry.io/api/0/`.
- Least privilege: use an org or project-scoped auth token with only the scopes the task needs (for example `project:read`, `event:read`); prefer read-only for investigation.
- CLI: Sentry CLI (`sentry --version`). API: Sentry API (`https://sentry.io/api/0/...`).

## Commands

### CLI

```bash
sentry --version
sentry auth login
sentry auth status
sentry info
sentry issue list <org>/<project> --query "is:unresolved" --limit 20
sentry issue events <short-id>
sentry release list <org>/<project> --limit 20
sentry release view <org>/<version>
sentry release create <org>/<version>
sentry sourcemap inject ./dist --dry-run
sentry sourcemap upload <org>/<project> ./dist --release <version>
```

### API

```bash
# Use an auth token with only the scopes the task needs; never echo it.
curl -s -H "Authorization: Bearer $SENTRY_AUTH_TOKEN" \
  "https://sentry.io/api/0/projects/<org>/<project>/issues/?query=is:unresolved&limit=20"
curl -s -H "Authorization: Bearer $SENTRY_AUTH_TOKEN" \
  "https://sentry.io/api/0/issues/<issue-id>/"
curl -s -H "Authorization: Bearer $SENTRY_AUTH_TOKEN" \
  "https://sentry.io/api/0/projects/<org>/<project>/events/?limit=20"
curl -s -H "Authorization: Bearer $SENTRY_AUTH_TOKEN" \
  "https://sentry.io/api/0/organizations/<org>/releases/?limit=20"
# Writes: read the issue first, then update its status or assignee.
curl -s -H "Authorization: Bearer $SENTRY_AUTH_TOKEN" -H "Content-Type: application/json" \
  -X PUT "https://sentry.io/api/0/projects/<org>/<project>/issues/<issue-id>/" \
  -d '{"status":"resolved"}'
```

## Safety rules

- Never print secrets: no auth token, DSN key, webhook secret or user data from events in output or logs.
- Least privilege: use an org or project-scoped token with only the scopes the task needs; prefer read-only for investigation; never share a personal token with an agent.
- Read before write: get the issue, release or project, then create or update. Show the target and the change and get approval before writing.
- Destructive calls (delete an issue or release, resolve or ignore an issue, remove a project) need explicit confirmation and a named target.
- Never resolve or mute issues to hide failures, and never change org-wide retention, billing or member roles without a human owner.
- Redact personal data before quoting events; never upload sourcemaps that contain secrets.

## Dirgha here

Dirgha gates each Sentry call before it runs, records a signed receipt of the allowed or denied action, and scans project settings for exposed DSNs, over-broad tokens and unresolved high-frequency issues.
