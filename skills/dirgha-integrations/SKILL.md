---
name: dirgha-integrations
description: Use when an agent or operator needs to connect Gmail, GitHub, Slack, Notion, Stripe, or another app through the self-hosted Dirgha integrations gateway, search its tools, run a read/write/spend action under policy, or verify its audit log.
license: Apache-2.0
---

# Dirgha integrations

Use the `dirgha integrations` verb to work in third-party apps through the
governed gateway in `packages/integrations`. Credentials live in an encrypted
vault on the operator's machine, are injected server-side at execution time,
and never enter the conversation. Every call is policy-checked and written
to a hash-chained audit log.

## Preconditions

- Dirgha with the integrations package installed (`dirgha integrations --help` prints usage).
- `DIRGHA_INTEGRATIONS_KEY` set to the operator's 32-byte vault key (hex or base64). Never ask the user to paste the key or a credential into chat; if it is missing, stop and tell them which variable to set.
- State defaults to `~/.dirgha/integrations/store.json`. Set `DIRGHA_INTEGRATIONS_DATA` only when the operator chooses another path.

## Discover first

Always search before executing. Tool ids and access classes come from search
results, never from memory:

```bash
dirgha integrations providers
dirgha integrations search "send email"
dirgha integrations schemas gmail
```

Search returns `providerId`, `toolId`, and the access class (`read`, `write`,
or `spend`) for every hit. Read results and their parameters before choosing.

## Connect an account

The operator sets the credential in their own shell environment; the agent
never receives it:

```bash
# Set DIRGHA_INTEGRATION_SECRET to the token you obtained from the provider
# (in your own shell; never paste the value into this conversation).
export DIRGHA_INTEGRATION_SECRET
dirgha integrations connect github ci-bot
dirgha integrations connections          # redacted; confirms hasCredential
```

For OAuth providers, use the gateway flow instead of pasting tokens:
`GET /oauth/authorize-url` on the HTTP gateway, then `POST /oauth/exchange`
with the returned code. Refresh tokens are stored encrypted and refreshed
server-side; never handle them directly.

## Execute under policy

```bash
# Read: runs directly.
dirgha integrations execute gmail messages.list <connectionId> \
  '{"pathParams":{"userId":"me"},"query":{"q":"newer_than:7d","maxResults":5}}'

# Write: requires explicit operator approval.
dirgha integrations execute github issues.create <connectionId> \
  '{"pathParams":{"owner":"acme","repo":"widgets"},"body":{"title":"Bug report"}}' --approved

# Spend: approval plus an amount inside the connection mandate cap.
dirgha integrations execute stripe payment_links.create <connectionId> \
  '{"body":{"line_items":[{"price":"price_1","quantity":1}]}}' --approved --amount 50
```

Rules that do not bend:

- A write without `--approved` is denied and audit-logged. Never retry it as approved unless the operator actually approved that specific action.
- A spend amount above the mandate cap is denied. Report the cap; do not split the charge to evade it.
- Missing path parameters fail validation before any network call. Fix the arguments from the schema output, not by guessing values.
- Upstream errors return in the envelope (`ok:false` with the provider status). Report the provider's status and message; do not invent a success.

## Verify the record

```bash
dirgha integrations audit verify
```

A valid chain proves allow/deny history was not altered after the fact. If
verification fails, stop and report the entry index it names.

## HTTP and MCP surfaces

- **HTTP** (`dirgha integrations serve`): discovery routes are public;
  connections, execute, OAuth, and audit routes need
  `Authorization: Bearer <DIRGHA_INTEGRATIONS_TOKEN>`. With no token set,
  protected routes return `503` by design.
- **MCP** (`dirgha integrations mcp`): five meta-tools
  (`list_providers`, `search_tools`, `get_tool_schemas`,
  `list_connections`, `execute_tool`). When the operator sets
  `DIRGHA_INTEGRATIONS_APPROVAL_TOKEN`, writes also need that out-of-band
  human token; a model-supplied `approved: true` alone is downgraded. Never
  guess or request that token in chat.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `vault key is required` | `DIRGHA_INTEGRATIONS_KEY` unset; operator sets it (32 bytes hex/base64). |
| `APPROVAL_REQUIRED` | Write tool without approval. Ask the operator about that specific action. |
| `SPEND_LIMIT` | Amount exceeds the connection mandate. Report the cap. |
| `TOOL_NOT_ALLOWED` | Connection allow-list excludes the tool. Reconnect with `--tool` or pick a listed tool from `schemas`. |
| `GATEWAY_UNCONFIGURED` (503) | HTTP token unset on the server. Operator sets `DIRGHA_INTEGRATIONS_TOKEN`. |
| Upstream 401/403 in envelope | Credential expired or under-scoped. Operator reconnects or re-runs the OAuth exchange; do not retry blindly. |
