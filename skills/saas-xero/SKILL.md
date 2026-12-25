---
name: saas-xero
description: Use when an agent needs to inspect or operate Xero - confirm the tenant and connection, read contacts, invoices, accounts and reports, call the Xero Accounting API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Xero

Xero exposes contacts, invoices, bills, accounts, bank transactions, payments and reports through the Xero Accounting API. Xero ships no first-party CLI; the API is called with `curl` or an SDK using OAuth 2.0 tokens and a `Xero-tenant-id` header.

## When to use

- Confirm the connected tenant, organisation and scopes before any call.
- Read contacts, invoices, accounts, bank transactions, payments and organisation details.
- Read reports such as profit and loss, balance sheet and aged receivables.
- Create or update a draft invoice, contact or bank transaction after review and explicit approval.
- Not for: deleting transactions, voiding invoices, changing organisation settings or closing periods without a human owner.

## Preconditions

- Credentials come from a Xero OAuth 2.0 app with a refresh token in the environment; access tokens are short-lived. Never print the access token, refresh token, client secret or contact financial data.
- Confirm the tenant and organisation first: `GET https://api.xero.com/connections` and `GET https://api.xero.com/api.xro/2.0/Organisation` with the `Xero-tenant-id` header.
- Least privilege: request only the scopes the task needs (`accounting.transactions.read`, `accounting.contacts.read`, `accounting.reports.read`); prefer read-only for investigation.
- CLI: no first-party CLI; use `curl` or the official Xero SDKs. API: Xero Accounting API (`https://api.xero.com/api.xro/2.0/...`).

## Commands

### CLI

```bash
# No first-party Xero CLI: use curl or the official Xero SDKs.
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://api.xero.com/connections"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Organisation"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Contacts?page=1"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Invoices?statuses=AUTHORISED&page=1"
```

### API

```bash
# Use a tenant-scoped OAuth token; never echo it.
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Organisation"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Accounts"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/BankTransactions?page=1"
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Accept: application/json" "https://api.xero.com/api.xro/2.0/Reports/ProfitAndLoss?fromDate=2026-01-01&toDate=2026-03-31"
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $XERO_ACCESS_TOKEN" -H "Xero-tenant-id: <tenant-id>" \
  -H "Content-Type: application/json" -X POST "https://api.xero.com/api.xro/2.0/Contacts" \
  -d '{"Name":"<contact-name>"}'
```

## Safety rules

- Never print secrets: no access token, refresh token, client secret, bank details or contact financial data in output or logs.
- Least privilege: request only the scopes the task needs; prefer read-only for investigation; never use a broad accounting admin connection for routine reads.
- Read before write: read the contact, invoice, account or transaction, then write. Show the tenant, entity, amount, currency and reason and get approval before writing.
- Destructive calls (delete a transaction, void an invoice, post a manual journal, change organisation settings) need explicit confirmation and a named target.
- Bound every list with `page` and filters; never run an unbounded export or a bulk update against production books.
- Treat financial and contact data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Xero call before it runs, records a signed receipt of the allowed or denied action, and scans connections and accounting writes for over-broad scopes, unbounded queries and money-moving changes without an owner.
