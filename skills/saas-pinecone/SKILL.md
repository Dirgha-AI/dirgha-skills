---
name: saas-pinecone
description: Use when an agent needs to inspect or operate Pinecone - confirm the project, index and namespace, read index stats, query or fetch vectors, upsert or delete reviewed vectors, call the pc CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Pinecone

Pinecone is a managed vector database. The `pc` CLI and the control-plane API manage indexes, namespaces and backups; the data-plane API on each index host runs queries, fetches, upserts and deletes. An agent confirms the organization, project, index and namespace before reading or changing anything.

## When to use

- Confirm the organization, project, index and namespace before any call.
- Read index list, description, stats, namespaces and backups.
- Run a bounded vector query or fetch by ID for an investigation.
- Upsert or delete reviewed vectors after approval.
- Not for: deleting an index or namespace, restoring a backup over production, or changing API keys without a human owner.

## Preconditions

- Credentials come from `pc auth login` / `pc auth configure` or `PINECONE_API_KEY` in the environment; never print the API key, service-account secret or vector metadata containing personal data.
- Confirm the target and index first: `pc target --show`, `pc index list`, and `pc index describe -i <index>`.
- Least privilege: use a project-scoped API key with read access for investigation; prefer read-only for routine reads; never use an organization-wide key when a project key suffices.
- CLI: `pc` (`pc version`). API: control plane (`https://api.pinecone.io/...`) and data plane (`https://<index-host>/...`) with `Api-Key: $PINECONE_API_KEY` and `X-Pinecone-Api-Version: 2026-10`.

## Commands

### CLI

```bash
pc version
pc target --show
pc index list
pc index describe -i <index>
pc index stats -i <index>
pc index namespace list -i <index>
pc index backup list -i <index>
pc index vector query -i <index> --vector '[0.1, 0.2, 0.3]' --top-k 10 --include-metadata
pc index vector fetch -i <index> --ids '["<id>"]'
pc index vector list -i <index>
# Writes: read the index and namespace first; show the change and get approval.
pc index vector upsert -i <index> --body '{"vectors":[{"id":"<id>","values":[0.1,0.2,0.3],"metadata":{"<key>":"<value>"}}]}'
pc index vector delete -i <index> --ids '["<id>"]'
```

### API

```bash
# Control plane: list and describe indexes; never echo the API key.
curl -s -H "Api-Key: $PINECONE_API_KEY" -H "X-Pinecone-Api-Version: 2026-10" \
  "https://api.pinecone.io/indexes"
curl -s -H "Api-Key: $PINECONE_API_KEY" -H "X-Pinecone-Api-Version: 2026-10" \
  "https://api.pinecone.io/indexes/<index>"
# Data plane: bounded query and fetch against the index host.
curl -s -H "Api-Key: $PINECONE_API_KEY" -H "Content-Type: application/json" \
  -H "X-Pinecone-Api-Version: 2026-10" \
  "https://<index-host>/query" \
  -d '{"namespace":"<namespace>","vector":[0.1,0.2,0.3],"topK":10,"includeMetadata":false}'
curl -s -H "Api-Key: $PINECONE_API_KEY" -H "Content-Type: application/json" \
  -H "X-Pinecone-Api-Version: 2026-10" \
  "https://<index-host>/vectors/fetch" \
  -d '{"namespace":"<namespace>","ids":["<id>"]}'
# Upsert: read the namespace and vector first; show the record and get approval.
curl -s -H "Api-Key: $PINECONE_API_KEY" -H "Content-Type: application/json" \
  -H "X-Pinecone-Api-Version: 2026-10" \
  "https://<index-host>/vectors/upsert" \
  -d '{"namespace":"<namespace>","vectors":[{"id":"<id>","values":[0.1,0.2,0.3]}]}'
```

## Safety rules

- Never print secrets: no API key, service-account secret or vector metadata containing personal data in output or logs.
- Least privilege: use a project-scoped API key; prefer read-only for investigation; never use an organization-wide key for routine work.
- Read before write: describe the index, read stats and fetch the vector, then show the namespace, ID and values and get approval before upsert or delete.
- Destructive calls (delete index, namespace, vectors or backup, restore over an index) need explicit confirmation and a named target.
- Bound every query with `topK` and a namespace; never list or delete across all namespaces without a named target.
- Treat embeddings and metadata as sensitive; redact personal data before quoting.

## Dirgha here

Dirgha gates each Pinecone call before it runs, records a signed receipt of the allowed or denied action, and scans indexes, namespaces and API keys for over-broad access, exposed secrets and unapproved vector changes.
