---
name: saas-n8n
description: Use when an agent needs to inspect or operate n8n - confirm the instance and API key, read workflows and executions, export or import workflow JSON, call the n8n API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# n8n

n8n is a workflow automation platform with a node-based editor and a REST API. The `n8n` CLI manages a self-hosted instance (start, import, export, execute, update workflows); the public REST API v1 reads and changes workflows, executions and credentials metadata with an API key.

## When to use

- Confirm the n8n instance, environment and API key scope before any call.
- List and read workflows, executions and their status, and inspect failed execution data.
- Export a workflow to JSON, import a reviewed workflow, or activate and deactivate a workflow.
- Not for: reading credential secret values, deleting workflows or executions, or changing instance settings without a human owner.

## Preconditions

- Credentials come from an n8n API key in `N8N_API_KEY` (header `X-N8N-API-KEY`) or the CLI's own config. Never print the API key, credential values, webhook URLs with secrets or execution payloads containing personal data.
- Confirm the instance and API key first: `n8n --version` and `GET https://<n8n-host>/api/v1/workflows?limit=1`.
- Least privilege: create an API key scoped to the workflows and executions the task needs; prefer read-only for investigation; never use an owner key for routine reads.
- CLI: n8n CLI (`n8n --help`). API: n8n Public REST API v1 (`https://<n8n-host>/api/v1/...`).

## Commands

### CLI

```bash
n8n --version
n8n start
n8n list:workflow
n8n export:workflow --all --output=<workflows.json>
n8n export:workflow --id=<workflow-id> --output=<workflow.json>
n8n import:workflow --input=<workflow.json>
n8n update:workflow --id=<workflow-id> --active=true
n8n execute --file=<workflow.json>
n8n execute --id=<workflow-id>
```

### API

```bash
# Use an API key scoped to workflows and executions; never echo it.
curl -s -H "X-N8N-API-KEY: $N8N_API_KEY" -H "Accept: application/json" \
  "https://<n8n-host>/api/v1/workflows?limit=10"
curl -s -H "X-N8N-API-KEY: $N8N_API_KEY" -H "Accept: application/json" \
  "https://<n8n-host>/api/v1/workflows/<workflow-id>"
curl -s -H "X-N8N-API-KEY: $N8N_API_KEY" -H "Accept: application/json" \
  "https://<n8n-host>/api/v1/executions?limit=10"
curl -s -H "X-N8N-API-KEY: $N8N_API_KEY" -H "Accept: application/json" \
  "https://<n8n-host>/api/v1/executions/<execution-id>?includeData=false"
# Writes: read the workflow first; show the change and get approval.
curl -s -H "X-N8N-API-KEY: $N8N_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://<n8n-host>/api/v1/workflows/<workflow-id>/activate"
```

## Safety rules

- Never print secrets: no API key, credential values, webhook URLs with tokens or execution payloads containing personal data in output or logs.
- Least privilege: use an API key scoped to the workflows and executions the task needs; prefer read-only for investigation; never use an owner key for routine reads.
- Read before write: read the workflow, its nodes and its active state, then import, activate or execute. Show the workflow name, trigger, nodes and side effects and get approval before activating or executing.
- Destructive calls (delete a workflow, delete executions, deactivate a production workflow, change credentials) need explicit confirmation and a named target.
- Treat workflow JSON and execution data as sensitive; redact credentials and personal data before export or sharing, and never commit exported workflows with secrets.
- Never execute an untrusted workflow or a Code node with unrestricted access; review the nodes and limit the execution to a test instance first.

## Dirgha here

Dirgha gates each n8n workflow action before it runs, records a signed receipt of the allowed or denied action, and scans workflows for embedded credentials, unapproved webhook triggers and active automations without an owner.
