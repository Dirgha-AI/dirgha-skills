---
name: saas-datacite
description: Use when an agent needs to inspect or operate DataCite - confirm the repository account and environment, search and read DOIs, create or update DOI metadata, publish a reviewed DOI, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# DataCite

DataCite is the DOI registration agency for research data and outputs. The REST API at `https://api.datacite.org/` (test `https://api.test.datacite.org/`) exposes DOIs, activities, events, providers and clients; GraphQL is at `https://api.datacite.org/graphql`. Repository accounts authenticate with Basic auth or an API key; no first-party CLI exists.

## When to use

- Confirm the repository account, prefix and test or production environment before any call.
- Search and read DOI metadata, related identifiers, activities and events.
- Create a draft DOI or a findable DOI with reviewed metadata.
- Update metadata, URL or state after review and explicit approval.
- Not for: deleting DOIs, changing another repository's DOIs, or publishing without a human owner.

## Preconditions

- Credentials come from a DataCite repository account (username and password) or API key in the environment; use the test API for tests. Never print passwords, API keys or personal data.
- Confirm the environment and account first: `curl -s -u "$DATACITE_USERNAME:$DATACITE_PASSWORD" "https://api.test.datacite.org/dois?page[size]=1"`.
- Least privilege: use a repository account scoped to the prefix and task; prefer read-only for investigation; never use a production account for tests; never publish without a human owner.
- CLI: no first-party DataCite CLI; use `curl` or a DataCite client library. API: DataCite REST API (`https://api.datacite.org/...`) and GraphQL (`https://api.datacite.org/graphql`).

## Commands

### CLI

```bash
curl -s "https://api.datacite.org/dois?query=<query>&page[size]=10" | jq '.data[] | {doi: .id, title: .attributes.titles[0].title, state: .attributes.state}'
curl -s "https://api.datacite.org/dois/<doi>" | jq '.data.attributes | {doi, titles, publisher, publicationYear, state, url}'
curl -s "https://api.datacite.org/dois/<doi>/activities" | jq '.data[] | {action, createdAt}'
curl -s "https://api.datacite.org/dois?resource-type-id=dataset&page[size]=5" | jq '.meta.total'
```

### API

```bash
# Create a draft DOI in the test environment first; never echo credentials.
curl -s -X POST "https://api.test.datacite.org/dois" \
  -u "$DATACITE_USERNAME:$DATACITE_PASSWORD" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{"data":{"type":"dois","attributes":{"prefix":"10.xxxx","titles":[{"title":"<title>"}],"publisher":"<publisher>","publicationYear":2026,"types":{"resourceTypeGeneral":"Dataset"},"url":"https://<url>"}}}'
# Publish a reviewed DOI by adding the publish event; read the draft first.
curl -s -X PUT "https://api.test.datacite.org/dois/<doi>" \
  -u "$DATACITE_USERNAME:$DATACITE_PASSWORD" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{"data":{"id":"<doi>","type":"dois","attributes":{"event":"publish","titles":[{"title":"<title>"}],"publisher":"<publisher>","publicationYear":2026,"types":{"resourceTypeGeneral":"Dataset"},"url":"https://<url>"}}}'
# GraphQL: read DOI metadata with a bounded query.
curl -s -X POST "https://api.datacite.org/graphql" -H "Content-Type: application/json" \
  -d '{"query":"{ doi(id: \"<doi>\") { id titles { title } publisher { name } } }"}'
```

## Safety rules

- Never print secrets or personal data: no password, API key, email or personal data in output or logs.
- Least privilege: use a repository account scoped to the prefix and task; prefer read-only for investigation; never use a production account for tests.
- Read before write: read the DOI, metadata and state, then create or update. Show the prefix, DOI, metadata, landing page, license and state and get approval before publishing.
- Destructive calls (publish, delete a draft, change state, update a URL) need explicit confirmation and a named target.
- Bound every query with `page[size]`, a query and a timeout; never export the full DOI inventory or personal data into a conversation or an unapproved file.
- Verify metadata, landing page, license and related identifiers before publishing; never mint a DOI for an unapproved or unlicensed output.

## Dirgha here

Dirgha gates each DataCite call before it runs, records a signed receipt of the allowed or denied action, and scans DOI metadata and state changes for missing landing pages, unapproved publishes and credentials in logs.
