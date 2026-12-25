<p align="center">
  <img src="assets/banner.svg" alt="Dirgha Skills: 80 agent skills in one repository, plain SKILL.md files, no runtime" width="100%">
</p>

<h1 align="center">Dirgha Skills</h1>

<p align="center"><strong>Agent skills you install as files, with no runtime and nothing to phone home.</strong></p>

Dirgha Skills holds reusable agent instructions for Dirgha work; it is not a product surface. Every agent action gets a rule, an owner, and a receipt; a skill is the written part of that, and Dirgha Guard is the enforced part. Dirgha is security, control and payment infrastructure for enterprise agents and robots.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills

## What it is

A skill is a folder with a `SKILL.md` file that follows the Agent Skills specification. The host reads the front matter, decides whether the task matches, and loads the body when it does. Nothing is compiled, and nothing runs on its own.

This repository holds 80 of them, written for the work around building and running Dirgha: coordinating agent workers, writing and reviewing prose, security review, fundraising, applications, and the SaaS tools an enterprise agent meets in production.

## What it does

- **Coordinates parallel agents.** One architect, several workers, exclusive file ownership and small verified milestones.
- **Writes and reviews prose.** A humanizer pass, a writing-guidelines review and a claim register that makes every number name its source.
- **Runs a security review.** A threat-model pass over a change, a prompt-injection review and a receipt check.
- **Prepares funding material.** A deck outline, an application answer set and an objection bank.
- **Covers the enterprise SaaS stack.** 49 skills across Wave 1 and Wave 2 for cloud, containers, CI/CD, infrastructure as code, identity and access, secrets and keys, observability, ticketing and collaboration, data, AI providers, payments and the Model Context Protocol.

The full list, grouped by job, is under `skills/` in this repository. The SaaS library has its own index at [`docs/saas-skills-index.md`](docs/saas-skills-index.md).

## SaaS skills library

The SaaS skills library gives an agent the concrete CLI and API surface, preconditions and safety rules for the software it meets in enterprise environments. Each skill is one folder under `skills/saas-<tool>/SKILL.md` and ends with the Dirgha hook: the gate, receipt or scan that applies to the action.

| Category | Skills |
|---|---|
| Cloud | `saas-aws`, `saas-gcp`, `saas-azure` |
| Containers and orchestration | `saas-kubernetes`, `saas-docker` |
| CI/CD | `saas-github-actions`, `saas-gitlab-ci`, `saas-jenkins`, `saas-azure-devops`, `saas-argocd` |
| Infrastructure as code | `saas-terraform` |
| Identity and access | `saas-okta`, `saas-entra-id`, `saas-auth0`, `saas-keycloak`, `saas-google-workspace`, `saas-spire` |
| Secrets and keys | `saas-hashicorp-vault`, `saas-azure-key-vault`, `saas-gcp-kms`, `saas-1password`, `saas-doppler` |
| Observability | `saas-datadog`, `saas-splunk`, `saas-prometheus`, `saas-grafana`, `saas-opentelemetry`, `saas-sentry`, `saas-pagerduty` |
| Ticketing and collaboration | `saas-jira`, `saas-servicenow`, `saas-slack`, `saas-linear`, `saas-confluence`, `saas-notion`, `saas-teams` |
| Data | `saas-snowflake`, `saas-postgres`, `saas-databricks`, `saas-bigquery`, `saas-mongodb` |
| AI providers | `saas-openai`, `saas-bedrock`, `saas-vertex-ai`, `saas-ollama`, `saas-vllm` |
| Agent protocol | `saas-mcp` |
| Payments | `saas-stripe`, `saas-adyen` |

<p align="center">
  <img src="assets/skills-map.svg" alt="Dirgha Skills map: 80 skills in six groups - orchestration, engineering, fundraising, startup and strategy, Dirgha Train, and the 49-skill SaaS library" width="100%">
</p>

Categories, inclusion criteria and the full table are in [`docs/saas-skills-index.md`](docs/saas-skills-index.md).

## Install

```bash
npx skills add Dirgha-AI/dirgha-skills --skill multi-agent-coordinator -a <host>
```

Or copy a folder by hand:

```bash
git clone https://github.com/Dirgha-AI/dirgha-skills.git
cp -r dirgha-skills/skills/multi-agent-coordinator ~/.config/<host>/skills/
```

No Node, no package manager and no build step are needed for the second path.

## How it works

```text
task arrives ──▶ host reads skill front matter ──▶ match?
                                                    │ yes
                                                    ▼
                                       body loads into context
                                                    │
                                                    ▼
                                   agent works, cites the skill
```

Discovery paths differ by host: a global skills folder under the host's config directory, and a project-level `skills/` folder. The specification is at [agentskills.io](https://agentskills.io/specification.md).

## Status and scope

- **Published, at 80 skills.** The count matches the folder listing under `skills/` and the SaaS index.
- **Some skills are opinionated about this project.** Where a skill names Dirgha paths or conventions, it is written for this repository and reads as advice elsewhere.
- **A skill is an instruction, not a boundary.** The host follows it because it was loaded, and a model can drift from an instruction. Enforcement lives in Dirgha Guard.
- **Verification is a scaffold check.** `python3 scripts/verify-scaffold.py` checks structure and front matter.

## Links

- **Skill specification:** [agentskills.io/specification.md](https://agentskills.io/specification.md)
- **SaaS skills index:** [docs/saas-skills-index.md](docs/saas-skills-index.md)
- **Dirgha:** [github.com/Dirgha-AI/dirgha](https://github.com/Dirgha-AI/dirgha) · **Website:** [dirgha.ai](https://dirgha.ai)
- **Security:** email [hello@dirgha.ai](mailto:hello@dirgha.ai) with `SECURITY` in the subject

Apache-2.0 / MIT.
