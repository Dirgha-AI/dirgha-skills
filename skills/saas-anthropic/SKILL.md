---
name: saas-anthropic
description: Use when an agent needs to call the Anthropic Claude API - list models, count tokens, send a Messages request, inspect batches or files, use the ant CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Anthropic API

The Claude Platform exposes models, messages, token counting, batches and files over HTTPS at `https://api.anthropic.com/v1`. The `ant` CLI and the official SDKs are clients of the same API; an API key or a Claude Console login is the credential.

## When to use

- List available models and confirm the key's workspace and limits.
- Count tokens before sending a prompt, then send a Messages request.
- Inspect message batches and files for a reviewed task.
- Not for: creating or revoking API keys, changing organization billing, or managing workspace members without a human owner.

## Preconditions

- Credentials come from `ANTHROPIC_API_KEY` in the environment or `ant auth login`; never print, echo or log the key, and never paste it into a prompt.
- Confirm the account and models first: `ant auth status` and `ant models list`, or `GET /v1/models`.
- Least privilege: use a workspace-scoped key with the narrowest permissions and a spend limit; never use an organization admin key for inference.
- CLI: Anthropic CLI (`ant --version`). API: `https://api.anthropic.com/v1/...` with `x-api-key: $ANTHROPIC_API_KEY` (or `Authorization: Bearer`) and the required `anthropic-version` header.

## Commands

### CLI

```bash
ant --version
ant auth status
ant auth login
ant models list
ant messages count-tokens --model "<model-id>" --message '{role: user, content: "<prompt>"}'
ant messages create --model "<model-id>" --max-tokens 1024 --message '{role: user, content: "<prompt>"}'
```

### API

```bash
# Never echo the key. Send the current anthropic-version header on every call.
curl -s -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2026-10-21" \
  https://api.anthropic.com/v1/models
curl -s -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2026-10-21" \
  -H "Content-Type: application/json" -X POST https://api.anthropic.com/v1/messages/count_tokens \
  -d '{"model":"<model-id>","messages":[{"role":"user","content":"<prompt>"}]}'
curl -s -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2026-10-21" \
  -H "Content-Type: application/json" -X POST https://api.anthropic.com/v1/messages \
  -d '{"model":"<model-id>","max_tokens":1024,"messages":[{"role":"user","content":"<prompt>"}]}'
curl -s -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2026-10-21" \
  https://api.anthropic.com/v1/messages/batches
```

## Safety rules

- Never print secrets: no API key, auth token, `x-api-key` or `Authorization` header in output, logs or prompts.
- Least privilege: use a workspace-scoped key with a spend limit; never use an organization admin key for inference; rotate a key that may have leaked.
- Read before write: list models and count tokens, read the model card and limits, then send the request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each Anthropic request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
