---
name: saas-oracle-fusion
description: Use when an agent needs to inspect or operate Oracle Fusion Cloud ERP - confirm the instance, pod and integration user, read invoices, suppliers, purchase orders, payments and ledger balances, call the Fusion REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Oracle Fusion Cloud ERP

Oracle Fusion Cloud ERP exposes financials, procurement, payables, receivables, general ledger and project data through REST APIs under `/fscmRestApi/resources/<version>/`. Oracle ships no first-party ERP CLI; the API is called with `curl` or an HTTP client using OAuth 2.0 or basic auth for a scoped integration user.

## When to use

- Confirm the Fusion instance, pod, API version and integration user before any call.
- Read invoices, suppliers, purchase orders, payments, ledger balances and ERP integration jobs.
- Create or update an invoice, supplier or purchase order after review and explicit approval.
- Not for: posting or reversing journal entries, paying invoices, closing a period, or changing roles or security without a human owner.

## Preconditions

- Credentials come from a Fusion integration user in `FUSION_USERNAME` and `FUSION_PASSWORD` (Basic) or an OAuth 2.0 client in `FUSION_CLIENT_ID` and `FUSION_CLIENT_SECRET`; the instance host is in `FUSION_HOST` (for example `<instance>.fa.<datacenter>.oraclecloud.com`, without the scheme). Never print the password, client secret, access token or financial data.
- Confirm the instance and API version first: `GET https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/invoices?limit=1` or `GET .../erpintegrations?limit=1`.
- Least privilege: use an integration user with roles scoped to the exact module and operations the task needs; prefer read-only for investigation; never use an administrator role for routine reads.
- CLI: no first-party Fusion ERP CLI; use `curl` or an HTTP client. API: Oracle Fusion Cloud ERP REST API (`https://<instance>.fa.<datacenter>.oraclecloud.com/fscmRestApi/resources/11.13.18.05/...`).

## Commands

### CLI

```bash
# No first-party Fusion ERP CLI: use curl or an HTTP client with a scoped user.
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/invoices?limit=10" | jq '.items[] | {InvoiceId, InvoiceNumber, InvoiceAmount, InvoiceCurrency}'
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/suppliers?limit=10" | jq '.items[] | {SupplierId, Supplier, SupplierNumber}'
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/purchaseOrders?limit=10" | jq '.items[] | {POHeaderId, OrderNumber, Status}'
```

### API

```bash
# Use a scoped integration user; never echo the password or token.
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/invoices?limit=10"
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/invoices/<invoice-id>"
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/ledgerBalances?limit=10"
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Accept: application/json" \
  "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/payablesPayments?limit=10"
# Writes: read the invoice first; show the change and get approval.
curl -s -u "$FUSION_USERNAME:$FUSION_PASSWORD" -H "Content-Type: application/json" -H "Accept: application/json" \
  -X PATCH "https://$FUSION_HOST/fscmRestApi/resources/11.13.18.05/invoices/<invoice-id>" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no password, client secret, access token, supplier or invoice financial data in output or logs.
- Least privilege: use an integration user with module-scoped roles; prefer read-only for investigation; never use an administrator role for routine reads.
- Read before write: read the invoice, supplier or purchase order, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete, cancel an invoice, pay an invoice, post or reverse a journal, close a period) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `limit`, `offset` and `fields`; never run an unbounded query or a bulk update against production data.
- Treat financial and supplier data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Fusion ERP call before it runs, records a signed receipt of the allowed or denied action, and scans integration user roles and financial writes for over-broad access, unbounded queries and changes without an owner.
