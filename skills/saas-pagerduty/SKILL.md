---
name: saas-pagerduty
description: Use when an agent needs to inspect or operate PagerDuty - confirm the account and user, read incidents, services, schedules and on-call rotations, call the PagerDuty REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# PagerDuty

PagerDuty manages incidents, services, escalation policies, schedules and on-call rotations. The `pd` CLI from PagerDuty's `go-pagerduty` client covers read commands; incident updates, notes and configuration changes go through the PagerDuty REST API v2.

## When to use

- Confirm the PagerDuty account, user and time range before reading incidents.
- Read incidents, services, schedules, escalation policies and on-call rotations.
- Acknowledge, resolve, reassign or comment on an incident after review.
- Not for: deleting services or schedules, changing escalation policies or paging a human without a human owner.

## Preconditions

- Credentials come from a PagerDuty API key in the environment or a scoped OAuth app token. Never print the API key, OAuth token or integration key.
- Confirm the account and user first: `GET https://api.pagerduty.com/users/me`.
- Least privilege: use a read-only API key for investigation and a scoped OAuth app for writes; never use an account-wide admin key for routine work.
- CLI: PagerDuty CLI (`pd --help`, from `PagerDuty/go-pagerduty`). API: PagerDuty REST API v2 (`https://api.pagerduty.com/...`).

## Commands

### CLI

```bash
pd --help
pd incident list --team-id <team-id>
pd service list --query "<service>"
pd schedule list --query "<schedule>"
pd escalation-policy list --query "<policy>"
pd oncall list --earliest
pd maintenance-window list
pd analytics incident show --help
```

### API

```bash
# PagerDuty uses Token auth and the v2 Accept header; never echo the API key.
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" \
  "https://api.pagerduty.com/users/me"
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" \
  "https://api.pagerduty.com/incidents?statuses[]=triggered&limit=20"
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" \
  "https://api.pagerduty.com/incidents/<incident-id>"
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" \
  "https://api.pagerduty.com/incidents/<incident-id>/log_entries"
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" \
  "https://api.pagerduty.com/oncalls?earliest=true"
# Writes: read the incident first; updates need the From header of a valid user.
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" -H "From: <user-email>" \
  -H "Content-Type: application/json" -X PUT "https://api.pagerduty.com/incidents/<incident-id>" \
  -d '{"incident":{"type":"incident_reference","status":"acknowledged"}}'
curl -s -H "Authorization: Token token=$PAGERDUTY_API_KEY" \
  -H "Accept: application/vnd.pagerduty+json;version=2" -H "From: <user-email>" \
  -H "Content-Type: application/json" -X POST "https://api.pagerduty.com/incidents/<incident-id>/notes" \
  -d '{"note":{"content":"<note>"}}'
```

## Safety rules

- Never print secrets: no API key, OAuth token, integration key or user email beyond the From header in output or logs.
- Least privilege: use a read-only API key for investigation and a scoped OAuth app for writes; never use an account-wide admin key for routine work.
- Read before write: read the incident, its log entries and the current assignee, then acknowledge, resolve, reassign or comment. Show the incident, action and reason and get approval before writing.
- Destructive calls (resolve an incident, delete a service or schedule, remove an escalation policy) need explicit confirmation and a named target.
- Never page a human, change escalation policies or schedules, or silence a service without a human owner.
- Treat incident details, log entries and user contact data as sensitive; redact before quoting.

## Dirgha here

Dirgha gates each PagerDuty call before it runs, records a signed receipt of the allowed or denied action, and scans services and escalation policies for missing owners, unacknowledged alerts and over-broad API keys.
