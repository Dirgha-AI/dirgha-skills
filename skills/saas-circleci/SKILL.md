---
name: saas-circleci
description: Use when an agent needs to inspect or operate CircleCI - confirm the project and token, read runs, workflows, jobs and logs, trigger or rerun a pipeline, call the CircleCI CLI or API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# CircleCI

CircleCI runs pipelines from `.circleci/config.yml` and exposes runs, workflows, jobs, artifacts and logs through the `circleci` CLI and the API v3. An agent confirms the project, organization and token scope before reading or changing anything.

## When to use

- Confirm the project, organization and token scope before any call.
- Read runs, workflows, jobs, failed logs, artifacts and test results.
- Validate or process a CircleCI config locally before pushing.
- Trigger a pipeline, rerun a workflow or cancel a run you own after approval.
- Not for: changing organization settings, contexts or secrets, or deleting projects without a human owner.

## Preconditions

- Credentials come from `circleci auth login` or `CIRCLE_TOKEN` in the environment; never print the token, context secrets or environment variable values.
- Confirm the identity and project first: `circleci auth me` (or `circleci api me`) and `circleci run list` in the repository.
- Least privilege: use a token scoped to the project and read access; prefer read-only for investigation; never use an organization admin token for routine reads.
- CLI: `circleci` (`circleci version`). API: CircleCI API v3 (`https://circleci.com/api/v3/...`) with `Authorization: Bearer $CIRCLE_TOKEN`; API v2 remains available with the `Circle-Token` header.

## Commands

### CLI

```bash
circleci version
circleci auth me
circleci config validate
circleci config process .circleci/config.yml
circleci run list
circleci run get <run-id>
circleci run watch <run-id>
circleci workflow list
circleci workflow get <workflow-id>
circleci job output get <job-id> --step-num <n>
circleci job artifact <job-id>
circleci context list
# Writes: read the run and config first; show the action and get approval.
circleci run trigger --branch <branch>
circleci workflow rerun <workflow-id>
circleci workflow cancel <workflow-id>
```

### API

```bash
# API v3: bearer token; never echo it.
curl -s -H "Authorization: Bearer $CIRCLE_TOKEN" \
  "https://circleci.com/api/v3/projects"
curl -s -H "Authorization: Bearer $CIRCLE_TOKEN" \
  "https://circleci.com/api/v3/runs?filter[project_id]=<project-id>"
curl -s -H "Authorization: Bearer $CIRCLE_TOKEN" \
  "https://circleci.com/api/v3/runs/<run-id>"
curl -s -H "Authorization: Bearer $CIRCLE_TOKEN" \
  "https://circleci.com/api/v3/workflows?filter[run_id]=<run-id>"
curl -s -H "Authorization: Bearer $CIRCLE_TOKEN" \
  "https://circleci.com/api/v3/jobs/<job-id>/stderr?filter[step_num]=<n>"
# Trigger a run: read the pipeline and branch first; show the request and get approval.
curl -s -X POST -H "Authorization: Bearer $CIRCLE_TOKEN" -H "Content-Type: application/json" \
  "https://circleci.com/api/v3/runs?filter[project_id]=<project-id>" \
  -d '{"data":{"attributes":{"checkout":{"branch":"<branch>"}},"references":{"pipeline":{"id":"<pipeline-id>"}}}}'
```

## Safety rules

- Never print secrets: no API token, context secret, environment variable value or job log line containing a secret in output or logs.
- Least privilege: use a token scoped to the project and read access; prefer read-only for investigation; never use an organization admin token for routine work.
- Read before write: list/get, then show the run, workflow or config change and get approval before trigger, rerun or cancel.
- Destructive calls (cancel a workflow, delete a context or project, rotate a context secret) need explicit confirmation and a named target.
- Never print or copy context secrets; never rerun a deploy job without checking its side effects.
- Treat logs and artifacts as sensitive; redact tokens and personal data before quoting.

## Dirgha here

Dirgha gates each CircleCI call before it runs, records a signed receipt of the allowed or denied action, and scans config, contexts and job logs for unpinned orbs, exposed secrets and over-broad tokens.
