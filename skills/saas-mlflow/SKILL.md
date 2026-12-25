---
name: saas-mlflow
description: Use when an agent needs to inspect or operate MLflow - confirm the tracking server and experiment, read runs, metrics and model versions, log a reviewed run, call the MLflow REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# MLflow

MLflow tracks machine-learning experiments, runs, parameters, metrics, artifacts and registered models. The `mlflow` CLI starts the tracking server and UI, searches experiments and runs, and serves models; the REST API (`/api/2.0/mlflow/...`) and the Python client (`MlflowClient`) expose the same operations.

## When to use

- Confirm the tracking server URI, experiment and registry before any call.
- Read experiments, runs, metrics, parameters, artifacts and registered model versions.
- Log a reviewed run, register a model version or serve a model from the registry.
- Not for: deleting experiments, runs or model versions, changing server or backend settings, or promoting a model to production without a human owner.

## Preconditions

- Credentials come from the tracking server's auth (basic auth, token or cloud credentials) in the environment; never print credentials, artifact contents or dataset data.
- Confirm the tracking server and experiment first: `mlflow --version`, `echo $MLFLOW_TRACKING_URI` and `mlflow experiments search`.
- Least privilege: use a tracking server account scoped to the experiments and models the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- CLI: MLflow CLI (`mlflow --help`). API: MLflow REST API (`https://<mlflow-host>/api/2.0/mlflow/...`) and the Python client (`mlflow.tracking.MlflowClient`).

## Commands

### CLI

```bash
mlflow --version
echo $MLFLOW_TRACKING_URI
mlflow experiments search --max-results 10
mlflow runs list --experiment-id <experiment-id>
mlflow runs describe --run-id <run-id>
mlflow artifacts list --run-id <run-id>
mlflow models serve -m "models:/<model-name>/<version>" -p 5001 --host 127.0.0.1
mlflow models predict -m "models:/<model-name>/<version>" --input <input.json>
```

### API

```bash
# REST API: use a scoped token; never echo it.
curl -s -X POST "https://<mlflow-host>/api/2.0/mlflow/experiments/search" \
  -H "Authorization: Bearer $MLFLOW_TOKEN" -H "Content-Type: application/json" \
  -d '{"max_results":10}'
curl -s -X POST "https://<mlflow-host>/api/2.0/mlflow/runs/search" \
  -H "Authorization: Bearer $MLFLOW_TOKEN" -H "Content-Type: application/json" \
  -d '{"experiment_ids":["<experiment-id>"],"max_results":10}'
curl -s "https://<mlflow-host>/api/2.0/mlflow/registered-models/list?max_results=10" \
  -H "Authorization: Bearer $MLFLOW_TOKEN"
curl -s "https://<mlflow-host>/api/2.0/mlflow/model-versions/get?name=<model-name>&version=<version>" \
  -H "Authorization: Bearer $MLFLOW_TOKEN"
# Python client: read runs and log a reviewed run.
python3 -c '
from mlflow.tracking import MlflowClient
client = MlflowClient()
for run in client.search_runs(["<experiment-id>"], max_results=10):
    print(run.info.run_id, run.info.status)
'
```

## Safety rules

- Never print secrets: no credentials, tokens, artifact contents or dataset data in output or logs.
- Least privilege: use a tracking server account scoped to the experiments and models the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- Read before write: read the experiment, run or model version, then log, register or serve. Show the experiment, run, artifact or model version and get approval before writing.
- Destructive calls (delete an experiment, run or model version, run garbage collection, change backend or artifact settings) need explicit confirmation and a named target.
- Bound every search with `max_results` and filters; never export the full run history or artifact store into a conversation or an unapproved file.
- Treat datasets, model weights and metrics as sensitive; never log secrets or personal data, and never promote a model version to production without a human owner.

## Dirgha here

Dirgha gates each MLflow call before it runs, records a signed receipt of the allowed or denied action, and scans experiments and model versions for logged secrets, unapproved promotions and artifacts without an owner.
