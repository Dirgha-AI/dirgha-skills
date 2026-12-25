---
name: saas-notion
description: Use when an agent needs to inspect or change Notion - confirm the workspace and integration, search pages and data sources, read blocks, create or update pages, call the Notion API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Notion

Notion stores pages, databases, data sources and blocks behind a versioned REST API. The official `ntn` CLI authenticates and makes API requests; the Notion API reads and writes pages, blocks, data sources and comments.

## When to use

- Confirm the workspace, integration and API version before reading or writing.
- Search pages and data sources, read pages and block children, query a data source.
- Create or update a page, append blocks or add a comment after review.
- Not for: deleting or archiving pages, changing workspace settings or member permissions without a human owner.

## Preconditions

- Credentials come from `ntn login` or an integration token in `NOTION_API_TOKEN`. Never print the token or page content containing secrets.
- Confirm the integration and API version first: `ntn api v1/users/me` or `GET https://api.notion.com/v1/users/me` with `Notion-Version: 2026-12-01`.
- Least privilege: share only the pages and data sources the integration needs; prefer read-only for investigation.
- CLI: Notion CLI (`ntn --version`). API: Notion API (`https://api.notion.com/v1/...`).

## Commands

### CLI

```bash
ntn --version
ntn login
ntn api v1/users/me
ntn api v1/search query=<query>
ntn api v1/pages/<page-id>
ntn files list
```

### API

```bash
# Use an integration token and the current Notion-Version header; never echo the token.
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  "https://api.notion.com/v1/users/me"
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  -H "Content-Type: application/json" -X POST "https://api.notion.com/v1/search" \
  -d '{"filter":{"property":"object","value":"page"},"page_size":20}'
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  "https://api.notion.com/v1/pages/<page-id>"
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  "https://api.notion.com/v1/blocks/<block-id>/children?page_size=50"
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  -H "Content-Type: application/json" -X POST "https://api.notion.com/v1/data_sources/<data-source-id>/query" \
  -d '{"page_size":20}'
# Writes: read the parent page first, then create or update with the exact ids.
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  -H "Content-Type: application/json" -X POST "https://api.notion.com/v1/pages" \
  -d '{"parent":{"page_id":"<page-id>"},"properties":{"title":{"title":[{"text":{"content":"<title>"}}]}}}'
curl -s -H "Authorization: Bearer $NOTION_API_TOKEN" -H "Notion-Version: 2026-12-01" \
  -H "Content-Type: application/json" -X POST "https://api.notion.com/v1/comments" \
  -d '{"parent":{"page_id":"<page-id>"},"rich_text":[{"text":{"content":"<comment>"}}]}'
```

## Safety rules

- Never print secrets: no integration token, OAuth token or page content containing credentials in output or logs.
- Least privilege: share only the pages and data sources the integration needs; prefer read-only for investigation; never use a workspace owner's token for routine work.
- Read before write: get the page, parent and block children, then create, update or comment. Show the page, parent and change and get approval before writing.
- Destructive calls (archive a page, delete a block, remove an integration) need explicit confirmation and a named target.
- Never change workspace settings, member permissions or sharing without a human owner.
- Never publish secrets, personal data or unverified claims into a page; keep the API version pinned in every request.

## Dirgha here

Dirgha gates each Notion call before it runs, records a signed receipt of the allowed or denied action, and scans shared pages for exposed credentials, public links and integrations with access beyond their team.
