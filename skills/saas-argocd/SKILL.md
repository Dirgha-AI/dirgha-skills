---
name: saas-argocd
description: Use when an agent needs to inspect or operate Argo CD - confirm the server and application, read sync and health status, diff and sync an application, call the Argo CD API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Argo CD

Argo CD is a GitOps continuous delivery controller: applications, their target clusters, sync status and resource trees live behind the Argo CD API server. The `argocd` CLI and the REST API expose the same reads and sync operations.

## When to use

- Confirm the Argo CD server, account and project before touching an application.
- Read applications, sync and health status, resource trees, history and cluster or repo metadata.
- Preview a sync with `--dry-run`, then sync or roll back an application after review.
- Not for: deleting applications or clusters, pruning resources or changing RBAC and repo credentials without a human owner.

## Preconditions

- Credentials come from `argocd login` (SSO or local account) or an API token in the environment. Never print the token, password or repository credentials.
- Confirm the server and identity first: `argocd context` and `argocd account get-user-info`.
- Least privilege: use a project-scoped role or account with only the applications the task needs; prefer read-only for investigation.
- CLI: Argo CD CLI (`argocd version --client`). API: Argo CD API server (`https://<argocd-host>/api/v1/...`).

## Commands

### CLI

```bash
argocd version --client
argocd login <argocd-host> --sso
argocd context
argocd account get-user-info
argocd app list
argocd app get <app>
argocd app diff <app>
argocd app resources <app>
argocd app history <app>
argocd app logs <app>
argocd cluster list
argocd proj list
argocd proj get <project>
argocd repo list
# Writes: diff first, preview with --dry-run, then sync or roll back.
argocd app sync <app> --dry-run
argocd app sync <app>
argocd app wait <app> --health --sync
argocd app rollback <app> <history-id>
```

### API

```bash
# Use an API token with the account's permissions; never echo it.
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/applications"
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/applications/<app>"
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/applications/<app>/resource-tree"
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/applications/<app>/history"
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/clusters"
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" "https://<argocd-host>/api/v1/projects"
# Writes: preview with dryRun first, then sync with the reviewed revision.
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<argocd-host>/api/v1/applications/<app>/sync" -d '{"dryRun":true}'
curl -s -H "Authorization: Bearer $ARGOCD_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<argocd-host>/api/v1/applications/<app>/sync" -d '{"dryRun":false,"prune":false}'
```

## Safety rules

- Never print secrets: no API token, password, repository credential or cluster secret in output or logs.
- Least privilege: use a project-scoped role or account with only the applications the task needs; prefer read-only for investigation; never use the admin account for routine work.
- Read before write: get the app, diff and history, preview with `--dry-run` or `dryRun: true`, then sync. Show the app, revision and change and get approval before writing.
- Destructive calls (delete an application, sync with prune, roll back, delete a cluster or repository) need explicit confirmation and a named target.
- Never enable auto-sync, change RBAC, projects or repository credentials without a human owner.
- Treat app logs and resource manifests as sensitive; redact secrets before quoting them.

## Dirgha here

Dirgha gates each Argo CD call before it runs, records a signed receipt of the allowed or denied action, and scans applications for auto-sync without approval, prune enabled and over-broad project roles.
