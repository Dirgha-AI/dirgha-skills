# Dirgha Skills

Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills (created 2026-12-05,
Salik decision D4). The `multi-agent` installer CLI installs the coordinator skill from
this tree into OpenCode and Claude Code skill directories.

This repo distributes Dirgha's agent skills as one `SKILL.md` source tree that
compatible agent hosts can reference. It contains no product code: the skills
are guidance files, copied verbatim from the Dirgha repository
([Dirgha-AI/dirgha](https://github.com/Dirgha-AI/dirgha) at commit
`1678be5d5e9ef3dfa8418c3f7e2d38ce2660bb4a`, Apache-2.0 — see `LICENSE`).

## Install

Primary path, on a machine with Node.js 22.20+ — the maintained `skills` CLI
writes the skill into the host you name, with a lockfile and content hashes:

```bash
npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode
```

No-Node alternative: the `multi-agent` installer is one standard-library Rust
binary that supports exactly two hosts, `opencode` and `claude-code`. It writes
a single `SKILL.md` and keeps no lockfile. There is no public release today, so
clone and build it (Apache-2.0) until one exists:

```bash
git clone https://github.com/Dirgha-AI/multi-agent
cd multi-agent
cargo build --release
./target/release/multi-agent install opencode
./target/release/multi-agent install claude-code
```

Verified skill discovery paths (checked 2026-12). Only the first two are
supported by the binary; the rest state what a host needs:

| Host | Skill discovery path today | Supported by the `multi-agent` binary? | Delta needed |
| :--- | :--- | :--- | :--- |
| **OpenCode** | Global `~/.config/opencode/skills`; project `.opencode/skills`; compatibility `~/.claude/skills` and `~/.agents/skills` | Yes — writes `~/.config/opencode/skills/multi-agent-coordinator/SKILL.md` | None |
| **Claude Code** | `~/.claude/skills/<name>/SKILL.md` (personal), `.claude/skills/` (project), managed and plugin scopes | Yes — same path the binary writes | None. Unknown frontmatter fields are ignored, not rejected |
| **Codex** | `$HOME/.agents/skills` (user), `.agents/skills` from CWD to repo root, `/etc/codex/skills` (admin) | No | `--target ~/.agents/skills/multi-agent-coordinator`, or add a `codex` host alias. A `name` collision is not merged: both appear |
| **Gemini CLI** | User `~/.gemini/skills/` or `~/.agents/skills/`; workspace `.gemini/skills/` or `.agents/skills/` | No | `--target`, plus Gemini prompts for **consent** before a skill gains file access — an install does not equal activation |
| **Qoder CLI** | User `~/.qoder/skills/{skill-name}/SKILL.md`; project `.qoder/skills/...` | No | `--target ~/.qoder/skills/multi-agent-coordinator` |
| **Aider** | No skill concept. Conventions are a Markdown file loaded read-only: `aider --read CONVENTIONS.md` | Not applicable | None possible without an Aider change. Do not list Aider as supported |
| **Goose** | **UNKNOWN.** The recipes documentation describes YAML recipes and scheduling; it documents no `SKILL.md` path | UNKNOWN | Do not claim Goose until a Goose user confirms a skill loads |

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
