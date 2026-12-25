---
name: saas-claude-agent-sdk
description: Use when an agent needs to inspect or operate the Claude Agent SDK - confirm the SDK and API key, run headless agents, manage tools, hooks and sessions, call the Claude CLI or Messages API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Claude Agent SDK

The Claude Agent SDK gives Python and TypeScript applications the same agent loop, tools, permissions, sessions and hooks as Claude Code. The `claude` CLI runs the same agent headlessly with `-p` and JSON output; the Anthropic Messages API is the underlying model endpoint.

## When to use

- Confirm the SDK version, API key and permission mode before running an agent.
- Run a headless agent with `claude -p`, inspect JSON output, and manage sessions and MCP servers.
- Build a reviewed agent with explicit allowed tools, hooks and permission callbacks.
- Not for: running an agent with unrestricted shell or write tools, sending production data to a third-party model, or changing organization settings without a human owner.

## Preconditions

- Credentials come from `ANTHROPIC_API_KEY` (or a supported cloud provider credential); never print the API key, prompts containing secrets or user data.
- Confirm the environment first: `claude --version` and `python3 -c "import claude_agent_sdk; print(claude_agent_sdk.__version__)"` (or `npm list @anthropic-ai/claude-agent-sdk`).
- Least privilege: use a dedicated API key and an explicit tool allowlist; prefer read-only tools for investigation; never run with `bypassPermissions` or unrestricted shell access without an owner.
- CLI: Claude Code CLI (`claude --version`). API: Anthropic Messages API (`https://api.anthropic.com/v1/messages`) and the Claude Agent SDK (`claude-agent-sdk` Python, `@anthropic-ai/claude-agent-sdk` TypeScript).

## Commands

### CLI

```bash
claude --version
claude -p "<prompt>" --output-format json
claude -p "<prompt>" --allowedTools "Read,Grep,Glob" --output-format json
claude mcp list
claude --help
```

### API

```bash
# Use a dedicated API key; never echo it.
curl -s -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  "https://api.anthropic.com/v1/messages" \
  -d '{"model":"<model>","max_tokens":256,"messages":[{"role":"user","content":"<bounded-input>"}]}'
```

## Safety rules

- Never print secrets: no API key, prompts containing credentials or user data in output, traces or logs.
- Least privilege: use a dedicated API key, an explicit tool allowlist and read-only tools for investigation; never run with `bypassPermissions` or unrestricted shell access without an owner.
- Read before write: read the agent configuration, tools, hooks and permission mode, show the model, tools and expected side effects, and get explicit human approval before an agent that can write files or run commands.
- Destructive calls (delete files, run shell commands, change settings) are irreversible; they need explicit confirmation and a named target.
- Bound every run with a step limit, token budget and timeout; keep the working directory scoped to the task.
- Treat prompts, sessions and traces as sensitive; redact secrets and personal data before logging or sharing, and never send production data to a third-party model without approval.

## Dirgha here

Dirgha gates each Claude Agent SDK tool call before it runs, records a signed receipt of the allowed or denied action, and scans agent configurations for unrestricted tools, bypassed permissions and prompts or traces that carry secrets or personal data.
