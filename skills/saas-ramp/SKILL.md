---
name: saas-ramp
description: Use when an agent needs to inspect or operate Ramp - confirm the business and token scopes, read transactions, cards, bills, vendors and approvals, call the Ramp CLI or Developer API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Ramp

Ramp exposes transactions, cards, bills, vendors, purchase orders, reimbursements, users, approvals and audit logs through the Ramp Developer API at `https://api.ramp.com/developer/v1`. The `ramp` CLI gives terminal and agent access to the same API with OAuth sign-in and read-only mode; every command runs as the signed-in user's role.

## When to use

- Confirm the business, environment (production or sandbox) and token scopes before any call.
- Read transactions, cards, bills, vendors, purchase orders, reimbursements, users and audit logs.
- Approve a bill, upload a receipt, or create a purchase order after review and explicit approval.
- Not for: moving money, changing bank accounts, or changing roles and spend programs without a human owner.

## Preconditions

- Credentials come from `ramp auth login` (the CLI stores OAuth tokens locally) or an OAuth 2.0 access token from `POST https://api.ramp.com/developer/v1/token`; use `--read-only` for investigation and `--env sandbox` for development. Never print the client secret, access token, card data or employee personal data.
- Confirm the business and user first: `ramp users me` or `GET https://api.ramp.com/developer/v1/users`.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use a write-all token for routine reads.
- CLI: Ramp CLI (`ramp --version`). API: Ramp Developer API (`https://api.ramp.com/developer/v1/...`).

## Commands

### CLI

```bash
ramp --version
ramp auth login --read-only
ramp users me
ramp transactions get <transaction-id>
ramp bills search --query "<query>"
ramp bills pending
ramp bills approve <bill-id>
ramp --help
```

### API

```bash
# Use a scoped token; never echo the client secret or token.
curl -s -H "Authorization: Bearer $RAMP_ACCESS_TOKEN" \
  "https://api.ramp.com/developer/v1/users" | jq '.data[] | {id, email, role}'
curl -s -H "Authorization: Bearer $RAMP_ACCESS_TOKEN" \
  "https://api.ramp.com/developer/v1/transactions?limit=10" | jq '.data[] | {id, amount, merchant_name}'
curl -s -H "Authorization: Bearer $RAMP_ACCESS_TOKEN" \
  "https://api.ramp.com/developer/v1/bills?limit=10" | jq '.data[] | {id, status, amount}'
curl -s -H "Authorization: Bearer $RAMP_ACCESS_TOKEN" \
  "https://api.ramp.com/developer/v1/purchase-orders?limit=10"
# Writes: read the bill or vendor first; show the change and get approval.
curl -s -H "Authorization: Bearer $RAMP_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.ramp.com/developer/v1/bills" \
  -d '{"vendor_id":"<vendor-id>","invoice_number":"<invoice-number>","amount":{"amount":1000,"currency_code":"USD"}}'
```

## Safety rules

- Never print secrets: no client secret, access token, card data or employee personal data in output or logs.
- Least privilege: use a token scoped to the resources and operations the task needs; prefer read-only for investigation; never use a write-all token for routine reads.
- Read before write: read the bill, transaction or vendor, show the fields, amount, old and new values and reason, and get explicit human approval before writing or approving.
- Destructive calls (approve a bill, pay a vendor, cancel a card, change spend limits) move money or are irreversible; they need explicit confirmation and a named target.
- The Developer API has no bill-approval endpoint; approve bills only through the Ramp CLI or Ramp MCP as an authorized reviewer.
- Treat transaction, card and employee data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Ramp call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes, approvals and spend writes for over-broad access, unreviewed approvals and changes without an owner.
