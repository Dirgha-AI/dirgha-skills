---
name: saas-brex
description: Use when an agent needs to inspect or operate Brex - confirm the account and token scopes, read users, cards, accounts, transactions, vendors and payments, call the Brex REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Brex

Brex exposes users, cards, card and cash accounts, transactions, expenses, vendors, payments, budgets and trips through its REST APIs at `https://api.brex.com`. Brex ships no first-party CLI; the API is called with `curl` or an HTTP client using a bearer user token or OAuth 2.0.

## When to use

- Confirm the Brex account, token scopes and user role before any call.
- Read users, cards, card and cash accounts, transactions, statements, vendors and payments.
- Create a vendor, send a payment, or update a card after review and explicit approval.
- Not for: moving money, changing bank accounts, or changing roles and limits without a human owner.

## Preconditions

- Credentials come from a Brex user token in `BREX_API_TOKEN` (Bearer) or an OAuth 2.0 access token; tokens are scoped to one Brex account. Never print the token, card number, bank details or employee personal data.
- Confirm the account and user first: `GET https://api.brex.com/v2/users/me`.
- Least privilege: create a token with only the scopes the task needs (for example `transactions.card.readonly` or `accounts.card.readonly`); prefer read-only for investigation; never use an admin token for routine reads.
- CLI: no first-party Brex CLI; use `curl` or an HTTP client. API: Brex REST APIs (`https://api.brex.com/v2/...` and `https://api.brex.com/v1/...`).

## Commands

### CLI

```bash
# No first-party Brex CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/users/me" | jq '{id, email, role}'
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/accounts/card" | jq '.[] | {id, status, current_balance}'
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/transactions/card/primary?limit=10" | jq '.transactions[] | {id, amount, merchant}'
```

### API

```bash
# Use a scoped token; never echo the token or card data.
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/users/me"
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/accounts/card"
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/accounts/cash"
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v2/transactions/card/primary?limit=10"
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" \
  "https://api.brex.com/v1/vendors?limit=10"
# Writes: read the vendor or card first; show the change and get approval.
curl -s -H "Authorization: Bearer $BREX_API_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.brex.com/v1/vendors" \
  -d '{"company_name":"<company-name>"}'
```

## Safety rules

- Never print secrets: no API token, card number, bank details or employee personal data in output or logs.
- Least privilege: create a token with only the scopes the task needs; prefer read-only for investigation; never use an admin token for routine reads.
- Read before write: read the vendor, card or account, show the fields, amount, old and new values and reason, and get explicit human approval before writing or sending a payment.
- Destructive calls (send a payment, lock or cancel a card, change limits) move money or are irreversible; they need explicit confirmation and a named target.
- Never change bank accounts, roles or limits without a human owner; verify webhook signatures before acting on them.
- Treat transaction, card and employee data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Brex call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes, card actions and payment writes for over-broad access, unreviewed payments and changes without an owner.
