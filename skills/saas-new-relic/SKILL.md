---
name: saas-new-relic
description: Use when an agent needs to inspect or operate New Relic - confirm the account and region, read entities, applications, alerts or NRQL results, run the newrelic CLI or NerdGraph calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# New Relic

New Relic exposes entities, APM applications, alerts, dashboards and telemetry through the `newrelic` CLI, the NerdGraph GraphQL API and the REST API. An agent confirms the account, region and profile before reading or changing anything.

## When to use

- Confirm the account, region (US, EU or JP) and profile before any call.
- Read entities, APM applications, alert policies, workloads and dashboards.
- Run a bounded NRQL query or a read-only NerdGraph query.
- Tag an entity or update a reviewed alert policy after approval.
- Not for: deleting accounts or users, changing billing, or rotating license keys without a human owner.

## Preconditions

- Credentials come from a `newrelic` CLI profile (`newrelic profile add`) or `NEW_RELIC_API_KEY` / `NEW_RELIC_USER_KEY` in the environment; never print the user key, license key or account password.
- Confirm the profile, account and region first: `newrelic profile list`, `newrelic entity search --name <name>`, and `newrelic nerdgraph query '{ actor { user { email } } }'`.
- Least privilege: use a user key scoped to the account and read permissions; prefer read-only for investigation; never use an admin key for routine reads.
- CLI: `newrelic` (`newrelic version`). API: NerdGraph (`https://api.newrelic.com/graphql` or `https://api.eu.newrelic.com/graphql`) with `API-Key: $NEW_RELIC_USER_KEY`; REST API v2 with `X-Api-Key: $NEW_RELIC_API_KEY`; Insights query API with `X-Query-Key`.

## Commands

### CLI

```bash
newrelic version
newrelic profile list
newrelic entity search --name <name>
newrelic apm application search --name <name>
newrelic nrql query --accountId <account-id> \
  --query 'SELECT count(*) FROM Transaction SINCE 1 hour ago'
newrelic nerdgraph query 'query($guid: EntityGuid!) { actor { entity(guid: $guid) { guid name domain entityType } } }' \
  --variables '{"guid":"<guid>"}'
newrelic entity tags get --guid <guid>
newrelic workload list --accountId <account-id>
# Writes: read the entity or policy first; show the change and get approval.
newrelic entity tags create --guid <guid> --tag key:value
```

### API

```bash
# NerdGraph: user key in API-Key; never echo it.
curl -s -H "API-Key: $NEW_RELIC_USER_KEY" -H "Content-Type: application/json" \
  "https://api.newrelic.com/graphql" \
  -d '{"query":"{ actor { account(id: <account-id>) { nrql(query: \"SELECT count(*) FROM Transaction SINCE 1 hour ago\") { results } } } }"}'
# REST API v2: account-scoped API key.
curl -s -H "X-Api-Key: $NEW_RELIC_API_KEY" \
  "https://api.newrelic.com/v2/applications.json"
curl -s -H "X-Api-Key: $NEW_RELIC_API_KEY" \
  "https://api.newrelic.com/v2/alerts_policies.json"
# Insights query API: query key, bounded NRQL.
curl -s -H "X-Query-Key: $NEW_RELIC_QUERY_KEY" \
  "https://insights-api.newrelic.com/v1/accounts/<account-id>/query?nrql=SELECT%20count(*)%20FROM%20Transaction%20SINCE%201%20hour%20ago"
```

## Safety rules

- Never print secrets: no user key, API key, query key, license key or account password in output or logs.
- Least privilege: use a user key scoped to the account and read permissions; prefer read-only for investigation; never use an admin key for routine work.
- Read before write: search/get, then show the entity, policy or dashboard change and get approval before tagging, updating or deleting.
- Destructive calls (delete alert policy, dashboard, workload or entity tag, change notification channels) need explicit confirmation and a named target.
- Bound every NRQL query with `SINCE`, `UNTIL` and `LIMIT`; never run an unbounded query over a long window on production.
- Treat telemetry as sensitive; redact personal data and tokens before quoting results.

## Dirgha here

Dirgha gates each New Relic call before it runs, records a signed receipt of the allowed or denied action, and scans alert policies, notification channels and queries for exposed keys, missing coverage and unbounded reads.
