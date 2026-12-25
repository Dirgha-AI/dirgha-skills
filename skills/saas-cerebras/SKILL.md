---
name: saas-cerebras
description: Use when an agent needs to call the Cerebras Inference API - list models, send a chat or completion request, use the OpenAI-compatible REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Cerebras Inference API

Cerebras serves fast inference through an OpenAI-compatible API at `https://api.cerebras.ai/v1`. Chat completions, completions and model listing are served over HTTPS; the API key is the credential.

## When to use

- List available Cerebras models and confirm the key's account and limits.
- Send a chat completion or text completion for a reviewed task.
- Set reasoning effort for a model that supports it.
- Not for: creating or revoking API keys, changing billing or organization settings without a human owner.

## Preconditions

- Credentials come from `CEREBRAS_API_KEY` in the environment. Never print, echo or log the key, and never paste it into a prompt.
- Confirm the key and models first: `GET https://api.cerebras.ai/v1/models`.
- Least privilege: use a dedicated key with a spend limit; never share a key across environments.
- CLI: `curl` against the REST API (no dedicated Cerebras CLI). API: `https://api.cerebras.ai/v1/...` with `Authorization: Bearer $CEREBRAS_API_KEY`.

## Commands

### CLI

```bash
curl -s -H "Authorization: Bearer $CEREBRAS_API_KEY" \
  https://api.cerebras.ai/v1/models
```

### API

```bash
# Never echo the key. Use a model ID returned by /v1/models.
curl -s -H "Authorization: Bearer $CEREBRAS_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.cerebras.ai/v1/chat/completions \
  -d '{"model":"<model-id>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
curl -s -H "Authorization: Bearer $CEREBRAS_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.cerebras.ai/v1/completions \
  -d '{"model":"<model-id>","prompt":"<prompt>","max_tokens":256}'
```

## Safety rules

- Never print secrets: no API key, `Authorization` header or prompt containing secrets in output or logs.
- Least privilege: use a dedicated key with a spend limit; never share a key across environments; rotate a key that may have leaked.
- Read before write: list models, read the model card and limits, then send the request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each Cerebras request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
