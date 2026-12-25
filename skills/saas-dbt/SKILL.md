---
name: saas-dbt
description: Use when an agent needs to inspect or operate dbt - confirm the project, target and profile, run parse, compile, run, test and build, read dbt Cloud jobs and runs, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# dbt

dbt transforms data in a warehouse with SQL models, tests, seeds and snapshots. dbt Core runs locally through the `dbt` CLI with `profiles.yml`; dbt Cloud exposes projects, environments, jobs and runs through the API v2 at `https://cloud.getdbt.com/api/v2/` (or a regional host). No first-party CLI exists for the Cloud API; use `curl` or the dbt Cloud API.

## When to use

- Confirm the project, target, profile and warehouse before any command.
- Read models, sources, tests, lineage and run results with `dbt ls`, `dbt compile` and `dbt show`.
- Run a bounded model, test or build in a development target.
- Trigger a dbt Cloud job or read run artifacts after review and explicit approval.
- Not for: running against production without an owner, changing warehouse credentials, or deleting models or jobs.

## Preconditions

- Credentials come from `profiles.yml` and environment variables (`DBT_PROFILES_DIR`, warehouse credentials) or a dbt Cloud API token in `DBT_CLOUD_TOKEN`; use a development target for tests. Never print passwords, tokens, warehouse credentials or sensitive model output.
- Confirm the project and target first: `dbt --version`, `dbt debug` and `dbt ls --resource-type model --select <selector>`.
- Least privilege: use a development target and a scoped warehouse role; prefer read-only commands for investigation; never run against production without a human owner.
- CLI: dbt Core (`dbt --help`). API: dbt Cloud API v2 (`https://cloud.getdbt.com/api/v2/...`) with `Authorization: Token <token>`.

## Commands

### CLI

```bash
dbt --version
dbt debug
dbt deps
dbt parse
dbt compile --select <model>
dbt ls --resource-type model --select <selector>
dbt show --inline "select * from {{ ref('<model>') }} limit 10"
dbt run --select <model> --target dev
dbt test --select <model> --target dev
dbt build --select <model> --target dev
dbt source freshness --select <source>
dbt docs generate
```

### API

```bash
# dbt Cloud API v2: read projects, jobs and runs; never echo the token.
curl -s -H "Authorization: Token $DBT_CLOUD_TOKEN" \
  "https://cloud.getdbt.com/api/v2/accounts/<account-id>/projects/" | jq '.data[] | {id, name}'
curl -s -H "Authorization: Token $DBT_CLOUD_TOKEN" \
  "https://cloud.getdbt.com/api/v2/accounts/<account-id>/jobs/" | jq '.data[] | {id, name, environment_id}'
curl -s -H "Authorization: Token $DBT_CLOUD_TOKEN" \
  "https://cloud.getdbt.com/api/v2/accounts/<account-id>/runs/?job_definition_id=<job-id>&limit=10" | jq '.data[] | {id, status, created_at}'
# Trigger a job after reading it and getting approval; poll the run.
curl -s -X POST -H "Authorization: Token $DBT_CLOUD_TOKEN" \
  "https://cloud.getdbt.com/api/v2/accounts/<account-id>/jobs/<job-id>/run/"
curl -s -H "Authorization: Token $DBT_CLOUD_TOKEN" \
  "https://cloud.getdbt.com/api/v2/accounts/<account-id>/runs/<run-id>/" | jq '.data | {id, status, run_results}'
```

## Safety rules

- Never print secrets: no password, API token, warehouse credentials or sensitive model output in output or logs.
- Least privilege: use a development target and a scoped warehouse role; prefer read-only commands for investigation; never run against production without a human owner.
- Read before write: read the model, target and run results, then run or trigger. Show the project, target, model or job, SQL and expected warehouse impact and get approval before any production run.
- Destructive calls (run against production, trigger a deploy job, delete a job, change an environment) need explicit confirmation and a named target.
- Bound every run with `--select`, a row limit in the model SQL and a timeout; never run an unbounded build or full refresh on a production warehouse without an owner.
- Treat warehouse data and profiles as sensitive; never commit profiles or credentials and never export sensitive model output into a conversation or an unapproved file.

## Dirgha here

Dirgha gates each dbt command and Cloud API call before it runs, records a signed receipt of the allowed or denied action, and scans profiles, targets and run artifacts for production writes, exposed credentials and unbounded model runs.
