---
name: saas-coinbase
description: Use when an agent needs to inspect or operate Coinbase - confirm the environment and CDP key, read products, accounts, portfolios, orders and fills, preview and place orders through the Coinbase CLI or Advanced Trade API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Coinbase

Coinbase Advanced Trade API exposes accounts, orders, fills, products, portfolios and conversions through REST endpoints under `https://api.coinbase.com/api/v3/brokerage`. The `coinbase` CLI gives terminal and agent access to the same API with JSON output, order preview and `--dry-run`; private calls authenticate with a CDP ECDSA API key and JWT.

## When to use

- Confirm the environment, CDP API key type and portfolio before any call.
- Read products, prices, accounts, portfolios, orders, fills and fee summaries.
- Preview an order, then create or cancel an order after review and explicit approval.
- Not for: withdrawing or transferring funds, changing API keys, or trading without a human owner.

## Preconditions

- Credentials come from a CDP API key file (`coinbase env live --key-file <path>`) or a CDP ECDSA key in the environment; the brokerage API requires an ECDSA key. Never print the key file, private key, JWT or account balances.
- Confirm the environment and key first: `coinbase --version`, `coinbase env` and `coinbase balance`.
- Least privilege: create a CDP key with only View for reads, add Trade only for reviewed orders; never enable Transfer or Withdraw for routine work; use a dedicated key per agent.
- CLI: Coinbase CLI (`@coinbase/coinbase-cli`, `coinbase --version`). API: Coinbase Advanced Trade API (`https://api.coinbase.com/api/v3/brokerage/...`) with JWT auth.

## Commands

### CLI

```bash
coinbase --version
coinbase env live --key-file <path-to-key.json>
coinbase env
coinbase balance
coinbase products get BTC-USD --jq '.price'
coinbase products list symbol==USD
coinbase orders preview product_id=BTC-USD side=BUY type=market quote_size=10
coinbase orders create product_id=BTC-USD side=BUY type=market quote_size=10 client_order_id=$(uuidgen)
coinbase orders get <order_id>
coinbase orders list
```

### API

```bash
# Public market data needs no key; private calls need a CDP ECDSA key and a short-lived JWT.
curl -s "https://api.coinbase.com/api/v3/brokerage/time"
curl -s "https://api.coinbase.com/api/v3/brokerage/market/products?limit=10"
curl -s -H "Authorization: Bearer $COINBASE_JWT" \
  "https://api.coinbase.com/api/v3/brokerage/accounts"
curl -s -H "Authorization: Bearer $COINBASE_JWT" \
  "https://api.coinbase.com/api/v3/brokerage/orders/historical/batch?limit=10"
curl -s -H "Authorization: Bearer $COINBASE_JWT" \
  "https://api.coinbase.com/api/v3/brokerage/portfolios"
# Orders: preview first, then create with a client_order_id and approval.
curl -s -H "Authorization: Bearer $COINBASE_JWT" -H "Content-Type: application/json" \
  -X POST "https://api.coinbase.com/api/v3/brokerage/orders/preview" \
  -d '{"product_id":"BTC-USD","side":"BUY","order_configuration":{"market_market_ioc":{"quote_size":"10"}}}'
curl -s -H "Authorization: Bearer $COINBASE_JWT" -H "Content-Type: application/json" \
  -X POST "https://api.coinbase.com/api/v3/brokerage/orders" \
  -d '{"client_order_id":"<client-order-id>","product_id":"BTC-USD","side":"BUY","order_configuration":{"market_market_ioc":{"quote_size":"10"}}}'
```

## Safety rules

- Never print secrets: no key file contents, private key, JWT, account balances or trading history in output or logs.
- Least privilege: use a View-only key for reads and add Trade only for reviewed orders; never enable Transfer or Withdraw for routine work; use a dedicated key per agent.
- Read before write: preview the order, show the product, side, size, fees and estimated fill price, and get explicit human approval before creating or canceling an order.
- Destructive calls (create or cancel an order, convert, move funds) move value or are irreversible; they need explicit confirmation, a named target and a `client_order_id` idempotency key.
- Never change API keys, portfolios or withdrawal settings without a human owner.
- Treat balances, orders and trading data as confidential; mask or exclude them in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Coinbase call before it runs, records a signed receipt of the allowed or denied action, and scans API key permissions and order requests for over-broad scopes, missing previews and orders without an idempotency key.
