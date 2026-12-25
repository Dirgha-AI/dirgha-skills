---
name: saas-autogen
description: Use when an agent needs to inspect or operate AutoGen - confirm the Python environment and model keys, launch AutoGen Studio, serve a team as an API, run a reviewed team, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# AutoGen

AutoGen is a framework for building multi-agent conversations and teams, with AutoGen Studio for prototyping and a CLI (`autogenstudio`) that serves the UI or a team as a headless API. The Python packages (`autogen-agentchat`, `autogen-core`, `autogen-ext`) define agents, teams, tools and model clients.

## When to use

- Confirm the Python environment, model keys and team configuration before running an agent.
- Launch AutoGen Studio, serve a team as an API, and inspect sessions and runs.
- Run a reviewed team against a bounded input after approval.
- Not for: sending production data to a third-party model, changing workspace settings, or deleting sessions without a human owner.

## Preconditions

- Credentials come from environment variables (model provider keys in the environment) or a local `.env` file that is never committed. Never print API keys, prompts containing secrets or user data.
- Confirm the environment first: `autogenstudio --help` and `python3 -c "import autogen_agentchat; print(autogen_agentchat.__version__)"`.
- Least privilege: use a dedicated project and a scoped model key; prefer local runs for development; never use a production key for experiments.
- CLI: AutoGen Studio CLI (`autogenstudio --help`). API: AutoGen Studio FastAPI endpoints (`http://127.0.0.1:8081/api/...`) and the served team endpoint (`http://127.0.0.1:8084/api/chat`).

## Commands

### CLI

```bash
autogenstudio --help
autogenstudio ui --port 8081 --host 127.0.0.1
autogenstudio serve --team <team.json> --port 8084 --host 127.0.0.1
python3 -c "import autogen_agentchat; print(autogen_agentchat.__version__)"
```

### API

```bash
# Local AutoGen Studio API: keep it on loopback and never expose it publicly.
curl -s "http://127.0.0.1:8081/api/docs" | head -5
curl -s "http://127.0.0.1:8081/api/teams"
curl -s "http://127.0.0.1:8081/api/sessions"
curl -s "http://127.0.0.1:8081/api/runs"
curl -s -H "Content-Type: application/json" \
  -X POST "http://127.0.0.1:8084/api/chat" \
  -d '{"workflow":"<workflow-name>","message":"<bounded-input>"}'
```

## Safety rules

- Never print secrets: no API keys, tokens, prompts containing credentials or user data in output, traces or logs.
- Least privilege: use a dedicated project and a scoped model key; prefer local runs for development; never use a production key for experiments.
- Read before write: read the team configuration, tools and model settings, show the model, tools, input and expected side effects, and get explicit human approval before running a team that can call tools or write data.
- Destructive calls (delete a session, delete a team, revoke a key, change settings) are irreversible; they need explicit confirmation and a named target.
- Keep AutoGen Studio on loopback; never expose its API to a public network or run it without an owner.
- Bound every run with a step limit, token budget and timeout; never give an agent unrestricted shell, network or write tools without an owner.

## Dirgha here

Dirgha gates each AutoGen tool call and served team run before it executes, records a signed receipt of the allowed or denied action, and scans team configurations for unrestricted tools, unbounded loops and prompts or traces that carry secrets or personal data.
