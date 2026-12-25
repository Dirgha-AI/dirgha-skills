---
name: saas-greenhouse
description: Use when an agent needs to inspect or operate Greenhouse - confirm the Harvest v3 credentials and scopes, read jobs, candidates, applications and job posts, call the Harvest or Job Board API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Greenhouse

Greenhouse Recruiting exposes jobs, candidates, applications, job posts, offers and users through the Harvest API v3 with OAuth 2.0 client credentials, and publishes open jobs through the Job Board API. Greenhouse ships no first-party CLI; the API is called with `curl` or an HTTP client.

## When to use

- Confirm the Greenhouse account, Harvest v3 credentials and scopes before any call.
- Read jobs, candidates, applications, job posts, offers and users; search candidates and applications.
- Read the public Job Board for a board token.
- Create or update a candidate, application or job after review and explicit approval.
- Not for: rejecting or hiring candidates, deleting records, or changing account or API settings without a human owner.

## Preconditions

- Credentials come from Harvest v3 OAuth credentials (`GREENHOUSE_CLIENT_ID` and `GREENHOUSE_CLIENT_SECRET`) exchanged at `POST https://auth.greenhouse.io/token` with `grant_type=client_credentials` and `sub=<user-id>`; the Job Board API needs only the board token. Never print the client secret, access token or candidate personal data.
- Confirm the account and token first: `POST https://auth.greenhouse.io/token`, then `GET https://harvest.greenhouse.io/v3/jobs?per_page=1`.
- Least privilege: use an integration service user (ISU) with the minimum scopes and a Site Admin only where list endpoints require it; prefer read-only for investigation.
- CLI: no first-party Greenhouse CLI; use `curl` or an HTTP client. API: Harvest API v3 (`https://harvest.greenhouse.io/v3/...`) and Job Board API (`https://boards-api.greenhouse.io/v1/boards/<board-token>/jobs`).

## Commands

### CLI

```bash
# No first-party Greenhouse CLI: use curl or an HTTP client with a scoped token.
curl -s -X POST "https://auth.greenhouse.io/token" \
  -u "$GREENHOUSE_CLIENT_ID:$GREENHOUSE_CLIENT_SECRET" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&sub=$GREENHOUSE_USER_ID" | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/jobs?per_page=10" | jq '.[] | {id, name, status}'
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/candidates?per_page=10" | jq '.[] | {id, first_name, last_name}'
curl -s "https://boards-api.greenhouse.io/v1/boards/<board-token>/jobs" | jq '.jobs[] | {id, title}'
```

### API

```bash
# Use a scoped Harvest v3 token; never echo the client secret, token or candidate data.
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/jobs"
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/candidates?per_page=10"
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/applications?per_page=10"
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" \
  "https://harvest.greenhouse.io/v3/job_posts?per_page=10"
# Writes: read the candidate or job first; show the change and get approval.
curl -s -H "Authorization: Bearer $GREENHOUSE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://harvest.greenhouse.io/v3/applications" \
  -d '{"candidate_id":<candidate-id>,"job_id":<job-id>}'
```

## Safety rules

- Never print secrets: no client secret, access token, candidate personal data, offer or compensation data in output or logs.
- Least privilege: use an integration service user with the minimum scopes; prefer read-only for investigation; never use an administrator token for routine reads.
- Read before write: read the candidate, application or job, show the change and reason, and get explicit human approval before writing.
- Destructive calls (reject, hire, delete, change an offer or stage) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `per_page` and cursor pagination; never export the full candidate list into a conversation or an unapproved file.
- Treat candidate data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Greenhouse call before it runs, records a signed receipt of the allowed or denied action, and scans Harvest scopes and candidate writes for over-broad access, unmasked personal data and stage changes without an owner.
