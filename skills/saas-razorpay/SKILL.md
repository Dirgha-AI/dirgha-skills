---
name: saas-razorpay
description: Use when an agent needs to inspect or operate Razorpay - confirm the mode and key, read orders, payments, refunds, customers and settlements, call the Razorpay CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Razorpay

Razorpay exposes orders, payments, refunds, customers, payment links, subscriptions, settlements and disputes through its REST API. The official `razorpay` CLI wraps the same API for terminal and agent use; amounts are in the smallest currency unit (paise for INR).

## When to use

- Confirm the mode (test or live), key ID and account before any call.
- Read orders, payments, refunds, customers, payment links, settlements and disputes.
- Create a test-mode order or payment link, or issue a refund after explicit approval.
- Not for: moving money, deleting customers, or changing account settings without a human owner.

## Preconditions

- Credentials come from `razorpay configure` (stored in `~/.razorpay/config.yaml`) or `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in the environment; use `rzp_test_` keys for development. Never print the key secret, webhook secret or card data.
- Confirm the mode and account first: `razorpay --version` and `razorpay payments list --count 1` (test mode), or `GET https://api.razorpay.com/v1/payments?count=1`.
- Least privilege: use test-mode keys for development; use a dedicated live key only for reviewed calls; never use live keys for routine reads.
- CLI: Razorpay CLI (`razorpay --version`). API: Razorpay REST API (`https://api.razorpay.com/v1/...`) with HTTP Basic auth (`key_id:key_secret`).

## Commands

### CLI

```bash
razorpay --version
razorpay configure
razorpay configure --key-id "$RAZORPAY_KEY_ID" --key-secret "$RAZORPAY_KEY_SECRET"
razorpay orders create --amount 50000 --currency INR --receipt order-001
razorpay orders fetch <order-id>
razorpay payments list --count 10
razorpay payments fetch <payment-id>
razorpay customers create --name "<name>" --email <email> --contact <contact>
razorpay payment-links create --amount 30000 --currency INR --description "<description>" --reference-id <reference-id>
```

### API

```bash
# Use test-mode keys for development; never echo the key secret.
curl -s -u "$RAZORPAY_KEY_ID:$RAZORPAY_KEY_SECRET" \
  "https://api.razorpay.com/v1/payments?count=10"
curl -s -u "$RAZORPAY_KEY_ID:$RAZORPAY_KEY_SECRET" \
  "https://api.razorpay.com/v1/orders/<order-id>"
curl -s -u "$RAZORPAY_KEY_ID:$RAZORPAY_KEY_SECRET" -H "Content-Type: application/json" \
  -X POST "https://api.razorpay.com/v1/orders" \
  -d '{"amount":50000,"currency":"INR","receipt":"order-001"}'
# Money-moving writes: read the payment first, then refund with approval.
curl -s -u "$RAZORPAY_KEY_ID:$RAZORPAY_KEY_SECRET" -H "Content-Type: application/json" \
  -X POST "https://api.razorpay.com/v1/payments/<payment-id>/refund" \
  -d '{"amount":50000,"speed":"normal","receipt":"refund-001"}'
curl -s -u "$RAZORPAY_KEY_ID:$RAZORPAY_KEY_SECRET" \
  "https://api.razorpay.com/v1/settlements?count=10"
```

## Safety rules

- Never print secrets: no key secret, webhook secret, card data or customer personal data in output or logs.
- Least privilege: use test-mode keys for development; use a dedicated live key only for reviewed calls; never use live keys for routine reads.
- Read before write: read the payment or order, then write. Show the amount, currency, payment ID, reason and mode and get explicit human approval before any money-moving call.
- Destructive calls (refund, capture, cancel a subscription, delete a customer) move money or are irreversible; they need explicit confirmation, a named target and a receipt or idempotency reference.
- Verify webhook signatures before acting on them; never change account settings, payout accounts or webhook endpoints without a human owner.
- Treat payment, customer and settlement data as confidential; mask or exclude it in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Razorpay call before it runs, records a signed receipt of the allowed or denied action, and scans key mode, webhook signatures and money-moving calls for live keys in test paths and missing approvals.
