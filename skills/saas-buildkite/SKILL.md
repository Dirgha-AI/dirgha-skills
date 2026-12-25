---
name: saas-buildkite
description: Use when an agent needs to inspect or operate Buildkite - confirm the organization and pipeline, read builds, jobs, logs and agents, trigger or retry a build, call the bk CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Buildkite

Buildkite runs pipelines on hosted or self-hosted agents and exposes builds, jobs, logs, agents and clusters through the `bk` CLI and the REST API v2. An agent confirms the organization, pipeline and token scope before reading or changing anything.

## When to use

- Confirm the organization, pipeline and token scope before any call.
- Read builds, jobs, failed logs, annotations and agent state.
- Create a build on a branch, retry failed jobs or cancel a build after approval.
- Not for: changing organization settings, agent tokens or cluster permissions without a human owner.

## Preconditions

- Credentials come from `bk` authentication or `BUILDKITE_API_TOKEN` in the environment; never print the token, agent token or job environment variables.
- Confirm the organization and pipeline first: `bk pipeline list` and `bk build list --pipeline <org>/<pipeline> --summary --json`.
- Least privilege: use a token scoped to the organization and read access (`read_builds`, `read_pipelines`); prefer read-only for investigation.
- CLI: `bk` (`bk --version`). API: Buildkite REST API v2 (`https://api.buildkite.com/v2/...`) with `Authorization: Bearer $BUILDKITE_API_TOKEN`.

## Commands

### CLI

```bash
bk --version
bk pipeline list
bk build list --pipeline <org>/<pipeline> --summary --json
bk build view <org>/<pipeline>/<build-number> --summary --json
bk job list --pipeline <org>/<pipeline> --build <build-number> --state failed --json
bk job log <job-uuid> --no-timestamps
bk build annotations <org>/<pipeline>/<build-number> --json
bk build watch <build-number> --pipeline <org>/<pipeline> --timeout 20m
# Writes: read the pipeline and branch first; show the build and get approval.
bk build create --pipeline <org>/<pipeline> --branch <branch>
bk build retry-failed-jobs <org>/<pipeline>/<build-number>
```

### API

```bash
# REST API v2: bearer token; never echo it.
curl -s -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines"
curl -s -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines/<pipeline>/builds?per_page=10"
curl -s -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines/<pipeline>/builds/<build-number>"
curl -s -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines/<pipeline>/builds/<build-number>/jobs/<job-id>/log"
curl -s -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/agents"
# Create a build: read the pipeline and branch first; show the request and get approval.
curl -s -X POST -H "Authorization: Bearer $BUILDKITE_API_TOKEN" -H "Content-Type: application/json" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines/<pipeline>/builds" \
  -d '{"commit":"HEAD","branch":"<branch>","message":"<reason>"}'
curl -s -X PUT -H "Authorization: Bearer $BUILDKITE_API_TOKEN" \
  "https://api.buildkite.com/v2/organizations/<org>/pipelines/<pipeline>/builds/<build-number>/cancel"
```

## Safety rules

- Never print secrets: no API token, agent token, job environment variable or log line containing a secret in output or logs.
- Least privilege: use a token scoped to the organization and read access; prefer read-only for investigation; never use an organization admin token for routine work.
- Read before write: list/view/logs, then show the build, branch and reason and get approval before create, retry or cancel.
- Destructive calls (cancel a build, delete a pipeline or agent, revoke an agent token) need explicit confirmation and a named target.
- Retrying can repeat side effects; check whether a failed job is a deploy or migration before retrying.
- Treat logs and artifacts as sensitive; redact tokens and personal data before quoting.

## Dirgha here

Dirgha gates each Buildkite call before it runs, records a signed receipt of the allowed or denied action, and scans pipeline steps, agent configuration and logs for exposed secrets, unpinned plugins and over-broad tokens.
