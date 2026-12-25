---
name: saas-crowdstrike
description: Use when an agent needs to inspect or operate CrowdStrike Falcon - confirm the API client and cloud, read hosts, detections and incidents, contain or release a host, run a reviewed RTR command, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# CrowdStrike Falcon

CrowdStrike Falcon exposes hosts, detections, incidents, alerts and Real Time Response (RTR) through the Falcon API at `https://api.crowdstrike.com/` (region-specific clouds use other hosts). OAuth2 client credentials issue a 30-minute bearer token; FalconPy wraps the API; `falconctl` reads sensor state on a host.

## When to use

- Confirm the API client, cloud region, scopes and host before any call.
- Read hosts, detections, incidents, alerts and RTR sessions.
- Contain or lift containment on a host, or run a read-only RTR command after review and explicit approval.
- Not for: deleting hosts, changing prevention policies, running active-responder commands or isolating a production host without a human owner.

## Preconditions

- Credentials come from a Falcon API client (`client_id`, `client_secret`) with the exact scopes the task needs; tokens expire after 30 minutes. Never print client secrets, access tokens or host personal data.
- Confirm the cloud and client first: `POST https://api.crowdstrike.com/oauth2/token` and `GET /devices/queries/devices/v1?limit=1`.
- Least privilege: use a read-only API client for investigation; use a separate client with `Hosts: WRITE` only for containment; never use an administrator client for routine reads.
- CLI: `falconctl` on a host (`falconctl -g --aid`, `-g --version`) or `falconpy` Python SDK. API: CrowdStrike Falcon API (`https://api.crowdstrike.com/...`) with OAuth2 bearer tokens.

## Commands

### CLI

```bash
falconctl -g --aid
falconctl -g --version
falconctl -g --rfm-state
python3 -m pip install falconpy
python3 -c '
import os
from falconpy import Hosts
hosts = Hosts(client_id=os.environ["FALCON_CLIENT_ID"], client_secret=os.environ["FALCON_CLIENT_SECRET"])
print(hosts.query_devices_by_filter(limit=10))
'
```

### API

```bash
# OAuth2 token: use env vars; never echo the secret or token.
curl -s -X POST "https://api.crowdstrike.com/oauth2/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$FALCON_CLIENT_ID&client_secret=$FALCON_CLIENT_SECRET" | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" \
  "https://api.crowdstrike.com/devices/queries/devices/v1?limit=10"
curl -s -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" \
  "https://api.crowdstrike.com/devices/entities/devices/v2?ids=<device-id>"
curl -s -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" \
  "https://api.crowdstrike.com/detects/queries/detects/v1?limit=10"
curl -s -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" \
  "https://api.crowdstrike.com/incidents/queries/incidents/v1?limit=10"
# Contain a host after reading it and getting approval; release with lift_containment.
curl -s -X POST -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"ids":["<device-id>"]}' \
  "https://api.crowdstrike.com/devices/entities/devices-actions/v2?action_name=contain"
curl -s -X POST -H "Authorization: Bearer $FALCON_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"ids":["<device-id>"]}' \
  "https://api.crowdstrike.com/devices/entities/devices-actions/v2?action_name=lift_containment"
# RTR: init a session and run a read-only command through FalconPy.
python3 -c '
import os
from falconpy import RealTimeResponse
rtr = RealTimeResponse(client_id=os.environ["FALCON_CLIENT_ID"], client_secret=os.environ["FALCON_CLIENT_SECRET"])
session = rtr.init_session(body={"device_id": "<device-id>"})
print(session.get("body", {}).get("resources", [{}])[0].get("session_id"))
'
```

## Safety rules

- Never print secrets: no client secret, access token, host personal data or detection contents in output or logs.
- Least privilege: use a read-only API client for investigation; use a separate client with `Hosts: WRITE` only for containment; never use an administrator client for routine reads.
- Read before write: read the host, detection or incident, then act. Show the host, action, reason and expected impact and get approval before containment or any RTR command.
- Destructive calls (contain, lift containment, active-responder RTR commands, delete a host, change a policy) need explicit confirmation and a named target.
- Bound every query with `limit`, a filter and a timeout; never export the full host inventory or detection data into a conversation or an unapproved file.
- Treat host and detection data as sensitive; log only host IDs and status codes, redact before sharing and never run active-responder commands without a human owner.

## Dirgha here

Dirgha gates each CrowdStrike Falcon call before it runs, records a signed receipt of the allowed or denied action, and scans API clients, containment actions and RTR commands for over-broad scopes, unapproved isolation and host data leaving the boundary.
