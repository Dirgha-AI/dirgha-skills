<p align="center">
  <img src="assets/banner.svg" alt="Dirgha Skills banner: open agent skills in one repository, using the SKILL.md standard with no runtime" width="100%">
</p>

# Dirgha Skills

Open agent skills for secure, verifiable work, installable as plain `SKILL.md` files.

## What is Dirgha Skills?

Agent skills are folders of instructions, scripts, and resources that an agent host loads for specialized tasks. This repository publishes skills as plain files you can inspect, edit, and version, each following the Agent Skills specification with one `SKILL.md` file that a host loads when the current task matches the skill description.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills

## Who is it for?

- Agent users who want proven procedures for coordination, engineering, startup, and fundraising tasks.
- Teams that prefer inspectable plain files over a hosted skill service or account.
- Maintainers who want skills they can edit, version, and review like any other source.
- Hosts and tools implementing the open Agent Skills specification.

## How it works

1. Pick a skill from the index below by the job you are doing now.
2. Install its files into your agent host with the command pattern in the next section.
3. Your host discovers the skill folder and loads `SKILL.md` when a task matches its description.
4. The agent follows the procedure in that file for the matched task.

<p align="center">
  <img src="assets/how-it-works.svg" alt="Four-step workflow: pick a skill, install its SKILL.md, let the host load it, and have the agent follow the procedure" width="100%">
</p>

<p align="center">
  <img src="assets/skills-map.svg" alt="Dirgha Skills map: orchestration, engineering, startup and strategy, and fundraising skills in one repository" width="100%">
</p>

The `multi-agent` installer writes OpenCode and Claude Code paths directly. The other rows document the manual target a host needs or the current limitation.

| Host | Skill discovery path | Supported by the `multi-agent` binary? | Next step |
| :--- | :--- | :--- | :--- |
| **OpenCode** | Global `~/.config/opencode/skills`; project `.opencode/skills`; compatibility `~/.claude/skills` and `~/.agents/skills` | Yes. Writes `~/.config/opencode/skills/multi-agent-coordinator/SKILL.md` | None |
| **Claude Code** | `~/.claude/skills/<name>/SKILL.md` (personal), `.claude/skills/` (project), managed and plugin scopes | Yes. Writes the same path the binary uses | None. Unknown frontmatter fields are ignored |
| **Codex** | `$HOME/.agents/skills` (user), `.agents/skills` from CWD to repo root, `/etc/codex/skills` (admin) | No | Use `--target ~/.agents/skills/multi-agent-coordinator`, or add a `codex` host alias. A name collision is not merged |
| **Gemini CLI** | User `~/.gemini/skills/` or `~/.agents/skills/`; workspace `.gemini/skills/` or `.agents/skills/` | No | Use `--target`. Gemini asks for consent before a skill gains file access, so installation does not equal activation |
| **Qoder CLI** | User `~/.qoder/skills/{skill-name}/SKILL.md`; project `.qoder/skills/{skill-name}` | No | Use `--target ~/.qoder/skills/multi-agent-coordinator` |
| **Aider** | No skill concept. Conventions are a Markdown file loaded read-only with `aider --read CONVENTIONS.md` | Not applicable | None without an Aider change. Do not list Aider as supported |
| **Goose** | **Unconfirmed.** The recipes documentation describes YAML recipes and scheduling, but no `SKILL.md` path | Unconfirmed | Do not claim support until a Goose user confirms that a skill loads |

## Quickstart

The primary path uses Node.js 22.20+ and the maintained `skills` CLI. It writes the skill into the host you name and records a lockfile and content hashes.

```bash
npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a opencode
```

Replace `--skill <name>` with any skill in the index below, and `-a opencode` with your host. Every skill lives flat under `skills/<name>/` in this repository, so you can also copy a skill folder by hand if your host does not offer an installer.

### No-Node alternative

The source-only `multi-agent` installer supports exactly two hosts, `opencode` and `claude-code`. It writes a single `SKILL.md` and keeps no lockfile. There is no public release today, and the installer source is not yet published as a standalone repository, so use the skills CLI command above.

| Skill | Group | What it does |
|---|---|---|
| `multi-agent-coordinator` | Orchestration | Coordinate parallel workers with one architect, exclusive file ownership, and verified milestones |
| `deepseek-worker-briefing` | Engineering | Write bounded worker briefs with explicit scope, allowed paths, verification commands, and return contracts |
| `strict-diff-reviewer` | Engineering | Review the full diff for scope drift, constraint regressions, and unsupported claims before merge |
| `ui-ux-polish-audit` | Engineering | Audit first-run flow, empty states, contrast, responsive layouts, and dead controls |
| `lean-startup-method` | Startup and strategy | Test risky business hypotheses with MVPs and decide whether to pivot or persevere |
| `aeo-geo-playbook` | Startup and strategy | Improve AEO and GEO visibility and earn citations from AI answer engines |
| `growth-hacking-loop` | Startup and strategy | Run structured growth experiments across acquisition, activation, retention, and revenue |
| `traction-channel-prioritization` | Startup and strategy | Prioritize and test traction channels with the bullseye framework |
| `scaling-up-framework` | Startup and strategy | Align people, strategy, execution, and cash as the company grows past founder-led management |
| `content-strategy-framework` | Startup and strategy | Build bundled, linked content strategies that create a defensible platform advantage |
| `doing-content-right-sop` | Startup and strategy | Run a distribution-first content engine with clear pillars, calendars, and repurposing |
| `acquisition-readiness-audit` | Startup and strategy | Prepare for acquisition with buyer research, cap-table cleanup, and due-diligence materials |
| `ai-native-build-log` | Startup and strategy | Document an AI-native build, including prompts, agent orchestration, process, and results |
| `deep-work-protocol` | Startup and strategy | Design rituals and schedules for sustained, distraction-free work |
| `unicorn-pattern-analysis` | Startup and strategy | Analyze unicorn case studies for category, timing, funding, and founder-market-fit patterns |
| `business-plan-template` | Startup and strategy | Write a business plan with market analysis, positioning, financial projections, and a funding ask |
| `category-positioning-sop` | Startup and strategy | Test whether an AI product is a thin wrapper, define a category, and write the positioning narrative |
| `openaeo` | Startup and strategy | Run a free AEO or GEO audit: buyer questions, AI answers, scores, accuracy, site checks, and a ranked fix list |
| `post-eval` | Startup and strategy | Score a draft social post for strategy, proof, quality, timing, and risk before publishing |
| `vc-scouting-eval` | Fundraising | Build and score a neutral investor target list, then diligence VCs before a term sheet |

## Trust and limits

- Installation is not activation. Whether a host loads a skill on a live task depends on that host, so confirm discovery in your own environment.
- The local install proof in `scripts/install-proof/` covers placement and Dirgha discovery for `multi-agent-coordinator` only; it does not prove that every host activates every skill.
- Goose support is unconfirmed and Aider has no skill concept; neither is listed as supported until a user confirms a skill loads.
- Draft MCP server manifests under `mcp/` are unpublished. See [mcp/README.md](mcp/README.md) for the fields that must be resolved before publication.
- Verify the scaffold after editing with `python3 scripts/verify-scaffold.py`, which checks frontmatter, documented install commands, graphics accessibility, and license.
- To install Dirgha itself alongside these skills, follow [INSTALL-FOR-AGENTS.md](INSTALL-FOR-AGENTS.md), which uses `npm install -g @dirgha/code` and then `dirgha doctor` to verify the installation.

## How it fits the Dirgha suite

Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots. Dirgha Skills is the open distribution segment of that spine: plain, inspectable procedures that agents can load into the Dirgha runtime and other hosts, alongside [Dirgha](https://github.com/Dirgha-AI/dirgha) for execution, [Lokahi](https://github.com/Dirgha-AI/lokahi) for policy, [Arniko](https://github.com/Dirgha-AI/arniko) for scanning, and [Abundance](https://github.com/Dirgha-AI/abundance) for agent payments.

## Frequently asked questions

### What is an agent skill?

A folder containing a `SKILL.md` instruction file, plus optional scripts and resources, that a host loads when a task matches the skill description. The format follows the [Agent Skills specification](https://agentskills.io/specification.md).

### How do I install a skill?

Use the `npx skills add Dirgha-AI/dirgha-skills --skill <name> -a <host>` pattern from the Quickstart, or copy the skill folder from `skills/<name>/` into your host's discovery path by hand.

### Does installing a skill guarantee my agent will use it?

No. The host decides when to load a skill, and some hosts ask for consent before a skill gains file access. Installation places the files; activation is the host's behavior.

### Can I edit a skill after installing it?

Yes. Skills are plain files. Edit the installed copy, or edit the source in this repository and reinstall, and version the result with your project.

### How are skills verified before publication?

Each skill's frontmatter, the documented install commands, the graphics, and the MCP drafts are checked by `python3 scripts/verify-scaffold.py` in this repository.

## Canonical links

- [Agent install guide](INSTALL-FOR-AGENTS.md)
- [MCP server drafts](mcp/README.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Security](SECURITY.md)
- [Support](SUPPORT.md)
- [License](LICENSE)
- [Releases](https://github.com/Dirgha-AI/dirgha-skills/releases)

Report vulnerabilities privately to [hello@dirgha.ai](mailto:hello@dirgha.ai) with `SECURITY` in the subject. See [SECURITY.md](SECURITY.md).

---

<div align="center">

[Website](https://dirgha.ai) · [GitHub](https://github.com/Dirgha-AI) · [X](https://x.com/salik) · [Sponsor](https://github.com/sponsors/Dirgha-AI) · [Contact](mailto:hello@dirgha.ai)

<sub>Dirgha builds open runtime, security, and payment infrastructure for enterprise agents and robots.</sub>

</div>
