# SaaS skills index

The SaaS skills library covers the software an enterprise agent meets in production. Each skill is one folder under `skills/saas-<tool>/SKILL.md`, follows the same Agent Skills front matter as the rest of the repository, and gives an agent the concrete CLI and API surface, the preconditions, and the safety rules for one tool.

Wave 1 covers infrastructure and platform: cloud, containers, CI/CD, infrastructure as code, identity, secrets, observability, ticketing and collaboration, data, AI providers, and the Model Context Protocol. Wave 2 adds identity and access, secrets and keys, CI/CD, observability, ticketing and collaboration, data, and payments. Wave 3 adds CRM, ERP and finance, endpoint and device management, browser and desktop automation, agent frameworks and orchestration, robotics and OT, compliance and GRC, research and science, healthcare, and messaging and data. Wave 4 adds cloud, observability, CI/CD, infrastructure as code, containers and service mesh, databases and vector stores, and messaging. Wave 5 adds payments and fintech, HR, support, CRM, ERP and finance, agent frameworks and orchestration, and compliance and GRC. Wave 6 adds healthcare, research and science, robotics and OT, endpoint and device management, browser and desktop automation, and data pipelines. Wave 7 adds model providers and platform SaaS.

## Categories

| Category | Skills | What the agent gets |
|---|---|---|
| Cloud | `saas-aws`, `saas-gcp`, `saas-azure`, `saas-oracle`, `saas-cloudflare`, `saas-hetzner`, `saas-ovhcloud` | Caller and region confirmation, inventory and log reads, scoped changes, IAM and network safety |
| Containers and service mesh | `saas-kubernetes`, `saas-docker`, `saas-helm`, `saas-istio`, `saas-cilium`, `saas-rancher` | Context and namespace checks, workload reads, reviewed manifests, mesh and policy review, image and runtime safety |
| CI/CD | `saas-github-actions`, `saas-gitlab-ci`, `saas-jenkins`, `saas-azure-devops`, `saas-argocd`, `saas-circleci`, `saas-buildkite`, `saas-bitbucket`, `saas-tekton` | Run and job reads, failed logs, dispatch, rerun, sync preview, workflow hardening |
| Infrastructure as code | `saas-terraform`, `saas-pulumi`, `saas-ansible`, `saas-cloudformation`, `saas-crossplane` | Init, validate, plan and preview, saved-plan apply, state reads, check mode, change sets, controller API |
| Identity and access | `saas-okta`, `saas-entra-id`, `saas-auth0`, `saas-keycloak`, `saas-google-workspace`, `saas-spire` | Directory and tenant reads, app and role review, least-privilege writes, sign-in and audit logs, workload identity |
| Secrets and keys | `saas-hashicorp-vault`, `saas-azure-key-vault`, `saas-gcp-kms`, `saas-1password`, `saas-doppler` | Seal and auth status, metadata-only reads, key and secret inventory, policy and audit review, short-lived tokens |
| Observability | `saas-datadog`, `saas-splunk`, `saas-prometheus`, `saas-grafana`, `saas-opentelemetry`, `saas-sentry`, `saas-pagerduty`, `saas-elastic`, `saas-new-relic`, `saas-dynatrace`, `saas-sumo-logic`, `saas-wazuh`, `saas-microsoft-sentinel` | Bounded log, metric and trace queries, dashboards and rules, alert and incident changes |
| Ticketing and collaboration | `saas-jira`, `saas-servicenow`, `saas-slack`, `saas-linear`, `saas-confluence`, `saas-notion`, `saas-teams` | Bounded searches, record and issue reads, reviewed comments, pages, transitions and posts |
| Data | `saas-snowflake`, `saas-postgres`, `saas-databricks`, `saas-bigquery`, `saas-mongodb` | Session and role checks, metadata reads, bounded SQL and queries, transaction and migration safety |
| Databases and vector stores | `saas-mysql`, `saas-clickhouse`, `saas-duckdb`, `saas-pgvector`, `saas-pinecone` | Session and extension checks, schema and index reads, bounded SQL and similarity queries, reviewed writes |
| AI providers | `saas-openai`, `saas-bedrock`, `saas-vertex-ai`, `saas-ollama`, `saas-vllm`, `saas-anthropic`, `saas-google-gemini`, `saas-deepseek`, `saas-mistral`, `saas-cohere`, `saas-xai`, `saas-perplexity`, `saas-moonshot-kimi`, `saas-z-ai-glm`, `saas-groq`, `saas-cerebras`, `saas-together-ai`, `saas-fireworks-ai`, `saas-openrouter`, `saas-deepinfra`, `saas-nvidia-nim`, `saas-llama-cpp`, `saas-vast-ai` | Model listing, scoped inference, local serving, GPU rental, prompt and output safety |
| Agent protocol | `saas-mcp` | Capability discovery, tool listing, JSON-RPC calls, server and schema review |
| Payments and fintech | `saas-stripe`, `saas-adyen`, `saas-paypal`, `saas-wise`, `saas-plaid`, `saas-coinbase`, `saas-razorpay`, `saas-mollie` | Account and mode checks, payment, refund and subscription reads, money-moving writes with approval and idempotency |
| CRM | `saas-salesforce`, `saas-hubspot`, `saas-zoho`, `saas-pipedrive` | Org and portal checks, SOQL and CRM searches, record reads, property and pipeline review, reviewed record writes |
| ERP and finance | `saas-netsuite`, `saas-workday`, `saas-quickbooks`, `saas-xero`, `saas-sap`, `saas-oracle-fusion`, `saas-coupa`, `saas-ariba`, `saas-ramp`, `saas-brex` | Account, tenant and realm checks, bounded SuiteQL and queries, record and report reads, reviewed financial writes |
| HR | `saas-bamboohr`, `saas-greenhouse`, `saas-rippling`, `saas-deel` | Company and tenant checks, employee, candidate, worker and contract reads, reviewed HR writes with PII protection |
| Support | `saas-zendesk`, `saas-freshdesk`, `saas-intercom` | Helpdesk and workspace checks, ticket, contact and conversation reads, reviewed replies and status changes |
| Endpoint and device management | `saas-intune`, `saas-jamf`, `saas-crowdstrike`, `saas-sentinelone`, `saas-defender` | Tenant, console and API role checks, device, agent and policy reads, compliance and threat status, reviewed remote actions |
| Browser and desktop automation | `saas-playwright`, `saas-selenium`, `saas-puppeteer`, `saas-appium` | Browser, driver and device checks, isolated profiles and sessions, test runs, screenshots and traces, reviewed page and app actions |
| Agent frameworks and orchestration | `saas-langchain`, `saas-n8n`, `saas-temporal`, `saas-crewai`, `saas-autogen`, `saas-openai-agents-sdk`, `saas-claude-agent-sdk`, `saas-semantic-kernel`, `saas-zapier`, `saas-make` | Project and namespace checks, graph and workflow reads, trace and history reads, reviewed runs and signals |
| Robotics and OT | `saas-ros2`, `saas-opcua`, `saas-mqtt`, `saas-isaac`, `saas-ur`, `saas-fanuc`, `saas-kuka`, `saas-abb`, `saas-siemens`, `saas-modbus` | Domain, endpoint and controller checks, node, topic, broker, robot and PLC reads, bounded subscriptions and simulations, reviewed writes with an e-stop owner |
| Compliance and GRC | `saas-vanta`, `saas-drata`, `saas-onetrust`, `saas-secureframe`, `saas-auditboard` | Tenant and scope checks, control, test, risk and evidence reads, reviewed evidence and owner updates |
| Research and science | `saas-wandb`, `saas-mlflow`, `saas-jupyter`, `saas-ro-crate`, `saas-zenodo`, `saas-arxiv`, `saas-orcid`, `saas-datacite`, `saas-osf`, `saas-kaggle`, `saas-huggingface` | Entity, server and repository checks, run, experiment, notebook, record and model reads, metadata validation, reviewed logging and writes |
| Healthcare | `saas-epic`, `saas-hl7v2`, `saas-oracle-health`, `saas-meditech`, `saas-dicom`, `saas-smart-on-fhir`, `saas-redox` | FHIR, interface and PACS checks, patient, message and image reads, validation, reviewed writes with PHI protection |
| Messaging | `saas-kafka`, `saas-redis`, `saas-rabbitmq`, `saas-nats` | Cluster and instance checks, topic, queue, stream and consumer reads, bounded consumes and scans, reviewed writes |
| Data pipelines | `saas-redshift`, `saas-fivetran`, `saas-dbt`, `saas-airflow`, `saas-dagster`, `saas-prefect` | Cluster, account and deployment checks, connection, model, DAG, asset and run reads, bounded queries and runs, reviewed triggers and writes |
| Platform SaaS | `saas-vercel`, `saas-supabase`, `saas-posthog`, `saas-resend`, `saas-gmail`, `saas-microsoft-graph`, `saas-google-drive`, `saas-sqlite`, `saas-exa`, `saas-renovate`, `saas-dependabot`, `saas-npm` | Account and project checks, bounded reads, reviewed deploys, sends, migrations and publishes |

## Inclusion criteria

A tool enters the library when all of these hold:

- Enterprise teams run it in production and agents are expected to operate it through a CLI or API.
- It has a stable, documented CLI or HTTP API (or both) that an agent can call without a browser.
- The skill can state concrete read commands, write commands, preconditions and safety rules without inventing endpoints.
- It has a clear Dirgha hook: a gate, a receipt or a scan that applies to the action.
- The skill names no competitor products and carries no secrets, private paths or unverified figures.

Wave 1 is infrastructure and platform. Wave 2 adds the identity, secrets, CI/CD, observability, collaboration, data and payments tools an enterprise agent meets next. Wave 3 adds CRM, ERP and finance, endpoint and device management, browser and desktop automation, agent frameworks and orchestration, robotics and OT, compliance and GRC, research and science, healthcare, and messaging and data. Wave 4 adds cloud, observability, CI/CD, infrastructure as code, containers and service mesh, databases and vector stores, and messaging. Wave 5 adds payments and fintech, HR, support, CRM, ERP and finance, agent frameworks and orchestration, and compliance and GRC. Wave 6 adds healthcare, research and science, robotics and OT, endpoint and device management, browser and desktop automation, and data pipelines. Wave 7 adds model providers and platform SaaS. Later waves add the remaining categories under the same format and the same criteria.

## Skills

| Skill | Category | Tool | What it covers | Dirgha hook |
|---|---|---|---|---|
| [`saas-aws`](../skills/saas-aws/SKILL.md) | Cloud | AWS | STS identity, EC2, S3, IAM, CloudTrail, CloudFormation, CloudWatch Logs, SigV4 API calls | Gate, receipt, scan |
| [`saas-gcp`](../skills/saas-gcp/SKILL.md) | Cloud | Google Cloud | Auth and project checks, Compute Engine, Cloud Storage, IAM, GKE, Cloud Logging, REST calls | Gate, receipt, scan |
| [`saas-azure`](../skills/saas-azure/SKILL.md) | Cloud | Microsoft Azure | Subscription and tenant checks, resource groups, VMs, AKS, storage, role assignments, activity log, ARM and Graph calls | Gate, receipt, scan |
| [`saas-oracle`](../skills/saas-oracle/SKILL.md) | Cloud | Oracle Cloud Infrastructure | Tenancy, compartment and region checks, compute, object storage, OKE, vault metadata, audit events, OCI CLI and signed API calls | Gate, receipt, scan |
| [`saas-cloudflare`](../skills/saas-cloudflare/SKILL.md) | Cloud | Cloudflare | Account and zone checks, DNS records, Workers and deployments, R2, KV, D1, Pages, audit logs, Wrangler and API v4 | Gate, receipt, scan |
| [`saas-hetzner`](../skills/saas-hetzner/SKILL.md) | Cloud | Hetzner Cloud | Context and project checks, servers, volumes, networks, firewalls, load balancers, floating IPs, hcloud and Cloud API | Gate, receipt, scan |
| [`saas-ovhcloud`](../skills/saas-ovhcloud/SKILL.md) | Cloud | OVHcloud | Endpoint and project checks, instances, regions, quotas, storage, managed Kubernetes, operations, ovhcloud CLI and API v2 | Gate, receipt, scan |
| [`saas-kubernetes`](../skills/saas-kubernetes/SKILL.md) | Containers and service mesh | Kubernetes | Context and namespace checks, pods, events, logs, rollouts, RBAC, diff and server-side dry run, API server reads | Gate, receipt, scan |
| [`saas-docker`](../skills/saas-docker/SKILL.md) | Containers and service mesh | Docker | Daemon and context checks, containers, images, logs, compose, builds, Engine API over the Unix socket | Gate, receipt, scan |
| [`saas-helm`](../skills/saas-helm/SKILL.md) | Containers and service mesh | Helm | Release, values, manifest and history reads, template, lint and server-side dry run, rollback, Kubernetes release Secrets, OCI tags | Gate, receipt, scan |
| [`saas-istio`](../skills/saas-istio/SKILL.md) | Containers and service mesh | Istio | Mesh and namespace checks, analyze, proxy-status and proxy-config, certificates metadata, mesh CRDs, Envoy admin and Istiod debug | Gate, receipt, scan |
| [`saas-cilium`](../skills/saas-cilium/SKILL.md) | Containers and service mesh | Cilium | Agent status, endpoints, services, identities, policies, bounded drop monitor, Hubble flows, Cilium CRDs, agent API | Gate, receipt, scan |
| [`saas-rancher`](../skills/saas-rancher/SKILL.md) | Containers and service mesh | Rancher | Server, cluster and project checks, clusters, projects, namespaces, nodes, workloads, kubectl proxy, v3 API | Gate, receipt, scan |
| [`saas-github-actions`](../skills/saas-github-actions/SKILL.md) | CI/CD | GitHub Actions | Workflow runs, jobs, failed logs, dispatch, rerun, PR checks, Actions REST API | Gate, receipt, scan |
| [`saas-gitlab-ci`](../skills/saas-gitlab-ci/SKILL.md) | CI/CD | GitLab CI/CD | Pipelines, jobs, traces, lint, run, retry, GitLab REST API | Gate, receipt, scan |
| [`saas-jenkins`](../skills/saas-jenkins/SKILL.md) | CI/CD | Jenkins | Controller and user checks, jobs, builds, console logs, build trigger and stop, Jenkins CLI and REST API | Gate, receipt, scan |
| [`saas-azure-devops`](../skills/saas-azure-devops/SKILL.md) | CI/CD | Azure DevOps | Organization and project checks, pipelines, runs, repos, pull requests, work items, az devops and REST API | Gate, receipt, scan |
| [`saas-argocd`](../skills/saas-argocd/SKILL.md) | CI/CD | Argo CD | Application, sync and health reads, diff, dry-run sync, rollback, argocd CLI and API server | Gate, receipt, scan |
| [`saas-circleci`](../skills/saas-circleci/SKILL.md) | CI/CD | CircleCI | Project and token checks, runs, workflows, jobs, logs and artifacts, config validate, trigger, rerun and cancel, CLI and API v3 | Gate, receipt, scan |
| [`saas-buildkite`](../skills/saas-buildkite/SKILL.md) | CI/CD | Buildkite | Organization and pipeline checks, builds, jobs, logs, annotations, agents, create, retry and cancel, bk CLI and REST API v2 | Gate, receipt, scan |
| [`saas-bitbucket`](../skills/saas-bitbucket/SKILL.md) | CI/CD | Bitbucket Cloud | Workspace and repository checks, pipelines, steps and logs, pull requests, branches, commits, trigger and stop, REST API v2.0 | Gate, receipt, scan |
| [`saas-tekton`](../skills/saas-tekton/SKILL.md) | CI/CD | Tekton | Context and namespace checks, pipelines, tasks, PipelineRuns, TaskRuns, logs, start and cancel, tkn and Kubernetes API | Gate, receipt, scan |
| [`saas-terraform`](../skills/saas-terraform/SKILL.md) | Infrastructure as code | Terraform | Init, validate, plan, saved-plan apply, state reads, HCP Terraform API | Gate, receipt, scan |
| [`saas-pulumi`](../skills/saas-pulumi/SKILL.md) | Infrastructure as code | Pulumi | Stack and backend checks, outputs, config, history, preview, update, state export, pulumi CLI and Cloud API | Gate, receipt, scan |
| [`saas-ansible`](../skills/saas-ansible/SKILL.md) | Infrastructure as code | Ansible | Inventory and limit checks, facts, syntax check, check mode with diff, galaxy and lint, Automation Controller API | Gate, receipt, scan |
| [`saas-cloudformation`](../skills/saas-cloudformation/SKILL.md) | Infrastructure as code | AWS CloudFormation | Account and region checks, stacks, resources, events, drift, validate, change sets, execute approved change set, cfn-lint and cfn-guard | Gate, receipt, scan |
| [`saas-crossplane`](../skills/saas-crossplane/SKILL.md) | Infrastructure as code | Crossplane | Context and namespace checks, providers, XRDs, compositions, composites, claims, managed resources, local render and validate, Kubernetes API | Gate, receipt, scan |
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
| [`saas-elastic`](../skills/saas-elastic/SKILL.md) | Observability | Elasticsearch and Kibana | Cluster health, nodes, indices, mappings, ILM, bounded searches, data views, saved objects, alerting rules, Elasticsearch and Kibana APIs | Gate, receipt, scan |
| [`saas-new-relic`](../skills/saas-new-relic/SKILL.md) | Observability | New Relic | Profile and account checks, entities, APM applications, workloads, bounded NRQL, NerdGraph, REST API v2, Insights query API | Gate, receipt, scan |
| [`saas-dynatrace`](../skills/saas-dynatrace/SKILL.md) | Observability | Dynatrace | Environment and token checks, entities, problems, metrics, logs, SLOs, workflows, settings, dtctl and Environment API v2 | Gate, receipt, scan |
| [`saas-sumo-logic`](../skills/saas-sumo-logic/SKILL.md) | Observability | Sumo Logic | Deployment and key checks, bounded search jobs, messages and records, monitors, dashboards, health events, Sumo Logic API | Gate, receipt, scan |
| [`saas-wazuh`](../skills/saas-wazuh/SKILL.md) | Observability | Wazuh | Manager and API user checks, agents, rules, decoders, cluster, SCA, syscollector, indexer alerts and vulnerability state | Gate, receipt, scan |
| [`saas-microsoft-sentinel`](../skills/saas-microsoft-sentinel/SKILL.md) | Observability | Microsoft Sentinel | Workspace and tenant checks, incidents, alert rules, data connectors, watchlists, bookmarks, bounded KQL, az sentinel and ARM and Log Analytics APIs | Gate, receipt, scan |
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
| [`saas-mysql`](../skills/saas-mysql/SKILL.md) | Databases and vector stores | MySQL | Instance and user checks, schema, tables, processlist, grants, replica status, bounded SQL, mysql, mysqlsh and drivers | Gate, receipt, scan |
| [`saas-clickhouse`](../skills/saas-clickhouse/SKILL.md) | Databases and vector stores | ClickHouse | Host and user checks, databases, tables, processes, query log, settings, bounded SQL, clickhouse-client and HTTP interface | Gate, receipt, scan |
| [`saas-duckdb`](../skills/saas-duckdb/SKILL.md) | Databases and vector stores | DuckDB | File and mode checks, tables, columns, sizes, extensions, plans, bounded SQL, duckdb CLI and client libraries | Gate, receipt, scan |
| [`saas-pgvector`](../skills/saas-pgvector/SKILL.md) | Databases and vector stores | pgvector | Database and extension checks, vector columns and indexes, distance operators, bounded similarity queries, psql and drivers | Gate, receipt, scan |
| [`saas-pinecone`](../skills/saas-pinecone/SKILL.md) | Databases and vector stores | Pinecone | Project, index and namespace checks, stats, namespaces, backups, bounded queries and fetches, reviewed upserts and deletes, pc CLI and REST API | Gate, receipt, scan |
| [`saas-openai`](../skills/saas-openai/SKILL.md) | AI providers | OpenAI API | Model listing, Responses and chat requests, embeddings, files, openai CLI and REST API | Gate, receipt, scan |
| [`saas-bedrock`](../skills/saas-bedrock/SKILL.md) | AI providers | Amazon Bedrock | Foundation model and guardrail listing, converse and invoke-model, Bedrock Runtime API | Gate, receipt, scan |
| [`saas-vertex-ai`](../skills/saas-vertex-ai/SKILL.md) | AI providers | Vertex AI | Model, endpoint and custom-job listing, predict and generateContent, gcloud and REST API | Gate, receipt, scan |
| [`saas-ollama`](../skills/saas-ollama/SKILL.md) | AI providers | Ollama | Local model listing, pull, run, chat and embed, loopback HTTP API | Gate, receipt, scan |
| [`saas-vllm`](../skills/saas-vllm/SKILL.md) | AI providers | vLLM | Local serving, health and metrics, chat and completion requests, OpenAI-compatible API | Gate, receipt, scan |
| [`saas-mcp`](../skills/saas-mcp/SKILL.md) | Agent protocol | Model Context Protocol | Capability discovery, tool, resource and prompt listing, JSON-RPC over stdio and Streamable HTTP, Inspector CLI | Gate, receipt, scan |
| [`saas-stripe`](../skills/saas-stripe/SKILL.md) | Payments and fintech | Stripe | Account and mode checks, customers, payment intents, charges, invoices, subscriptions, events, stripe CLI and API | Gate, receipt, scan |
| [`saas-adyen`](../skills/saas-adyen/SKILL.md) | Payments and fintech | Adyen | Merchant and environment checks, webhooks, API credentials, test payments and refunds, Management and Checkout API | Gate, receipt, scan |
| [`saas-paypal`](../skills/saas-paypal/SKILL.md) | Payments and fintech | PayPal | Environment and app scope checks, orders, captures, refunds, payouts, subscriptions, transaction search, REST API | Gate, receipt, scan |
| [`saas-wise`](../skills/saas-wise/SKILL.md) | Payments and fintech | Wise | Environment and profile checks, balances, recipients, quotes, transfers, rates, Platform API | Gate, receipt, scan |
| [`saas-plaid`](../skills/saas-plaid/SKILL.md) | Payments and fintech | Plaid | Environment and Item checks, Link, accounts, balances, transactions, identity, investments, liabilities, CLI and API | Gate, receipt, scan |
| [`saas-coinbase`](../skills/saas-coinbase/SKILL.md) | Payments and fintech | Coinbase | Environment and key checks, products, accounts, portfolios, orders, fills, preview and order placement, CLI and Advanced Trade API | Gate, receipt, scan |
| [`saas-razorpay`](../skills/saas-razorpay/SKILL.md) | Payments and fintech | Razorpay | Mode and key checks, orders, payments, refunds, customers, payment links, settlements, CLI and REST API | Gate, receipt, scan |
| [`saas-mollie`](../skills/saas-mollie/SKILL.md) | Payments and fintech | Mollie | Environment and profile checks, payments, customers, subscriptions, orders, refunds, settlements, API | Gate, receipt, scan |
| [`saas-salesforce`](../skills/saas-salesforce/SKILL.md) | CRM | Salesforce | Org and user checks, SOQL queries, records, metadata, Apex, REST and Tooling API | Gate, receipt, scan |
| [`saas-hubspot`](../skills/saas-hubspot/SKILL.md) | CRM | HubSpot | Portal and scope checks, CRM object search and reads, properties, pipelines, CRM API v3 | Gate, receipt, scan |
| [`saas-zoho`](../skills/saas-zoho/SKILL.md) | CRM | Zoho CRM | Data center and scope checks, modules, records, COQL queries, record writes, API v8 | Gate, receipt, scan |
| [`saas-pipedrive`](../skills/saas-pipedrive/SKILL.md) | CRM | Pipedrive | Company and scope checks, deals, persons, organizations, activities, pipelines, API v2 | Gate, receipt, scan |
| [`saas-netsuite`](../skills/saas-netsuite/SKILL.md) | ERP and finance | Oracle NetSuite | Account and role checks, SuiteQL queries, records, saved searches, SuiteTalk REST API | Gate, receipt, scan |
| [`saas-workday`](../skills/saas-workday/SKILL.md) | ERP and finance | Workday | Tenant and environment checks, workers, organizations, reports, REST, SOAP and RaaS | Gate, receipt, scan |
| [`saas-quickbooks`](../skills/saas-quickbooks/SKILL.md) | ERP and finance | QuickBooks Online | Realm and environment checks, queries, customers, invoices, bills, reports, Accounting API v3 | Gate, receipt, scan |
| [`saas-xero`](../skills/saas-xero/SKILL.md) | ERP and finance | Xero | Tenant and connection checks, contacts, invoices, accounts, bank transactions, reports, Accounting API | Gate, receipt, scan |
| [`saas-sap`](../skills/saas-sap/SKILL.md) | ERP and finance | SAP S/4HANA Cloud and SAP BTP | System and client checks, business partners, sales orders, purchase orders, BTP and Cloud Foundry CLI, OData APIs | Gate, receipt, scan |
| [`saas-oracle-fusion`](../skills/saas-oracle-fusion/SKILL.md) | ERP and finance | Oracle Fusion Cloud ERP | Instance and user checks, invoices, suppliers, purchase orders, payments, ledger balances, Fusion REST API | Gate, receipt, scan |
| [`saas-coupa`](../skills/saas-coupa/SKILL.md) | ERP and finance | Coupa | Instance and OAuth checks, requisitions, purchase orders, invoices, suppliers, users, Core API | Gate, receipt, scan |
| [`saas-ariba`](../skills/saas-ariba/SKILL.md) | ERP and finance | SAP Ariba | Data center and realm checks, approvals, requisitions, procurement data, OAuth and API gateway | Gate, receipt, scan |
| [`saas-ramp`](../skills/saas-ramp/SKILL.md) | ERP and finance | Ramp | Business and scope checks, transactions, cards, bills, vendors, purchase orders, approvals, CLI and Developer API | Gate, receipt, scan |
| [`saas-brex`](../skills/saas-brex/SKILL.md) | ERP and finance | Brex | Account and scope checks, users, cards, accounts, transactions, vendors, payments, REST APIs | Gate, receipt, scan |
| [`saas-bamboohr`](../skills/saas-bamboohr/SKILL.md) | HR | BambooHR | Company and API user checks, directory, employee records, reports, time off, metadata, API | Gate, receipt, scan |
| [`saas-greenhouse`](../skills/saas-greenhouse/SKILL.md) | HR | Greenhouse | Account and scope checks, jobs, candidates, applications, job posts, Harvest v3 and Job Board API | Gate, receipt, scan |
| [`saas-rippling`](../skills/saas-rippling/SKILL.md) | HR | Rippling | Company and scope checks, workers, users, departments, leave requests, Platform API v2 | Gate, receipt, scan |
| [`saas-deel`](../skills/saas-deel/SKILL.md) | HR | Deel | Organization and scope checks, people, contracts, payroll, invoices, REST API | Gate, receipt, scan |
| [`saas-zendesk`](../skills/saas-zendesk/SKILL.md) | Support | Zendesk | Subdomain and agent checks, tickets, users, organizations, comments, search, Support API v2 | Gate, receipt, scan |
| [`saas-freshdesk`](../skills/saas-freshdesk/SKILL.md) | Support | Freshdesk | Domain and agent checks, tickets, contacts, companies, conversations, search, API v2 | Gate, receipt, scan |
| [`saas-intercom`](../skills/saas-intercom/SKILL.md) | Support | Intercom | Workspace and scope checks, contacts, companies, conversations, tickets, search, REST API | Gate, receipt, scan |
| [`saas-intune`](../skills/saas-intune/SKILL.md) | Endpoint and device management | Microsoft Intune | Tenant and permission checks, managed devices, compliance and configuration policies, Microsoft Graph | Gate, receipt, scan |
| [`saas-jamf`](../skills/saas-jamf/SKILL.md) | Endpoint and device management | Jamf Pro | Instance and role checks, computers, mobile devices, policies, Jamf Pro and Classic APIs | Gate, receipt, scan |
| [`saas-playwright`](../skills/saas-playwright/SKILL.md) | Browser and desktop automation | Playwright | Browser and profile checks, test runs, screenshots, PDFs, traces, Playwright CLI and API | Gate, receipt, scan |
| [`saas-selenium`](../skills/saas-selenium/SKILL.md) | Browser and desktop automation | Selenium | Browser and driver checks, Grid status, WebDriver sessions, screenshots, W3C WebDriver API | Gate, receipt, scan |
| [`saas-langchain`](../skills/saas-langchain/SKILL.md) | Agent frameworks and orchestration | LangChain and LangGraph | Project and key checks, app scaffolding, agent runs, traces, LangSmith API | Gate, receipt, scan |
| [`saas-n8n`](../skills/saas-n8n/SKILL.md) | Agent frameworks and orchestration | n8n | Instance and key checks, workflow and execution reads, export and import, Public REST API v1 | Gate, receipt, scan |
| [`saas-temporal`](../skills/saas-temporal/SKILL.md) | Agent frameworks and orchestration | Temporal | Namespace and connection checks, workflow list, describe and history, task queues, signal and cancel, CLI and HTTP API | Gate, receipt, scan |
| [`saas-crewai`](../skills/saas-crewai/SKILL.md) | Agent frameworks and orchestration | CrewAI | Project and key checks, crew and flow scaffolding, local runs, AMP deploy and kickoff, CLI and AMP API | Gate, receipt, scan |
| [`saas-autogen`](../skills/saas-autogen/SKILL.md) | Agent frameworks and orchestration | AutoGen | Environment and key checks, AutoGen Studio, team serving, sessions and runs, CLI and local API | Gate, receipt, scan |
| [`saas-openai-agents-sdk`](../skills/saas-openai-agents-sdk/SKILL.md) | Agent frameworks and orchestration | OpenAI Agents SDK | Environment and key checks, agents, tools, guardrails, handoffs, tracing, CLI and Responses API | Gate, receipt, scan |
| [`saas-claude-agent-sdk`](../skills/saas-claude-agent-sdk/SKILL.md) | Agent frameworks and orchestration | Claude Agent SDK | SDK and key checks, headless runs, tool allowlists, hooks, sessions, CLI and Messages API | Gate, receipt, scan |
| [`saas-semantic-kernel`](../skills/saas-semantic-kernel/SKILL.md) | Agent frameworks and orchestration | Microsoft Semantic Kernel | Runtime and provider checks, agents, plugins, filters, Python and .NET SDK, model API | Gate, receipt, scan |
| [`saas-zapier`](../skills/saas-zapier/SKILL.md) | Agent frameworks and orchestration | Zapier | Account and OAuth checks, Zaps, workflows, integration build and push, Platform CLI and public API | Gate, receipt, scan |
| [`saas-make`](../skills/saas-make/SKILL.md) | Agent frameworks and orchestration | Make | Zone and scope checks, scenarios, executions, connections, keys, runs, API v2 | Gate, receipt, scan |
| [`saas-ros2`](../skills/saas-ros2/SKILL.md) | Robotics and OT | ROS 2 | Domain and namespace checks, nodes, topics, services, actions, parameters, bags, ros2 CLI and rclpy | Gate, receipt, scan |
| [`saas-opcua`](../skills/saas-opcua/SKILL.md) | Robotics and OT | OPC UA | Endpoint and security checks, address space browse, node reads, subscriptions, asyncua and uaclient | Gate, receipt, scan |
| [`saas-mqtt`](../skills/saas-mqtt/SKILL.md) | Robotics and OT | MQTT | Broker and TLS checks, bounded subscriptions, retained topics, reviewed publishes, mosquitto clients and paho-mqtt | Gate, receipt, scan |
| [`saas-vanta`](../skills/saas-vanta/SKILL.md) | Compliance and GRC | Vanta | Tenant and scope checks, frameworks, controls, tests, evidence, people, vendors, Manage Vanta API | Gate, receipt, scan |
| [`saas-drata`](../skills/saas-drata/SKILL.md) | Compliance and GRC | Drata | Workspace and key checks, controls, personnel, vendors, assets, evidence, Drata Public API | Gate, receipt, scan |
| [`saas-onetrust`](../skills/saas-onetrust/SKILL.md) | Compliance and GRC | OneTrust | Tenant and OAuth checks, assessments, risks, collection points, data subjects, OneTrust REST APIs | Gate, receipt, scan |
| [`saas-secureframe`](../skills/saas-secureframe/SKILL.md) | Compliance and GRC | Secureframe | Region and key checks, controls, tests, evidence, users, vendors, REST API | Gate, receipt, scan |
| [`saas-auditboard`](../skills/saas-auditboard/SKILL.md) | Compliance and GRC | AuditBoard | Subdomain and scope checks, users, teams, entities, auditable entities, audit data, API | Gate, receipt, scan |
| [`saas-wandb`](../skills/saas-wandb/SKILL.md) | Research and science | Weights & Biases | Entity and project checks, runs, sweeps, artifacts, logging, wandb CLI and Public API | Gate, receipt, scan |
| [`saas-mlflow`](../skills/saas-mlflow/SKILL.md) | Research and science | MLflow | Tracking server and experiment checks, runs, metrics, artifacts, model versions, MLflow CLI and REST API | Gate, receipt, scan |
| [`saas-jupyter`](../skills/saas-jupyter/SKILL.md) | Research and science | Jupyter | Server and token checks, contents, kernels, sessions, notebook execution and conversion, Jupyter Server API | Gate, receipt, scan |
| [`saas-ro-crate`](../skills/saas-ro-crate/SKILL.md) | Research and science | RO-Crate | Crate root and profile checks, metadata reads, file and entity adds, validation, rocrate CLI and rocrate-validator | Gate, receipt, scan |
| [`saas-epic`](../skills/saas-epic/SKILL.md) | Healthcare | Epic | FHIR base URL and app checks, patient, observation, condition, medication and encounter reads, Epic on FHIR R4 | Gate, receipt, scan |
| [`saas-hl7v2`](../skills/saas-hl7v2/SKILL.md) | Healthcare | HL7 v2 | Interface and MLLP checks, message parsing and validation, segment reads, reviewed sends, hl7apy | Gate, receipt, scan |
| [`saas-kafka`](../skills/saas-kafka/SKILL.md) | Messaging | Apache Kafka | Cluster and topic checks, topics, partitions, consumer groups, bounded consumes, Kafka CLI, kcat and REST Proxy | Gate, receipt, scan |
| [`saas-redis`](../skills/saas-redis/SKILL.md) | Messaging | Redis | Instance and ACL checks, server info, bounded scans, key reads, memory and slowlog, redis-cli and Redis Cloud API | Gate, receipt, scan |
| [`saas-rabbitmq`](../skills/saas-rabbitmq/SKILL.md) | Messaging | RabbitMQ | Node and vhost checks, queues, exchanges, bindings, consumers, connections, policies, bounded get and reviewed publish, rabbitmqctl and HTTP API | Gate, receipt, scan |
| [`saas-nats`](../skills/saas-nats/SKILL.md) | Messaging | NATS | Context and server checks, streams, consumers, KV buckets, bounded reads, reviewed publish and request, nats CLI, monitoring endpoints and JetStream API | Gate, receipt, scan |
| [`saas-oracle-health`](../skills/saas-oracle-health/SKILL.md) | Healthcare | Oracle Health (Cerner) | Tenant and FHIR base checks, patient, encounter, observation, condition, medication and document reads, SMART on FHIR, Millennium Platform FHIR R4 APIs | Gate, receipt, scan |
| [`saas-meditech`](../skills/saas-meditech/SKILL.md) | Healthcare | MEDITECH Expanse | Hospital host and US Core checks, patient, encounter, observation, condition and document reads, SMART on FHIR, MEDITECH FHIR R4 APIs | Gate, receipt, scan |
| [`saas-dicom`](../skills/saas-dicom/SKILL.md) | Healthcare | DICOM | AE and PACS checks, C-ECHO, C-FIND, C-MOVE and C-STORE, tag reads without PHI, DICOMweb QIDO-RS, WADO-RS and STOW-RS, Orthanc REST API | Gate, receipt, scan |
| [`saas-smart-on-fhir`](../skills/saas-smart-on-fhir/SKILL.md) | Healthcare | SMART on FHIR | FHIR server and launch checks, SMART configuration, authorization code with PKCE, backend services JWT, scoped FHIR resource reads, token introspection | Gate, receipt, scan |
| [`saas-redox`](../skills/saas-redox/SKILL.md) | Healthcare | Redox | Source and destination checks, OAuth API key token exchange, Data Model API send and query, PatientAdmin and ClinicalSummary payloads | Gate, receipt, scan |
| [`saas-zenodo`](../skills/saas-zenodo/SKILL.md) | Research and science | Zenodo | Token and sandbox checks, record search and metadata reads, depositions, bucket uploads, reviewed publish, zenodo_get and REST API | Gate, receipt, scan |
| [`saas-arxiv`](../skills/saas-arxiv/SKILL.md) | Research and science | arXiv | Query and rate-limit checks, Atom API search, metadata and abstract reads, PDF and source downloads, OAI-PMH, arxiv Python package | Gate, receipt, scan |
| [`saas-orcid`](../skills/saas-orcid/SKILL.md) | Research and science | ORCID | iD and environment checks, public record, works, employments and search reads, OAuth token exchange, reviewed member record writes, Public and Member API v3.0 | Gate, receipt, scan |
| [`saas-datacite`](../skills/saas-datacite/SKILL.md) | Research and science | DataCite | Repository and environment checks, DOI search and metadata reads, draft and findable DOI creation, publish event, activities, REST and GraphQL API | Gate, receipt, scan |
| [`saas-osf`](../skills/saas-osf/SKILL.md) | Research and science | OSF | Token and node checks, project, file, contributor and registration reads, osfclient CLI, WaterButler uploads, reviewed node creation, API v2 | Gate, receipt, scan |
| [`saas-kaggle`](../skills/saas-kaggle/SKILL.md) | Research and science | Kaggle | Credential checks, competitions, datasets, kernels and leaderboard reads, data downloads, reviewed submissions and kernel pushes, CLI and API v1 | Gate, receipt, scan |
| [`saas-huggingface`](../skills/saas-huggingface/SKILL.md) | Research and science | Hugging Face Hub | Token and repo checks, model, dataset and space reads, bounded downloads, reviewed uploads and repo creation, hf CLI, Hub API and huggingface_hub | Gate, receipt, scan |
| [`saas-isaac`](../skills/saas-isaac/SKILL.md) | Robotics and OT | NVIDIA Isaac Sim and Isaac Lab | GPU and version checks, headless simulation, bounded training, ROS 2 bridge reads, SimulationApp, isaaclab.sh and ROS 2 CLI | Gate, receipt, scan |
| [`saas-ur`](../skills/saas-ur/SKILL.md) | Robotics and OT | Universal Robots | Robot and safety checks, Dashboard Server reads, RTDE state, URScript queries, reviewed program run, ur_rtde, urx and ROS 2 driver | Gate, receipt, scan |
| [`saas-fanuc`](../skills/saas-fanuc/SKILL.md) | Robotics and OT | FANUC | Controller and interface checks, CGTP web server, Robot Interface .NET reads, alarms, registers and I/O, reviewed program run, fieldbus options | Gate, receipt, scan |
| [`saas-kuka`](../skills/saas-kuka/SKILL.md) | Robotics and OT | KUKA | Controller and package checks, Ethernet KRL XML, RSI UDP, FRI reads, reviewed program run, Sunrise SDK and kuka_eki | Gate, receipt, scan |
| [`saas-abb`](../skills/saas-abb/SKILL.md) | Robotics and OT | ABB | Controller and RWS checks, system, panel, RAPID, I/O and motion reads, reviewed execution start and stop, signal writes, Robot Web Services | Gate, receipt, scan |
| [`saas-siemens`](../skills/saas-siemens/SKILL.md) | Robotics and OT | Siemens TIA Portal and S7 | CPU and interface checks, snap7 CPU info, data block and area reads, reviewed writes, TIA Portal Openness project reads, S7 protocol | Gate, receipt, scan |
| [`saas-modbus`](../skills/saas-modbus/SKILL.md) | Robotics and OT | Modbus | Unit and register-map checks, mbpoll reads, pymodbus TCP, RTU and TLS reads, reviewed coil and register writes | Gate, receipt, scan |
| [`saas-crowdstrike`](../skills/saas-crowdstrike/SKILL.md) | Endpoint and device management | CrowdStrike Falcon | Client and cloud checks, OAuth2 token, host, detection and incident reads, reviewed containment, RTR sessions, falconctl and FalconPy | Gate, receipt, scan |
| [`saas-sentinelone`](../skills/saas-sentinelone/SKILL.md) | Endpoint and device management | SentinelOne | Console and token checks, agent, threat and activity reads, reviewed network disconnect and reconnect, sentinelctl and Management API v2.1 | Gate, receipt, scan |
| [`saas-defender`](../skills/saas-defender/SKILL.md) | Endpoint and device management | Microsoft Defender for Endpoint | Tenant and permission checks, machine, alert and incident reads, advanced hunting, reviewed isolation, mdatp, MpCmdRun and Defender API | Gate, receipt, scan |
| [`saas-puppeteer`](../skills/saas-puppeteer/SKILL.md) | Browser and desktop automation | Puppeteer | Browser and profile checks, isolated context, navigation, screenshots and PDFs, CDP sessions, Puppeteer CLI and Node.js library | Gate, receipt, scan |
| [`saas-appium`](../skills/saas-appium/SKILL.md) | Browser and desktop automation | Appium | Server, driver and device checks, W3C capabilities, element tree and screenshot reads, reviewed gestures, Appium CLI and WebDriver API | Gate, receipt, scan |
| [`saas-redshift`](../skills/saas-redshift/SKILL.md) | Data pipelines | Amazon Redshift | Cluster and workgroup checks, metadata reads, bounded SQL, Redshift Data API, psql, reviewed writes, AWS CLI | Gate, receipt, scan |
| [`saas-fivetran`](../skills/saas-fivetran/SKILL.md) | Data pipelines | Fivetran | Account and group checks, connection, schema and sync status reads, reviewed sync and pause, Connector SDK CLI and REST API v1 | Gate, receipt, scan |
| [`saas-dbt`](../skills/saas-dbt/SKILL.md) | Data pipelines | dbt | Project, target and profile checks, parse, compile, ls, show, run, test and build, dbt Cloud jobs and runs, CLI and API v2 | Gate, receipt, scan |
| [`saas-airflow`](../skills/saas-airflow/SKILL.md) | Data pipelines | Apache Airflow | Deployment and DAG checks, DAG, run and task reads, reviewed trigger, clear and pause, Airflow CLI and REST API v1 | Gate, receipt, scan |
| [`saas-dagster`](../skills/saas-dagster/SKILL.md) | Data pipelines | Dagster | Deployment and code-location checks, asset, job and run reads, reviewed materialization and launch, Dagster CLI and GraphQL API | Gate, receipt, scan |
| [`saas-prefect`](../skills/saas-prefect/SKILL.md) | Data pipelines | Prefect | Profile and workspace checks, deployment, work-pool and flow-run reads, reviewed trigger and cancel, Prefect CLI and REST API | Gate, receipt, scan |
| [`saas-anthropic`](../skills/saas-anthropic/SKILL.md) | AI providers | Anthropic Claude | Key and model checks, token counting, Messages requests, batches, ant CLI and REST API | Gate, receipt, scan |
| [`saas-google-gemini`](../skills/saas-google-gemini/SKILL.md) | AI providers | Google Gemini | Key and model checks, generateContent, streaming, token counting, embeddings, REST API | Gate, receipt, scan |
| [`saas-deepseek`](../skills/saas-deepseek/SKILL.md) | AI providers | DeepSeek | Key and model checks, chat completions, Responses, Anthropic-compatible endpoint, REST API | Gate, receipt, scan |
| [`saas-mistral`](../skills/saas-mistral/SKILL.md) | AI providers | Mistral AI | Workspace and model checks, chat, embeddings, OCR, mistral CLI and REST API | Gate, receipt, scan |
| [`saas-cohere`](../skills/saas-cohere/SKILL.md) | AI providers | Cohere | Key and model checks, v2 chat, embeddings, rerank, REST API | Gate, receipt, scan |
| [`saas-xai`](../skills/saas-xai/SKILL.md) | AI providers | xAI | Key and model checks, chat completions, Responses, API-key inspection, REST API | Gate, receipt, scan |
| [`saas-perplexity`](../skills/saas-perplexity/SKILL.md) | AI providers | Perplexity | Key checks, Search API, Agent API, Context API, pplx CLI and REST API | Gate, receipt, scan |
| [`saas-moonshot-kimi`](../skills/saas-moonshot-kimi/SKILL.md) | AI providers | Moonshot AI Kimi | Key and model checks, chat completions, Responses, OpenAI-compatible REST API | Gate, receipt, scan |
| [`saas-z-ai-glm`](../skills/saas-z-ai-glm/SKILL.md) | AI providers | Z.AI GLM | Key and model checks, chat completions, OpenAI- and Anthropic-compatible endpoints | Gate, receipt, scan |
| [`saas-groq`](../skills/saas-groq/SKILL.md) | AI providers | Groq | Key and model checks, chat completions, Responses, audio transcription, REST API | Gate, receipt, scan |
| [`saas-cerebras`](../skills/saas-cerebras/SKILL.md) | AI providers | Cerebras Inference | Key and model checks, chat completions, text completions, REST API | Gate, receipt, scan |
| [`saas-together-ai`](../skills/saas-together-ai/SKILL.md) | AI providers | Together AI | Key and model checks, chat completions, embeddings, image generation, REST API | Gate, receipt, scan |
| [`saas-fireworks-ai`](../skills/saas-fireworks-ai/SKILL.md) | AI providers | Fireworks AI | Account and model checks, firectl deployments, chat completions, embeddings, REST API | Gate, receipt, scan |
| [`saas-openrouter`](../skills/saas-openrouter/SKILL.md) | AI providers | OpenRouter | Key spend and credit checks, model listing, chat completions, Responses, REST API | Gate, receipt, scan |
| [`saas-deepinfra`](../skills/saas-deepinfra/SKILL.md) | AI providers | DeepInfra | Key and model checks, chat completions, embeddings, image generation, REST API | Gate, receipt, scan |
| [`saas-nvidia-nim`](../skills/saas-nvidia-nim/SKILL.md) | AI providers | NVIDIA NIM | Hosted model checks, chat completions, self-hosted NIM containers, ngc CLI and REST API | Gate, receipt, scan |
| [`saas-llama-cpp`](../skills/saas-llama-cpp/SKILL.md) | AI providers | llama.cpp | Build and device checks, llama-cli, llama-server, llama-bench, local OpenAI-compatible API | Gate, receipt, scan |
| [`saas-vast-ai`](../skills/saas-vast-ai/SKILL.md) | AI providers | Vast.ai | Key and instance checks, GPU offer search, instance create and destroy, vastai CLI and REST API | Gate, receipt, scan |
| [`saas-vercel`](../skills/saas-vercel/SKILL.md) | Platform SaaS | Vercel | User, team and project checks, deployments, logs, environment variables, vercel CLI and REST API | Gate, receipt, scan |
| [`saas-supabase`](../skills/saas-supabase/SKILL.md) | Platform SaaS | Supabase | Project and migration checks, db diff and push, functions, types, supabase CLI and Management API | Gate, receipt, scan |
| [`saas-posthog`](../skills/saas-posthog/SKILL.md) | Platform SaaS | PostHog | Project and host checks, HogQL queries, feature flags, capture, hog CLI and REST API | Gate, receipt, scan |
| [`saas-resend`](../skills/saas-resend/SKILL.md) | Platform SaaS | Resend | Domain and email checks, reviewed sends with idempotency, resend CLI and REST API | Gate, receipt, scan |
| [`saas-gmail`](../skills/saas-gmail/SKILL.md) | Platform SaaS | Gmail | Account and scope checks, thread search, message reads, drafts and sends, gwscli and Gmail API | Gate, receipt, scan |
| [`saas-microsoft-graph`](../skills/saas-microsoft-graph/SKILL.md) | Platform SaaS | Microsoft Graph | Tenant and scope checks, users, groups, mail, drives, mgc, az rest and Graph API | Gate, receipt, scan |
| [`saas-google-drive`](../skills/saas-google-drive/SKILL.md) | Platform SaaS | Google Drive | Account and scope checks, file search, metadata, permissions, uploads, gwscli and Drive API | Gate, receipt, scan |
| [`saas-sqlite`](../skills/saas-sqlite/SKILL.md) | Platform SaaS | SQLite | Integrity and schema checks, read-only queries, backups, reviewed transactions, sqlite3 CLI and Python | Gate, receipt, scan |
| [`saas-exa`](../skills/saas-exa/SKILL.md) | Platform SaaS | Exa | Key checks, semantic search, contents and highlights, cited answers, REST API and MCP server | Gate, receipt, scan |
| [`saas-renovate`](../skills/saas-renovate/SKILL.md) | Platform SaaS | Renovate | Config validation, dry-run, Renovate pull request reads, renovate CLI and GitHub API | Gate, receipt, scan |
| [`saas-dependabot`](../skills/saas-dependabot/SKILL.md) | Platform SaaS | Dependabot | Config and alert reads, local update jobs, dependabot CLI and GitHub API | Gate, receipt, scan |
| [`saas-npm`](../skills/saas-npm/SKILL.md) | Platform SaaS | npm | User and registry checks, metadata and advisories, npm ci, audit, pack and publish, npm CLI and registry API | Gate, receipt, scan |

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
