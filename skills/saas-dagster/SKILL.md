---
name: saas-dagster
description: Use when an agent needs to inspect or operate Dagster - confirm the deployment and code location, read assets, jobs and runs, materialize or launch a reviewed run, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Dagster

Dagster orchestrates data assets, jobs, schedules and sensors. The `dagster` CLI validates definitions, lists assets and jobs, materializes assets and executes jobs; the GraphQL API at `https://<dagster-host>/graphql` exposes runs, assets and launch mutations; `DagsterGraphQLClient` wraps the API in Python.

## When to use

- Confirm the deployment, code location, repository and asset before any call.
- Read assets, jobs, runs, schedules, sensors and instance info.
- Materialize a bounded asset or execute a job in a development environment.
- Launch a run or reload a code location after review and explicit approval.
- Not for: deleting runs or assets, changing production schedules, or launching unbounded backfills without a human owner.

## Preconditions

- Credentials come from the Dagster deployment or Dagster+ token in the environment; use a role scoped to the code locations the task needs. Never print tokens, secrets or sensitive asset data.
- Confirm the deployment and definitions first: `dagster --version`, `dagster definitions validate` and `GET https://<dagster-host>/server_info` or the GraphQL `version` query.
- Least privilege: use a read-only role for investigation; use a separate role with launch permission only for runs; never use an admin token for routine reads.
- CLI: Dagster CLI (`dagster --help`). API: Dagster GraphQL (`https://<dagster-host>/graphql`) and `DagsterGraphQLClient` (`dagster_graphql`).

## Commands

### CLI

```bash
dagster --version
dagster definitions validate
dagster asset list
dagster job list
dagster run list
dagster schedule list
dagster sensor list
dagster instance info
dagster asset materialize --select <asset>
dagster job execute -j <job>
```

### API

```bash
# GraphQL: read runs and assets; never echo tokens or sensitive asset data.
curl -s -X POST "https://<dagster-host>/graphql" -H "Content-Type: application/json" \
  -d '{"query":"{ runsOrError(limit: 10) { ... on Runs { results { runId status jobName } } } }"}' | jq '.data.runsOrError'
curl -s -X POST "https://<dagster-host>/graphql" -H "Content-Type: application/json" \
  -d '{"query":"{ assetsOrError { ... on AssetConnection { nodes { key { path } } } } }"}' | jq '.data.assetsOrError'
# Python client: read runs and launch a reviewed job; never print tokens.
python3 -c '
from dagster_graphql import DagsterGraphQLClient
client = DagsterGraphQLClient("<dagster-host>", port_number=443, use_https=True)
print(client.get_run_status("<run-id>"))
'
# Launch a run after reading the job and getting approval.
curl -s -X POST "https://<dagster-host>/graphql" -H "Content-Type: application/json" \
  -d '{"query":"mutation LaunchRun($executionParams: ExecutionParams!) { launchRun(executionParams: $executionParams) { __typename ... on LaunchRunSuccess { run { runId status } } ... on PythonError { message } } }","variables":{"executionParams":{"selector":{"repositoryLocationName":"<location>","repositoryName":"<repo>","jobName":"<job>"},"runConfigData":{}}}}'
```

## Safety rules

- Never print secrets: no token, secret, asset sample or personal data in output or logs.
- Least privilege: use a read-only role for investigation; use a separate role with launch permission only for runs; never use an admin token for routine reads.
- Read before write: read the asset, job and run state, then act. Show the code location, asset or job, run config and expected effect and get approval before materializing or launching.
- Destructive calls (launch a run, materialize a production asset, reload a code location, delete a run) need explicit confirmation and a named target.
- Bound every query and run with a limit, a partition window and a timeout; never launch an unbounded backfill or export asset data into a conversation or an unapproved file.
- Treat asset data and run configs as sensitive; log only run IDs and status codes, redact before sharing and never launch a production job without a human owner.

## Dirgha here

Dirgha gates each Dagster call before it runs, records a signed receipt of the allowed or denied action, and scans asset materializations, run launches and code-location reloads for unapproved production runs, unbounded backfills and secret exposure.
