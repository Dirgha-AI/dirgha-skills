---
name: saas-freshdesk
description: Use when an agent needs to inspect or operate Freshdesk - confirm the helpdesk domain and agent identity, read and search tickets, contacts and companies, call the Freshdesk API v2, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Freshdesk

Freshdesk exposes tickets, contacts, companies, agents, groups, conversations and search through its REST API v2 at `https://<domain>.freshdesk.com/api/v2`. Freshdesk ships no first-party CLI; the API is called with `curl` or an HTTP client using an API key over HTTP Basic auth.

## When to use

- Confirm the helpdesk domain, agent identity and API key permissions before any call.
- Read and search tickets, contacts, companies, agents and groups.
- Create or update a ticket, add a note or reply, or change status after review and explicit approval.
- Not for: deleting tickets or contacts, changing account or security settings, or sending bulk replies without a human owner.

## Preconditions

- Credentials come from a Freshdesk API key in `FRESHDESK_API_KEY` with the helpdesk domain in `FRESHDESK_DOMAIN`; authenticate with HTTP Basic (`api_key:X`). Never print the API key, requester personal data or ticket content with secrets.
- Confirm the domain and agent first: `GET https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/agents/me`.
- Least privilege: use a service account or agent with the minimum role and scope; prefer read-only for investigation; never use an account admin API key for routine reads.
- CLI: no first-party Freshdesk CLI; use `curl` or an HTTP client. API: Freshdesk API v2 (`https://<domain>.freshdesk.com/api/v2/...`).

## Commands

### CLI

```bash
# No first-party Freshdesk CLI: use curl or an HTTP client with a scoped API key.
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/agents/me" | jq '{id, type, contact}'
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets?per_page=10" | jq '.[] | {id, subject, status, priority}'
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/contacts?per_page=10" | jq '.[] | {id, name, email}'
```

### API

```bash
# Use a scoped API key; never echo the key or requester data.
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets?per_page=10"
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets/<ticket-id>"
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets/<ticket-id>/conversations"
curl -s -u "$FRESHDESK_API_KEY:X" \
  "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/companies?per_page=10"
# Writes: read the ticket first; show the change and get approval.
curl -s -u "$FRESHDESK_API_KEY:X" -H "Content-Type: application/json" \
  -X PUT "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets/<ticket-id>" \
  -d '{"status":2,"priority":2,"description":"<description>"}'
curl -s -u "$FRESHDESK_API_KEY:X" -H "Content-Type: application/json" \
  -X POST "https://$FRESHDESK_DOMAIN.freshdesk.com/api/v2/tickets/<ticket-id>/notes" \
  -d '{"body":"<note-body>","private":true}'
```

## Safety rules

- Never print secrets: no API key, requester personal data or ticket content with credentials in output or logs.
- Least privilege: use a service account or agent with the minimum role and scope; prefer read-only for investigation; never use an account admin API key for routine reads.
- Read before write: read the ticket, show the fields, old and new values, note visibility and reason, and get explicit human approval before writing.
- Destructive calls (delete a ticket or contact, bulk update, change account settings) are irreversible; they need explicit confirmation and a named target.
- Bound searches and lists with `per_page` and pagination; never send a public reply or bulk reply without approval.
- Treat ticket and contact data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Freshdesk call before it runs, records a signed receipt of the allowed or denied action, and scans agent roles and ticket writes for over-broad access, public replies without review and bulk changes without an owner.
