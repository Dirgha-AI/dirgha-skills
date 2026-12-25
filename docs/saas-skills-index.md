# SaaS skills index

The SaaS skills library covers the software an enterprise agent meets in production. Each skill is one folder under `skills/saas-<tool>/SKILL.md`, follows the same Agent Skills front matter as the rest of the repository, and gives an agent the concrete CLI and API surface, the preconditions, and the safety rules for one tool.

Wave 1 covers infrastructure and platform: cloud, containers, CI/CD, infrastructure as code, identity, secrets, observability, ticketing and collaboration, data, AI providers, and the Model Context Protocol. Wave 2 adds identity and access, secrets and keys, CI/CD, observability, ticketing and collaboration, data, and payments.

## Categories

| Category | Skills | What the agent gets |
|---|---|---|
| Cloud | `saas-aws`, `saas-gcp`, `saas-azure` | Caller and region confirmation, inventory and log reads, scoped changes, IAM and network safety |
| Containers and orchestration | `saas-kubernetes`, `saas-docker` | Context and namespace checks, workload reads, reviewed manifests, image and runtime safety |
| CI/CD | `saas-github-actions`, `saas-gitlab-ci`, `saas-jenkins`, `saas-azure-devops`, `saas-argocd` | Run and job reads, failed logs, dispatch, rerun, sync preview, workflow hardening |
| Infrastructure as code | `saas-terraform` | Init, validate, plan, saved-plan apply, state reads, HCP Terraform API |
| Identity and access | `saas-okta`, `saas-entra-id`, `saas-auth0`, `saas-keycloak`, `saas-google-workspace`, `saas-spire` | Directory and tenant reads, app and role review, least-privilege writes, sign-in and audit logs, workload identity |
| Secrets and keys | `saas-hashicorp-vault`, `saas-azure-key-vault`, `saas-gcp-kms`, `saas-1password`, `saas-doppler` | Seal and auth status, metadata-only reads, key and secret inventory, policy and audit review, short-lived tokens |
| Observability | `saas-datadog`, `saas-splunk`, `saas-prometheus`, `saas-grafana`, `saas-opentelemetry`, `saas-sentry`, `saas-pagerduty` | Bounded log, metric and trace queries, dashboards and rules, alert and incident changes |
| Ticketing and collaboration | `saas-jira`, `saas-servicenow`, `saas-slack`, `saas-linear`, `saas-confluence`, `saas-notion`, `saas-teams` | Bounded searches, record and issue reads, reviewed comments, pages, transitions and posts |
| Data | `saas-snowflake`, `saas-postgres`, `saas-databricks`, `saas-bigquery`, `saas-mongodb` | Session and role checks, metadata reads, bounded SQL and queries, transaction and migration safety |
| AI providers | `saas-openai`, `saas-bedrock`, `saas-vertex-ai`, `saas-ollama`, `saas-vllm` | Model listing, scoped inference, local serving, prompt and output safety |
| Agent protocol | `saas-mcp` | Capability discovery, tool listing, JSON-RPC calls, server and schema review |
| Payments | `saas-stripe`, `saas-adyen` | Account and mode checks, payment, refund and subscription reads, money-moving writes with approval and idempotency |

## Inclusion criteria

A tool enters the library when all of these hold:

- Enterprise teams run it in production and agents are expected to operate it through a CLI or API.
- It has a stable, documented CLI or HTTP API (or both) that an agent can call without a browser.
- The skill can state concrete read commands, write commands, preconditions and safety rules without inventing endpoints.
- It has a clear Dirgha hook: a gate, a receipt or a scan that applies to the action.
- The skill names no competitor products and carries no secrets, private paths or unverified figures.

Wave 1 is infrastructure and platform. Wave 2 adds the identity, secrets, CI/CD, observability, collaboration, data and payments tools an enterprise agent meets next. Later waves add the remaining categories under the same format and the same criteria.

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
| [`saas-jenkins`](../skills/saas-jenkins/SKILL.md) | CI/CD | Jenkins | Controller and user checks, jobs, builds, console logs, build trigger and stop, Jenkins CLI and REST API | Gate, receipt, scan |
| [`saas-azure-devops`](../skills/saas-azure-devops/SKILL.md) | CI/CD | Azure DevOps | Organization and project checks, pipelines, runs, repos, pull requests, work items, az devops and REST API | Gate, receipt, scan |
| [`saas-argocd`](../skills/saas-argocd/SKILL.md) | CI/CD | Argo CD | Application, sync and health reads, diff, dry-run sync, rollback, argocd CLI and API server | Gate, receipt, scan |
| [`saas-terraform`](../skills/saas-terraform/SKILL.md) | Infrastructure as code | Terraform | Init, validate, plan, saved-plan apply, state reads, HCP Terraform API | Gate, receipt, scan |
| [`saas-okta`](../skills/saas-okta/SKILL.md) | Identity and access | Okta | Org and identity checks, users, groups, apps, system logs, Okta Management API | Gate, receipt, scan |
| [`saas-entra-id`](../skills/saas-entra-id/SKILL.md) | Identity and access | Microsoft Entra ID | Tenant and principal checks, users, groups, apps, service principals, role assignments, sign-in logs, Microsoft Graph | Gate, receipt, scan |
| [`saas-auth0`](../skills/saas-auth0/SKILL.md) | Identity and access | Auth0 | Tenant and identity checks, users, applications, actions, organizations, logs, Auth0 CLI and Management API | Gate, receipt, scan |
| [`saas-keycloak`](../skills/saas-keycloak/SKILL.md) | Identity and access | Keycloak | Realm checks, users, clients, roles, groups, identity providers, events, kcadm and Admin REST API | Gate, receipt, scan |
| [`saas-google-workspace`](../skills/saas-google-workspace/SKILL.md) | Identity and access | Google Workspace | Domain and admin checks, users, groups, org units, audit logs, gwscli and Admin SDK API | Gate, receipt, scan |
| [`saas-spire`](../skills/saas-spire/SKILL.md) | Identity and access | SPIFFE/SPIRE | Server and agent health, registration entries, agents, trust bundles, SVID fetch, Workload API | Gate, receipt, scan |
| [`saas-hashicorp-vault`](../skills/saas-hashicorp-vault/SKILL.md) | Secrets and keys | HashiCorp Vault | Seal and auth status, metadata-only reads, policies, auth methods, audit devices, Vault HTTP API | Gate, receipt, scan |
| [`saas-azure-key-vault`](../skills/saas-azure-key-vault/SKILL.md) | Secrets and keys | Azure Key Vault | Vault and RBAC checks, secret, key and certificate metadata, az keyvault and Key Vault REST API | Gate, receipt, scan |
| [`saas-gcp-kms`](../skills/saas-gcp-kms/SKILL.md) | Secrets and keys | Google Cloud KMS | Key rings, keys, versions, IAM policy, encrypt and decrypt, gcloud kms and Cloud KMS REST API | Gate, receipt, scan |
| [`saas-1password`](../skills/saas-1password/SKILL.md) | Secrets and keys | 1Password | Account and vault checks, item metadata, secret references, op CLI and Connect API | Gate, receipt, scan |
| [`saas-doppler`](../skills/saas-doppler/SKILL.md) | Secrets and keys | Doppler | Project and config checks, secret names, process injection, doppler CLI and Doppler API | Gate, receipt, scan |
| [`saas-datadog`](../skills/saas-datadog/SKILL.md) | Observability | Datadog | Log search, metric queries, events, monitors, dashboards, Pup CLI and Datadog API | Gate, receipt, scan |
| [`saas-splunk`](../skills/saas-splunk/SKILL.md) | Observability | Splunk | Bounded SPL searches, indexes, users, roles, saved searches, Splunk CLI and REST API | Gate, receipt, scan |
| [`saas-prometheus`](../skills/saas-prometheus/SKILL.md) | Observability | Prometheus | Bounded PromQL queries, series, labels, targets, rules, alerts, promtool and HTTP API | Gate, receipt, scan |
| [`saas-grafana`](../skills/saas-grafana/SKILL.md) | Observability | Grafana | Dashboards, datasources, alert rules, alerts, grafana cli and Grafana HTTP API | Gate, receipt, scan |
| [`saas-opentelemetry`](../skills/saas-opentelemetry/SKILL.md) | Observability | OpenTelemetry | Collector validation, health and metrics, OTLP traces, metrics and logs, otelcol and OTLP HTTP and gRPC | Gate, receipt, scan |
| [`saas-sentry`](../skills/saas-sentry/SKILL.md) | Observability | Sentry | Issues, events, releases, sourcemaps, sentry CLI and Sentry API | Gate, receipt, scan |
| [`saas-pagerduty`](../skills/saas-pagerduty/SKILL.md) | Observability | PagerDuty | Incidents, services, schedules, on-call rotations, notes, pd CLI and PagerDuty REST API v2 | Gate, receipt, scan |
| [`saas-jira`](../skills/saas-jira/SKILL.md) | Ticketing and collaboration | Jira | JQL search, issue reads, create, comment, transitions, acli and Jira REST API v3 | Gate, receipt, scan |
| [`saas-servicenow`](../skills/saas-servicenow/SKILL.md) | Ticketing and collaboration | ServiceNow | Incident, change, request and CMDB queries, record reads and updates, snc CLI and Table API | Gate, receipt, scan |
| [`saas-slack`](../skills/saas-slack/SKILL.md) | Ticketing and collaboration | Slack | Channel and thread reads, user listing, reviewed posts, Slack CLI and Web API | Gate, receipt, scan |
| [`saas-linear`](../skills/saas-linear/SKILL.md) | Ticketing and collaboration | Linear | Viewer and team checks, issue search and reads, issue and comment writes, linear CLI and GraphQL API | Gate, receipt, scan |
| [`saas-confluence`](../skills/saas-confluence/SKILL.md) | Ticketing and collaboration | Confluence | Space and page reads, CQL search, page create and update, acli and Confluence REST API v2 | Gate, receipt, scan |
| [`saas-notion`](../skills/saas-notion/SKILL.md) | Ticketing and collaboration | Notion | Search, pages, block children, data source queries, page and comment writes, ntn CLI and Notion API | Gate, receipt, scan |
| [`saas-teams`](../skills/saas-teams/SKILL.md) | Ticketing and collaboration | Microsoft Teams | Team, channel and message reads, reviewed channel posts, m365 CLI and Microsoft Graph | Gate, receipt, scan |
| [`saas-snowflake`](../skills/saas-snowflake/SKILL.md) | Data | Snowflake | Session and role checks, metadata reads, bounded SQL, snow CLI and SQL REST API | Gate, receipt, scan |
| [`saas-postgres`](../skills/saas-postgres/SKILL.md) | Data | PostgreSQL | Session checks, schema and statistics reads, query plans, bounded SQL, psql and drivers | Gate, receipt, scan |
| [`saas-databricks`](../skills/saas-databricks/SKILL.md) | Data | Databricks | Workspace checks, clusters, jobs, runs, warehouses, bounded SQL, databricks CLI and REST API | Gate, receipt, scan |
| [`saas-bigquery`](../skills/saas-bigquery/SKILL.md) | Data | Google BigQuery | Project and dataset checks, tables, jobs, bounded SQL, bq CLI and BigQuery REST API | Gate, receipt, scan |
| [`saas-mongodb`](../skills/saas-mongodb/SKILL.md) | Data | MongoDB | Cluster and user checks, collections, documents, indexes, mongosh, atlas CLI and Atlas Administration API | Gate, receipt, scan |
| [`saas-openai`](../skills/saas-openai/SKILL.md) | AI providers | OpenAI API | Model listing, Responses and chat requests, embeddings, files, openai CLI and REST API | Gate, receipt, scan |
| [`saas-bedrock`](../skills/saas-bedrock/SKILL.md) | AI providers | Amazon Bedrock | Foundation model and guardrail listing, converse and invoke-model, Bedrock Runtime API | Gate, receipt, scan |
| [`saas-vertex-ai`](../skills/saas-vertex-ai/SKILL.md) | AI providers | Vertex AI | Model, endpoint and custom-job listing, predict and generateContent, gcloud and REST API | Gate, receipt, scan |
| [`saas-ollama`](../skills/saas-ollama/SKILL.md) | AI providers | Ollama | Local model listing, pull, run, chat and embed, loopback HTTP API | Gate, receipt, scan |
| [`saas-vllm`](../skills/saas-vllm/SKILL.md) | AI providers | vLLM | Local serving, health and metrics, chat and completion requests, OpenAI-compatible API | Gate, receipt, scan |
| [`saas-mcp`](../skills/saas-mcp/SKILL.md) | Agent protocol | Model Context Protocol | Capability discovery, tool, resource and prompt listing, JSON-RPC over stdio and Streamable HTTP, Inspector CLI | Gate, receipt, scan |
| [`saas-stripe`](../skills/saas-stripe/SKILL.md) | Payments | Stripe | Account and mode checks, customers, payment intents, charges, invoices, subscriptions, events, stripe CLI and API | Gate, receipt, scan |
| [`saas-adyen`](../skills/saas-adyen/SKILL.md) | Payments | Adyen | Merchant and environment checks, webhooks, API credentials, test payments and refunds, Management and Checkout API | Gate, receipt, scan |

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
