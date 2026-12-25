---
name: saas-teams
description: Use when an agent needs to inspect or change Microsoft Teams - confirm the tenant and user, list teams, channels and messages, post a reviewed message, call Microsoft Graph, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Microsoft Teams

Microsoft Teams organizes chat, channels and meetings inside a Microsoft 365 tenant. The CLI for Microsoft 365 (`m365`) wraps Microsoft Graph for teams, channels and messages; the Graph API is the full read and write surface.

## When to use

- Confirm the tenant, user and team before reading or posting.
- List teams, channels, members and channel messages.
- Post a reviewed message to a channel or reply to a thread.
- Not for: deleting channels or teams, changing membership, guest settings or org-wide policies without a human owner.

## Preconditions

- Credentials come from `m365 login` or a Microsoft Graph access token in the environment. Never print the access token, refresh token or message content containing personal data.
- Confirm the tenant and user first: `GET https://graph.microsoft.com/v1.0/me` or `m365 teams team list --joined`.
- Least privilege: use Graph scopes such as `Team.ReadBasic.All`, `Channel.ReadBasic.All`, `ChannelMessage.Read.All` and `ChannelMessage.Send`; prefer read-only for investigation.
- CLI: CLI for Microsoft 365 (`m365 --version`). API: Microsoft Graph (`https://graph.microsoft.com/v1.0/...`).

## Commands

### CLI

```bash
m365 --version
m365 login
m365 teams team list --joined
m365 teams channel list --teamId <team-id>
m365 teams message list --teamId <team-id> --channelId <channel-id>
m365 teams message send --teamId <team-id> --channelId <channel-id> --message "<message>"
```

### API

```bash
# Use a Graph access token with the scopes the task needs; never echo it.
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" "https://graph.microsoft.com/v1.0/me"
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" "https://graph.microsoft.com/v1.0/teams"
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" "https://graph.microsoft.com/v1.0/teams/<team-id>/channels"
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" \
  "https://graph.microsoft.com/v1.0/teams/<team-id>/channels/<channel-id>/messages?\$top=20"
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" "https://graph.microsoft.com/v1.0/teams/<team-id>/members"
# Writes: read the channel first, then post the reviewed message.
curl -s -H "Authorization: Bearer $GRAPH_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://graph.microsoft.com/v1.0/teams/<team-id>/channels/<channel-id>/messages" \
  -d '{"body":{"content":"<message>"}}'
```

## Safety rules

- Never print secrets: no access token, refresh token or message content containing personal data in output or logs.
- Least privilege: request only the Graph scopes the task needs; prefer read-only for investigation; never use a tenant admin token for routine work.
- Read before write: read the team, channel and recent messages, then post. Show the team, channel, message and reason and get approval before writing.
- Destructive calls (delete a channel or message, remove a member, archive a team) need explicit confirmation and a named target.
- Never change team membership, guest settings, external sharing or org-wide policies without a human owner.
- Never post secrets, personal data or unverified claims to a channel; treat channel history as visible to the whole team.

## Dirgha here

Dirgha gates each Teams call before it runs, records a signed receipt of the allowed or denied action, and scans team and channel settings for external sharing, guest access and over-broad Graph permissions.
