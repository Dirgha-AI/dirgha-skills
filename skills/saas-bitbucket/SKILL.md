---
name: saas-bitbucket
description: Use when an agent needs to inspect or operate Bitbucket Cloud - confirm the workspace and repository, read pipelines, pull requests, branches or commits, trigger or stop a pipeline, call the Bitbucket API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Bitbucket Cloud

Bitbucket Cloud hosts Git repositories and Pipelines and exposes repositories, pull requests, branches, commits and pipeline runs through the REST API v2.0. An agent confirms the workspace, repository and credential scope before reading or changing anything.

## When to use

- Confirm the workspace, repository and credential scope before any call.
- Read repositories, pull requests, branches, commits and pipeline runs, steps and logs.
- Trigger a pipeline on a branch or stop a running pipeline after approval.
- Approve or comment on a pull request after review.
- Not for: changing workspace membership, app passwords, access tokens or repository settings without a human owner.

## Preconditions

- Credentials come from a workspace or repository access token (`Authorization: Bearer`) or an Atlassian account email and API token (`-u`); never print the token, app password or repository variables.
- Confirm the workspace and repository first: `GET /2.0/user` (for user tokens) and `GET /2.0/repositories/<workspace>/<repo_slug>`.
- Least privilege: use a token scoped to the repository and read permissions (`repository:read`, `pipeline:read`, `pullrequest:read`); prefer read-only for investigation.
- CLI: `curl` and `jq` against the Bitbucket REST API v2.0. API: `https://api.bitbucket.org/2.0/...` with `Authorization: Bearer $BITBUCKET_TOKEN` or HTTP Basic auth with an email and API token.

## Commands

### CLI

```bash
# Workspace or repository access token; never echo it.
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" "https://api.bitbucket.org/2.0/user"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>?pagelen=20"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/refs/branches?pagelen=20"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pullrequests?state=OPEN&pagelen=20"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines?sort=-created_on&pagelen=10"
```

### API

```bash
# Pipeline steps and logs; bound every list with pagelen.
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines/<pipeline-uuid>/steps"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines/<pipeline-uuid>/steps/<step-uuid>/log"
curl -s -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines_config/variables"
# Trigger a pipeline: read the branch and config first; show the request and get approval.
curl -s -X POST -H "Authorization: Bearer $BITBUCKET_TOKEN" -H "Content-Type: application/json" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines" \
  -d '{"target":{"ref_type":"branch","type":"pipeline_ref_target","ref_name":"<branch>"}}'
curl -s -X POST -H "Authorization: Bearer $BITBUCKET_TOKEN" \
  "https://api.bitbucket.org/2.0/repositories/<workspace>/<repo_slug>/pipelines/<pipeline-uuid>/stopPipeline"
```

## Safety rules

- Never print secrets: no access token, app password, repository variable value or log line containing a secret in output or logs.
- Least privilege: use a token scoped to the repository and read permissions; prefer read-only for investigation; never use a workspace admin token for routine work.
- Read before write: list/get, then show the repository, branch or pipeline change and get approval before trigger, stop, approve or comment.
- Destructive calls (stop a pipeline, delete a branch, decline or merge a pull request, delete a repository variable) need explicit confirmation and a named target.
- Never print secured repository variables; never merge a pull request without a human owner.
- Treat logs and diffs as sensitive; redact tokens and personal data before quoting.

## Dirgha here

Dirgha gates each Bitbucket call before it runs, records a signed receipt of the allowed or denied action, and scans pipeline configuration, variables and logs for exposed secrets, unpinned images and over-broad tokens.
