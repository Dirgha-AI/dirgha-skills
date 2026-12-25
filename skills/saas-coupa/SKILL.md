---
name: saas-coupa
description: Use when an agent needs to inspect or operate Coupa - confirm the instance and OAuth client scopes, read requisitions, purchase orders, invoices, suppliers and users, call the Coupa Core API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Coupa

Coupa exposes requisitions, purchase orders, invoices, suppliers, users, contracts and expense reports through the Coupa Core API at `https://<instance>.coupahost.com/api/...`. Coupa ships no first-party CLI; the API is called with `curl` or an HTTP client using OAuth 2.0 client credentials.

## When to use

- Confirm the Coupa instance, environment and OAuth client scopes before any call.
- Read requisitions, purchase orders, invoices, suppliers, users and contracts.
- Create or update a requisition, purchase order or invoice after review and explicit approval.
- Not for: approving or paying invoices, deleting records, or changing approval chains or security settings without a human owner.

## Preconditions

- Credentials come from a Coupa OAuth 2.0 client (`COUPA_CLIENT_ID` and `COUPA_CLIENT_SECRET`) exchanged at `POST https://<instance>.coupahost.com/oauth2/token` with `grant_type=client_credentials` and scopes; the instance is in `COUPA_INSTANCE`. Never print the client secret, access token or supplier and financial data.
- Confirm the instance and token first: `POST https://$COUPA_INSTANCE.coupahost.com/oauth2/token`, then `GET https://$COUPA_INSTANCE.coupahost.com/api/users?limit=1`.
- Least privilege: request scopes scoped to the resources and operations the task needs (for example `core.purchase_orders.read`); prefer read-only for investigation; never use a write-all client for routine reads.
- CLI: no first-party Coupa CLI; use `curl` or an HTTP client. API: Coupa Core API (`https://<instance>.coupahost.com/api/...`).

## Commands

### CLI

```bash
# No first-party Coupa CLI: use curl or an HTTP client with a scoped OAuth client.
curl -s -X POST "https://$COUPA_INSTANCE.coupahost.com/oauth2/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$COUPA_CLIENT_ID&client_secret=$COUPA_CLIENT_SECRET&grant_type=client_credentials&scope=core.purchase_orders.read" \
  | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/purchase_orders?limit=10" | jq '.[] | {id, "po-number", status}'
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/suppliers?limit=10" | jq '.[] | {id, name, status}'
```

### API

```bash
# Use a scoped token; never echo the client secret or token.
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/purchase_orders?limit=10"
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/purchase_orders/<po-id>"
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/invoices?limit=10"
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://$COUPA_INSTANCE.coupahost.com/api/requisitions?limit=10"
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $COUPA_ACCESS_TOKEN" -H "Content-Type: application/json" -H "Accept: application/json" \
  -X POST "https://$COUPA_INSTANCE.coupahost.com/api/requisitions" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no client secret, access token, supplier or invoice financial data in output or logs.
- Least privilege: request scopes scoped to the resources and operations the task needs; prefer read-only for investigation; never use a write-all client for routine reads.
- Read before write: read the requisition, purchase order or invoice, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (approve or pay an invoice, cancel a purchase order, change approval chains) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit` and pagination; never export the full supplier or invoice list into a conversation or an unapproved file.
- Treat supplier and financial data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Coupa call before it runs, records a signed receipt of the allowed or denied action, and scans OAuth scopes and procurement writes for over-broad access, unreviewed approvals and changes without an owner.
