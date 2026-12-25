---
name: saas-sumo-logic
description: Use when an agent needs to inspect or operate Sumo Logic - confirm the deployment and access key, run bounded search jobs, read monitors, dashboards, collectors or users, call the Sumo Logic API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Sumo Logic

Sumo Logic ingests, indexes and searches logs and metrics through the Sumo Logic API. Search is job-based: create a bounded job, poll its status, page through messages or records, and delete the job when done. An agent confirms the deployment endpoint and access key scope before any call.

## When to use

- Confirm the deployment endpoint and access key scope before any call.
- Run a bounded search job for an incident or audit question and page through results.
- Read monitors, dashboards, collectors, users, roles and health events.
- Create or update a reviewed monitor or dashboard after approval.
- Not for: deleting data, changing retention or ingest budgets, or editing admin roles without a human owner.

## Preconditions

- Credentials come from a Sumo Logic access ID and access key in the environment (HTTP Basic auth); never print the access key, session cookie or log content containing personal data.
- Confirm the deployment endpoint and identity first: `GET /api/v1/roles?limit=1` and `GET /api/v1/users?limit=1` against `https://api.<deployment>.sumologic.com/api/v1/...`; US1 uses `https://api.sumologic.com/api/v1/...`.
- Least privilege: use an access key scoped to the exact role and capabilities the task needs (`Run Log Search`, read access); prefer read-only for investigation.
- CLI: `curl` and `jq` against the Sumo Logic API, or the Live Tail CLI (`livetail`) for a bounded live tail. API: Sumo Logic API (`https://api.<deployment>.sumologic.com/api/v1/...` and `/api/v2/...`) with HTTP Basic auth.

## Commands

### CLI

```bash
# Access ID and key are passed with curl --user; never echo them.
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v1/roles?limit=1"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v1/monitors?limit=20"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v2/dashboards?limit=20"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v1/healthEvents?limit=20"
# Search job: create, poll, page, then delete.
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.sumologic.com/api/v2/search/jobs" \
  -d '{"query":"_sourceCategory=<category> | limit 20","from":"2026-01-01T00:00:00","to":"2026-01-01T01:00:00","timezone":"UTC"}'
```

### API

```bash
# Poll the job status and page through messages or records; bound every request.
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v2/search/jobs/<job-id>"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v2/search/jobs/<job-id>/messages?offset=0&limit=20"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v2/search/jobs/<job-id>/records?offset=0&limit=20"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" -X DELETE \
  "https://api.sumologic.com/api/v2/search/jobs/<job-id>"
# Writes: read the monitor first, edit a reviewed copy, then show the change and get approval.
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" \
  "https://api.sumologic.com/api/v1/monitors/<monitor-id>"
curl -s --user "$SUMO_ACCESS_ID:$SUMO_ACCESS_KEY" -H "Content-Type: application/json" \
  -X PUT "https://api.sumologic.com/api/v1/monitors/<monitor-id>" \
  --data-binary @monitor.json
```

## Safety rules

- Never print secrets: no access key, session cookie, bearer token or log content containing personal data in output or logs.
- Least privilege: use an access key scoped to the exact role and capabilities; prefer read-only for investigation; never use an admin key for routine work.
- Read before write: get/list, then show the monitor, dashboard or job change and get approval before create, update or delete.
- Destructive calls (delete monitor, dashboard, collector or search job, change retention or ingest budget) need explicit confirmation and a named target.
- Bound every search job with `from`, `to` and a query `limit`; poll at 20-30 second intervals, page with `offset` and `limit`, and delete the job when done.
- Treat logs as sensitive; redact personal data and tokens before quoting results.

## Dirgha here

Dirgha gates each Sumo Logic call before it runs, records a signed receipt of the allowed or denied action, and scans access keys, monitors and search queries for over-broad scopes, exposed secrets and unbounded reads.
