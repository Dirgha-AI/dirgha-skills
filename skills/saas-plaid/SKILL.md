---
name: saas-plaid
description: Use when an agent needs to inspect or operate Plaid - confirm the environment and linked Items, read accounts, balances, transactions, identity, investments and liabilities, call the Plaid CLI or API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Plaid

Plaid exposes linked financial accounts, balances, transactions, identity, auth, investments and liabilities through its REST API. The `plaid` CLI wraps Link, Balance, Transactions, Investments and Liabilities for terminal and agent use; production access is gated by the Trial plan.

## When to use

- Confirm the environment (sandbox or production), client ID and linked Items before any call.
- Link an institution, list Items, and read accounts, balances, transactions, identity, holdings and liabilities.
- Create a sandbox Item or read sandbox data for development.
- Not for: moving money, deleting Items, or changing production webhooks without a human owner.

## Preconditions

- Credentials come from `plaid login` (the CLI stores tokens locally) or `PLAID_CLIENT_ID` and `PLAID_SECRET` in the environment; `PLAID_ENV` selects sandbox or production. Never print the secret, access token or account and transaction data.
- Confirm the environment and Items first: `plaid doctor` and `plaid item list`.
- Least privilege: use sandbox credentials for development; request only the products the task needs (`--products transactions,liabilities`); never use production credentials for routine reads.
- CLI: Plaid CLI (`plaid --version`). API: Plaid API (`https://sandbox.plaid.com` and `https://production.plaid.com`).

## Commands

### CLI

```bash
plaid --version
plaid login
plaid doctor
plaid config set --env sandbox
plaid sandbox link --products transactions,liabilities
plaid item list
plaid link --products transactions,liabilities
plaid link --item <item-id-or-alias>
plaid balance
plaid transactions list --count 10
plaid investments holdings
plaid investments transactions
plaid liabilities
```

### API

```bash
# Use sandbox credentials for development; never echo the secret or access token.
curl -s -H "Content-Type: application/json" \
  -d '{"client_id":"'"$PLAID_CLIENT_ID"'","secret":"'"$PLAID_SECRET"'","institution_id":"ins_109508","initial_products":["transactions"],"options":{"override_username":"user_good","override_password":"pass_good"}}' \
  "https://sandbox.plaid.com/sandbox/public_token/create"
curl -s -H "Content-Type: application/json" \
  -d '{"client_id":"'"$PLAID_CLIENT_ID"'","secret":"'"$PLAID_SECRET"'","public_token":"<public-token>"}' \
  "https://sandbox.plaid.com/item/public_token/exchange"
curl -s -H "Content-Type: application/json" \
  -d '{"client_id":"'"$PLAID_CLIENT_ID"'","secret":"'"$PLAID_SECRET"'","access_token":"<access-token>"}' \
  "https://sandbox.plaid.com/accounts/balance/get"
curl -s -H "Content-Type: application/json" \
  -d '{"client_id":"'"$PLAID_CLIENT_ID"'","secret":"'"$PLAID_SECRET"'","access_token":"<access-token>","count":10}' \
  "https://sandbox.plaid.com/transactions/sync"
curl -s -H "Content-Type: application/json" \
  -d '{"client_id":"'"$PLAID_CLIENT_ID"'","secret":"'"$PLAID_SECRET"'","access_token":"<access-token>"}' \
  "https://sandbox.plaid.com/liabilities/get"
```

## Safety rules

- Never print secrets: no client secret, access token, bank account numbers or transaction data in output or logs.
- Least privilege: use sandbox credentials for development; request only the products the task needs; never use production credentials for routine reads.
- Read before write: read the Item, accounts and balances, then act. Show the institution, accounts, products and reason and get explicit human approval before linking a production Item or changing webhooks.
- Destructive calls (remove an Item, revoke an access token, change production webhooks) are irreversible; they need explicit confirmation and a named target.
- Bound every transaction and holdings read with a count, date range or cursor; never export the full transaction history into a conversation or an unapproved file.
- Treat account, identity and transaction data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Plaid call before it runs, records a signed receipt of the allowed or denied action, and scans linked Items, product scopes and data reads for over-broad access, unmasked financial data and changes without an owner.
