<p align="center">
  <img src="assets/banner.svg" alt="Dirgha Skills — open agent skills for secure, verifiable autonomous work" width="100%">
</p>

<p align="center">
  <a href="https://agentskills.io/specification.md"><img src="https://img.shields.io/badge/spec-agentskills.io-1840ed.svg" alt="Agent Skills Spec"></a>
  <a href="#verification"><img src="https://img.shields.io/badge/verifier-259%20checks-brightgreen.svg" alt="Verifier: 259 checks passing"></a>
  <a href="#skill-index"><img src="https://img.shields.io/badge/skills-19-22c55e.svg" alt="19 skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0%20%2F%20MIT-informational.svg" alt="License: Apache-2.0 / MIT"></a>
  <a href="https://dirgha.ai"><img src="https://img.shields.io/badge/web-dirgha.ai-1840ed.svg" alt="Website"></a>
</p>

<h1 align="center">Dirgha Skills</h1>

<p align="center">
  <strong>Executable, gated agent skills for secure, verifiable autonomous work.</strong><br>
  CI-gated for OpenCode, Claude Code, Codex, and Dirgha — install one file, your agent loads it when the task matches.
</p>

Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills (created 2026-12-05).

**What are skills?** Folders of instructions, scripts, and resources that your
agent host loads dynamically to improve performance on specialized tasks —
the [Agent Skills](https://agentskills.io/specification.md) format: one
`SKILL.md` per skill, frontmatter carrying `name` and `description`, then the
procedure your agent follows. This repo ships nineteen of them, from
multi-agent coordination to investor diligence — plain files, no runtime,
no account, no lock-in.

## Quickstart (60 seconds)

```bash
npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode
```

Swap `--skill <name>` for any skill in the [index](#skill-index) below.
Primary path, on a machine with Node.js 22.20+ — the maintained `skills` CLI
writes the skill into the host you name, with a lockfile and content hashes.

| Your job | Start with |
|---|---|
| Ship features with agent teams | `multi-agent-coordinator` — one architect, parallel workers, exclusive files |
| Build and grow a startup | `lean-startup-method`, then the Startup & Strategy group below |
| Raise with evidence | `vc-scouting-eval` — gate, dedupe, score, diligence, funnel |

**No-Node alternative:** the `multi-agent` installer is one standard-library
Rust binary that supports exactly two hosts, `opencode` and `claude-code`. It
writes a single `SKILL.md` and keeps no lockfile. There is no public release today — the installer source is not yet published as a standalone repository,
so use the skills CLI path above until the first release (Apache-2.0).

## How it works

<p align="center">
  <img src="assets/how-it-works.svg" alt="How Dirgha Skills work: pick a skill, install one file, your host loads it, your agent follows the procedure" width="100%">
</p>

## Skills map

<p align="center">
  <img src="assets/skills-map.svg" alt="Map of the 19 Dirgha skills grouped by orchestration, engineering, startup and strategy, and fundraising" width="100%">
</p>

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

## Skill index

Every skill lives flat under `skills/<name>/`. The groups below are the README's
organisation, not a filesystem layout.

### Orchestration

| Skill | What it does |
|---|---|
| `multi-agent-coordinator` | Coordinate one architect with parallel worker agents under exclusive file ownership, verified milestones, and human-gated publishing |

### Engineering

| Skill | What it does |
|---|---|
| `deepseek-worker-briefing` | Write atomic task briefs that let fast open-weight worker models complete one bounded change with verifiable evidence |
| `strict-diff-reviewer` | Hostile pre-merge review that reads the full diff, checks constraint regressions, and rejects unverified claims |
| `ui-ux-polish-audit` | First-run and visual QA checklist for time-to-first-value, empty states, contrast, responsive viewports, and dead controls |

### Startup & Strategy

| Skill | What it does |
|---|---|
| `lean-startup-method` | Apply the Build-Measure-Learn loop to test hypotheses with minimum viable products and decide pivot or persevere |
| `aeo-geo-playbook` | Become the answer AI engines cite for category queries with an answer-engine and generative-engine optimisation system |
| `growth-hacking-loop` | Run rapid growth experiments across acquisition, activation, retention, and revenue with a structured team process |
| `traction-channel-prioritization` | Use the bullseye framework to pick and test the highest-potential traction channels |
| `scaling-up-framework` | Align people, strategy, execution, and cash to scale past the founder-led stage |
| `content-strategy-framework` | Build bundled, linked content strategies that create platform advantages instead of chasing better content |
| `doing-content-right-sop` | Run a distribution-first content engine that grows audience and authority without burnout |
| `acquisition-readiness-audit` | Prepare for acquisition: identify buyers, clean the cap table, and organise due diligence |
| `ai-native-build-log` | Document an AI-native build with its prompts, agent orchestration, process, and result |
| `deep-work-protocol` | Design rituals and schedules for focused, distraction-free work on the highest-value tasks |
| `unicorn-pattern-analysis` | Extract category, timing, and funding lessons from patterns across unicorn startups |
| `business-plan-template` | Write a business plan with an executive summary, market analysis, positioning, and financial projections |
| `category-positioning-sop` | Turn a thin AI wrapper into a category leader with a positioning narrative |
| `post-eval` | Score a draft social post for strategic alignment, proof, quality, timing, and risk before publishing |

### Fundraising

| Skill | What it does |
|---|---|
| `vc-scouting-eval` | Build and score a neutral investor target list, then diligence VCs before a term sheet |

### Install one skill

Every command below uses the long form. They are **documented, not executed** in
this repository: only `multi-agent-coordinator` has an executed local install
proof (`scripts/install-proof/`); the public `npx` leg is the documented
first-install proof step in that runbook.
Use the same form for any other skill by changing `--skill <name>`.

| Skill | Group | Install command |
|---|---|---|
| `multi-agent-coordinator` | Orchestration | `npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode` |
| `deepseek-worker-briefing` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill deepseek-worker-briefing -a opencode` |
| `strict-diff-reviewer` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill strict-diff-reviewer -a opencode` |
| `ui-ux-polish-audit` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill ui-ux-polish-audit -a opencode` |
| `lean-startup-method` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill lean-startup-method -a opencode` |
| `aeo-geo-playbook` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill aeo-geo-playbook -a opencode` |
| `growth-hacking-loop` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill growth-hacking-loop -a opencode` |
| `traction-channel-prioritization` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill traction-channel-prioritization -a opencode` |
| `scaling-up-framework` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill scaling-up-framework -a opencode` |
| `content-strategy-framework` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill content-strategy-framework -a opencode` |
| `doing-content-right-sop` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill doing-content-right-sop -a opencode` |
| `acquisition-readiness-audit` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill acquisition-readiness-audit -a opencode` |
| `ai-native-build-log` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill ai-native-build-log -a opencode` |
| `deep-work-protocol` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill deep-work-protocol -a opencode` |
| `unicorn-pattern-analysis` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill unicorn-pattern-analysis -a opencode` |
| `business-plan-template` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill business-plan-template -a opencode` |
| `category-positioning-sop` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill category-positioning-sop -a opencode` |
| `post-eval` | Startup & Strategy | `npx skills add Dirgha-AI/dirgha-skills --skill post-eval -a opencode` |
| `vc-scouting-eval` | Fundraising | `npx skills add Dirgha-AI/dirgha-skills --skill vc-scouting-eval -a opencode` |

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
paths and secrets-pattern strings, and that the published `origin` remote is configured.
