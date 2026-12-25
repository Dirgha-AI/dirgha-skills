---
name: saas-langchain
description: Use when an agent needs to inspect or operate LangChain and LangGraph - confirm the project and keys, scaffold and run agents, inspect traces, call the LangChain or LangSmith API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# LangChain

LangChain is a framework for building LLM applications and agents, with LangGraph for stateful orchestration and LangSmith for tracing and evaluation. The `langchain` CLI scaffolds LangChain templates and apps; the `langgraph` CLI runs and builds agent servers; the Python and JavaScript libraries expose chains, tools, graphs and tracers.

## When to use

- Confirm the project, environment and API keys before running an agent or a trace query.
- Scaffold a LangChain or LangGraph app, run it locally, and inspect its traces and runs.
- Read prompts, datasets, evaluators and experiments from LangSmith.
- Run a reviewed agent or graph against a bounded input after approval.
- Not for: sending production data to a third-party model, changing workspace or billing settings, or deleting traces or datasets without a human owner.

## Preconditions

- Credentials come from environment variables (`LANGSMITH_API_KEY`, `LANGCHAIN_API_KEY`, model provider keys) or a local `.env` file that is never committed. Never print API keys, prompts containing secrets or user data.
- Confirm the project and workspace first: `langchain --version`, `langgraph --version` and `GET https://api.smith.langchain.com/info` (LangSmith).
- Least privilege: use a LangSmith API key scoped to the workspace and role the task needs; prefer read-only for trace inspection; use a dedicated project for agent runs.
- CLI: LangChain CLI (`langchain --help`) and LangGraph CLI (`langgraph --help`). API: LangChain Hub (`https://api.hub.langchain.com`) and LangSmith API (`https://api.smith.langchain.com`).

## Commands

### CLI

```bash
langchain --version
langchain app new <app-dir> --package <template>
langchain template list
langchain serve
langgraph --version
langgraph new <app-dir> --template <template>
langgraph dev --host 127.0.0.1 --port 2024
langgraph build -t <image-tag>
langgraph up
```

### API

```bash
# LangSmith: use a workspace-scoped key; never echo it.
curl -s -H "X-API-Key: $LANGSMITH_API_KEY" -H "Accept: application/json" \
  "https://api.smith.langchain.com/info"
curl -s -H "X-API-Key: $LANGSMITH_API_KEY" -H "Accept: application/json" \
  "https://api.smith.langchain.com/api/v1/sessions?limit=10"
curl -s -H "X-API-Key: $LANGSMITH_API_KEY" -H "Accept: application/json" \
  "https://api.smith.langchain.com/api/v1/runs?session_id=<session-id>&limit=10"
curl -s -H "X-API-Key: $LANGSMITH_API_KEY" -H "Accept: application/json" \
  "https://api.smith.langchain.com/api/v1/datasets?limit=10"
# Python: invoke a reviewed chain with a bounded input and tracing enabled.
python3 -c '
from langchain_core.prompts import ChatPromptTemplate
prompt = ChatPromptTemplate.from_template("Summarize: {text}")
print(prompt.format(text="<bounded-input>"))
'
```

## Safety rules

- Never print secrets: no API keys, tokens, prompts containing credentials or user personal data in output, traces or logs.
- Least privilege: use a LangSmith key scoped to the workspace and role the task needs; prefer read-only for trace inspection; use a dedicated project for agent runs.
- Read before write: read the graph, prompt, dataset or run, then invoke or update. Show the model, tools, input and expected side effects and get approval before running an agent that can call tools or write data.
- Destructive calls (delete a dataset, delete traces, revoke a key, change workspace settings) need explicit confirmation and a named target.
- Bound every agent run with a step limit, a token budget and a timeout; never give an agent unrestricted shell, network or write tools without an owner.
- Treat prompts, traces and datasets as sensitive; redact secrets and personal data before logging or sharing, and never send production data to a third-party model without approval.

## Dirgha here

Dirgha gates each LangChain and LangGraph tool call before it runs, records a signed receipt of the allowed or denied action, and scans agent graphs for unrestricted tools, unbounded loops and traces that carry secrets or personal data.
