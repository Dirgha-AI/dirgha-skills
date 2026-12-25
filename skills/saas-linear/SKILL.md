---
name: saas-linear
description: Use when an agent needs to inspect or change Linear - confirm the workspace and viewer, search and read issues, create or update issues and comments, call the Linear GraphQL API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Linear

Linear tracks issues, projects, cycles and teams behind a GraphQL API at `https://api.linear.app/graphql`. The community `linear` CLI wraps common issue workflows; the GraphQL API is the complete read and write surface.

## When to use

- Confirm the workspace, viewer and team before reading or writing issues.
- Search and read issues, projects, cycles, teams and comments.
- Create an issue, update its status or assignee, or add a comment after review.
- Not for: deleting issues or teams, changing workspace settings, billing or member roles without a human owner.

## Preconditions

- Credentials come from a personal API key in `LINEAR_API_KEY` or an OAuth access token. Never print the API key or OAuth token.
- Confirm the workspace and viewer first: GraphQL `viewer { id name email }` or `linear issue mine`.
- Least privilege: use a personal API key or OAuth app with only the scopes the task needs; prefer read-only for investigation.
- CLI: community `linear` CLI (`linear --version`, schpet/linear-cli). API: Linear GraphQL API (`https://api.linear.app/graphql`).

## Commands

### CLI

```bash
linear --version
linear config
linear issue mine
linear issue query --all-teams
linear issue query --search "<text>"
linear issue view <ISSUE-ID>
linear issue create
linear issue start <ISSUE-ID>
linear issue gh pr <ISSUE-ID>
```

### API

```bash
# Use a personal API key or OAuth token; never echo it.
curl -s -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.linear.app/graphql" \
  -d '{"query":"{ viewer { id name email } teams { nodes { id key name } } }"}'
curl -s -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.linear.app/graphql" \
  -d '{"query":"{ issues(first: 20, filter: { team: { key: { eq: \"<TEAM>\" } } }) { nodes { identifier title state { name } assignee { name } } } }"}'
curl -s -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.linear.app/graphql" \
  -d '{"query":"{ issue(id: \"<ISSUE-ID>\") { identifier title description state { name } comments { nodes { body } } } }"}'
# Writes: read the issue and team states first, then mutate with the exact ids.
curl -s -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.linear.app/graphql" \
  -d '{"query":"mutation { issueCreate(input: { teamId: \"<team-id>\", title: \"<title>\", description: \"<description>\" }) { success issue { identifier url } } }"}'
curl -s -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.linear.app/graphql" \
  -d '{"query":"mutation { commentCreate(input: { issueId: \"<issue-id>\", body: \"<comment>\" }) { success comment { id } } }"}'
```

## Safety rules

- Never print secrets: no API key, OAuth token or webhook signing secret in output or logs.
- Least privilege: use a personal API key or OAuth app with only the scopes the task needs; prefer read-only for investigation; never share an admin key with an agent.
- Read before write: query the issue, team and workflow states, then create, update or comment. Show the issue, team and change and get approval before writing.
- Destructive calls (delete an issue, archive a team or project, remove a member) need explicit confirmation and a named target.
- Never change workspace settings, billing, member roles or integrations without a human owner.
- Bound every query with `first` and a filter; never export an entire workspace into a conversation.

## Dirgha here

Dirgha gates each Linear call before it runs, records a signed receipt of the allowed or denied action, and scans workspace configuration for over-broad API keys, unused integrations and issues missing an owner.
