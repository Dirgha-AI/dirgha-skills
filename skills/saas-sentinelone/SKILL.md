---
name: saas-sentinelone
description: Use when an agent needs to inspect or operate SentinelOne - confirm the management console and API token, read agents, threats and activities, isolate or reconnect an endpoint, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SentinelOne

SentinelOne's Management API v2.1 at `https://<management-console>/web/api/v2.1/` exposes agents, threats, activities, sites, groups and response actions; requests use an `Authorization: ApiToken <token>` header. `sentinelctl` is the on-host CLI for agent status and configuration. No first-party CLI exists for the management API.

## When to use

- Confirm the management console, API token scope and site before any call.
- Read agents, threats, activities, sites, groups and installed software.
- Disconnect an endpoint from the network or reconnect it after review and explicit approval.
- Not for: uninstalling agents, deleting sites, changing policies or isolating a production endpoint without a human owner.

## Preconditions

- Credentials come from a SentinelOne API token in `SENTINELONE_API_TOKEN`; scope the token to the site and role the task needs. Never print the token or endpoint personal data.
- Confirm the console and token first: `curl -s -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" "https://<management-console>/web/api/v2.1/agents?limit=1"`.
- Least privilege: use a read-only role for investigation; use a separate role with `Endpoints.reconnectToNetwork` or disconnect permission only for response; never use a global admin token for routine reads.
- CLI: `sentinelctl` on a host (`sentinelctl status`, `sentinelctl management status`). API: SentinelOne Management API v2.1 (`https://<management-console>/web/api/v2.1/...`).

## Commands

### CLI

```bash
sentinelctl status
sentinelctl version
sentinelctl management status
sentinelctl config --list
```

### API

```bash
# Management API: read agents, threats and activities; never echo the token.
curl -s -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" \
  "https://<management-console>/web/api/v2.1/agents?limit=10"
curl -s -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" \
  "https://<management-console>/web/api/v2.1/agents?computerName=<hostname>"
curl -s -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" \
  "https://<management-console>/web/api/v2.1/threats?limit=10"
curl -s -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" \
  "https://<management-console>/web/api/v2.1/activities?limit=10"
# Disconnect an endpoint from the network after reading it and getting approval; reconnect with connect.
curl -s -X POST -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"filter":{"ids":["<agent-id>"]}}' \
  "https://<management-console>/web/api/v2.1/agents/actions/disconnect"
curl -s -X POST -H "Authorization: ApiToken $SENTINELONE_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"filter":{"ids":["<agent-id>"]}}' \
  "https://<management-console>/web/api/v2.1/agents/actions/connect"
```

## Safety rules

- Never print secrets: no API token, endpoint personal data, threat contents or file paths in output or logs.
- Least privilege: use a read-only role for investigation; use a separate role with `Endpoints.reconnectToNetwork` or disconnect permission only for response; never use a global admin token for routine reads.
- Read before write: read the agent, threat or activity, then act. Show the endpoint, action, reason and expected impact and get approval before disconnecting or reconnecting.
- Destructive calls (disconnect, decommission, uninstall, change a policy, delete a site) need explicit confirmation and a named target.
- Bound every query with `limit`, a filter and a timeout; never export the full endpoint inventory or threat data into a conversation or an unapproved file.
- Treat endpoint and threat data as personal data; log only agent IDs and status codes, redact before sharing and never isolate a production endpoint without a human owner.

## Dirgha here

Dirgha gates each SentinelOne call before it runs, records a signed receipt of the allowed or denied action, and scans API tokens, endpoint actions and threat queries for over-broad roles, unapproved isolation and endpoint data leaving the boundary.
