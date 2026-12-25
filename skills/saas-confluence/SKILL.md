---
name: saas-confluence
description: Use when an agent needs to inspect or change Confluence - confirm the site and user, read spaces and pages, create or update a page, call the Confluence REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Confluence

Confluence stores team documentation in spaces and pages. The Atlassian `acli` CLI reads spaces and pages; the Confluence Cloud REST API v2 creates and updates pages and runs CQL searches.

## When to use

- Confirm the Confluence site, user and space before reading or writing.
- List spaces, read pages and search with CQL.
- Create or update a page after review.
- Not for: deleting pages or spaces, changing space permissions or global settings without a human owner.

## Preconditions

- Credentials come from `acli confluence auth login` or an Atlassian account email plus API token in the environment. Never print the API token, session cookie or OAuth token.
- Confirm the site and identity first: `acli confluence auth status` or `GET https://<site>.atlassian.net/wiki/rest/api/user/current`.
- Least privilege: use an account with only the space permissions the task needs; prefer read-only for investigation.
- CLI: Atlassian CLI (`acli --version`). API: Confluence Cloud REST API v2 (`https://<site>.atlassian.net/wiki/api/v2/...`).

## Commands

### CLI

```bash
acli --version
acli confluence auth login
acli confluence auth status
acli confluence space list --limit 20 --json
acli confluence page view --id <page-id> --body-format storage --json
```

### API

```bash
# Basic auth uses the account email and API token; never echo either value.
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/wiki/api/v2/spaces?limit=20"
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/wiki/api/v2/spaces/<space-id>/pages?limit=20"
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/wiki/api/v2/pages/<page-id>?body-format=storage"
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/wiki/rest/api/search?cql=space=<SPACE-KEY>%20AND%20type=page&limit=20"
# Writes: read the page and its version first, then create or update with the next version.
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<site>.atlassian.net/wiki/api/v2/pages" \
  -d '{"spaceId":"<space-id>","status":"current","title":"<title>","body":{"representation":"storage","value":"<p>content</p>"}}'
curl -s -u "$CONFLUENCE_EMAIL:$CONFLUENCE_API_TOKEN" -H "Content-Type: application/json" \
  -X PUT "https://<site>.atlassian.net/wiki/api/v2/pages/<page-id>" \
  -d '{"id":"<page-id>","status":"current","title":"<title>","body":{"representation":"storage","value":"<p>content</p>"},"version":{"number":<next-version>,"message":"<change-note>"}}'
```

## Safety rules

- Never print secrets: no API token, session cookie, OAuth token or page content containing secrets in output or logs.
- Least privilege: use an account with only the space permissions the task needs; prefer read-only for investigation; never use an admin account for routine work.
- Read before write: get the page, its version and the space, then create or update. Show the space, page and change and get approval before writing.
- Destructive calls (delete a page, delete a space, remove a restriction) need explicit confirmation and a named target.
- Never change space permissions, page restrictions or global settings without a human owner.
- Never publish secrets, personal data or unverified claims into a page; keep page history intact.

## Dirgha here

Dirgha gates each Confluence call before it runs, records a signed receipt of the allowed or denied action, and scans spaces for anonymous access, over-broad app permissions and pages containing exposed credentials.
