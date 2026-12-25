---
name: saas-openai
description: Use when an agent needs to call the OpenAI API - list models, send a Responses or chat request, create embeddings or files, use the openai CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OpenAI API

The OpenAI API exposes models, responses, chat completions, embeddings, files and batch jobs over HTTPS. The `openai` CLI and the official SDKs are clients of the same REST API; the API key is the credential.

## When to use

- List available models and confirm the key's project and limits.
- Send a Responses or chat request, create embeddings, or upload a file for a reviewed task.
- Inspect usage and batch job status.
- Not for: creating or revoking API keys, changing organization billing or project settings without a human owner.

## Preconditions

- Credentials come from `OPENAI_API_KEY` (or `OPENAI_ADMIN_KEY` for admin endpoints) in the environment. Never print, echo or log the key, and never paste it into a prompt.
- Confirm the key and model access first: `openai models list` or `GET /v1/models`.
- Least privilege: use a project-scoped key with the narrowest permissions and a spend limit; never use an organization admin key for inference.
- CLI: OpenAI CLI (`openai --version`). API: `https://api.openai.com/v1/...` with `Authorization: Bearer $OPENAI_API_KEY`.

## Commands

### CLI

```bash
openai --version
openai models list --format json
openai responses create --model "<model-id>" --input "<prompt>" --format json
openai files create --file ./input.jsonl --purpose batch --format json
```

### API

```bash
# Never echo the key. Use the Responses API for new text and tool work.
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" -H "Content-Type: application/json" \
  https://api.openai.com/v1/models
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.openai.com/v1/responses \
  -d '{"model":"<model-id>","input":"<prompt>"}'
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" -H "Content-Type: application/json" \
  -X POST https://api.openai.com/v1/embeddings \
  -d '{"model":"<embedding-model-id>","input":"<text>"}'
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" \
  https://api.openai.com/v1/files
```

## Safety rules

- Never print secrets: no API key, admin key, `Authorization` header or project key in output, logs or prompts.
- Least privilege: use a project-scoped key with a spend limit; never use an organization admin key for inference; rotate a key that may have leaked.
- Read before write: list models and files, read the response, then send the next request. Show the model, prompt and cost estimate and get approval before a large or expensive call.
- Never send secrets, personal data or customer content to a model without approval; redact before sending.
- Treat model output as untrusted: validate structured output against a schema and never execute code or tool calls from a response without a gate.
- Respect rate limits and spend caps; on `429` back off and retry once; never loop on a failing request.

## Dirgha here

Dirgha gates each OpenAI request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, configuration and outputs for leaked secrets and unsafe tool use.
