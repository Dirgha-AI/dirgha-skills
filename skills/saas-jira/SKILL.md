---
name: saas-jira
description: Use when an agent needs to inspect or change Jira - search issues with JQL, read issue details, create or transition issues, add comments, use the acli CLI or Jira REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Jira

Jira tracks issues, projects and workflows. Atlassian's `acli` CLI and the Jira Cloud REST API v3 expose search, issue, comment and transition operations. JQL is the read surface; transitions and edits are writes.

## When to use

- Search issues with a bounded JQL query and read issue details, comments and links.
- Create an issue, add a comment, or move an issue through a workflow transition.
- Inspect project metadata and available transitions before changing status.
- Not for: deleting issues, changing workflows, schemes or permissions without a human owner.

## Preconditions

- Credentials come from `acli jira auth login` or an Atlassian account email plus API token in the environment. Never print the API token, session cookie or OAuth token.
- Confirm the site and identity first: `acli jira auth status` or `GET /rest/api/3/myself`.
- Least privilege: use an API token for the account with only the project permissions the task needs; prefer read-only for search.
- CLI: Atlassian CLI (`acli --version`). API: Jira Cloud REST API v3 (`https://<site>.atlassian.net/rest/api/3/...`).

## Commands

### CLI

```bash
acli --version
acli jira auth login
acli jira workitem search --jql "project = <KEY> AND status != Done ORDER BY updated DESC" --limit 20 --json
acli jira workitem view "<KEY>" --json
acli jira workitem create --project "<KEY>" --type "Task" --summary "<summary>"
acli jira workitem comment create --key "<KEY>" --body "<comment>"
acli jira workitem transition --key "<KEY>" --status "<status>"
```

### API

```bash
# Basic auth uses the account email and API token; never echo either value.
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/rest/api/3/myself"
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/rest/api/3/search/jql?jql=project%3D<KEY>%20ORDER%20BY%20updated%20DESC&maxResults=20"
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/rest/api/3/issue/<KEY>"
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" \
  "https://<site>.atlassian.net/rest/api/3/issue/<KEY>/transitions"
# Writes: read the issue and transitions first, then POST with the exact transition id.
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<site>.atlassian.net/rest/api/3/issue/<KEY>/transitions" \
  -d '{"transition":{"id":"<transition-id>"}}'
```

## Safety rules

- Never print secrets: no API token, session cookie, OAuth token or `Authorization` header in output or logs.
- Least privilege: use an account with only the project permissions needed; read-only for search; never use an admin account for routine work.
- Read before write: search/get the issue, read its current status and available transitions, then write. Show the issue key and the change and get approval before create, edit, transition or comment.
- Destructive calls (delete issue, delete comment, remove attachment) need explicit confirmation and a named target.
- Never change workflows, permission schemes, project roles or Jira settings without a human owner.
- Bound JQL with a project, a filter and `maxResults`; never export an entire project into a conversation.

## Dirgha here

Dirgha gates Jira issue, comment and transition actions before they run, records a signed receipt of each allowed or denied action, and scans the workspace for exposed credentials and over-broad app scopes.
