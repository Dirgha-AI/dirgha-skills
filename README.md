<p align="center">
  <img src="assets/banner.svg" alt="Dirgha Skills banner: 31 open agent skills in one repository, using the SKILL.md standard with no runtime" width="100%">
</p>

<p align="center">
  <a href="https://agentskills.io/specification.md"><img src="https://img.shields.io/badge/spec-agentskills.io-1840ed.svg" alt="Agent Skills specification"></a>
  <a href="#verification"><img src="https://img.shields.io/badge/verifier-scaffold-brightgreen.svg" alt="Scaffold verifier"></a>
  <a href="#verification"><img src="https://img.shields.io/badge/verifier-scaffold-brightgreen.svg" alt="Scaffold verifier"></a>
  <a href="#skill-index"><img src="https://img.shields.io/badge/skills-31-22c55e.svg" alt="31 skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0%20%2F%20MIT-informational.svg" alt="License: Apache-2.0 / MIT"></a>
  <a href="https://dirgha.ai"><img src="https://img.shields.io/badge/web-dirgha.ai-1840ed.svg" alt="Dirgha website"></a>
</p>

<h1 align="center">Dirgha Skills</h1>

<p align="center">
  <strong>Open agent skills for secure, verifiable work.</strong><br>
  Install a skill as plain files. Your agent host loads its <code>SKILL.md</code> when the task matches.
</p>

Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills

## What are skills?

Agent Skills are folders of instructions, scripts, and resources that an agent host loads for specialized tasks. Each skill follows the [Agent Skills specification](https://agentskills.io/specification.md): one `SKILL.md` file with `name` and `description` frontmatter, followed by the procedure the agent should use.

This repository contains 31 skills, from multi-agent coordination to investor diligence and receipted fine-tuning. They are plain files that you can inspect, edit, and version. No account or hosted service is required to read or install them.

## Quickstart

```bash
npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode
```

Replace `--skill <name>` with any skill in the [index](#skill-index).

The primary path uses Node.js 22.20+ and the maintained `skills` CLI. It writes the skill into the host you name and records a lockfile and content hashes.

### Choose by job

| Your job | Start with |
|---|---|
| Ship features with agent teams | `multi-agent-coordinator`: one architect, parallel workers, exclusive files |
| Build and grow a startup | `lean-startup-method`, then the startup and strategy skills below |
| Raise with evidence | `vc-scouting-eval`: gate, dedupe, score, diligence, funnel |
| Review a risky change | `strict-diff-reviewer`: full diff, constraint checks, verified claims |
| Polish a user-facing surface | `ui-ux-polish-audit`: first run, empty states, contrast, responsive layouts |
| Prove a mobile change on a device | `android-device-testing`: headless emulator, adb UI loop, screenshots, crash gate |
| Show a product working | `product-demo-video`: one honest job, real output, captions, mp4/gif cuts |
| Find training resources for a model | `ai-training-index`: 490 link-verified training libraries, trainers, recipes, datasets and reports |

### No-Node alternative

The source-only `multi-agent` installer supports exactly two hosts, `opencode` and `claude-code`. It writes a single `SKILL.md` and keeps no lockfile. There is no public release today, and the installer source is not yet published as a standalone repository, so use the skills CLI command above.

## How it works

<p align="center">
  <img src="assets/how-it-works.svg" alt="Four-step workflow: pick a skill, install its SKILL.md, let the host load it, and have the agent follow the procedure" width="100%">
</p>

## Host discovery paths

The `multi-agent` installer writes OpenCode and Claude Code paths directly. The other rows document the manual target a host needs or the current limitation.

| Host | Skill discovery path | Supported by the `multi-agent` binary? | Next step |
| :--- | :--- | :--- | :--- |
| **OpenCode** | Global `~/.config/opencode/skills`; project `.opencode/skills`; compatibility `~/.claude/skills` and `~/.agents/skills` | Yes. Writes `~/.config/opencode/skills/multi-agent-coordinator/SKILL.md` | None |
| **Claude Code** | `~/.claude/skills/<name>/SKILL.md` (personal), `.claude/skills/` (project), managed and plugin scopes | Yes. Writes the same path the binary uses | None. Unknown frontmatter fields are ignored |
| **Codex** | `$HOME/.agents/skills` (user), `.agents/skills` from CWD to repo root, `/etc/codex/skills` (admin) | No | Use `--target ~/.agents/skills/multi-agent-coordinator`, or add a `codex` host alias. A name collision is not merged |
| **Gemini CLI** | User `~/.gemini/skills/` or `~/.agents/skills/`; workspace `.gemini/skills/` or `.agents/skills/` | No | Use `--target`. Gemini asks for consent before a skill gains file access, so installation does not equal activation |
| **Qoder CLI** | User `~/.qoder/skills/{skill-name}/SKILL.md`; project `.qoder/skills/...` | No | Use `--target ~/.qoder/skills/multi-agent-coordinator` |
| **Aider** | No skill concept. Conventions are a Markdown file loaded read-only with `aider --read CONVENTIONS.md` | Not applicable | None without an Aider change. Do not list Aider as supported |
| **Goose** | **Unconfirmed.** The recipes documentation describes YAML recipes and scheduling, but no `SKILL.md` path | Unconfirmed | Do not claim support until a Goose user confirms that a skill loads |

## Skills map

<p align="center">
  <img src="assets/skills-map.svg" alt="Dirgha Skills map: 1 orchestration skill, 9 engineering skills, 15 startup and strategy skills, and 1 fundraising skill" width="100%">
</p>

## Skill index

Every skill lives flat under `skills/<name>/`. The groups below organize the README; they do not change the filesystem layout.

### Orchestration

| Skill | What it does |
|---|---|
| `multi-agent-coordinator` | Coordinate parallel workers with one architect, exclusive file ownership, and verified milestones |

### Engineering

| Skill | What it does |
|---|---|
| `deepseek-worker-briefing` | Write bounded worker briefs with explicit scope, allowed paths, verification commands, and return contracts |
| `dirgha-integrations` | Connect apps through the governed Dirgha gateway: vaulted credentials, policy-gated execution, signed audit |
| `strict-diff-reviewer` | Review the full diff for scope drift, constraint regressions, and unsupported claims before merge |
| `ui-ux-polish-audit` | Audit first-run flow, empty states, contrast, responsive layouts, and dead controls |
| `android-device-testing` | Verify an Android app or drive a device from an agent session: headless boot, uiautomator loop, screenshot evidence, logcat crash gate |
| `product-demo-video` | Make honest product demo videos: one real job, proof early, labelled mocks, per-platform capture, captions and cuts |
| `ai-training-index` | Query the Dirgha Science AI Training Index: 490 link-verified training libraries, trainers, recipes, datasets and reports across LLM, audio, vision and VLA models |
| `sancho` | Route clinic-facing work across intake, scheduling, clinician review, consent, FHIR/ABDM, comms, billing and audit with clinical guardrails |
| `labs` | Run and extend Dirgha Labs: JobSpec, placement policy, sandbox providers, single-request evidence with citation verification, receipts |
| `finetune-qlora` | Scaffold and run a QLoRA fine-tune with Unsloth through Dirgha Train: train.yaml, audit, Kaggle notebook, epoch ablation, receipt |
| `dataset-review` | Run the three blind agent reviewers, measure pairwise Cohen's kappa, accept 2-of-3 majorities, adjudicate 1-1-1 splits, fail closed |
| `eval-gate` | Score rules, TF-IDF, zero-shot and adapter baselines on the same splits and apply the pass/fail gate |
| `model-card` | Generate the model card, dataset card, cost ledger and Ed25519 receipt from the run record |
| `distill-teacher` | Label a corpus with a teacher model and record per-row provenance and licence checks |

### Startup and strategy

| Skill | What it does |
|---|---|
| `lean-startup-method` | Test risky business hypotheses with MVPs and decide whether to pivot or persevere |
| `aeo-geo-playbook` | Improve AEO and GEO visibility and earn citations from AI answer engines |
| `growth-hacking-loop` | Run structured growth experiments across acquisition, activation, retention, and revenue |
| `traction-channel-prioritization` | Prioritize and test traction channels with the bullseye framework |
| `scaling-up-framework` | Align people, strategy, execution, and cash as the company grows past founder-led management |
| `content-strategy-framework` | Build bundled, linked content strategies that create a defensible platform advantage |
| `doing-content-right-sop` | Run a distribution-first content engine with clear pillars, calendars, and repurposing |
| `acquisition-readiness-audit` | Prepare for acquisition with buyer research, cap-table cleanup, and due-diligence materials |
| `ai-native-build-log` | Document an AI-native build, including prompts, agent orchestration, process, and results |
| `deep-work-protocol` | Design rituals and schedules for sustained, distraction-free work |
| `unicorn-pattern-analysis` | Analyze unicorn case studies for category, timing, funding, and founder-market-fit patterns |
| `business-plan-template` | Write a business plan with market analysis, positioning, financial projections, and a funding ask |
| `category-positioning-sop` | Test whether an AI product is a thin wrapper, define a category, and write the positioning narrative |
| `openaeo` | Run a free AEO or GEO audit: buyer questions, AI answers, scores, accuracy, site checks, and a ranked fix list |
| `post-eval` | Score a draft social post for strategy, proof, quality, timing, and risk before publishing |

### Fundraising

| Skill | What it does |
|---|---|
| `vc-scouting-eval` | Build and score a neutral investor target list, then diligence VCs before a term sheet |

## Install one skill

Use the same command form for any skill by changing `--skill <name>`.

| Skill | Group | Install command |
|---|---|---|
| `multi-agent-coordinator` | Orchestration | `npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode` |
| `deepseek-worker-briefing` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill deepseek-worker-briefing -a opencode` |
| `dirgha-integrations` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill dirgha-integrations -a opencode` |
| `strict-diff-reviewer` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill strict-diff-reviewer -a opencode` |
| `ui-ux-polish-audit` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill ui-ux-polish-audit -a opencode` |
| `lean-startup-method` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill lean-startup-method -a opencode` |
| `aeo-geo-playbook` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill aeo-geo-playbook -a opencode` |
| `growth-hacking-loop` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill growth-hacking-loop -a opencode` |
| `traction-channel-prioritization` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill traction-channel-prioritization -a opencode` |
| `scaling-up-framework` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill scaling-up-framework -a opencode` |
| `content-strategy-framework` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill content-strategy-framework -a opencode` |
| `doing-content-right-sop` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill doing-content-right-sop -a opencode` |
| `acquisition-readiness-audit` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill acquisition-readiness-audit -a opencode` |
| `ai-native-build-log` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill ai-native-build-log -a opencode` |
| `deep-work-protocol` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill deep-work-protocol -a opencode` |
| `unicorn-pattern-analysis` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill unicorn-pattern-analysis -a opencode` |
| `business-plan-template` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill business-plan-template -a opencode` |
| `category-positioning-sop` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill category-positioning-sop -a opencode` |
| `openaeo` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill openaeo -a opencode` |
| `post-eval` | Startup and strategy | `npx skills add Dirgha-AI/dirgha-skills --skill post-eval -a opencode` |
| `vc-scouting-eval` | Fundraising | `npx skills add Dirgha-AI/dirgha-skills --skill vc-scouting-eval -a opencode` |
| `finetune-qlora` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill finetune-qlora -a opencode` |
| `dataset-review` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill dataset-review -a opencode` |
| `eval-gate` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill eval-gate -a opencode` |
| `model-card` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill model-card -a opencode` |
| `distill-teacher` | Engineering | `npx skills add Dirgha-AI/dirgha-skills --skill distill-teacher -a opencode` |

The commands above are documented install paths. The local install proof in `scripts/install-proof/` covers placement and Dirgha discovery for `multi-agent-coordinator`; it does not prove that every host activates the skill on a live task.

## Installing Dirgha itself

Other repositories can copy the agent-install block in [`INSTALL-FOR-AGENTS.md`](INSTALL-FOR-AGENTS.md). It uses the verified commands `npm install -g @dirgha/code`, `dirgha setup --features`, `dirgha doctor`, and `dirgha --version`.

## MCP server drafts

Draft `server.json` manifests for the Official MCP Registry live under `mcp/`. They are unpublished. [`mcp/README.md`](mcp/README.md) lists the fields that must be resolved before publication.

## Verification

Run the standard-library verifier:

```bash
python3 scripts/verify-scaffold.py
```

It checks skill frontmatter, trigger-first descriptions, MCP drafts, documented install commands, graphics accessibility and palette, machine-absolute paths, secret-pattern strings, the Apache-2.0 license, and the published `origin` remote.
