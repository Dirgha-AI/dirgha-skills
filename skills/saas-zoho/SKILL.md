---
name: saas-zoho
description: Use when an agent needs to inspect or operate Zoho CRM - confirm the data center and token scopes, read and search records, run bounded COQL queries, call the Zoho CRM API v8, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Zoho CRM

Zoho CRM exposes leads, contacts, accounts, deals, activities and metadata through the Zoho CRM API v8 at `https://www.zohoapis.com/crm/v8` (or the region-specific domain). Zoho ships no general CRM CLI; the ZDK CLI scaffolds extensions, while record reads and writes go through the API with OAuth 2.0.

## When to use

- Confirm the data center, API version, token scopes and module before any call.
- Read and search records, run bounded COQL queries, and inspect modules and fields.
- Create or update a record, or add a note or task, after review and explicit approval.
- Not for: deleting records, changing org settings or sharing rules, or bulk-updating records without a human owner.

## Preconditions

- Credentials come from a Zoho OAuth 2.0 token in `ZOHO_ACCESS_TOKEN` (header `Authorization: Zoho-oauthtoken <token>`) with scopes such as `ZohoCRM.modules.READ` and `ZohoCRM.coql.READ`; the data center domain is in `ZOHO_API_DOMAIN` (for example `https://www.zohoapis.com`). Never print the token, refresh token, client secret or customer personal data.
- Confirm the data center and token first: `GET https://www.zohoapis.com/crm/v8/settings/modules` or the region-specific domain.
- Least privilege: use a token scoped to the modules and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- CLI: no general Zoho CRM CLI (ZDK CLI scaffolds extensions); use `curl` or an HTTP client. API: Zoho CRM API v8 (`https://www.zohoapis.com/crm/v8/...`).

## Commands

### CLI

```bash
# No general Zoho CRM CLI (ZDK CLI scaffolds extensions): use curl or an HTTP client.
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" \
  "https://www.zohoapis.com/crm/v8/settings/modules" | jq '.modules[] | {api_name, singular_label}'
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" \
  "https://www.zohoapis.com/crm/v8/Leads?per_page=10" | jq '.data[] | {id, Last_Name, Company}'
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" \
  "https://www.zohoapis.com/crm/v8/Deals?per_page=10" | jq '.data[] | {id, Deal_Name, Stage}'
```

### API

```bash
# Use a scoped token; never echo the token or customer data.
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" \
  "https://www.zohoapis.com/crm/v8/Contacts?per_page=10"
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" \
  "https://www.zohoapis.com/crm/v8/Contacts/<record-id>"
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://www.zohoapis.com/crm/v8/coql" \
  -d '{"select_query":"select Last_Name, First_Name, Email from Contacts where Last_Name is not null limit 10"}'
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Zoho-oauthtoken $ZOHO_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://www.zohoapis.com/crm/v8/Leads" \
  -d '{"data":[{"Last_Name":"<last-name>","Company":"<company>"}]}'
```

## Safety rules

- Never print secrets: no access token, refresh token, client secret or customer personal data in output or logs.
- Least privilege: use a token scoped to the modules and operations the task needs; prefer read-only for investigation; never use an administrator token for routine reads.
- Read before write: read the record, show the module, fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete a record, change sharing or org settings, bulk update) are irreversible; they need explicit confirmation and a named target.
- Bound every list and COQL query with `per_page` and `limit`; never run an unbounded query or a bulk update against production records.
- Treat customer data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Zoho CRM call before it runs, records a signed receipt of the allowed or denied action, and scans OAuth scopes and record writes for over-broad access, unbounded COQL queries and changes without an owner.
