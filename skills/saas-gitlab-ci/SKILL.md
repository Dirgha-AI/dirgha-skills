---
name: saas-gitlab-ci
description: Use when an agent needs to inspect or operate GitLab CI/CD - read pipelines, jobs and traces, lint or run a pipeline, retry a failed job, call the GitLab REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# GitLab CI/CD

GitLab CI/CD runs pipelines defined in `.gitlab-ci.yml` and exposes pipelines, jobs, traces, variables and triggers through the GitLab REST API. `glab` is the authenticated CLI over that API.

## When to use

- Read pipeline status, job traces and failed jobs.
- Lint `.gitlab-ci.yml`, run a pipeline on a branch, or retry a failed job.
- Inspect CI variables and protected branches for scope and exposure.
- Not for: changing project membership, protected branches or CI/CD variables without a human owner.

## Preconditions

- Credentials come from `glab auth login` or `GITLAB_TOKEN`/`PRIVATE-TOKEN` in the environment. Never print the token, `CI_JOB_TOKEN` or masked variable values.
- Confirm the host and project first: `glab auth status`, `glab repo view`.
- Least privilege: use a project or group access token with the `api`/`read_api` scope the task needs; prefer read-only.
- CLI: `glab --version`. API: GitLab REST API through `glab api` or an authenticated client.

## Commands

### CLI

```bash
glab auth status
glab ci status
glab ci list
glab ci view
glab ci trace "<job-id>"
glab ci lint .gitlab-ci.yml
glab ci run --branch "<branch>"
glab pipeline list
glab api "projects/:id/pipelines?per_page=10"
```

### API

```bash
# glab api resolves :id to the current project and signs with the active token.
glab api "projects/:id/pipelines?per_page=10"
glab api "projects/:id/pipelines/<pipeline-id>/jobs"
glab api "projects/:id/jobs/<job-id>/trace"
glab api --method POST "projects/:id/pipeline" -f ref="<branch>"
glab api --method POST "projects/:id/jobs/<job-id>/retry"
# For raw HTTPS, send PRIVATE-TOKEN in a header; never echo it.
```

## Safety rules

- Never print secrets: no `glab auth token`, no CI variable values, no masked variables in traces; never commit secrets to `.gitlab-ci.yml`.
- Least privilege: use a project access token with the narrowest scope; mark variables masked and protected; never expose them to merge request pipelines from forks.
- Read before write: list/view/trace, then lint, then run or retry. Show the pipeline, ref and reason and get approval before running or retrying.
- Destructive calls (cancel pipeline, delete job artifacts, erase job) need explicit confirmation and a named target.
- Never disable protected branches, never allow force-push to a protected branch, and never run untrusted merge request code with protected variables.
- Pin container images by digest and include only the jobs the pipeline needs.

## Dirgha here

Dirgha gates pipeline runs, retries and variable changes before they execute, records a signed receipt of each allowed or denied action, and scans `.gitlab-ci.yml` for unpinned images, over-broad tokens and script injection.
