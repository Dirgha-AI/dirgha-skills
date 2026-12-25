---
name: saas-ariba
description: Use when an agent needs to inspect or operate SAP Ariba - confirm the data center, realm and application key, read approvals, requisitions and procurement data, call the SAP Ariba APIs, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SAP Ariba

SAP Ariba exposes sourcing, procurement, approval, supplier and network data through APIs on the SAP Ariba Developer Portal, protected by an API Gateway with OAuth 2.0 and an application key. SAP Ariba ships no first-party CLI; the API is called with `curl` or an HTTP client using a bearer token and the `apiKey` header.

## When to use

- Confirm the data center, realm, application key and OAuth scopes before any call.
- Read approval changes, requisitions, purchase orders, suppliers and sourcing events.
- Create or update a requisition or supplier record after review and explicit approval.
- Not for: approving or paying invoices, deleting records, or changing realm or security settings without a human owner.

## Preconditions

- Credentials come from an SAP Ariba Developer Portal application (`ARIBA_CLIENT_ID` and `ARIBA_CLIENT_SECRET`) exchanged at `POST https://api.ariba.com/v2/oauth/token` for an access token, plus the application key in `ARIBA_API_KEY`; the runtime URL is in `ARIBA_RUNTIME_URL` (for example `https://openapi.ariba.com`). Never print the client secret, access token, API key or supplier and financial data.
- Confirm the data center and token first: `POST https://api.ariba.com/v2/oauth/token`, then `GET https://openapi.ariba.com/api/approval/v1/prod/changes?realm=<realm>&limit=1` with `apiKey` and `Authorization` headers.
- Least privilege: request only the APIs and scopes the task needs in the developer portal; prefer read-only for investigation; never use a write-all application for routine reads.
- CLI: no first-party SAP Ariba CLI; use `curl` or an HTTP client. API: SAP Ariba APIs (`https://openapi.ariba.com/api/...`; EU, CN, UAE, KSA, AU and JP data centers use their own hosts).

## Commands

### CLI

```bash
# No first-party SAP Ariba CLI: use curl or an HTTP client with a scoped application.
curl -s -X POST "https://api.ariba.com/v2/oauth/token" \
  -u "$ARIBA_CLIENT_ID:$ARIBA_CLIENT_SECRET" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" | jq '{token_type, expires_in}'
curl -s -H "apiKey: $ARIBA_API_KEY" -H "Authorization: Bearer $ARIBA_ACCESS_TOKEN" \
  -H "Accept: application/json" \
  "https://openapi.ariba.com/api/approval/v1/prod/changes?realm=<realm>&limit=10" | jq '.items[] | {id, state}'
```

### API

```bash
# Use a scoped application; never echo the client secret, token or API key.
curl -s -H "apiKey: $ARIBA_API_KEY" -H "Authorization: Bearer $ARIBA_ACCESS_TOKEN" \
  -H "Accept: application/json" \
  "https://openapi.ariba.com/api/approval/v1/prod/changes?realm=<realm>&limit=10"
curl -s -H "apiKey: $ARIBA_API_KEY" -H "Authorization: Bearer $ARIBA_ACCESS_TOKEN" \
  -H "Accept: application/json" \
  "https://openapi.ariba.com/api/procurement/v1/requisitions?realm=<realm>&limit=10"
curl -s -H "apiKey: $ARIBA_API_KEY" -H "Authorization: Bearer $ARIBA_ACCESS_TOKEN" \
  -H "Accept: application/json" \
  "https://openapi.ariba.com/api/procurement/v1/requisitions/<requisition-id>?realm=<realm>"
# Writes: read the requisition first; show the change and get approval.
curl -s -H "apiKey: $ARIBA_API_KEY" -H "Authorization: Bearer $ARIBA_ACCESS_TOKEN" \
  -H "Content-Type: application/json" -H "Accept: application/json" \
  -X POST "https://openapi.ariba.com/api/procurement/v1/requisitions?realm=<realm>" \
  -d '{"title":"<title>","lineItems":[]}'
```

## Safety rules

- Never print secrets: no client secret, access token, API key, supplier or financial data in output or logs.
- Least privilege: request only the APIs and scopes the task needs in the developer portal; prefer read-only for investigation; never use a write-all application for routine reads.
- Read before write: read the requisition or approval, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (approve or pay an invoice, cancel a requisition, delete a record) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and `skip`; never export the full supplier or requisition list into a conversation or an unapproved file.
- Treat supplier and financial data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each SAP Ariba call before it runs, records a signed receipt of the allowed or denied action, and scans application scopes and procurement writes for over-broad access, unreviewed approvals and changes without an owner.
