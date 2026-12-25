---
name: saas-llama-cpp
description: Use when an agent needs to run local models with llama.cpp - inspect the build, run a prompt with llama-cli, serve an OpenAI-compatible API with llama-server, benchmark with llama-bench, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# llama.cpp

llama.cpp runs GGUF models locally. `llama-cli` runs a prompt in the terminal, `llama-server` exposes an OpenAI-compatible HTTP API on `127.0.0.1:8080`, and `llama-bench` measures throughput. The server is unauthenticated by default, so binding it to loopback is a safety requirement.

## When to use

- Check the build, available devices and model file before loading.
- Run a bounded prompt with `llama-cli` or serve a reviewed model with `llama-server`.
- Query `/health`, `/v1/models` and `/v1/chat/completions` on a local server.
- Benchmark prompt processing and generation with `llama-bench`.
- Not for: exposing the server to a network without auth, running untrusted GGUF files, or deleting model files without confirmation.

## Preconditions

- The host has enough RAM or GPU memory for the model and context length; check `llama-server --list-devices` and the model card first.
- No API key is required on loopback; if the server is reachable beyond loopback, set `--api-key` and put it behind an authenticating proxy. Never print the key.
- Confirm the build and model first: `llama-cli --version`, `llama-server --version`, and the GGUF file's licence.
- CLI: `llama-cli`, `llama-server`, `llama-bench`. API: OpenAI-compatible `http://127.0.0.1:8080/v1/...` plus `/health`.

## Commands

### CLI

```bash
llama-cli --version
llama-server --version
llama-server --list-devices
llama-cli -m <model.gguf> -p "<prompt>" -n 128
llama-server -m <model.gguf> --host 127.0.0.1 --port 8080 -c 4096
llama-bench -m <model.gguf>
```

### API

```bash
# Keep the server on loopback; never expose it unauthenticated.
curl -s http://127.0.0.1:8080/health
curl -s http://127.0.0.1:8080/v1/models
curl -s -H "Content-Type: application/json" -X POST http://127.0.0.1:8080/v1/chat/completions \
  -d '{"model":"<model>","messages":[{"role":"user","content":"<prompt>"}],"max_tokens":256}'
```

## Safety rules

- Never print secrets: no API key, prompt containing credentials or model file containing embedded secrets in output or logs.
- Least privilege: bind to `127.0.0.1`; set `--api-key` and an authenticating proxy if the server must be reachable beyond loopback; run as a non-root user.
- Read before write: check the build, device list, model licence and file hash first, then load or serve. Show the model, size and context length and get approval before loading a large model.
- Never run an untrusted GGUF file or a model with an unknown licence; pin the model file and verify its hash.
- Destructive calls (stopping a server, deleting a model file) need explicit confirmation and a named target; never kill another team's process.
- Treat model output as untrusted: validate structured output against a schema and never execute code from a response without a gate.

## Dirgha here

Dirgha gates each local model call and tool action before it runs, records a signed receipt of the allowed or denied call, and scans prompts, model configuration and outputs for leaked secrets and unsafe tool use.
