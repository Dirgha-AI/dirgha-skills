---
name: saas-mollie
description: Use when an agent needs to inspect or operate Mollie - confirm the environment and profile, read payments, customers, subscriptions, orders and settlements, call the Mollie API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Mollie

Mollie exposes payments, customers, mandates, subscriptions, orders, refunds, settlements, profiles and balances through its REST API at `https://api.mollie.com/v2`. Mollie ships no first-party CLI; the official SDKs or `curl` call the API with an API key or OAuth access token.

## When to use

- Confirm the environment (test or live), profile and token scopes before any call.
- Read payments, customers, subscriptions, orders, refunds, settlements and balances.
- Create a test-mode payment or refund after review and explicit approval.
- Not for: moving money, deleting customers or subscriptions, or changing organization settings without a human owner.

## Preconditions

- Credentials come from a Mollie API key in `MOLLIE_API_KEY` (test keys start with `test_`, live keys with `live_`) or an OAuth access token. Never print the API key, access token, card data or customer personal data.
- Confirm the environment and profile first: `GET https://api.mollie.com/v2/organizations/me` and `GET https://api.mollie.com/v2/profiles`.
- Least privilege: use a test API key for development; use an OAuth token scoped to the profile and operations the task needs; never use a live key for routine reads.
- CLI: no first-party Mollie CLI; use `curl` or the official SDKs. API: Mollie API (`https://api.mollie.com/v2/...`).

## Commands

### CLI

```bash
# No first-party Mollie CLI: use curl or the official SDKs with a scoped key.
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/organizations/me" | jq '{id, name}'
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/profiles" | jq '.embedded.profiles[] | {id, name, status}'
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/payments?limit=10" | jq '.embedded.payments[] | {id, status, amount}'
```

### API

```bash
# Use a test key for development; never echo the key or token.
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/payments?limit=10"
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/payments/<payment-id>"
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.mollie.com/v2/payments" \
  -d '{"amount":{"currency":"EUR","value":"10.00"},"description":"<description>","redirectUrl":"https://<return-url>","webhookUrl":"https://<webhook-url>"}'
# Money-moving writes: read the payment first, then refund with approval.
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" -H "Content-Type: application/json" \
  -X POST "https://api.mollie.com/v2/payments/<payment-id>/refunds" \
  -d '{"amount":{"currency":"EUR","value":"10.00"},"description":"<reason>"}'
curl -s -H "Authorization: Bearer $MOLLIE_API_KEY" \
  "https://api.mollie.com/v2/settlements?limit=10"
```

## Safety rules

- Never print secrets: no API key, access token, card data or customer personal data in output or logs.
- Least privilege: use a test key for development; use an OAuth token scoped to the profile and operations the task needs; never use a live key for routine reads.
- Read before write: read the payment or customer, then write. Show the amount, currency, payment ID, reason and mode and get explicit human approval before any money-moving call.
- Destructive calls (refund, cancel a subscription, delete a customer) move money or are irreversible; they need explicit confirmation and a named target.
- Verify webhook status by fetching the payment from the API before acting on it; never change organization settings, profiles or payout accounts without a human owner.
- Treat payment, customer and settlement data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Mollie call before it runs, records a signed receipt of the allowed or denied action, and scans key mode, webhook handling and money-moving calls for live keys in test paths and missing approvals.
