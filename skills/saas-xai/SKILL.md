---
name: saas-xai
description: Use when an agent needs to call the xAI API - list models, inspect the API key, send a chat or Responses request, use the OpenAI-compatible REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# xAI API

xAI exposes an OpenAI-compatible API at `https://api.x.ai/v1` with chat completions, Responses, models and API-key inspection. The API key is the credential and travels as a bearer token.

## When to use

- List available xAI models and confirm the key's permissions and limits.
- Send a chat completion or Responses request for a reviewed task.
- Inspect the current API key's name, status and permissions.
- Not for: creating or revoking API keys, changing billing or team settings without a human owner.

## Preconditions

- Credentials come from `XAI_API_KEY` in the environment. Never print, echo or log the key, and never paste it into a prompt.
- Confirm the key and models first: `GET https://api.x.ai/v1/models` and `GET https://api.x.ai/v1/api-key`.
- Least privilege: use a dedicated key with the narrowest permissions and a spend limit; never share a key across environments.
- CLI: `curl` against the REST API (no dedicated xAI CLI). API: `https://api.x.ai/v1/...` with `Authorization: Bearer $XAI_API_KEY`.

## Commands

### CLI

```bash
curl -s -H "Authorization: Bearer $XAI_API_KEY" https://api.x.ai/v1/models
curl -s -H "Authorization: Bearer $XAI_API_KEY" https://api.x.ai/v1/api-key
```

### API

```bash
# Never echo the key. Use a model ID returned by /v1/models.
curl -s -H "Authorization: Bearer $XAI_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.x.ai/v1/chat/completions \
  -d '{"model":"<model-id>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
curl -s -H "Authorization: Bearer $XAI_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.x.ai/v1/responses \
  -d '{"model":"<model-id>","input":"<prompt>"}'
```

## Safety rules

- Never print secrets: no API key, `Authorization` header or prompt containing secrets in output or logs.
- Least privilege: use a dedicated key with the narrowest permissions and a spend limit; never share a key across environments; rotate a key that may have leaked.
- Read before write: list models and inspect the key, read the model card and limits, then send the request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each xAI request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
