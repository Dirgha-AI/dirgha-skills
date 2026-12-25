---
name: saas-fivetran
description: Use when an agent needs to inspect or operate Fivetran - confirm the account and group, read connections, schemas and sync status, trigger or pause a sync, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Fivetran

Fivetran replicates data from sources into warehouses through connections grouped by destination. The REST API at `https://api.fivetran.com/v1/` uses HTTP Basic auth with an API key and secret; the Connector SDK (`fivetran-connector-sdk`) provides `fivetran debug` and `fivetran deploy` for custom connectors. No first-party CLI exists for the management API.

## When to use

- Confirm the account, group, destination and connection before any call.
- Read connections, schemas, tables, sync status, logs and metadata.
- Trigger a sync or resync, or pause and resume a connection after review and explicit approval.
- Test a custom connector locally with the Connector SDK.
- Not for: deleting connections or destinations, changing credentials, or triggering a production resync without a human owner.

## Preconditions

- Credentials come from a Fivetran API key and secret in the environment (`FIVETRAN_API_KEY`, `FIVETRAN_API_SECRET`); use a scoped key. Never print the key, secret, connection config credentials or replicated data.
- Confirm the account and connections first: `curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/groups"` and `GET /v1/connections?limit=10`.
- Least privilege: use a read-only API key for investigation; use a separate key with write permission only for sync control; never use an account admin key for routine reads.
- CLI: `fivetran` from `fivetran-connector-sdk` (`fivetran debug --configuration configuration.json`, `fivetran deploy`). API: Fivetran REST API (`https://api.fivetran.com/v1/...`) with HTTP Basic auth.

## Commands

### CLI

```bash
python3 -m pip install fivetran-connector-sdk
fivetran --help
fivetran debug --configuration configuration.json
fivetran deploy --help
```

### API

```bash
# REST API: read groups, destinations and connections; never echo the secret.
curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/groups" | jq '.data.items[] | {id, name}'
curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/destinations" | jq '.data.items[] | {id, group_id, service}'
curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/connections?limit=10" | jq '.data.items[] | {id, schema, sync_state: .status.sync_state, paused}'
curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/connections/<connection-id>" | jq '.data | {id, schema, status, paused}'
curl -s -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/connections/<connection-id>/schemas" | jq '.data.schemas[].name'
# Sync control: read the connection first; show the action and get approval.
curl -s -X POST -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" "https://api.fivetran.com/v1/connections/<connection-id>/sync"
curl -s -X PATCH -u "$FIVETRAN_API_KEY:$FIVETRAN_API_SECRET" -H "Content-Type: application/json" \
  -d '{"paused":true}' "https://api.fivetran.com/v1/connections/<connection-id>"
```

## Safety rules

- Never print secrets: no API key, API secret, connection config credentials or replicated data in output or logs.
- Least privilege: use a read-only API key for investigation; use a separate key with write permission only for sync control; never use an account admin key for routine reads.
- Read before write: read the connection, schema and sync status, then act. Show the connection, action, reason and expected sync impact and get approval before a sync, resync or pause.
- Destructive calls (delete a connection or destination, resync, change credentials, pause a production sync) need explicit confirmation and a named target.
- Bound every query with `limit`, a cursor and a timeout; never export the full connection inventory or replicated data into a conversation or an unapproved file.
- Treat connection configs and replicated data as sensitive; log only connection IDs and status codes, redact before sharing and never print connector credentials.

## Dirgha here

Dirgha gates each Fivetran call before it runs, records a signed receipt of the allowed or denied action, and scans API keys, connection configs and sync actions for over-broad access, unapproved resyncs and credentials leaving the boundary.
