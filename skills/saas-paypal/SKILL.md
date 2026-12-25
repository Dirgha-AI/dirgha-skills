---
name: saas-paypal
description: Use when an agent needs to inspect or operate PayPal - confirm the environment and app scopes, read orders, captures, refunds, payouts and transaction reports, call the PayPal REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# PayPal

PayPal exposes orders, payments, payouts, subscriptions, invoices and transaction reporting through PayPal REST APIs. PayPal has no generally available first-party CLI; the official server-side SDKs or `curl` call the same HTTPS APIs with OAuth 2.0 access tokens.

## When to use

- Confirm the environment (sandbox or live), client ID and app scopes before any call.
- Read orders, captures, refunds, payouts, subscriptions, invoices and transaction reports.
- Create a sandbox order, or capture, authorize or refund a payment after explicit approval.
- Not for: moving money, deleting webhooks, or changing account settings without a human owner.

## Preconditions

- Credentials come from a PayPal REST app client ID and secret in `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET`; exchange them at `POST /v1/oauth2/token` for a short-lived bearer token. Never print the client secret, access token or payer personal data.
- Confirm the environment and app first: `POST https://api-m.sandbox.paypal.com/v1/oauth2/token` (sandbox) or `https://api-m.paypal.com/v1/oauth2/token` (live), then `GET /v1/notifications/webhooks`.
- Least privilege: use a REST app with only the scopes the task needs; prefer sandbox credentials for development; never use live credentials for routine reads.
- CLI: no generally available first-party CLI; use `curl` or the official server-side SDKs. API: PayPal REST APIs (`https://api-m.sandbox.paypal.com` and `https://api-m.paypal.com`).

## Commands

### CLI

```bash
# No generally available first-party PayPal CLI: use curl or the official SDKs.
curl -s -X POST "https://api-m.sandbox.paypal.com/v1/oauth2/token" \
  -u "$PAYPAL_CLIENT_ID:$PAYPAL_CLIENT_SECRET" \
  -d "grant_type=client_credentials" | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" \
  "https://api-m.sandbox.paypal.com/v1/notifications/webhooks" | jq '.webhooks[] | {id, url}'
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" \
  "https://api-m.sandbox.paypal.com/v2/checkout/orders/<order-id>" | jq '{id, status, purchase_units}'
```

### API

```bash
# Use a sandbox app for development; never echo the client secret or token.
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api-m.sandbox.paypal.com/v2/checkout/orders" \
  -d '{"intent":"CAPTURE","purchase_units":[{"amount":{"currency_code":"USD","value":"10.00"}}]}'
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" \
  "https://api-m.sandbox.paypal.com/v2/checkout/orders/<order-id>"
# Money-moving writes: read the order or capture first, use a request ID and get approval.
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -H "PayPal-Request-Id: <request-id>" \
  -X POST "https://api-m.sandbox.paypal.com/v2/checkout/orders/<order-id>/capture"
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -H "PayPal-Request-Id: <request-id>" \
  -X POST "https://api-m.sandbox.paypal.com/v2/payments/captures/<capture-id>/refund" \
  -d '{"amount":{"currency_code":"USD","value":"10.00"}}'
# Transaction search: bound the date range and page size.
curl -s -H "Authorization: Bearer $PAYPAL_ACCESS_TOKEN" \
  "https://api-m.sandbox.paypal.com/v1/reporting/transactions?start_date=2026-01-01T00:00:00Z&end_date=2026-01-31T23:59:59Z&page_size=10"
```

## Safety rules

- Never print secrets: no client secret, access token, payer personal data or card data in output or logs.
- Least privilege: use a REST app scoped to the resources and operations the task needs; prefer sandbox credentials for development; never use live credentials for routine reads.
- Read before write: read the order, capture or subscription, then write. Show the amount, currency, payer and reason and get explicit human approval before any money-moving call.
- Destructive calls (capture, refund, payout, cancel a subscription, delete a webhook) move money or are irreversible; they need explicit confirmation, a named target and a `PayPal-Request-Id` idempotency key.
- Verify webhook signatures before acting on them; never change account settings, payout accounts or webhook endpoints without a human owner.
- Treat payer, transaction and payout data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each PayPal call before it runs, records a signed receipt of the allowed or denied action, and scans app scopes, webhook signatures and money-moving calls for over-broad access and missing idempotency keys.
