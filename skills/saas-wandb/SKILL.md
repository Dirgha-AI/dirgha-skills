---
name: saas-wandb
description: Use when an agent needs to inspect or operate Weights & Biases - confirm the entity and project, read runs, sweeps and artifacts, log metrics, call the W&B API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Weights & Biases

Weights & Biases (W&B) tracks machine-learning experiments, sweeps, artifacts, reports and tables. The `wandb` CLI logs in, runs sweeps and syncs offline runs; the Python SDK (`wandb.init`, `wandb.log`, `wandb.Api`) and the GraphQL API read and write runs, artifacts and projects.

## When to use

- Confirm the W&B entity, project and API key scope before any call.
- Read runs, metrics, configs, sweeps, artifacts and reports.
- Log a reviewed run, metrics, an artifact or a sweep from a training job.
- Not for: deleting runs, artifacts or projects, changing team or billing settings, or logging secrets or personal data without a human owner.

## Preconditions

- Credentials come from `wandb login` or `WANDB_API_KEY` in the environment; use a service account or a scoped API key for automation. Never print the API key, run secrets or dataset contents.
- Confirm the entity and project first: `wandb status` and `wandb.Api().default_entity` or `POST https://api.wandb.ai/graphql` with a viewer query.
- Least privilege: use a project-scoped service account or API key; prefer read-only for investigation; never use a personal admin key for routine reads.
- CLI: W&B CLI (`wandb --help`). API: W&B Public API (`wandb.Api()`), GraphQL (`https://api.wandb.ai/graphql`) and the W&B SDK.

## Commands

### CLI

```bash
wandb --version
wandb login
wandb status
wandb init --project <project>
wandb sweep <sweep.yaml>
wandb agent <entity>/<project>/<sweep-id>
wandb artifact get <entity>/<project>/<artifact-name>:<version>
wandb artifact put --name <project>/<artifact-name> --type <type> <path>
wandb offline
wandb sync <run-dir>
```

### API

```bash
# Public API: use a scoped key; never echo it.
python3 -c '
import wandb
api = wandb.Api()
entity, project = "<entity>", "<project>"
runs = api.runs(f"{entity}/{project}", per_page=10)
for run in runs:
    print(run.id, run.state, run.config.get("learning_rate"))
'
# GraphQL: read project runs with a scoped token.
curl -s -X POST "https://api.wandb.ai/graphql" \
  -H "Authorization: Bearer $WANDB_API_KEY" -H "Content-Type: application/json" \
  -d '{"query":"query Runs($entity: String!, $project: String!) { project(name: $project, entityName: $entity) { runs(first: 10) { edges { node { id name state } } } } }","variables":{"entity":"<entity>","project":"<project>"}}'
# Logging: a reviewed run with a bounded config and no secrets.
python3 -c '
import wandb
run = wandb.init(project="<project>", entity="<entity>", config={"learning_rate": 0.001})
run.log({"loss": 0.5, "step": 1})
run.finish()
'
```

## Safety rules

- Never print secrets: no API key, run secrets, dataset contents or personal data in output, logs or artifacts.
- Least privilege: use a project-scoped service account or API key; prefer read-only for investigation; never use a personal admin key for routine reads.
- Read before write: read the run, sweep or artifact, then log or update. Show the entity, project, run and data and get approval before logging to a shared project or overwriting an artifact.
- Destructive calls (delete a run, artifact or project, change team or billing settings, revoke a key) need explicit confirmation and a named target.
- Bound every query and run listing with `per_page` and filters; never export the full run history or dataset into a conversation or an unapproved file.
- Treat datasets, model weights and configs as sensitive; never log secrets, personal data or unlicensed data, and never publish an artifact or report without an owner.

## Dirgha here

Dirgha gates each W&B call before it runs, records a signed receipt of the allowed or denied action, and scans runs and artifacts for logged secrets, unmasked personal data and artifacts published without an owner.
