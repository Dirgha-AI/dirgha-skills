---
name: saas-github-actions
description: Use when an agent needs to inspect or operate GitHub Actions - read workflow runs, jobs and failed logs, dispatch or rerun a workflow, check PR status, call the Actions REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# GitHub Actions

GitHub Actions runs workflows from `.github/workflows/` and exposes runs, jobs, logs, artifacts and dispatches through the GitHub REST API. `gh` is the authenticated CLI over that API.

## When to use

- Read workflow runs, job steps, failed logs and PR checks.
- Dispatch a workflow on a branch, rerun a failed job, or cancel a run you own.
- Inspect workflow files for permissions, pinned actions and unsafe triggers.
- Not for: changing repository secrets, branch protection or organization settings without a human owner.

## Preconditions

- Credentials come from `gh auth login` or `GITHUB_TOKEN`/`GH_TOKEN` in the environment. Never print the token, `gh auth token` output or workflow secrets.
- Confirm the account and repository first: `gh auth status`, `gh repo view --json nameWithOwner,defaultBranchRef`.
- Least privilege: use a token scoped to the repository and the actions needed; workflow jobs declare minimal `permissions:`.
- CLI: `gh --version`. API: GitHub REST API through `gh api` or an authenticated client.

## Commands

### CLI

```bash
gh auth status
gh workflow list
gh run list --limit 10
gh run view "<run-id>" --json status,conclusion,headSha,jobs
gh run view "<run-id>" --log-failed
gh run watch "<run-id>"
gh run rerun "<run-id>" --failed
gh workflow run "<workflow-file>" --ref "<branch>"
gh pr checks "<pr-number>"
gh api "repos/<owner>/<repo>/actions/workflows"
```

### API

```bash
# gh api signs requests with the active token and prints JSON.
gh api "repos/<owner>/<repo>/actions/runs?per_page=10"
gh api "repos/<owner>/<repo>/actions/runs/<run-id>/jobs"
gh api --method POST "repos/<owner>/<repo>/actions/workflows/<workflow-id>/dispatches" \
  -f ref="<branch>"
gh api --method POST "repos/<owner>/<repo>/actions/runs/<run-id>/rerun" \
  -f enable_debug_logging=false
# Logs are a zip archive; download with gh run download or the logs endpoint.
```

## Safety rules

- Never print secrets: no `gh auth token`, no `env` dumps in job logs, no secret values in workflow files; use repository or environment secrets.
- Least privilege: set `permissions:` explicitly in every workflow (default `contents: read`), and use a token scoped to the repository.
- Read before write: list/view/logs, then dispatch, rerun or cancel. Show the run, ref and reason and get approval before dispatching or rerunning.
- Pin third-party actions to a full commit SHA; never use `pull_request_target` with an untrusted checkout; never interpolate untrusted input into `run:` scripts.
- Never cancel or rerun another team's run without a reason; never force-push or delete workflow runs.
- Do not enable debug logging on a run that handles secrets; treat logs as public within the repository.

## Dirgha here

Dirgha gates workflow dispatch, rerun and secret changes before they run, records a signed receipt of each allowed or denied action, and scans workflow files for unpinned actions, over-broad tokens and script injection.
