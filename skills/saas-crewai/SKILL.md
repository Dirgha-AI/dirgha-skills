---
name: saas-crewai
description: Use when an agent needs to inspect or operate CrewAI - confirm the project and keys, scaffold and run crews and flows, deploy to AMP, inspect runs, call the CrewAI CLI or AMP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# CrewAI

CrewAI is a framework for building multi-agent crews and flows, with a CLI for scaffolding, running, training and deploying projects and an AMP REST API for hosted crew execution. The `crewai` CLI wraps project creation and deployment; the Python library defines agents, tasks, tools and crews.

## When to use

- Confirm the project, environment and API keys before creating or running a crew.
- Scaffold a crew, flow or agent project, run it locally, and inspect its configuration.
- Deploy a crew to AMP, check deployment status and logs, and kick off a hosted run.
- Run a reviewed crew or flow against a bounded input after approval.
- Not for: sending production data to a third-party model, changing workspace or billing settings, or deleting deployments without a human owner.

## Preconditions

- Credentials come from environment variables (model provider keys in the environment) or a local `.env` file that is never committed; AMP uses `crewai login` device flow. Never print API keys, prompts containing secrets or user data.
- Confirm the project and CLI first: `crewai version`, `crewai --help`, and `crewai login` for AMP.
- Least privilege: use a dedicated project and a scoped AMP token; prefer local runs for development; never use an organization-wide token for routine reads.
- CLI: CrewAI CLI (`crewai --version`). API: CrewAI AMP REST API (`https://<crew-url>.crewai.com/...`) with a bearer token.

## Commands

### CLI

```bash
crewai --version
crewai create crew <crew-name>
crewai create flow <flow-name>
crewai run
crewai train -n 5
crewai test -n 3
crewai replay --task-id <task-id>
crewai login
crewai deploy create
crewai deploy status
crewai deploy logs
```

### API

```bash
# Use a crew-scoped bearer token; never echo it.
curl -s -H "Authorization: Bearer $CREWAI_TOKEN" "https://<crew-url>.crewai.com/"
curl -s -H "Authorization: Bearer $CREWAI_TOKEN" "https://<crew-url>.crewai.com/inputs"
curl -s -H "Authorization: Bearer $CREWAI_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<crew-url>.crewai.com/kickoff" \
  -d '{"inputs":{"topic":"<topic>"}}'
curl -s -H "Authorization: Bearer $CREWAI_TOKEN" \
  "https://<crew-url>.crewai.com/status/<kickoff-id>"
```

## Safety rules

- Never print secrets: no API keys, tokens, prompts containing credentials or user data in output, traces or logs.
- Least privilege: use a dedicated project and a scoped AMP token; prefer local runs for development; never use an organization-wide token for routine reads.
- Read before write: read the crew, inputs and tools, show the model, tools, input and expected side effects, and get explicit human approval before a hosted run or deployment.
- Destructive calls (delete a deployment, revoke a token, change workspace settings) are irreversible; they need explicit confirmation and a named target.
- Bound every run with a step limit, token budget and timeout; never give an agent unrestricted shell, network or write tools without an owner.
- Treat prompts, traces and datasets as sensitive; redact secrets and personal data before logging or sharing, and never send production data to a third-party model without approval.

## Dirgha here

Dirgha gates each CrewAI tool call and hosted kickoff before it runs, records a signed receipt of the allowed or denied action, and scans crews for unrestricted tools, unbounded loops and prompts or traces that carry secrets or personal data.
