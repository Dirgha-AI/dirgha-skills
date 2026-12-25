---
name: saas-prefect
description: Use when an agent needs to inspect or operate Prefect - confirm the profile and workspace, read flows, deployments, work pools and runs, trigger or cancel a reviewed run, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Prefect

Prefect orchestrates Python data workflows as flows, deployments and work pools. The `prefect` CLI manages profiles, deployments, work pools and flow runs; the REST API at `https://api.prefect.cloud/api/` (Prefect Cloud) or `http://localhost:4200/api/` (self-hosted) exposes flow runs, deployments and work pools; the Python client `get_client()` wraps the API.

## When to use

- Confirm the Prefect profile, API URL, workspace and flow before any call.
- Read flows, deployments, work pools, work queues, blocks, variables and flow runs.
- Trigger a deployment run or cancel a flow run after review and explicit approval.
- Inspect run logs and state for a bounded window.
- Not for: deleting deployments or work pools, changing block secrets, or triggering production runs without a human owner.

## Preconditions

- Credentials come from `prefect profile` configuration or `PREFECT_API_KEY` and `PREFECT_API_URL` in the environment; use a service account scoped to the workspace. Never print API keys, block secrets or variable values.
- Confirm the profile and workspace first: `prefect version`, `prefect profile list`, `prefect config view` and `GET $PREFECT_API_URL/health`.
- Least privilege: use a read-only service account for investigation; use a separate account with run permission only for triggers; never use an organization admin key for routine reads.
- CLI: Prefect CLI (`prefect --help`). API: Prefect REST API (`https://api.prefect.cloud/api/accounts/<account-id>/workspaces/<workspace-id>/...` or `http://localhost:4200/api/...`) and the Python client `get_client()`.

## Commands

### CLI

```bash
prefect version
prefect profile list
prefect config view
prefect work-pool ls
prefect deployment ls
prefect flow-run ls --limit 10
prefect flow-run inspect <flow-run-id>
prefect block ls
prefect variable ls
prefect deployment run '<flow-name>/<deployment-name>'
prefect flow-run cancel <flow-run-id>
```

### API

```bash
# Prefect Cloud REST API: read flow runs and deployments; never echo the API key.
curl -s -X POST "https://api.prefect.cloud/api/accounts/<account-id>/workspaces/<workspace-id>/flow_runs/filter" \
  -H "Authorization: Bearer $PREFECT_API_KEY" -H "Content-Type: application/json" \
  -d '{"limit":10,"sort":"START_TIME_DESC"}' | jq '.[] | {id, name, state: .state.type}'
curl -s -X POST "https://api.prefect.cloud/api/accounts/<account-id>/workspaces/<workspace-id>/deployments/filter" \
  -H "Authorization: Bearer $PREFECT_API_KEY" -H "Content-Type: application/json" \
  -d '{"limit":10}' | jq '.[] | {id, name, flow_id}'
curl -s -H "Authorization: Bearer $PREFECT_API_KEY" \
  "https://api.prefect.cloud/api/accounts/<account-id>/workspaces/<workspace-id>/flow_runs/<flow-run-id>" | jq '{id, name, state: .state.type}'
# Python client: read runs and trigger a reviewed deployment; never print secrets.
python3 -c '
import asyncio
from prefect.client.orchestration import get_client
async def main():
    async with get_client() as client:
        runs = await client.read_flow_runs(limit=10)
        for run in runs:
            print(run.id, run.name, run.state.type)
asyncio.run(main())
'
```

## Safety rules

- Never print secrets: no API key, block secret, variable value or sensitive run log in output or logs.
- Least privilege: use a read-only service account for investigation; use a separate account with run permission only for triggers; never use an organization admin key for routine reads.
- Read before write: read the deployment, work pool and run state, then act. Show the workspace, deployment or run, parameters and expected effect and get approval before triggering or cancelling.
- Destructive calls (trigger a deployment, cancel a run, delete a deployment, change a block or variable) need explicit confirmation and a named target.
- Bound every query with `limit`, a time window and a timeout; never export block or variable values or full run logs into a conversation or an unapproved file.
- Treat block and variable values as secrets; log only flow-run IDs and status codes, redact before sharing and never trigger a production run without a human owner.

## Dirgha here

Dirgha gates each Prefect call before it runs, records a signed receipt of the allowed or denied action, and scans deployments, work pools and run triggers for unapproved production runs, secret exposure and unbounded concurrency.
