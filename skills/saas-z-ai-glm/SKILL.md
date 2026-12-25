---
name: saas-z-ai-glm
description: Use when an agent needs to call the Z.AI GLM API - list models, send a chat request, use the OpenAI-compatible or Anthropic-compatible endpoint, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Z.AI (GLM) API

Z.AI serves GLM models through an OpenAI-compatible API at `https://api.z.ai/api/paas/v4` and an Anthropic-compatible endpoint at `https://api.z.ai/api/anthropic`. The API key is the credential and travels as a bearer token.

## When to use

- List available GLM models and confirm the key's plan and limits.
- Send a chat completion for a reviewed task through the OpenAI-compatible endpoint.
- Call GLM through an Anthropic-compatible client when that wire format is required.
- Not for: creating or revoking API keys, changing billing or plan settings without a human owner.

## Preconditions

- Credentials come from `ZAI_API_KEY` (or `GLM_API_KEY`) in the environment. Never print, echo or log the key.
- Confirm the key and models first: `GET https://api.z.ai/api/paas/v4/models`.
- Least privilege: use a dedicated key with a spend limit; never share a key across environments.
- CLI: `curl` against the REST API (no dedicated Z.AI CLI). API: `https://api.z.ai/api/paas/v4/...` with `Authorization: Bearer $ZAI_API_KEY`; Anthropic-compatible base `https://api.z.ai/api/anthropic`.

## Commands

### CLI

```bash
curl -s -H "Authorization: Bearer $ZAI_API_KEY" \
  https://api.z.ai/api/paas/v4/models
```

### API

```bash
# Never echo the key. Use a model ID returned by /models.
curl -s -H "Authorization: Bearer $ZAI_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.z.ai/api/paas/v4/chat/completions \
  -d '{"model":"<model-id>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
# Anthropic-compatible wire format: use the /api/anthropic base with the same key.
curl -s -H "x-api-key: $ZAI_API_KEY" -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" -X POST https://api.z.ai/api/anthropic/v1/messages \
  -d '{"model":"<model-id>","max_tokens":256,"messages":[{"role":"user","content":"<prompt>"}]}'
```

## Safety rules

- Never print secrets: no API key, `Authorization` header or prompt containing secrets in output or logs.
- Least privilege: use a dedicated key with a spend limit; never share a key across environments; rotate a key that may have leaked.
- Read before write: list models, read the model card and limits, then send the request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each Z.AI request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
