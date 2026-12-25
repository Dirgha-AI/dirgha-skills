---
name: saas-datadog
description: Use when an agent needs to inspect or change Datadog - search logs, query metrics, read monitors, dashboards or incidents, use the Pup CLI or Datadog API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Datadog

Datadog collects metrics, logs, traces and events and exposes them through the Datadog API and the `pup` CLI. An agent investigating an incident reads first; monitor, dashboard and incident changes are writes.

## When to use

- Search logs, query metrics, read events and inspect monitors or dashboards.
- Check an incident, its timeline and affected services.
- Create or update a monitor, dashboard or incident after review.
- Not for: deleting monitors or dashboards, changing org-wide retention or billing, or muting alerts without a human owner.

## Preconditions

- Credentials come from `pup auth login` (OAuth) or `DD_API_KEY` and `DD_APPLICATION_KEY` in the environment. Never print API keys, application keys or OAuth tokens.
- Confirm the site and identity first: `GET https://api.<site>/api/v1/validate` (or `pup auth login` when not authenticated).
- Least privilege: use an application key scoped to the task; prefer read-only for investigation.
- CLI: Datadog Pup (`pup --version`). API: Datadog API (`https://api.datadoghq.com` or the org's site).

## Commands

### CLI

```bash
pup --version
pup auth login
pup monitors list --tags="team:<team>"
pup logs search --query="status:error service:<service>" --from="1h" --limit=50
pup metrics query --query="avg:system.cpu.user{*}" --from="1h"
pup events search --query="@user.id:<id>"
pup dashboards get "<dashboard-id>"
```

### API

```bash
# Use DD-API-KEY and DD-APPLICATION-KEY headers; never echo either key.
curl -s -H "DD-API-KEY: $DD_API_KEY" -H "DD-APPLICATION-KEY: $DD_APP_KEY" \
  "https://api.datadoghq.com/api/v1/validate"
curl -s -H "DD-API-KEY: $DD_API_KEY" -H "DD-APPLICATION-KEY: $DD_APP_KEY" \
  "https://api.datadoghq.com/api/v1/query?query=avg:system.cpu.user{*}&from=<epoch>&to=<epoch>"
curl -s -H "DD-API-KEY: $DD_API_KEY" -H "DD-APPLICATION-KEY: $DD_APP_KEY" \
  -H "Content-Type: application/json" -X POST "https://api.datadoghq.com/api/v2/logs/events/search" \
  -d '{"filter":{"query":"service:<service> status:error","from":"now-15m","to":"now"},"page":{"limit":20}}'
curl -s -H "DD-API-KEY: $DD_API_KEY" -H "DD-APPLICATION-KEY: $DD_APP_KEY" \
  "https://api.datadoghq.com/api/v1/monitor"
```

## Safety rules

- Never print secrets: no API key, application key, OAuth token or webhook URL with credentials in output or logs.
- Least privilege: use a scoped application key; read-only for investigation; never share an org-wide admin key with an agent.
- Read before write: search/query/get, then create or update. Show the monitor, dashboard or incident change and get approval before writing.
- Destructive calls (delete monitor, delete dashboard, mute or resolve an incident) need explicit confirmation and a named target.
- Never change log retention, billing settings or org-wide access; never disable a monitor to silence an alert without a human owner.
- Bound every query with a time range and a limit; redact sensitive log fields before quoting them.

## Dirgha here

Dirgha gates Datadog queries, monitor changes and alert actions before they run, records a signed receipt of each allowed or denied action, and scans telemetry configuration for exposed keys and missing audit coverage.
