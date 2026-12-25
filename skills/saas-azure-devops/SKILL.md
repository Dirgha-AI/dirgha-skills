---
name: saas-azure-devops
description: Use when an agent needs to inspect or operate Azure DevOps - confirm the organization and project, read pipelines, runs, repos, pull requests and work items, call the Azure DevOps REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Azure DevOps

Azure DevOps hosts pipelines, repositories, boards and artifacts under an organization and project. The `az devops` CLI extension wraps the Azure DevOps REST API for pipelines, repos and boards; the REST API covers the same resources directly.

## When to use

- Confirm the organization, project and identity behind the credentials.
- Read pipelines, runs, repositories, pull requests and work items.
- Queue a pipeline run, update a work item or comment on a pull request after review.
- Not for: deleting projects or repositories, changing branch policies or service connections without a human owner.

## Preconditions

- Credentials come from `az login` plus the `azure-devops` extension, or a personal access token in `AZURE_DEVOPS_EXT_PAT`. Never print the PAT, OAuth token or service-connection secrets.
- Confirm the organization and project first: `az devops configure --list` and `az devops project list`.
- Least privilege: use a PAT scoped to the organization and only the scopes the task needs (for example Build read, Code read, Work items read); prefer read-only for investigation.
- CLI: Azure CLI with `azure-devops` extension (`az version`). API: Azure DevOps REST API (`https://dev.azure.com/<org>/<project>/_apis/...`).

## Commands

### CLI

```bash
az version
az extension add --name azure-devops
az devops configure --defaults organization=https://dev.azure.com/<org> project=<project>
az devops project list --query '[].{name:name,id:id}' -o table
az pipelines list --query '[].{name:name,id:id}' -o table
az pipelines runs list --top 10 --query '[].{id:id,status:status,result:result,sourceBranch:sourceBranch}'
az pipelines runs show --id <run-id>
az pipelines run --name <pipeline> --branch <branch>
az repos list --query '[].{name:name,id:id}' -o table
az repos pr list --status active --query '[].{id:pullRequestId,title:title,source:sourceRefName}'
az repos pr show --id <pr-id>
az boards work-item show --id <work-item-id>
az boards query --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project ORDER BY [System.ChangedDate] DESC"
```

### API

```bash
# Use a PAT with Basic auth (empty username) or an Entra ID bearer token; never echo it.
curl -s -u ":$AZURE_DEVOPS_PAT" \
  "https://dev.azure.com/<org>/<project>/_apis/build/builds?api-version=7.1"
curl -s -u ":$AZURE_DEVOPS_PAT" \
  "https://dev.azure.com/<org>/<project>/_apis/build/builds/<run-id>?api-version=7.1"
curl -s -u ":$AZURE_DEVOPS_PAT" \
  "https://dev.azure.com/<org>/<project>/_apis/git/repositories?api-version=7.1"
curl -s -u ":$AZURE_DEVOPS_PAT" \
  "https://dev.azure.com/<org>/<project>/_apis/git/repositories/<repo>/pullrequests?api-version=7.1"
curl -s -u ":$AZURE_DEVOPS_PAT" \
  "https://dev.azure.com/<org>/<project>/_apis/wit/workitems/<work-item-id>?api-version=7.1"
# Writes: read the resource first, then POST/PATCH with the exact id.
curl -s -u ":$AZURE_DEVOPS_PAT" -H "Content-Type: application/json" \
  -X POST "https://dev.azure.com/<org>/<project>/_apis/build/builds?api-version=7.1" \
  -d '{"definition":{"id":<pipeline-id>},"sourceBranch":"refs/heads/<branch>"}'
```

## Safety rules

- Never print secrets: no PAT, OAuth token, service-connection secret or variable-group value in output or logs.
- Least privilege: use a PAT scoped to the organization and only the scopes the task needs; prefer read-only for investigation; never use an admin PAT for routine work.
- Read before write: read the pipeline, run, PR or work item, then queue, update or comment. Show the target and the change and get approval before writing.
- Destructive calls (delete a pipeline, repository or work item, abandon a PR, cancel a run) need explicit confirmation and a named target.
- Never change branch policies, permissions, service connections or pipeline variable groups without a human owner.
- Treat logs, artifacts and work-item attachments as sensitive; redact secrets before quoting them.

## Dirgha here

Dirgha gates each Azure DevOps call before it runs, records a signed receipt of the allowed or denied action, and scans pipeline configuration for over-broad PATs, unpinned tasks and exposed variable groups.
