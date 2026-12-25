---
name: saas-temporal
description: Use when an agent needs to inspect or operate Temporal - confirm the namespace and connection, list and describe workflows, read history and task queues, signal or cancel a workflow, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Temporal

Temporal runs durable workflows and activities through a cluster frontend. The `temporal` CLI lists, describes, queries, signals, cancels and terminates workflows and inspects task queues; the `tcld` CLI manages Temporal Cloud accounts and namespaces; the gRPC and HTTP APIs expose the same operations.

## When to use

- Confirm the namespace, cluster address and TLS settings before any call.
- List and describe workflows, read event history, and inspect task queues and workers.
- Query a workflow's state, or signal, cancel or terminate a workflow after review.
- Not for: terminating production workflows, deleting namespaces, or changing retention or security settings without a human owner.

## Preconditions

- Credentials come from the CLI profile (`temporal env set`), a mTLS certificate or an API key in the environment; `tcld login` stores Cloud credentials. Never print API keys, certificates, workflow input or output containing personal data.
- Confirm the namespace and connection first: `temporal operator namespace list` and `temporal workflow list --limit 1`.
- Least privilege: use a namespace-scoped API key or mTLS identity with only the operations the task needs; prefer read-only for investigation; never use an account administrator key for routine reads.
- CLI: Temporal CLI (`temporal --help`) and Temporal Cloud CLI (`tcld --help`). API: Temporal gRPC frontend (`<host>:7233`) and HTTP API (`https://<host>:7243/api/v1/...`).

## Commands

### CLI

```bash
temporal --version
temporal env list
temporal operator namespace list
temporal workflow list --limit 10
temporal workflow describe --workflow-id <workflow-id>
temporal workflow show --workflow-id <workflow-id>
temporal workflow query --workflow-id <workflow-id> --name <query-name>
temporal task-queue describe --task-queue <task-queue>
tcld --version
tcld login
tcld namespace list
tcld namespace get --namespace <namespace>
# Writes: read the workflow first; show the action and get approval.
temporal workflow signal --workflow-id <workflow-id> --name <signal-name> --input '<json-input>'
temporal workflow cancel --workflow-id <workflow-id>
temporal workflow terminate --workflow-id <workflow-id> --reason "<reason>"
```

### API

```bash
# HTTP API: use a namespace-scoped token; never echo it.
curl -s -H "Authorization: Bearer $TEMPORAL_API_KEY" \
  "https://<host>:7243/api/v1/namespaces/<namespace>/workflows?pageSize=10"
curl -s -H "Authorization: Bearer $TEMPORAL_API_KEY" \
  "https://<host>:7243/api/v1/namespaces/<namespace>/workflows/<workflow-id>"
curl -s -H "Authorization: Bearer $TEMPORAL_API_KEY" \
  "https://<host>:7243/api/v1/namespaces/<namespace>/workflows/<workflow-id>/history?maximumPageSize=10"
curl -s -H "Authorization: Bearer $TEMPORAL_API_KEY" \
  "https://<host>:7243/api/v1/namespaces/<namespace>/task-queues/<task-queue>"
# Writes: read the workflow first; show the action and get approval.
curl -s -H "Authorization: Bearer $TEMPORAL_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://<host>:7243/api/v1/namespaces/<namespace>/workflows/<workflow-id>/signal/<signal-name>" \
  -d '{"input":{"payloads":[{"data":"<base64-json>"}]}}'
```

## Safety rules

- Never print secrets: no API key, mTLS private key, workflow input or output containing personal data in output or logs.
- Least privilege: use a namespace-scoped API key or mTLS identity with only the operations the task needs; prefer read-only for investigation; never use an account administrator key for routine reads.
- Read before write: read the workflow, its status and history, then signal, cancel or terminate. Show the workflow ID, run ID, action and reason and get approval before writing.
- Destructive calls (terminate a workflow, cancel a production workflow, delete a namespace, change retention) stop or destroy in-flight work; they need explicit confirmation and a named target.
- Bound every list and history read with `limit` or `maximumPageSize`; never export full histories or payloads into a conversation or an unapproved file.
- Treat workflow inputs, outputs and search attributes as sensitive; redact personal data before quoting and never change namespace security or retention settings without a human owner.

## Dirgha here

Dirgha gates each Temporal call before it runs, records a signed receipt of the allowed or denied action, and scans namespaces and workflow actions for over-broad API keys, unapproved terminations and payloads that carry secrets or personal data.
