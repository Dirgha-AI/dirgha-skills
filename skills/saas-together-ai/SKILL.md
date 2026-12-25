---
name: saas-together-ai
description: Use when an agent needs to call the Together AI API - list models, send a chat or embeddings request, generate images, use the OpenAI-compatible REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Together AI API

Together AI serves open models through an OpenAI-compatible API at `https://api.together.ai/v1` (with `https://api.together.xyz/v1` as the legacy alias). Chat completions, embeddings, images and model listing are served over HTTPS; the API key is the credential.

## When to use

- List available Together models and confirm the key's project and limits.
- Send a chat completion or embeddings request for a reviewed task.
- Generate an image from a reviewed prompt.
- Not for: creating or revoking API keys, changing billing or project settings without a human owner.

## Preconditions

- Credentials come from `TOGETHER_API_KEY` in the environment. Never print, echo or log the key, and never paste it into a prompt.
- Confirm the key and models first: `GET https://api.together.ai/v1/models`.
- Least privilege: use a project-scoped key with a spend limit; never share a key across environments.
- CLI: `curl` against the REST API (no dedicated Together CLI). API: `https://api.together.ai/v1/...` with `Authorization: Bearer $TOGETHER_API_KEY`.

## Commands

### CLI

```bash
curl -s -H "Authorization: Bearer $TOGETHER_API_KEY" \
  https://api.together.ai/v1/models
```

### API

```bash
# Never echo the key. Together model IDs are namespaced, for example org/model.
curl -s -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.together.ai/v1/chat/completions \
  -d '{"model":"<org>/<model-id>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
curl -s -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.together.ai/v1/embeddings \
  -d '{"model":"<org>/<embedding-model-id>","input":"<text>"}'
curl -s -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.together.ai/v1/images/generations \
  -d '{"model":"<image-model-id>","prompt":"<prompt>","n":1}'
```

## Safety rules

- Never print secrets: no API key, `Authorization` header or prompt containing secrets in output or logs.
- Least privilege: use a project-scoped key with a spend limit; never share a key across environments; rotate a key that may have leaked.
- Read before write: list models, read the model card and limits, then send the request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each Together AI request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
