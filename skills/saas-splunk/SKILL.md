---
name: saas-splunk
description: Use when an agent needs to inspect or operate Splunk - run bounded SPL searches, read indexes, users or server info, use the Splunk CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Splunk

Splunk indexes machine data and exposes search, index, user and configuration operations through the Splunk CLI and the REST API on the management port. Searches are jobs: create a bounded job, read its results, and never leave an unbounded search running.

## When to use

- Run a bounded SPL search for an incident or audit question.
- Read index, user, role, app and server information.
- Inspect saved searches, alerts and forwarder health.
- Not for: deleting indexes or data, changing retention, or editing admin roles without a human owner.

## Preconditions

- Credentials come from a Splunk authentication token or a least-privilege user in the environment. Never print tokens, passwords or session keys.
- Confirm the server and identity first: `splunk status` or `GET /services/server/info` and `GET /services/authentication/current-context`.
- Least privilege: use a role scoped to the indexes and capabilities the task needs; read-only for investigation.
- CLI: `splunk` on the Splunk host. API: Splunk REST API (`https://<host>:8089/services/...`) with a bearer token.

## Commands

### CLI

```bash
splunk status
splunk search 'index=<index> sourcetype=<sourcetype> | head 20' -earliest_time -15m -latest_time now
splunk list user
splunk list role
splunk list index
splunk list saved-search
```

### API

```bash
# Use a bearer token; never echo it. Bound every search with earliest/latest and a limit.
curl -s -H "Authorization: Bearer $SPLUNK_TOKEN" \
  "https://<host>:8089/services/server/info?output_mode=json"
curl -s -H "Authorization: Bearer $SPLUNK_TOKEN" \
  "https://<host>:8089/services/data/indexes?output_mode=json"
curl -s -H "Authorization: Bearer $SPLUNK_TOKEN" \
  -X POST "https://<host>:8089/services/search/jobs" \
  -d 'search=search index=<index> | head 20' -d 'earliest_time=-15m' -d 'latest_time=now' -d 'output_mode=json'
curl -s -H "Authorization: Bearer $SPLUNK_TOKEN" \
  "https://<host>:8089/services/search/jobs/<sid>/results?output_mode=json&count=20"
# HEC ingest uses POST /services/collector/event on port 8088; never log the HEC token.
```

## Safety rules

- Never print secrets: no bearer token, HEC token, admin password or session key in output or logs.
- Least privilege: use a role scoped to the indexes and capabilities needed; read-only for investigation; never use the `admin` account for routine work.
- Read before write: search/get, then create or update. Show the saved search, alert or config change and get approval before writing.
- Destructive calls (delete index, delete saved search, remove user or role, change retention) need explicit confirmation and a named target.
- Bound every search with `earliest_time`, `latest_time` and a result limit; never run an all-time search on a production index.
- Never disable audit logging or change forwarder configuration without a human owner; redact sensitive fields before quoting results.

## Dirgha here

Dirgha gates Splunk searches, saved-search changes and alert actions before they run, records a signed receipt of each allowed or denied action, and scans Splunk configuration for exposed tokens and missing audit coverage.
