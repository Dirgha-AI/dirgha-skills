---
name: saas-adyen
description: Use when an agent needs to inspect or operate Adyen - confirm the merchant account and environment, read webhooks and API credentials, call the Management or Checkout API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Adyen

Adyen processes payments and exposes merchant configuration through the Management API and payment operations through the Checkout API. Adyen ships no first-party CLI; the official server-side SDKs or `curl` call the same HTTPS APIs.

## When to use

- Confirm the merchant account, company account and environment (test or live) before any call.
- Read merchant configuration: API credentials, webhooks, stores and payment methods.
- Create a test-mode payment or issue a refund after explicit approval.
- Not for: moving money, deleting API credentials or webhooks, or changing account settings without a human owner.

## Preconditions

- Credentials come from an Adyen API key in `ADYEN_API_KEY`, scoped to the merchant account and role the task needs. Never print the API key, client key, HMAC key or card data.
- Confirm the merchant account and environment first: `GET https://management-test.adyen.com/v3/merchants/<merchantId>` (test) or `https://management.adyen.com/v3/merchants/<merchantId>` (live).
- Least privilege: use a Management API key with read-only roles for investigation and a Checkout API key only for reviewed payment calls; never use a live key for development.
- CLI: no first-party CLI; use the official server-side SDKs or `curl` with `jq`. API: Management API v3 (`https://management-test.adyen.com/v3/...`) and Checkout API v71 (`https://checkout-test.adyen.com/v71/...`).

## Commands

### CLI

```bash
# No first-party Adyen CLI: use the official server-side SDKs or curl with jq.
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/merchants/<merchantId>" | jq '{id, name, status}'
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/merchants/<merchantId>/webhooks" | jq '.data[] | {id, url, active}'
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/merchants/<merchantId>/apiCredentials" | jq '.data[] | {id, description, active}'
```

### API

```bash
# Management API v3: use a scoped API key; never echo it.
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/merchants/<merchantId>/webhooks"
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/merchants/<merchantId>/apiCredentials"
curl -s -H "X-API-Key: $ADYEN_API_KEY" \
  "https://management-test.adyen.com/v3/companies/<companyId>/webhooks"
# Checkout API v71 (test): read the payment first; money-moving calls need approval.
curl -s -H "X-API-Key: $ADYEN_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: <idempotency-key>" \
  -X POST "https://checkout-test.adyen.com/v71/payments" \
  -d '{"amount":{"currency":"EUR","value":1000},"reference":"<reference>","paymentMethod":{"type":"scheme","encryptedCardNumber":"<encrypted-card-number>","encryptedExpiryMonth":"<encrypted-expiry-month>","encryptedExpiryYear":"<encrypted-expiry-year>","encryptedSecurityCode":"<encrypted-security-code>"},"returnUrl":"https://<return-url>","merchantAccount":"<merchant-account>"}'
curl -s -H "X-API-Key: $ADYEN_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: <idempotency-key>" \
  -X POST "https://checkout-test.adyen.com/v71/payments/<paymentPspReference>/refunds" \
  -d '{"amount":{"currency":"EUR","value":1000},"merchantAccount":"<merchant-account>"}'
```

## Safety rules

- Never print secrets: no API key, client key, HMAC key, card number, CVC or shopper personal data in output or logs.
- Least privilege: use a Management API key with read-only roles for investigation and a Checkout API key only for reviewed payment calls; never use a live key for development.
- Read before write: read the merchant, payment or webhook, then write. Show the merchant account, amount, currency and reason and get explicit human approval before any money-moving call.
- Destructive calls (refund, cancel, disable a webhook, delete an API credential) move money or are irreversible; they need explicit confirmation, a named target and an idempotency key.
- Test in the test environment first; never log raw card data or full API responses containing shopper data.
- Verify webhook HMAC signatures before acting on them; never change account settings, payout accounts or webhook endpoints without a human owner.

## Dirgha here

Dirgha gates each Adyen call before it runs, records a signed receipt of the allowed or denied action, and scans merchant configuration for over-broad API keys, inactive webhooks and payments without an idempotency key.
