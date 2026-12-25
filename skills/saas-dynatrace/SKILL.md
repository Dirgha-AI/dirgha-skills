---
name: saas-dynatrace
description: Use when an agent needs to inspect or operate Dynatrace - confirm the environment and token scope, read entities, problems, metrics or logs, run dtctl or API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Dynatrace

Dynatrace exposes entities, problems, metrics, logs, SLOs, workflows and settings through the `dtctl` CLI, the Environment API v2 and the Grail DQL query API. An agent confirms the environment, token scope and context before reading or changing anything.

## When to use

- Confirm the environment, context and token scopes before any call.
- Read entities, problems, metrics, logs, SLOs, dashboards and settings.
- Run a bounded DQL query or a metrics query for an incident.
- Apply a reviewed workflow, dashboard or settings change after approval.
- Not for: deleting Grail buckets, changing IAM or platform tokens, or editing tenant-wide settings without a human owner.

## Preconditions

- Credentials come from a `dtctl` context (`dtctl auth login`) or an API token in the environment; never print the API token, OAuth client secret or platform token.
- Confirm the environment and identity first: `dtctl doctor`, `dtctl get settings-schemas | head`, and `GET /api/v2/activeGates` or `GET /api/v2/entities?pageSize=1`.
- Least privilege: use a token scoped to the exact environment and read scopes (`entities.read`, `problems.read`, `metrics.read`, `logs.read`); prefer read-only for investigation.
- CLI: `dtctl` (`dtctl version`). API: Environment API v2 (`https://<env-id>.live.dynatrace.com/api/v2/...`) with `Authorization: Api-Token $DT_API_TOKEN`; Grail/DQL through `dtctl query` or the platform query API.

## Commands

### CLI

```bash
dtctl version
dtctl doctor
dtctl get workflows -o json
dtctl get dashboards -o json
dtctl get slos -o json
dtctl get settings-schemas | head
dtctl query "fetch logs | limit 10"
dtctl query "fetch logs | filter loglevel == \"ERROR\" | limit 20"
dtctl query "timeseries avg(dt.host.cpu.usage), by: {dt.entity.host} | limit 5"
# Writes: read the workflow or dashboard first; preview the change and get approval.
dtctl apply -f workflow.yaml --dry-run
dtctl apply -f workflow.yaml
```

### API

```bash
# Environment API v2: API token with read scopes; never echo it.
curl -s -H "Authorization: Api-Token $DT_API_TOKEN" \
  "https://<env-id>.live.dynatrace.com/api/v2/entities?entitySelector=type(\"HOST\")&pageSize=10"
curl -s -H "Authorization: Api-Token $DT_API_TOKEN" \
  "https://<env-id>.live.dynatrace.com/api/v2/problems?from=now-24h&pageSize=10"
curl -s -H "Authorization: Api-Token $DT_API_TOKEN" \
  "https://<env-id>.live.dynatrace.com/api/v2/metrics/query?metricSelector=builtin:host.cpu.usage&from=now-1h&resolution=5m"
curl -s -H "Authorization: Api-Token $DT_API_TOKEN" \
  "https://<env-id>.live.dynatrace.com/api/v2/activeGates"
curl -s -H "Authorization: Api-Token $DT_API_TOKEN" \
  "https://<env-id>.live.dynatrace.com/api/v2/settings/objects?schemaIds=builtin:alerting.profile&pageSize=10"
# Log ingest: read the payload and redact secrets before sending.
curl -s -X POST -H "Authorization: Api-Token $DT_API_TOKEN" -H "Content-Type: application/json" \
  "https://<env-id>.live.dynatrace.com/api/v2/logs/ingest" \
  -d '[{"content":"<message>","loglevel":"INFO"}]'
```

## Safety rules

- Never print secrets: no API token, OAuth client secret, platform token or log content containing personal data in output or logs.
- Least privilege: use a token scoped to the exact environment and read scopes; prefer read-only for investigation; never use an all-scopes token for routine work.
- Read before write: get/describe, then `dtctl apply --dry-run`, then show the change and get approval before apply, create or delete.
- Destructive calls (delete workflow, dashboard, SLO, Grail bucket or settings object, change notification or token settings) need explicit confirmation and a named target.
- Bound every query with a time range and `limit`; never run an unbounded DQL or metrics query over a long window on production.
- Treat logs and traces as sensitive; redact personal data and tokens before quoting or ingesting.

## Dirgha here

Dirgha gates each Dynatrace call before it runs, records a signed receipt of the allowed or denied action, and scans tokens, settings and ingest payloads for over-broad scopes, exposed secrets and missing audit coverage.
