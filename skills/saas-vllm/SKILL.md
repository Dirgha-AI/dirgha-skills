---
name: saas-vllm
description: Use when an agent needs to serve or call models with vLLM - start an OpenAI-compatible server, check health and metrics, send chat or completion requests, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# vLLM

vLLM serves open models behind an OpenAI-compatible HTTP API. `vllm serve` starts the server; `vllm chat`, `vllm complete` and any OpenAI client call it. The server holds GPU memory and model weights, so launch and shutdown are operator actions.

## When to use

- Check GPU memory and model licence before launching a server.
- Start a local server on loopback with a reviewed model and context length.
- Read `/health`, `/v1/models` and `/metrics`, or send a bounded chat request.
- Not for: exposing the server publicly without auth, using `--trust-remote-code` on an unreviewed model, or killing another team's server.

## Preconditions

- The host has enough GPU memory for the model and context length; check `nvidia-smi` before launch.
- Credentials for gated models come from the environment (`HF_TOKEN`); never print or paste the token. The server API key, if set, is never echoed.
- Confirm the version and model first: `vllm --version`, `vllm serve --help`.
- CLI: `vllm --version`. API: OpenAI-compatible `http://127.0.0.1:8000/v1/...` plus `/health` and `/metrics`.

## Commands

### CLI

```bash
vllm --version
nvidia-smi
vllm serve "<model>" --host 127.0.0.1 --port 8000 --max-model-len 8192 --api-key "$VLLM_API_KEY"
vllm chat --url http://127.0.0.1:8000/v1 --quick "<prompt>"
vllm complete --url http://127.0.0.1:8000/v1 --quick "<prompt>"
vllm bench serve --model "<model>" --host 127.0.0.1 --port 8000 --num-prompts 5
```

### API

```bash
# Bind to loopback and set an API key; never echo the key.
curl -s http://127.0.0.1:8000/health
curl -s -H "Authorization: Bearer $VLLM_API_KEY" http://127.0.0.1:8000/v1/models
curl -s -H "Authorization: Bearer $VLLM_API_KEY" -H "Content-Type: application/json" \
  -X POST http://127.0.0.1:8000/v1/chat/completions \
  -d '{"model":"<model>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
curl -s http://127.0.0.1:8000/metrics
```

## Safety rules

- Never print secrets: no `HF_TOKEN`, `VLLM_API_KEY`, `Authorization` header or prompt containing secrets in output or logs.
- Least privilege: bind to `127.0.0.1` and set an API key; never expose the server to a network without an authenticating proxy; run as a non-root user.
- Read before write: check GPU memory, model licence and `/v1/models` first, then launch or send a request. Show the model, context length and GPU use and get approval before launching a large model.
- Never use `--trust-remote-code` on an unreviewed model; pin the model revision; check the licence before serving.
- Destructive calls (stopping a server, deleting a model cache) need explicit confirmation and a named target; never kill another team's process.
- Treat model output as untrusted: validate structured output against a schema and never execute code from a response without a gate.

## Dirgha here

Dirgha gates each vLLM request and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, server configuration and outputs for leaked secrets and unsafe tool use.
