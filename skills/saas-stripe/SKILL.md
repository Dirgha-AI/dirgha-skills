---
name: saas-stripe
description: Use when an agent needs to inspect or operate Stripe - confirm the account and mode, read customers, payments, invoices, subscriptions and events, call the Stripe API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Stripe

Stripe processes payments and exposes customers, payment intents, charges, invoices, subscriptions and events through the Stripe API. The `stripe` CLI wraps the API for reads, test-mode triggers and webhook forwarding; money-moving calls are writes that need explicit approval.

## When to use

- Confirm the Stripe account, mode (test or live) and key scope before any call.
- Read customers, payment intents, charges, invoices, subscriptions and events.
- Create a test-mode object, or issue a refund or cancel a subscription after explicit approval.
- Not for: moving money, deleting customers or changing account settings without a human owner.

## Preconditions

- Credentials come from `stripe login` or a secret key in `STRIPE_SECRET_KEY`; prefer a restricted key (`rk_...`) scoped to the resources needed. Never print the secret key, restricted key, webhook signing secret or card data.
- Confirm the account and mode first: `stripe config --list` and `GET https://api.stripe.com/v1/account` (or `stripe get /v1/account`).
- Least privilege: use a restricted key with read access for investigation; use a test-mode key for development; never use a live secret key for routine reads.
- CLI: Stripe CLI (`stripe --version`). API: Stripe API (`https://api.stripe.com/v1/...`).

## Commands

### CLI

```bash
stripe --version
stripe login
stripe config --list
stripe get /v1/account
stripe customers list --limit 10
stripe customers retrieve <customer-id>
stripe payment_intents list --limit 10
stripe payment_intents retrieve <payment-intent-id>
stripe charges list --limit 10
stripe invoices list --limit 10
stripe subscriptions list --limit 10
stripe events list --limit 10
# Money-moving writes: test mode first, explicit approval, idempotency key.
stripe post /v1/refunds -d payment_intent=<payment-intent-id> -i <idempotency-key>
stripe listen --forward-to <webhook-url>
```

### API

```bash
# Use a restricted key scoped to the resources needed; never echo the key.
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/account"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/customers?limit=10"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/customers/<customer-id>"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/payment_intents?limit=10"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/charges?limit=10"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/invoices?limit=10"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/subscriptions?limit=10"
curl -s -u "$STRIPE_SECRET_KEY:" "https://api.stripe.com/v1/events?limit=10"
# Money-moving writes: read the object first, use an idempotency key and get approval.
curl -s -u "$STRIPE_SECRET_KEY:" -H "Idempotency-Key: <idempotency-key>" \
  -X POST "https://api.stripe.com/v1/refunds" -d payment_intent=<payment-intent-id>
```

## Safety rules

- Never print secrets: no secret key, restricted key, webhook signing secret, card number or customer personal data in output or logs.
- Least privilege: use a restricted key scoped to the resources needed; prefer read-only for investigation; never use a live secret key for routine reads.
- Read before write: read the customer, payment intent or subscription, then write. Show the object, amount, currency and reason and get explicit human approval before any money-moving call.
- Destructive calls (refund, cancel a subscription, capture a payment, delete a customer) move money or are irreversible; they need explicit confirmation, a named target and an idempotency key.
- Test in test mode first; never run `stripe trigger` or webhook forwarding against live mode.
- Never change account settings, payout schedules or webhook endpoints without a human owner.

## Dirgha here

Dirgha gates each Stripe call before it runs, records a signed receipt of the allowed or denied action, and scans account configuration for over-broad keys, unverified webhook endpoints and payments without an idempotency key.
