---
name: saas-orcid
description: Use when an agent needs to inspect or operate ORCID - confirm the ORCID iD and API environment, read public records, search the registry, update a member record with OAuth, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# ORCID

ORCID provides persistent identifiers for researchers and an open registry of records. The Public API (`https://pub.orcid.org/v3.0/`) reads public records and search; the Member API (`https://api.orcid.org/v3.0/`) writes with OAuth 2.0 tokens; sandbox hosts are `https://pub.sandbox.orcid.org/v3.0/` and `https://api.sandbox.orcid.org/v3.0/`. No first-party CLI exists; use `curl` or an ORCID client library.

## When to use

- Confirm the ORCID iD, environment (production or sandbox) and scopes before any call.
- Read a public record, person, works, employments, educations, fundings and peer reviews.
- Search the registry with a bounded query.
- Add or update a work, employment or funding on a member record after review and explicit approval.
- Not for: editing another person's record without consent, deleting works, or bulk-harvesting personal data.

## Preconditions

- Credentials come from an ORCID OAuth 2.0 client (public API client credentials for public reads; member API authorization code for writes) in the environment. Never print client secrets, access tokens or personal data.
- Confirm the environment and iD first: `curl -s -H "Accept: application/json" "https://pub.orcid.org/v3.0/<orcid-id>/record"`.
- Least privilege: use `/read-public` for public reads and `/authenticate` or `/activities/update` only for the task; prefer read-only; use the sandbox for tests; never use a member token for routine reads.
- CLI: no first-party ORCID CLI; use `curl` or an ORCID client library. API: ORCID Public API and Member API v3.0 (`https://pub.orcid.org/v3.0/`, `https://api.orcid.org/v3.0/`).

## Commands

### CLI

```bash
curl -s -H "Accept: application/json" "https://pub.orcid.org/v3.0/<orcid-id>/record" | jq '{orcid: ."orcid-identifier".path, name: .person.name}'
curl -s -H "Accept: application/json" "https://pub.orcid.org/v3.0/<orcid-id>/works" | jq '.group[] | .["work-summary"][0] | {title: .title.title.value, type, "publication-date"}'
curl -s -H "Accept: application/json" "https://pub.orcid.org/v3.0/<orcid-id>/employments" | jq '.affiliation-group'
curl -s -H "Accept: application/json" "https://pub.orcid.org/v3.0/expanded-search/?q=<query>&rows=10" | jq '.expanded-result[] | {orcid: ."orcid-id", name: ."given-names"}'
```

### API

```bash
# Public API token: client credentials with /read-public; never echo the secret.
curl -s -X POST "https://orcid.org/oauth/token" \
  -H "Accept: application/json" -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$ORCID_CLIENT_ID&client_secret=$ORCID_CLIENT_SECRET&grant_type=client_credentials&scope=/read-public"
# Member API: add a reviewed work with a member token; read the record first.
curl -s -X POST "https://api.orcid.org/v3.0/<orcid-id>/work" \
  -H "Authorization: Bearer $ORCID_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"title":{"title":{"value":"<work-title>"}},"type":"journal-article","external-ids":{"external-id":[{"external-id-type":"doi","external-id-value":"<doi>","external-id-relationship":"self"}]}}'
curl -s -H "Authorization: Bearer $ORCID_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.orcid.org/v3.0/<orcid-id>/works"
```

## Safety rules

- Never print secrets or personal data: no client secret, access token, email, address or researcher personal data in output or logs.
- Least privilege: use `/read-public` for public reads and `/authenticate` or `/activities/update` only for the task; prefer read-only; use the sandbox for tests.
- Read before write: read the record and the target section, then write. Show the ORCID iD, section, change and source and get approval before adding or updating a work, employment or funding.
- Destructive calls (delete a work, revoke a token, change visibility, edit another person's record) need explicit confirmation, a named target and the record owner's consent.
- Bound every search and read with `rows`, a query and a timeout; never bulk-harvest the registry or export personal data into a conversation or an unapproved file.
- Treat researcher records as personal data; log only ORCID iDs and status codes, redact before sharing and never send personal data to a third-party model or service without approval.

## Dirgha here

Dirgha gates each ORCID call before it runs, records a signed receipt of the allowed or denied action, and scans tokens, scopes and writes for over-broad access, unconsented edits and personal data leaving the boundary.
