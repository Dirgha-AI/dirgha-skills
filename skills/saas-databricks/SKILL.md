---
name: saas-databricks
description: Use when an agent needs to inspect or operate Databricks - confirm the workspace and identity, read clusters, jobs, runs and warehouses, run bounded SQL, call the Databricks REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Databricks

Databricks exposes clusters, jobs, SQL warehouses, notebooks and Unity Catalog data behind workspace REST APIs. The `databricks` CLI wraps those APIs; SQL statements run through a SQL warehouse with the Statements API.

## When to use

- Confirm the workspace, user and token before reading or running anything.
- Read clusters, jobs, runs, SQL warehouses, query history and secret scope names.
- Run a bounded SQL statement or trigger a reviewed job run.
- Not for: deleting clusters or jobs, dropping tables, changing permissions or reading secret values without a human owner.

## Preconditions

- Credentials come from `databricks auth login` (OAuth) or a personal access token or service-principal token in the environment. Never print the token, secret value or connection string.
- Confirm the workspace and identity first: `databricks current-user me` or `GET https://<workspace>/api/2.0/preview/scim/v2/Me`.
- Least privilege: use a service principal or scoped token with only the workspace permissions the task needs; prefer read-only for investigation.
- CLI: Databricks CLI (`databricks --version`). API: Databricks REST API (`https://<workspace>/api/2.0/...` and `/api/2.1/...`).

## Commands

### CLI

```bash
databricks --version
databricks auth profiles
databricks auth login --host https://<workspace>.cloud.databricks.com
databricks current-user me
databricks clusters list
databricks clusters get --cluster-id <cluster-id>
databricks jobs list
databricks jobs get --job-id <job-id>
databricks jobs list-runs --job-id <job-id> --limit 10
databricks jobs run-now --job-id <job-id>
databricks warehouses list
databricks query-history list
databricks secrets list-scopes
databricks secrets list-secrets --scope <scope>
databricks fs ls dbfs:/
databricks workspace list /
```

### API

```bash
# Use a scoped token or service-principal token; never echo it.
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.0/clusters/list"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.0/clusters/get?cluster_id=<cluster-id>"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.1/jobs/list"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.1/jobs/runs/list?job_id=<job-id>&limit=10"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.0/sql/warehouses"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.0/secrets/scopes/list"
# Writes: read the job or warehouse first; bound SQL with LIMIT and a timeout.
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<workspace>/api/2.0/sql/statements" \
  -d '{"warehouse_id":"<warehouse-id>","statement":"SELECT 1","wait_timeout":"30s"}'
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" \
  "https://<workspace>/api/2.0/sql/statements/<statement-id>"
curl -s -H "Authorization: Bearer $DATABRICKS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<workspace>/api/2.1/jobs/run-now" -d '{"job_id":<job-id>}'
```

## Safety rules

- Never print secrets: no personal access token, OAuth token, secret value or connection string in output or logs.
- Least privilege: use a service principal or scoped token with only the workspace permissions the task needs; prefer read-only for investigation; never use a workspace admin token for routine work.
- Read before write: read the cluster, job, warehouse or table, then run or change. Show the SQL, job or target and get approval before writing.
- Destructive calls (delete a cluster or job, drop a table, delete a secret scope, terminate a cluster) need explicit confirmation and a named target.
- Bound every SQL statement with a `LIMIT`, a timeout and a right-sized warehouse; never run an unbounded scan on production data.
- Mask or exclude personal data; never copy production data into a notebook, a conversation or a development workspace.

## Dirgha here

Dirgha gates each Databricks call before it runs, records a signed receipt of the allowed or denied action, and scans workspace configuration for over-broad tokens, public clusters and secrets stored outside a scope.
