---
name: saas-prometheus
description: Use when an agent needs to inspect Prometheus - confirm the server and time range, run bounded PromQL queries, read targets, rules and alerts, validate configuration, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Prometheus

Prometheus scrapes metrics and evaluates alerting and recording rules; its HTTP API serves PromQL queries, targets, rules and alerts. The `promtool` CLI validates configuration and rules and runs queries against a server.

## When to use

- Confirm the Prometheus server, time range and query before reading metrics.
- Run bounded instant or range PromQL queries, list series, labels and targets.
- Read alerting and recording rules and active alerts; validate a rule or config file.
- Not for: deleting series, reloading configuration or changing scrape targets without a human owner.

## Preconditions

- Credentials come from the server URL and, where configured, a bearer token or basic auth in the environment. Never print the token, password or remote-write URL credentials.
- Confirm the server first: `GET <prometheus-url>/-/healthy` and `GET <prometheus-url>/api/v1/status/buildinfo`.
- Least privilege: use read-only API access; the admin API and lifecycle reload are disabled by default and must stay that way for routine work.
- CLI: `promtool --version`. API: Prometheus HTTP API (`<prometheus-url>/api/v1/...`).

## Commands

### CLI

```bash
promtool --version
promtool check config <prometheus.yml>
promtool check rules <rules.yml>
promtool query instant <prometheus-url> 'up'
promtool query range <prometheus-url> 'rate(http_requests_total[5m])' \
  --start=<rfc3339-start> --end=<rfc3339-end> --step=1m
promtool query series <prometheus-url> --match='{job="<job>"}'
promtool query labels <prometheus-url> job
promtool test rules <rules-test.yml>
```

### API

```bash
# Use the server URL and any configured auth header; never echo credentials.
curl -s "<prometheus-url>/-/healthy"
curl -s "<prometheus-url>/api/v1/query?query=up&time=<rfc3339>"
curl -s "<prometheus-url>/api/v1/query_range?query=rate(http_requests_total%5B5m%5D)&start=<rfc3339-start>&end=<rfc3339-end>&step=60s"
curl -s "<prometheus-url>/api/v1/series?match[]={job=\"<job>\"}"
curl -s "<prometheus-url>/api/v1/labels"
curl -s "<prometheus-url>/api/v1/label/job/values"
curl -s "<prometheus-url>/api/v1/targets"
curl -s "<prometheus-url>/api/v1/rules"
curl -s "<prometheus-url>/api/v1/alerts"
curl -s "<prometheus-url>/api/v1/status/config"
# Admin API is disabled by default; delete_series and reload are destructive writes.
```

## Safety rules

- Never print secrets: no bearer token, basic auth password or remote-write URL credentials in output or logs.
- Least privilege: use read-only API access; never enable the admin API or lifecycle reload for routine work.
- Read before write: validate config and rules with `promtool`, read the current rule or target, then change. Show the file, rule and change and get approval before writing.
- Destructive calls (delete series, reload configuration, drop data) need explicit confirmation and a named target.
- Bound every query with a time range, a step and a specific selector; never run an unbounded regex over all series.
- Treat metric labels as potentially sensitive; redact user identifiers before quoting results.

## Dirgha here

Dirgha gates each Prometheus call before it runs, records a signed receipt of the allowed or denied action, and scans scrape and rule configuration for unauthenticated endpoints, missing alert rules and exposed admin APIs.
