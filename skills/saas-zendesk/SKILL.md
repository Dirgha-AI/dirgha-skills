---
name: saas-zendesk
description: Use when an agent needs to inspect or operate Zendesk - confirm the subdomain and agent identity, read and search tickets, users, organizations and comments, call the Support API v2, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Zendesk

Zendesk Support exposes tickets, users, organizations, groups, comments and search through the Ticketing API v2 at `https://<subdomain>.zendesk.com/api/v2`. Zendesk ships no first-party ticketing CLI; ZCLI manages apps and themes, while ticket reads and writes go through the API with Basic or OAuth bearer auth.

## When to use

- Confirm the subdomain, agent identity and API token or OAuth scopes before any call.
- Read and search tickets, users, organizations, groups and ticket comments.
- Create or update a ticket, add a comment, or change status after review and explicit approval.
- Not for: deleting tickets or users, changing account or security settings, or closing tickets in bulk without a human owner.

## Preconditions

- Credentials come from a Zendesk API token in `ZENDESK_API_TOKEN` with `ZENDESK_EMAIL` (Basic auth) or an OAuth access token in `ZENDESK_ACCESS_TOKEN`; the subdomain is in `ZENDESK_SUBDOMAIN`. Never print the token, requester personal data or ticket content with secrets.
- Confirm the subdomain and agent first: `GET https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/users/me.json`.
- Least privilege: use an agent role or OAuth token scoped to the tickets and organizations the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- CLI: no first-party ticketing CLI (ZCLI manages apps and themes); use `curl` or an HTTP client. API: Zendesk Support API v2 (`https://<subdomain>.zendesk.com/api/v2/...`).

## Commands

### CLI

```bash
# No first-party ticketing CLI (ZCLI manages apps and themes): use curl or an HTTP client.
curl -s -u "$ZENDESK_EMAIL/token:$ZENDESK_API_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/users/me.json" | jq '.user | {id, name, role}'
curl -s -u "$ZENDESK_EMAIL/token:$ZENDESK_API_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/tickets?per_page=10" | jq '.tickets[] | {id, subject, status, priority}'
curl -s -u "$ZENDESK_EMAIL/token:$ZENDESK_API_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/search.json?query=type%3Aticket+status%3Aopen" | jq '.results[] | {id, subject, status}'
```

### API

```bash
# Use a scoped token; never echo the token or requester data.
curl -s -H "Authorization: Bearer $ZENDESK_ACCESS_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/tickets?per_page=10"
curl -s -H "Authorization: Bearer $ZENDESK_ACCESS_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/tickets/<ticket-id>.json"
curl -s -H "Authorization: Bearer $ZENDESK_ACCESS_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/tickets/<ticket-id>/comments.json"
curl -s -H "Authorization: Bearer $ZENDESK_ACCESS_TOKEN" \
  "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/organizations?per_page=10"
# Writes: read the ticket first; show the change and get approval.
curl -s -H "Authorization: Bearer $ZENDESK_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PUT "https://$ZENDESK_SUBDOMAIN.zendesk.com/api/v2/tickets/<ticket-id>.json" \
  -d '{"ticket":{"status":"open","comment":{"body":"<comment-body>","public":false}}}'
```

## Safety rules

- Never print secrets: no API token, OAuth token, requester personal data or ticket content with credentials in output or logs.
- Least privilege: use an agent role or OAuth token scoped to the tickets and organizations the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- Read before write: read the ticket, show the fields, old and new values, comment visibility and reason, and get explicit human approval before writing.
- Destructive calls (delete a ticket or user, bulk update, change security settings) are irreversible; they need explicit confirmation and a named target.
- Bound searches and lists with `per_page` and pagination; never make an internal comment public or send a bulk reply without approval.
- Treat ticket and requester data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Zendesk call before it runs, records a signed receipt of the allowed or denied action, and scans agent roles, OAuth scopes and ticket writes for over-broad access, public replies without review and bulk changes without an owner.
