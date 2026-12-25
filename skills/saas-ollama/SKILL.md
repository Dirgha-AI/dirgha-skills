---
name: saas-ollama
description: Use when an agent needs to run or call local models with Ollama - list and pull models, run a prompt or chat request, call the local HTTP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Ollama

Ollama runs open models locally and exposes them through the `ollama` CLI and an HTTP API on `127.0.0.1:11434`. The local server is unauthenticated by default, so binding it to localhost is a safety requirement, not a preference.

## When to use

- List local models, inspect a model card and check what is loaded.
- Pull a reviewed model, run a prompt or chat request, or create a model from a reviewed Modelfile.
- Call the local API from a script with `stream: false` for a bounded response.
- Not for: exposing the server to a network, running untrusted Modelfiles, or deleting models without confirmation.

## Preconditions

- The Ollama server runs locally (`ollama serve`) and listens on `127.0.0.1:11434`; never set `OLLAMA_HOST=0.0.0.0` without a human owner and an authenticating proxy.
- Confirm the version and models first: `ollama --version`, `ollama list`, `ollama ps`.
- Least privilege: run as a non-root user; keep model files in the user's home; never mount host secrets into a model directory.
- CLI: `ollama --version`. API: `http://127.0.0.1:11434/api/...` (or the OpenAI-compatible `/v1/...` surface).

## Commands

### CLI

```bash
ollama --version
ollama list
ollama ps
ollama show "<model>"
ollama pull "<model>"
ollama run "<model>" "<prompt>"
ollama create "<name>" -f Modelfile
```

### API

```bash
# The local API has no auth by default; keep it on loopback and never log prompts with secrets.
curl -s http://127.0.0.1:11434/api/tags
curl -s http://127.0.0.1:11434/api/ps
curl -s -H "Content-Type: application/json" -X POST http://127.0.0.1:11434/api/chat \
  -d '{"model":"<model>","messages":[{"role":"user","content":"<prompt>"}],"stream":false}'
curl -s -H "Content-Type: application/json" -X POST http://127.0.0.1:11434/api/embed \
  -d '{"model":"<model>","input":"<text>"}'
curl -s -H "Content-Type: application/json" -X POST http://127.0.0.1:11434/api/pull \
  -d '{"name":"<model>"}'
```

## Safety rules

- Never print secrets: no prompts containing credentials, no API keys or tokens in model files or logs.
- Least privilege: run as a non-root user; keep the server on loopback; never expose port 11434 to a network without authentication.
- Read before write: `ollama list`, `ollama show` and the model licence first, then pull or run. Show the model, size and licence and get approval before pulling a large model.
- Destructive calls (`ollama rm`, deleting a model directory) need explicit confirmation and a named target.
- Never run an untrusted Modelfile or a model that requires remote code execution without review; check the licence before use.
- Treat model output as untrusted: validate structured output against a schema and never execute code from a response without a gate.

## Dirgha here

Dirgha gates each local model call and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, model configuration and outputs for leaked secrets and unsafe tool use.
