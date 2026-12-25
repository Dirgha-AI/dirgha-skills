---
name: saas-openai-agents-sdk
description: Use when an agent needs to inspect or operate the OpenAI Agents SDK - confirm the environment and API key, build and run agents with tools, guardrails and handoffs, inspect traces, call the OpenAI CLI or Responses API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OpenAI Agents SDK

The OpenAI Agents SDK is a lightweight Python and JavaScript library for building agents with instructions, tools, guardrails, handoffs, sessions and built-in tracing. It uses the Responses API by default; the `openai` CLI and the Responses API cover terminal and HTTP workflows.

## When to use

- Confirm the Python or Node environment, API key and model before running an agent.
- Build and run an agent with tools, guardrails, handoffs and sessions.
- Inspect traces and runs, and disable or redirect tracing when data must not leave the environment.
- Run a reviewed agent against a bounded input after approval.
- Not for: sending production data to a third-party model, changing organization or billing settings, or deleting traces without a human owner.

## Preconditions

- Credentials come from `OPENAI_API_KEY` (and optionally `OPENAI_BASE_URL` for a compatible endpoint) or a tracing key set with `set_tracing_export_api_key`; never print the API key, prompts containing secrets or user data.
- Confirm the environment first: `python3 -c "import agents; print(agents.__version__)"` or `npm list @openai/agents`, and `openai --version`.
- Least privilege: use a project-scoped API key with the minimum permissions; prefer a dedicated project for agent runs; disable tracing with `OPENAI_AGENTS_DISABLE_TRACING=1` when data must not leave the environment.
- CLI: OpenAI CLI (`openai --version`) and Python or Node SDKs (`pip install openai-agents`). API: OpenAI Responses API (`https://api.openai.com/v1/responses`) and the Agents SDK tracing exporter.

## Commands

### CLI

```bash
openai --version
python3 -c "import agents; print(agents.__version__)"
python3 -c '
from agents import Agent, Runner
agent = Agent(name="Assistant", instructions="Answer briefly.")
result = Runner.run_sync(agent, "<bounded-input>")
print(result.final_output)
'
openai responses create --model <model> --input "<bounded-input>"
```

### API

```bash
# Use a project-scoped key; never echo it.
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" -H "Content-Type: application/json" \
  "https://api.openai.com/v1/responses" \
  -d '{"model":"<model>","input":"<bounded-input>"}'
# Tracing: disable it for sensitive runs or point the exporter at an approved destination.
export OPENAI_AGENTS_DISABLE_TRACING=1
```

## Safety rules

- Never print secrets: no API key, tracing key, prompts containing credentials or user data in output, traces or logs.
- Least privilege: use a project-scoped API key and a dedicated project; prefer read-only tools for investigation; never use an organization-wide key for routine runs.
- Read before write: read the agent, tools, guardrails and input, show the model, tools and expected side effects, and get explicit human approval before an agent that can call tools or write data.
- Destructive calls (delete traces, revoke keys, change organization settings) are irreversible; they need explicit confirmation and a named target.
- Bound every run with a step limit, token budget and timeout; never give an agent unrestricted shell, network or write tools without an owner.
- Disable tracing or redact data when prompts contain sensitive information; treat traces and datasets as confidential.

## Dirgha here

Dirgha gates each OpenAI Agents SDK tool call before it runs, records a signed receipt of the allowed or denied action, and scans agent definitions for unrestricted tools, unbounded loops and traces that carry secrets or personal data.
