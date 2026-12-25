---
name: saas-intercom
description: Use when an agent needs to inspect or operate Intercom - confirm the workspace and token scopes, read and search contacts, companies, conversations and tickets, call the Intercom REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Intercom

Intercom exposes contacts, companies, conversations, tickets, admins and tags through its REST API at `https://api.intercom.io`. Intercom ships no first-party CLI; the API is called with `curl` or an HTTP client using a bearer access token and the `Intercom-Version` header.

## When to use

- Confirm the workspace, token scopes and API version before any call.
- Read and search contacts, companies, conversations, tickets, admins and tags.
- Reply to a conversation, add a note, or update a ticket after review and explicit approval.
- Not for: deleting contacts or conversations, changing workspace or security settings, or sending messages to all users without a human owner.

## Preconditions

- Credentials come from an Intercom access token in `INTERCOM_ACCESS_TOKEN` (Bearer) with `Intercom-Version: 2.19`; OAuth tokens are scoped to the workspace. Never print the token, contact personal data or conversation content with secrets.
- Confirm the workspace and token first: `GET https://api.intercom.io/me`.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- CLI: no first-party Intercom CLI; use `curl` or an HTTP client. API: Intercom REST API (`https://api.intercom.io/...`).

## Commands

### CLI

```bash
# No first-party Intercom CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/me" | jq '{id, name, email}'
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/contacts?per_page=10" | jq '.data[] | {id, name, email}'
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/conversations?per_page=10" | jq '.data[] | {id, title, state}'
```

### API

```bash
# Use a scoped token; never echo the token or contact data.
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/contacts?per_page=10"
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/conversations?per_page=10"
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  "https://api.intercom.io/tickets?per_page=10"
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  -H "Content-Type: application/json" -X POST "https://api.intercom.io/contacts/search" \
  -d '{"query":{"field":"email","operator":"=","value":"<email>"}}'
# Writes: read the conversation first; show the reply and get approval.
curl -s -H "Authorization: Bearer $INTERCOM_ACCESS_TOKEN" -H "Intercom-Version: 2.19" \
  -H "Content-Type: application/json" -X POST "https://api.intercom.io/conversations/<conversation-id>/reply" \
  -d '{"message_type":"comment","type":"admin","admin_id":"<admin-id>","body":"<reply-body>"}'
```

## Safety rules

- Never print secrets: no access token, contact personal data or conversation content with credentials in output or logs.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- Read before write: read the conversation or ticket, show the reply, visibility and reason, and get explicit human approval before writing.
- Destructive calls (delete a contact or conversation, close or snooze in bulk, change workspace settings) are irreversible; they need explicit confirmation and a named target.
- Bound lists with `per_page` and pagination; never send a public reply or message to all users without approval.
- Treat contact and conversation data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Intercom call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes and conversation writes for over-broad access, public replies without review and bulk messages without an owner.
