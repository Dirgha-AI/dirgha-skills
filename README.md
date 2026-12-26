<p align="center">
  <img src="assets/banner.svg" alt="Dirgha Skills: 239 agent skills in one repository, plain SKILL.md files, no runtime" width="100%">
</p>

<h1 align="center">Dirgha Skills</h1>

<p align="center"><strong>Agent skills you install as files, with no runtime and nothing to phone home.</strong></p>

Dirgha Skills holds reusable agent instructions for Dirgha work; it is not a product surface. Every agent action gets a rule, an owner, and a receipt; a skill is the written part of that, and Dirgha Guard is the enforced part. Dirgha is security, control and payment infrastructure for enterprise agents and robots.

Status: **published** at https://github.com/Dirgha-AI/dirgha-skills

## What it is

A skill is a folder with a `SKILL.md` file that follows the Agent Skills specification. The host reads the front matter, decides whether the task matches, and loads the body when it does. Nothing is compiled, and nothing runs on its own.

This repository holds 239 of them, written for the work around building and running Dirgha: coordinating agent workers, writing and reviewing prose, security review, fundraising, applications, the SaaS tools an enterprise agent meets in production, and the open-source chip and fab design toolchain.

## What it does

- **Coordinates parallel agents.** One architect, several workers, exclusive file ownership and small verified milestones.
- **Writes and reviews prose.** A humanizer pass, a writing-guidelines review and a claim register that makes every number name its source.
- **Runs a security review.** A threat-model pass over a change, a prompt-injection review and a receipt check.
- **Prepares funding material.** A deck outline, an application answer set and an objection bank.
- **Covers the enterprise SaaS stack.** 195 skills across Waves 1 through 7 for cloud, containers and service mesh, CI/CD, infrastructure as code, identity and access, secrets and keys, observability, ticketing and collaboration, data, databases and vector stores, AI providers and model providers, payments and fintech, the Model Context Protocol, CRM, ERP and finance, HR, support, endpoint and device management, browser and desktop automation, agent frameworks and orchestration, robotics and OT, compliance and GRC, research and science, healthcare, data pipelines, platform SaaS, and messaging.

The full list, grouped by job, is under `skills/` in this repository. The SaaS library has its own index at [`docs/saas-skills-index.md`](docs/saas-skills-index.md), and the chip and fab design category has its own index at [`docs/chip-fab-design.md`](docs/chip-fab-design.md).

## SaaS skills library

The SaaS skills library gives an agent the concrete CLI and API surface, preconditions and safety rules for the software it meets in enterprise environments. Each skill is one folder under `skills/saas-<tool>/SKILL.md` and ends with the Dirgha hook: the gate, receipt or scan that applies to the action.

| Category | Skills |
|---|---|
| Cloud, containers and infrastructure | `saas-aws`, `saas-gcp`, `saas-azure`, `saas-oracle`, `saas-cloudflare`, `saas-hetzner`, `saas-ovhcloud`, `saas-vercel`, `saas-kubernetes`, `saas-docker`, `saas-helm`, `saas-istio`, `saas-cilium`, `saas-rancher`, `saas-terraform`, `saas-pulumi`, `saas-ansible`, `saas-cloudformation`, `saas-crossplane` |
| CI/CD | `saas-github-actions`, `saas-gitlab-ci`, `saas-jenkins`, `saas-azure-devops`, `saas-argocd`, `saas-circleci`, `saas-buildkite`, `saas-bitbucket`, `saas-tekton`, `saas-renovate`, `saas-dependabot`, `saas-npm` |
| Identity, secrets and keys | `saas-okta`, `saas-entra-id`, `saas-auth0`, `saas-keycloak`, `saas-google-workspace`, `saas-spire`, `saas-hashicorp-vault`, `saas-azure-key-vault`, `saas-gcp-kms`, `saas-1password`, `saas-doppler` |
| Observability | `saas-datadog`, `saas-splunk`, `saas-prometheus`, `saas-grafana`, `saas-opentelemetry`, `saas-sentry`, `saas-pagerduty`, `saas-elastic`, `saas-new-relic`, `saas-dynatrace`, `saas-sumo-logic`, `saas-wazuh`, `saas-microsoft-sentinel`, `saas-posthog` |
| Ticketing and collaboration | `saas-jira`, `saas-servicenow`, `saas-slack`, `saas-linear`, `saas-confluence`, `saas-notion`, `saas-teams`, `saas-gmail`, `saas-microsoft-graph`, `saas-google-drive`, `saas-resend` |
| Data, data pipelines and databases | `saas-snowflake`, `saas-postgres`, `saas-databricks`, `saas-bigquery`, `saas-mongodb`, `saas-mysql`, `saas-clickhouse`, `saas-duckdb`, `saas-pgvector`, `saas-pinecone`, `saas-redshift`, `saas-fivetran`, `saas-dbt`, `saas-airflow`, `saas-dagster`, `saas-prefect`, `saas-supabase`, `saas-sqlite` |
| AI providers, agent protocol and messaging | `saas-openai`, `saas-bedrock`, `saas-vertex-ai`, `saas-ollama`, `saas-vllm`, `saas-anthropic`, `saas-google-gemini`, `saas-deepseek`, `saas-mistral`, `saas-cohere`, `saas-xai`, `saas-perplexity`, `saas-moonshot-kimi`, `saas-z-ai-glm`, `saas-groq`, `saas-cerebras`, `saas-together-ai`, `saas-fireworks-ai`, `saas-openrouter`, `saas-deepinfra`, `saas-nvidia-nim`, `saas-llama-cpp`, `saas-vast-ai`, `saas-exa`, `saas-mcp`, `saas-kafka`, `saas-redis`, `saas-rabbitmq`, `saas-nats` |
| Payments and fintech | `saas-stripe`, `saas-adyen`, `saas-paypal`, `saas-wise`, `saas-plaid`, `saas-coinbase`, `saas-razorpay`, `saas-mollie` |
| CRM, ERP and finance | `saas-salesforce`, `saas-hubspot`, `saas-zoho`, `saas-pipedrive`, `saas-netsuite`, `saas-workday`, `saas-quickbooks`, `saas-xero`, `saas-sap`, `saas-oracle-fusion`, `saas-coupa`, `saas-ariba`, `saas-ramp`, `saas-brex` |
| HR and support | `saas-bamboohr`, `saas-greenhouse`, `saas-rippling`, `saas-deel`, `saas-zendesk`, `saas-freshdesk`, `saas-intercom` |
| Endpoint and browser automation | `saas-intune`, `saas-jamf`, `saas-crowdstrike`, `saas-sentinelone`, `saas-defender`, `saas-playwright`, `saas-selenium`, `saas-puppeteer`, `saas-appium` |
| Agent frameworks and orchestration | `saas-langchain`, `saas-n8n`, `saas-temporal`, `saas-crewai`, `saas-autogen`, `saas-openai-agents-sdk`, `saas-claude-agent-sdk`, `saas-semantic-kernel`, `saas-zapier`, `saas-make` |
| Robotics and OT | `saas-ros2`, `saas-opcua`, `saas-mqtt`, `saas-isaac`, `saas-ur`, `saas-fanuc`, `saas-kuka`, `saas-abb`, `saas-siemens`, `saas-modbus` |
| Compliance and GRC | `saas-vanta`, `saas-drata`, `saas-onetrust`, `saas-secureframe`, `saas-auditboard` |
| Research, science and healthcare | `saas-wandb`, `saas-mlflow`, `saas-jupyter`, `saas-ro-crate`, `saas-zenodo`, `saas-arxiv`, `saas-orcid`, `saas-datacite`, `saas-osf`, `saas-kaggle`, `saas-huggingface`, `saas-epic`, `saas-hl7v2`, `saas-oracle-health`, `saas-meditech`, `saas-dicom`, `saas-smart-on-fhir`, `saas-redox` |

<p align="center">
  <img src="assets/skills-map.svg" alt="Dirgha Skills map: 239 skills in seven groups - orchestration, engineering, fundraising, startup and strategy, Dirgha Train, chip and fab design, and the 195-skill SaaS library" width="100%">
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

## Chip and fab design

Each chip skill records tool/source/PDK hashes and actual verification evidence. Tape-out, external layout upload, fabrication purchase and spending are hard human-approved actions for the exact candidate hash. GDSII output is not foundry signoff; SKY130 is upstream-labelled experimental and not intended for production. Analog/advanced-node coverage and current shuttle availability must be separately verified.

| Category | Skills |
|---|---|
| **Chip and fab design** | `chip-design`, `chip-yosys`, `chip-chisel`, `chip-amaranth`, `chip-verilator`, `chip-icarus-verilog`, `chip-cocotb`, `chip-sky130`, `chip-openroad`, `chip-librelane`, `chip-klayout`, `chip-magic`, `chip-xschem` |

The 13-entry index, commands and tape-out gate are in [`docs/chip-fab-design.md`](docs/chip-fab-design.md).

## Status and scope

- **Published, at 239 skills.** The count matches the folder listing under `skills/`.
- **Some skills are opinionated about this project.** Where a skill names Dirgha paths or conventions, it is written for this repository and reads as advice elsewhere.
- **A skill is an instruction, not a boundary.** The host follows it because it was loaded, and a model can drift from an instruction. Enforcement lives in Dirgha Guard.
- **Verification is a scaffold check.** `python3 scripts/verify-scaffold.py` checks structure and front matter.

## Links

- **Skill specification:** [agentskills.io/specification.md](https://agentskills.io/specification.md)
- **SaaS skills index:** [docs/saas-skills-index.md](docs/saas-skills-index.md)
- **Dirgha:** [github.com/Dirgha-AI/dirgha](https://github.com/Dirgha-AI/dirgha) · **Website:** [dirgha.ai](https://dirgha.ai)
- **Security:** email [hello@dirgha.ai](mailto:hello@dirgha.ai) with `SECURITY` in the subject

Apache-2.0 / MIT.
