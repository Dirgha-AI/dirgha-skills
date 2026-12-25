---
name: saas-slack
description: Use when an agent needs to inspect or operate Slack - read channels, messages and users, post or reply in a thread, call the Slack Web API or Slack CLI, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Slack

Slack exposes conversations, messages, users and reactions through the Slack Web API and the Slack CLI for app development. Posting is an outbound action: read the channel and thread first, then send only what was approved.

## When to use

- Read channel history, thread replies, user profiles and conversation metadata.
- Post a message or reply in a thread after review.
- Inspect app scopes and bot identity before acting.
- Not for: mass DMs, deleting messages, changing workspace settings or installing apps without a human owner.

## Preconditions

- Credentials come from a bot or user token in the environment (`SLACK_BOT_TOKEN` or the Slack CLI login). Never print tokens (`xoxb-`, `xoxp-`), signing secrets or OAuth client secrets.
- Confirm the workspace and identity first: `POST /api/auth.test` or `slack --version` and `slack auth list`.
- Least privilege: request only the scopes the task needs (`channels:read`, `channels:history`, `chat:write`, `users:read`); prefer a bot token over a user token.
- CLI: Slack CLI (`slack --version`) for app development. API: Slack Web API (`https://slack.com/api/...`).

## Commands

### CLI

```bash
slack --version
slack auth list
slack app list
slack run
```

### API

```bash
# Use a bot token; never echo it. Check the identity and scopes before posting.
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" https://slack.com/api/auth.test
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  "https://slack.com/api/conversations.list?types=public_channel,private_channel&limit=100"
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  "https://slack.com/api/conversations.history?channel=<channel-id>&limit=20"
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  "https://slack.com/api/conversations.replies?channel=<channel-id>&ts=<thread-ts>"
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  "https://slack.com/api/users.list?limit=100"
# Writes: read the channel and thread first, then post with the exact channel id.
curl -s -H "Authorization: Bearer $SLACK_BOT_TOKEN" -H "Content-Type: application/json" \
  -X POST https://slack.com/api/chat.postMessage \
  -d '{"channel":"<channel-id>","text":"<message>","thread_ts":"<thread-ts>"}'
```

## Safety rules

- Never print secrets: no bot token, user token, signing secret, OAuth client secret or `Authorization` header in output or logs.
- Least privilege: request only the scopes the task needs; prefer a bot token; never install a workspace-wide app without a human owner.
- Read before write: read the channel and thread, confirm the audience, then post. Show the channel, thread and message text and get approval before sending.
- Destructive calls (delete message, archive channel, remove user, revoke token) need explicit confirmation and a named target.
- Never mass-DM users, never post to external or shared channels without approval, and never paste secrets or personal data into a message.
- Respect rate limits: on `429`, wait for `Retry-After` and retry once; never loop on a failing post.

## Dirgha here

Dirgha gates Slack reads, posts and app changes before they run, records a signed receipt of each allowed or denied action, and scans the workspace configuration for exposed tokens and over-broad app scopes.
