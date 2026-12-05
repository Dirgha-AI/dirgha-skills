# Dirgha Skills

Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots.

Status: **local scaffold, publication pending Salik.** This repository exists only on the
machine where it was scaffolded. It has no remote, is not published anywhere, and no GitHub
repository has been created for it yet. Salik creates and pushes the public repository later.

This repo distributes Dirgha's agent skills as one `SKILL.md` source tree that four agent
hosts can reference. It contains no product code: the skills are guidance files, copied
verbatim from the Dirgha repository
([Dirgha-AI/dirgha](https://github.com/Dirgha-AI/dirgha) at commit
`1678be5d5e9ef3dfa8418c3f7e2d38ce2660bb4a`, Apache-2.0 — see `LICENSE`).

## Install, per host

One `SKILL.md` source tree (`skills/<name>/SKILL.md`), four thin references:

- **OpenCode** — add the repo URL to the `skills` array in `opencode.json(c)`.
- **Claude Code** — add the marketplace that vendors the skills.
- **Codex** — reference the same `SKILL.md` tree.
- **OpenHands** — `/add-skill https://github.com/Dirgha-AI/dirgha-skills`.

`https://github.com/Dirgha-AI/dirgha-skills` is a placeholder until the public repository exists (publication pending
Salik, above).

## Skills in this tree

| Skill | What it does |
|---|---|
| `deepseek-worker-briefing` | Write atomic task briefs that let fast open-weight worker models complete one bounded change with verifiable evidence |
| `multi-agent-coordinator` | Coordinate one architect with parallel worker agents using exclusive ownership, small verified milestones, and human-gated publishing |
| `strict-diff-reviewer` | Hostile pre-merge review protocol that reads the full diff, checks for constraint regressions, and rejects unverified claims |
| `ui-ux-polish-audit` | First-run and visual QA checklist covering time-to-first-value, empty states, contrast, responsive viewports, and dead controls |

## Installing Dirgha itself

Other repositories should copy the agent-install block in
[`INSTALL-FOR-AGENTS.md`](INSTALL-FOR-AGENTS.md). Its commands are the verified ones:
`npm install -g @dirgha/code`, `dirgha setup --features`, `dirgha doctor`, and
`dirgha --version`.

## MCP server drafts

Draft `server.json` manifests for the Official MCP Registry live under `mcp/`. They are
drafts only — nothing is published, and `mcp/README.md` lists which fields are placeholders
awaiting a publish decision.

## Verification

`python3 scripts/verify-scaffold.py` (standard library only) checks skill front matter,
the `server.json` drafts, the verified-command surface, the absence of machine-absolute
paths and secrets-pattern strings, and that this repo has no git remote configured.
