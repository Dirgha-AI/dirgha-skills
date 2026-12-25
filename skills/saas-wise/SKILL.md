---
name: saas-wise
description: Use when an agent needs to inspect or operate Wise - confirm the environment and profile, read balances, recipients, quotes, transfers and rates, call the Wise Platform API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Wise

Wise Platform API exposes profiles, balances, recipients, quotes, transfers and exchange rates through REST endpoints versioned by quarter (`2026Q4`). Wise ships no first-party CLI; the official SDKs or `curl` call the API with OAuth 2.0 tokens.

## When to use

- Confirm the environment (production or sandbox), profile and token scopes before any call.
- Read profiles, balances, recipients, quotes, transfers and exchange rates.
- Create a quote and transfer, or fund a transfer, after review and explicit approval.
- Not for: moving money, closing balances, deleting recipients, or changing profile settings without a human owner.

## Preconditions

- Credentials come from a Wise OAuth 2.0 client (`WISE_CLIENT_ID` and `WISE_CLIENT_SECRET`) exchanged at `POST https://api.wise.com/2026Q4/oauth/token` (production) or `https://api.wise-sandbox.com/2026Q4/oauth/token` (sandbox) for a user token. Never print the client secret, access token, refresh token or recipient bank details.
- Confirm the environment and profile first: `GET https://api.wise.com/2026Q4/profiles` or `GET https://api.wise-sandbox.com/2026Q4/profiles`.
- Least privilege: use a token scoped to the profile and operations the task needs; prefer read-only for investigation; use sandbox credentials for development.
- CLI: no first-party Wise CLI; use `curl` or the official SDKs. API: Wise Platform API (`https://api.wise.com/2026Q4/...` and `https://api.wise-sandbox.com/2026Q4/...`).

## Commands

### CLI

```bash
# No first-party Wise CLI: use curl or the official SDKs with a scoped token.
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/profiles" | jq '.[] | {id, type, fullName}'
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/profiles/<profile-id>/balances?types=STANDARD" | jq '.[] | {id, currency, amount}'
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/rates?source=EUR&target=GBP" | jq '.[] | {rate, source, target}'
```

### API

```bash
# Use a sandbox token for development; never echo the client secret or token.
curl -s -X POST "https://api.wise-sandbox.com/2026Q4/oauth/token" \
  -u "$WISE_CLIENT_ID:$WISE_CLIENT_SECRET" \
  -d "grant_type=client_credentials" | jq '{token_type, expires_in}'
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/profiles/<profile-id>/balances?types=STANDARD"
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/accounts?profile=<profile-id>" | jq '.[] | {id, currency, accountSummary}'
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.wise-sandbox.com/2026Q4/profiles/<profile-id>/quotes" \
  -d '{"sourceCurrency":"EUR","targetCurrency":"GBP","sourceAmount":100,"targetAccount":<recipient-id>}'
# Money-moving writes: read the quote and recipient first, use a unique transaction ID and get approval.
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.wise-sandbox.com/2026Q4/transfers" \
  -d '{"targetAccount":<recipient-id>,"quoteUuid":"<quote-id>","customerTransactionId":"<transaction-id>","details":{"reference":"<reference>"}}'
curl -s -H "Authorization: Bearer $WISE_ACCESS_TOKEN" \
  "https://api.wise-sandbox.com/2026Q4/transfers/<transfer-id>"
```

## Safety rules

- Never print secrets: no client secret, access token, refresh token, recipient bank details or personal data in output or logs.
- Least privilege: use a token scoped to the profile and operations the task needs; prefer read-only for investigation; use sandbox credentials for development.
- Read before write: read the quote, recipient and transfer, then write. Show the source and target currency, amount, fee, rate, recipient and reason and get explicit human approval before any money-moving call.
- Destructive calls (create or fund a transfer, cancel a transfer, delete a recipient, close a balance) move money or are irreversible; they need explicit confirmation, a named target and a unique `customerTransactionId`.
- Never change profile settings, verification data or payout accounts without a human owner.
- Treat balances, recipients and transfer data as confidential; mask or exclude them in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Wise call before it runs, records a signed receipt of the allowed or denied action, and scans token scopes, recipient changes and transfer requests for over-broad access and missing idempotency keys.
