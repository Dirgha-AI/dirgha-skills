---
name: saas-zapier
description: Use when an agent needs to inspect or operate Zapier - confirm the account and OAuth client, list and read Zaps, build and push integrations, call the Zapier CLI or public API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Zapier

Zapier is an automation platform that connects apps through Zaps and exposes public APIs at `https://api.zapier.com` for Zaps and workflows. The `zapier-platform` Platform CLI builds, tests and pushes integrations; the `zapier-sdk` CLI manages SDK credentials.

## When to use

- Confirm the Zapier account, environment and OAuth client before any call.
- List and read Zaps, workflows and their status.
- Build, validate, test and push an integration with the Platform CLI.
- Create or enable a Zap, or change a workflow, after review and explicit approval.
- Not for: sending messages to customers, changing billing or account settings, or deleting Zaps without a human owner.

## Preconditions

- Credentials come from `zapier-platform login` (Platform CLI) or OAuth 2.0 client credentials (`ZAPIER_CREDENTIALS_CLIENT_ID` and `ZAPIER_CREDENTIALS_CLIENT_SECRET`) exchanged at `POST https://zapier.com/oauth/token` for an access token; never print the client secret, access token or Zap payloads containing personal data.
- Confirm the account and token first: `npx zapier-sdk get-profile` (SDK CLI) or `GET https://api.zapier.com/v2/zaps`.
- Least privilege: use a dedicated OAuth client per environment and the minimum scopes (`zap:all` for reads, `zap:write` only for reviewed changes); prefer read-only for investigation.
- CLI: Zapier Platform CLI (`zapier-platform --version`) and Zapier SDK CLI (`npx zapier-sdk --help`). API: Zapier public APIs (`https://api.zapier.com/...`).

## Commands

### CLI

```bash
zapier-platform --version
zapier-platform login
zapier-platform init <app-dir>
zapier-platform validate
zapier-platform test
zapier-platform push
zapier-platform logs
npx zapier-sdk login
npx zapier-sdk get-profile
npx zapier-sdk create-client-credentials <name>
```

### API

```bash
# Use a scoped OAuth token; never echo the client secret or token.
curl -s -H "Authorization: Bearer $ZAPIER_ACCESS_TOKEN" \
  "https://api.zapier.com/v2/zaps" | jq '.data[] | {id, title, is_enabled}'
curl -s -H "Authorization: Bearer $ZAPIER_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.zapier.com/v2/zaps" \
  -d '{"data":{"enabled":false,"title":"<title>","steps":[]}}'
```

## Safety rules

- Never print secrets: no client secret, access token or Zap payloads with personal data in output or logs.
- Least privilege: use a dedicated OAuth client per environment and the minimum scopes; prefer read-only for investigation; never use a write-all credential for routine reads.
- Read before write: read the Zap or workflow, show the trigger, actions, inputs and expected side effects, and get explicit human approval before enabling or creating a Zap.
- Destructive calls (delete a Zap, disable a workflow, revoke credentials) are irreversible; they need explicit confirmation and a named target.
- Never run a Zap that sends messages or moves money without an owner; keep client secrets in a secret manager and never paste them into a command or chat.
- Treat Zap payloads and connected-app data as confidential; mask or exclude them in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Zapier API call and Zap run before it executes, records a signed receipt of the allowed or denied action, and scans Zaps and integrations for over-broad scopes, unreviewed actions and payloads that carry secrets or personal data.
