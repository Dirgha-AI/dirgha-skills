# SaaS skills index

The SaaS skills library covers the software an enterprise agent meets in production. Each skill is one folder under `skills/saas-<tool>/SKILL.md`, follows the same Agent Skills front matter as the rest of the repository, and gives an agent the concrete CLI and API surface, the preconditions, and the safety rules for one tool.

Wave 1 covers infrastructure and platform: cloud, containers, CI/CD, infrastructure as code, identity, secrets, observability, ticketing and collaboration, data, AI providers, and the Model Context Protocol.

## Categories

| Category | Skills | What the agent gets |
|---|---|---|
| Cloud | `saas-aws`, `saas-gcp`, `saas-azure` | Caller and region confirmation, inventory and log reads, scoped changes, IAM and network safety |
| Containers and orchestration | `saas-kubernetes`, `saas-docker` | Context and namespace checks, workload reads, reviewed manifests, image and runtime safety |
| CI/CD | `saas-github-actions`, `saas-gitlab-ci` | Run and job reads, failed logs, dispatch and rerun, workflow hardening |
| Infrastructure as code | `saas-terraform` | Init, validate, plan, saved-plan apply, state reads, HCP Terraform API |
| Identity | `saas-okta`, `saas-entra-id` | Directory reads, app and role review, least-privilege writes, sign-in and audit logs |
| Secrets | `saas-hashicorp-vault` | Seal and auth status, metadata-only reads, policy and audit review, short-lived tokens |
| Observability | `saas-datadog`, `saas-splunk` | Bounded log and metric queries, monitors and saved searches, alert changes |
| Ticketing and collaboration | `saas-jira`, `saas-servicenow`, `saas-slack` | Bounded searches, record and issue reads, reviewed comments, transitions and posts |
| Data | `saas-snowflake`, `saas-postgres` | Session and role checks, metadata reads, bounded SQL, transaction and migration safety |
| AI providers | `saas-openai`, `saas-bedrock`, `saas-vertex-ai`, `saas-ollama`, `saas-vllm` | Model listing, scoped inference, local serving, prompt and output safety |
| Agent protocol | `saas-mcp` | Capability discovery, tool listing, JSON-RPC calls, server and schema review |

## Inclusion criteria

A tool enters the library when all of these hold:

- Enterprise teams run it in production and agents are expected to operate it through a CLI or API.
- It has a stable, documented CLI or HTTP API (or both) that an agent can call without a browser.
- The skill can state concrete read commands, write commands, preconditions and safety rules without inventing endpoints.
- It has a clear Dirgha hook: a gate, a receipt or a scan that applies to the action.
- The skill names no competitor products and carries no secrets, private paths or unverified figures.

Wave 1 is infrastructure and platform. Later waves add the remaining categories under the same format and the same criteria.

## Skills

| Skill | Category | Tool | What it covers | Dirgha hook |
|---|---|---|---|---|
| [`saas-aws`](../skills/saas-aws/SKILL.md) | Cloud | AWS | STS identity, EC2, S3, IAM, CloudTrail, CloudFormation, CloudWatch Logs, SigV4 API calls | Gate, receipt, scan |
| [`saas-gcp`](../skills/saas-gcp/SKILL.md) | Cloud | Google Cloud | Auth and project checks, Compute Engine, Cloud Storage, IAM, GKE, Cloud Logging, REST calls | Gate, receipt, scan |
| [`saas-azure`](../skills/saas-azure/SKILL.md) | Cloud | Microsoft Azure | Subscription and tenant checks, resource groups, VMs, AKS, storage, role assignments, activity log, ARM and Graph calls | Gate, receipt, scan |
| [`saas-kubernetes`](../skills/saas-kubernetes/SKILL.md) | Containers and orchestration | Kubernetes | Context and namespace checks, pods, events, logs, rollouts, RBAC, diff and server-side dry run, API server reads | Gate, receipt, scan |
| [`saas-docker`](../skills/saas-docker/SKILL.md) | Containers and orchestration | Docker | Daemon and context checks, containers, images, logs, compose, builds, Engine API over the Unix socket | Gate, receipt, scan |
| [`saas-github-actions`](../skills/saas-github-actions/SKILL.md) | CI/CD | GitHub Actions | Workflow runs, jobs, failed logs, dispatch, rerun, PR checks, Actions REST API | Gate, receipt, scan |
| [`saas-gitlab-ci`](../skills/saas-gitlab-ci/SKILL.md) | CI/CD | GitLab CI/CD | Pipelines, jobs, traces, lint, run, retry, GitLab REST API | Gate, receipt, scan |
| [`saas-terraform`](../skills/saas-terraform/SKILL.md) | Infrastructure as code | Terraform | Init, validate, plan, saved-plan apply, state reads, HCP Terraform API | Gate, receipt, scan |
| [`saas-okta`](../skills/saas-okta/SKILL.md) | Identity | Okta | Org and identity checks, users, groups, apps, system logs, Okta Management API | Gate, receipt, scan |
| [`saas-entra-id`](../skills/saas-entra-id/SKILL.md) | Identity | Microsoft Entra ID | Tenant and principal checks, users, groups, apps, service principals, role assignments, sign-in logs, Microsoft Graph | Gate, receipt, scan |
| [`saas-hashicorp-vault`](../skills/saas-hashicorp-vault/SKILL.md) | Secrets | HashiCorp Vault | Seal and auth status, metadata-only reads, policies, auth methods, audit devices, Vault HTTP API | Gate, receipt, scan |
| [`saas-datadog`](../skills/saas-datadog/SKILL.md) | Observability | Datadog | Log search, metric queries, events, monitors, dashboards, Pup CLI and Datadog API | Gate, receipt, scan |
| [`saas-splunk`](../skills/saas-splunk/SKILL.md) | Observability | Splunk | Bounded SPL searches, indexes, users, roles, saved searches, Splunk CLI and REST API | Gate, receipt, scan |
| [`saas-jira`](../skills/saas-jira/SKILL.md) | Ticketing and collaboration | Jira | JQL search, issue reads, create, comment, transitions, acli and Jira REST API v3 | Gate, receipt, scan |
| [`saas-servicenow`](../skills/saas-servicenow/SKILL.md) | Ticketing and collaboration | ServiceNow | Incident, change, request and CMDB queries, record reads and updates, snc CLI and Table API | Gate, receipt, scan |
| [`saas-slack`](../skills/saas-slack/SKILL.md) | Ticketing and collaboration | Slack | Channel and thread reads, user listing, reviewed posts, Slack CLI and Web API | Gate, receipt, scan |
| [`saas-snowflake`](../skills/saas-snowflake/SKILL.md) | Data | Snowflake | Session and role checks, metadata reads, bounded SQL, snow CLI and SQL REST API | Gate, receipt, scan |
| [`saas-postgres`](../skills/saas-postgres/SKILL.md) | Data | PostgreSQL | Session checks, schema and statistics reads, query plans, bounded SQL, psql and drivers | Gate, receipt, scan |
| [`saas-openai`](../skills/saas-openai/SKILL.md) | AI providers | OpenAI API | Model listing, Responses and chat requests, embeddings, files, openai CLI and REST API | Gate, receipt, scan |
| [`saas-bedrock`](../skills/saas-bedrock/SKILL.md) | AI providers | Amazon Bedrock | Foundation model and guardrail listing, converse and invoke-model, Bedrock Runtime API | Gate, receipt, scan |
| [`saas-vertex-ai`](../skills/saas-vertex-ai/SKILL.md) | AI providers | Vertex AI | Model, endpoint and custom-job listing, predict and generateContent, gcloud and REST API | Gate, receipt, scan |
| [`saas-ollama`](../skills/saas-ollama/SKILL.md) | AI providers | Ollama | Local model listing, pull, run, chat and embed, loopback HTTP API | Gate, receipt, scan |
| [`saas-vllm`](../skills/saas-vllm/SKILL.md) | AI providers | vLLM | Local serving, health and metrics, chat and completion requests, OpenAI-compatible API | Gate, receipt, scan |
| [`saas-mcp`](../skills/saas-mcp/SKILL.md) | Agent protocol | Model Context Protocol | Capability discovery, tool, resource and prompt listing, JSON-RPC over stdio and Streamable HTTP, Inspector CLI | Gate, receipt, scan |

## Install one skill

```bash
npx skills add Dirgha-AI/dirgha-skills --skill saas-aws -a <host>
```

Or copy the folder by hand:

```bash
git clone https://github.com/Dirgha-AI/dirgha-skills.git
cp -r dirgha-skills/skills/saas-aws ~/.config/<host>/skills/
```

## What every SaaS skill contains

- **When to use** - the tasks the skill covers and the tasks it leaves to a human owner.
- **Preconditions** - how credentials are supplied, how to confirm the target account or tenant, and the least-privilege role to use.
- **Commands** - the concrete CLI and API calls an agent needs for reads and reviewed writes.
- **Safety rules** - never print secrets, least privilege, read before write, confirmation for destructive calls.
- **Dirgha here** - one line on the gate, receipt or scan Dirgha applies to the action.
