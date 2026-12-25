---
name: saas-hubspot
description: Use when an agent needs to inspect or operate HubSpot - confirm the portal and private app, search and read CRM objects, inspect properties and pipelines, call the CRM API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# HubSpot

HubSpot exposes CRM objects (contacts, companies, deals, tickets), properties, pipelines and marketing assets through the HubSpot API. The `hs` CLI manages developer projects, accounts and CMS files; CRM record reads and writes go through the CRM API v3 with a private app access token.

## When to use

- Confirm the portal, account and private app scopes before any call.
- Search and read contacts, companies, deals, tickets, owners and pipelines.
- Read property definitions and object schemas.
- Create or update a CRM record, or upload a CMS file, after review and explicit approval.
- Not for: deleting records or properties, changing portal settings, or sending marketing email without a human owner.

## Preconditions

- Credentials come from a HubSpot private app access token in `HUBSPOT_ACCESS_TOKEN` (Bearer) or an OAuth app token. Never print the access token, client secret or contact personal data.
- Confirm the account and scopes first: `hs account list` and `GET https://api.hubapi.com/account-info/v3/details`.
- Least privilege: use a private app scoped to the exact CRM objects and operations the task needs; prefer read-only scopes for investigation; never use a legacy API key.
- CLI: HubSpot CLI (`hs --version`). API: HubSpot CRM API v3 (`https://api.hubapi.com/crm/v3/...`).

## Commands

### CLI

```bash
hs --version
hs account auth
hs account list
hs project list
hs project create
hs project upload
hs cms list <path>
hs cms upload <src> <dest>
```

### API

```bash
# Use a private app token scoped to the CRM objects needed; never echo it.
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/account-info/v3/details"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/objects/contacts?limit=10&properties=email,firstname,lastname"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/objects/companies?limit=10&properties=name,domain"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/objects/deals?limit=10&properties=dealname,dealstage,amount"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/objects/tickets?limit=10&properties=subject,status"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/properties/contacts"
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
  "https://api.hubapi.com/crm/v3/pipelines/deals"
# Search and writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.hubapi.com/crm/v3/objects/contacts/search" \
  -d '{"filterGroups":[{"filters":[{"propertyName":"email","operator":"EQ","value":"<email>"}]}],"limit":10}'
curl -s -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://api.hubapi.com/crm/v3/objects/deals/<deal-id>" \
  -d '{"properties":{"dealstage":"<stage-id>"}}'
```

## Safety rules

- Never print secrets: no access token, client secret, refresh token or contact personal data in output or logs.
- Least privilege: use a private app scoped to the exact CRM objects and operations the task needs; prefer read-only scopes for investigation; never use a legacy API key.
- Read before write: read the record, property definitions and pipeline stages, then write. Show the object, record ID, properties and reason and get approval before writing.
- Destructive calls (delete a record, archive a property, change a pipeline or portal setting) need explicit confirmation and a named target.
- Bound every list and search with `limit` and pagination; never export the full contact database into a conversation or an unapproved file.
- Treat contact, deal and ticket data as personal data; mask or exclude it in output and never send marketing email or enroll a contact in a sequence without a human owner.

## Dirgha here

Dirgha gates each HubSpot call before it runs, records a signed receipt of the allowed or denied action, and scans private app scopes and CRM exports for over-broad access, unmasked personal data and bulk changes without an owner.
