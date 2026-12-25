---
name: saas-semantic-kernel
description: Use when an agent needs to inspect or operate Microsoft Semantic Kernel - confirm the runtime and model provider, build and run agents with plugins and filters, call the SDK or model API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Semantic Kernel

Microsoft Semantic Kernel is a model-agnostic SDK for building agents and multi-agent systems in Python, .NET and Java, with plugins, planners, memory and connectors. It ships no standalone CLI; agents run through the Python or .NET SDK and call the configured model provider's API.

## When to use

- Confirm the language runtime, SDK version and model provider configuration before running an agent.
- Build and run a chat agent with plugins, structured output and function calling.
- Inspect plugin functions, filters and agent configuration.
- Run a reviewed agent against a bounded input after approval.
- Not for: sending production data to a third-party model, changing workspace or billing settings, or deleting resources without a human owner.

## Preconditions

- Credentials come from environment variables (`OPENAI_API_KEY`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT` or another provider's key) or a local `.env` file that is never committed. Never print API keys, prompts containing secrets or user data.
- Confirm the environment first: `python3 -c "import semantic_kernel; print(semantic_kernel.__version__)"` or `dotnet --version` and the project's package reference.
- Least privilege: use a dedicated project and a scoped model key; prefer local runs for development; never use a production key for experiments.
- CLI: no standalone Semantic Kernel CLI; use the Python or .NET SDK (`python3`, `dotnet run`). API: the configured model provider's chat completions endpoint (for example `https://api.openai.com/v1/chat/completions` or `https://<resource>.openai.azure.com/openai/deployments/<deployment>/chat/completions?api-version=<api-version>`).

## Commands

### CLI

```bash
python3 -c "import semantic_kernel; print(semantic_kernel.__version__)"
python3 -c '
import asyncio
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion
agent = ChatCompletionAgent(service=OpenAIChatCompletion(ai_model_id="<model>"), name="Assistant", instructions="Answer briefly.")
async def main():
    reply = await agent.get_response(messages="<bounded-input>")
    print(reply.content)
asyncio.run(main())
'
dotnet --version
```

### API

```bash
# Use a scoped model key; never echo it.
curl -s -H "Authorization: Bearer $OPENAI_API_KEY" -H "Content-Type: application/json" \
  "https://api.openai.com/v1/chat/completions" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"<bounded-input>"}]}'
# Azure OpenAI: use the deployment name and API version from the environment.
curl -s -H "api-key: $AZURE_OPENAI_API_KEY" -H "Content-Type: application/json" \
  "https://$AZURE_OPENAI_ENDPOINT/openai/deployments/<deployment>/chat/completions?api-version=<api-version>" \
  -d '{"messages":[{"role":"user","content":"<bounded-input>"}]}'
```

## Safety rules

- Never print secrets: no API keys, prompts containing credentials or user data in output, traces or logs.
- Least privilege: use a dedicated project and a scoped model key; prefer read-only plugins for investigation; never use a production key for experiments.
- Read before write: read the agent, plugins and filters, show the model, tools and expected side effects, and get explicit human approval before an agent that can call tools or write data.
- Destructive calls (delete resources, revoke keys, change settings) are irreversible; they need explicit confirmation and a named target.
- Bound every run with a step limit, token budget and timeout; never give an agent unrestricted shell, network or write tools without an owner.
- Treat prompts, plugin outputs and traces as sensitive; redact secrets and personal data before logging or sharing.

## Dirgha here

Dirgha gates each Semantic Kernel plugin call before it runs, records a signed receipt of the allowed or denied action, and scans agent and plugin configurations for unrestricted functions, unbounded loops and prompts or traces that carry secrets or personal data.
