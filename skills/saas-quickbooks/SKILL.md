---
name: saas-quickbooks
description: Use when an agent needs to inspect or operate QuickBooks Online - confirm the realm and environment, query customers, invoices, bills and accounts, call the QuickBooks API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# QuickBooks Online

QuickBooks Online exposes company data (customers, vendors, invoices, bills, accounts, journal entries) through the QuickBooks Online Accounting API v3. Intuit ships no first-party CLI; the API is called with `curl` or an SDK using OAuth 2.0 tokens scoped to a realm.

## When to use

- Confirm the realm ID, environment (sandbox or production) and app scopes before any call.
- Query and read customers, vendors, invoices, bills, payments, accounts and company info.
- Read reports such as profit and loss, balance sheet and aged receivables.
- Create or update a draft invoice, bill or customer after review and explicit approval.
- Not for: deleting transactions, posting journal entries, changing company settings or closing books without a human owner.

## Preconditions

- Credentials come from an Intuit OAuth 2.0 app with a refresh token in the environment; the access token is short-lived. Never print the access token, refresh token, client secret or customer financial data.
- Confirm the realm and environment first: `GET https://quickbooks.api.intuit.com/v3/company/<realmId>/companyinfo/<realmId>` (production) or `https://sandbox-quickbooks.api.intuit.com/v3/company/<realmId>/companyinfo/<realmId>` (sandbox).
- Least privilege: request only the scopes the task needs (`com.intuit.quickbooks.accounting` for accounting reads); prefer sandbox for development; never use production credentials for testing.
- CLI: no first-party CLI; use `curl` or the official Intuit SDKs. API: QuickBooks Online Accounting API v3 (`https://quickbooks.api.intuit.com/v3/company/<realmId>/...`).

## Commands

### CLI

```bash
# No first-party QuickBooks CLI: use curl or the official Intuit SDKs.
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/companyinfo/<realmId>"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  --get --data-urlencode "query=SELECT * FROM Customer WHERE Active = true MAXRESULTS 10" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/query"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  --get --data-urlencode "query=SELECT * FROM Invoice WHERE TxnDate >= '2026-01-01' MAXRESULTS 10" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/query"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/invoice/<invoice-id>"
```

### API

```bash
# Use a realm-scoped OAuth token; never echo it.
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/companyinfo/<realmId>"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  --get --data-urlencode "query=SELECT * FROM Account WHERE Active = true MAXRESULTS 20" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/query"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  --get --data-urlencode "query=SELECT * FROM Bill MAXRESULTS 10" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/query"
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://quickbooks.api.intuit.com/v3/company/<realmId>/reports/ProfitAndLoss?start_date=2026-01-01&end_date=2026-03-31"
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $QUICKBOOKS_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://quickbooks.api.intuit.com/v3/company/<realmId>/customer" \
  -d '{"DisplayName":"<display-name>"}'
```

## Safety rules

- Never print secrets: no access token, refresh token, client secret, bank details or customer financial data in output or logs.
- Least privilege: request only the scopes the task needs; prefer sandbox for development; never use production credentials for testing.
- Read before write: read the customer, invoice, bill or account, then write. Show the realm, entity, amount, currency and reason and get approval before writing.
- Destructive calls (delete a transaction, void an invoice, post a journal entry, close books, change company settings) need explicit confirmation and a named target.
- Bound every query with `MAXRESULTS` and filters; never run an unbounded query or a bulk update against production books.
- Treat financial and customer data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each QuickBooks call before it runs, records a signed receipt of the allowed or denied action, and scans app scopes and accounting writes for over-broad access, unbounded queries and money-moving changes without an owner.
