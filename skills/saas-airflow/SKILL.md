---
name: saas-airflow
description: Use when an agent needs to inspect or operate Apache Airflow - confirm the deployment and DAG, list DAGs and runs, read task logs and states, trigger or clear a reviewed run, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Apache Airflow

Apache Airflow schedules and monitors data workflows as DAGs. The `airflow` CLI reads DAGs, runs, tasks, connections and variables; the REST API at `https://<airflow-host>/api/v1/` exposes DAGs, DAG runs, task instances and health with Basic auth or a JWT token. No first-party CLI exists for the API.

## When to use

- Confirm the Airflow deployment, version, DAG and run before any call.
- List DAGs, DAG runs, tasks, task states, connections and variables.
- Read task logs and run history for a bounded window.
- Trigger a DAG run, pause or unpause a DAG, or clear task instances after review and explicit approval.
- Not for: deleting DAGs, changing connections or variables with secrets, or triggering production runs without a human owner.

## Preconditions

- Credentials come from the Airflow web user or a JWT token in the environment; use a role scoped to the DAGs the task needs. Never print passwords, tokens, connection secrets or variable values.
- Confirm the deployment and DAG first: `airflow version`, `airflow dags list` and `GET https://<airflow-host>/api/v1/health`.
- Least privilege: use a read-only role for investigation; use a separate role with trigger permission only for runs; never use an admin account for routine reads.
- CLI: Airflow CLI (`airflow --help`). API: Airflow REST API v1 (`https://<airflow-host>/api/v1/...`) with Basic auth or a JWT from the auth manager's token endpoint.

## Commands

### CLI

```bash
airflow version
airflow info
airflow dags list
airflow dags list-runs -d <dag-id> --state success
airflow tasks list <dag-id>
airflow tasks states-for-dag-run <dag-id> <run-id>
airflow tasks test <dag-id> <task-id> <date>
airflow db check
airflow connections list
airflow variables list
```

### API

```bash
# REST API: read DAGs, runs and task instances; never echo credentials or secrets.
curl -s -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" "https://<airflow-host>/api/v1/health"
curl -s -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" "https://<airflow-host>/api/v1/dags?limit=10" | jq '.dags[] | {dag_id, is_paused, schedule_interval}'
curl -s -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" "https://<airflow-host>/api/v1/dags/<dag-id>/dagRuns?limit=10" | jq '.dag_runs[] | {dag_run_id, state, execution_date}'
curl -s -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" "https://<airflow-host>/api/v1/dags/<dag-id>/dagRuns/<run-id>/taskInstances" | jq '.task_instances[] | {task_id, state}'
# Trigger a run after reading the DAG and getting approval.
curl -s -X POST -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" -H "Content-Type: application/json" \
  -d '{"dag_run_id":"<run-id>","conf":{}}' \
  "https://<airflow-host>/api/v1/dags/<dag-id>/dagRuns"
# Clear task instances: dry run first, then apply after approval.
curl -s -X POST -u "$AIRFLOW_USER:$AIRFLOW_PASSWORD" -H "Content-Type: application/json" \
  -d '{"dry_run":true,"task_ids":["<task-id>"]}' \
  "https://<airflow-host>/api/v1/dags/<dag-id>/clearTaskInstances"
```

## Safety rules

- Never print secrets: no password, JWT, connection secret, variable value or sensitive task log in output or logs.
- Least privilege: use a read-only role for investigation; use a separate role with trigger permission only for runs; never use an admin account for routine reads.
- Read before write: read the DAG, run and task state, then act. Show the DAG, run, task and expected effect and get approval before triggering, clearing or pausing.
- Destructive calls (trigger a run, clear task instances, pause a DAG, delete a DAG, change a connection or variable) need explicit confirmation and a named target.
- Bound every query with `limit`, a date window and a timeout; never export connection or variable values or full task logs into a conversation or an unapproved file.
- Treat connection and variable values as secrets; log only DAG IDs, run IDs and status codes, redact before sharing and never trigger a production run without a human owner.

## Dirgha here

Dirgha gates each Airflow call before it runs, records a signed receipt of the allowed or denied action, and scans DAG triggers, clears and connection reads for unapproved production runs, secret exposure and unbounded backfills.
