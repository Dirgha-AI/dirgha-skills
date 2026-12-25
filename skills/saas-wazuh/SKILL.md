---
name: saas-wazuh
description: Use when an agent needs to inspect or operate Wazuh - confirm the manager and API user, read agents, rules, decoders, alerts or vulnerability state, call the Wazuh API or indexer, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Wazuh

Wazuh is an open-source security platform with a manager, an indexer and a dashboard. The manager API (`https://<manager>:55000`) exposes agents, rules, decoders, groups, cluster and security endpoints with JWT authentication; the indexer (OpenSearch-compatible, port 9200) stores alerts and vulnerability state. An agent confirms the manager, indexer and API user before any call.

## When to use

- Confirm the manager, indexer and API user before any call.
- Read agent status, manager info, cluster status, rules, decoders, SCA and syscollector inventory.
- Query alerts and vulnerability state in the indexer with bounded searches.
- Restart an agent or run a vulnerability scan after review and approval.
- Not for: deleting agents, changing rules or decoders, or editing API users and roles without a human owner.

## Preconditions

- Credentials come from a Wazuh API user and password in the environment; never print the password, JWT, indexer password or alert content containing personal data.
- Confirm the manager and identity first: authenticate with `POST /security/user/authenticate`, then `GET /manager/info` and `GET /agents/summary/status`.
- Least privilege: use an API user with a role scoped to the exact endpoints and agents; prefer read-only for investigation; never use the `wazuh` administrator for routine reads.
- CLI: `wazuh-control`, `wazuh-logtest` and `/var/ossec/bin/agent_control` on the manager host; `curl` and `jq` for the API. API: Wazuh manager API (`https://<manager>:55000/...`) with `Authorization: Bearer <token>`; Wazuh indexer API (`https://<indexer>:9200/...`) with Basic auth.

## Commands

### CLI

```bash
wazuh-control status
wazuh-control info
/var/ossec/bin/agent_control -l
/var/ossec/bin/agent_control -i <agent-id>
wazuh-logtest
# API authentication: store the JWT in a variable; never echo it.
TOKEN=$(curl -s -u "$WAZUH_API_USER:$WAZUH_API_PASSWORD" \
  -X POST "https://<manager>:55000/security/user/authenticate" | jq -r '.data.token')
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/manager/info"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/agents?limit=20"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/agents/summary/status"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/cluster/status"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/rules?limit=20"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/decoders?limit=20"
curl -s -H "Authorization: Bearer $TOKEN" "https://<manager>:55000/security/users"
```

### API

```bash
# Manager API: read agent inventory, SCA and syscollector; bound every list.
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<manager>:55000/syscollector/<agent-id>/os"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<manager>:55000/sca/<agent-id>"
# Indexer: bounded alert and vulnerability searches.
curl -s -u "$WAZUH_INDEXER_USER:$WAZUH_INDEXER_PASSWORD" -H "Content-Type: application/json" \
  "https://<indexer>:9200/wazuh-alerts-*/_search?size=10" \
  -d '{"query":{"bool":{"filter":[{"range":{"timestamp":{"gte":"now-15m"}}}]}},"sort":[{"timestamp":"desc"}]}'
curl -s -u "$WAZUH_INDEXER_USER:$WAZUH_INDEXER_PASSWORD" -H "Content-Type: application/json" \
  "https://<indexer>:9200/wazuh-states-vulnerabilities/_search?size=10" \
  -d '{"query":{"match":{"agent.id":"<agent-id>"}}}'
# Writes: read the agent first; show the action and get approval.
curl -s -H "Authorization: Bearer $TOKEN" -X PUT \
  "https://<manager>:55000/agents/<agent-id>/restart"
```

## Safety rules

- Never print secrets: no API password, JWT, indexer password or alert content containing personal data in output or logs.
- Least privilege: use an API user with a role scoped to the exact endpoints and agents; prefer read-only for investigation; never use the `wazuh` administrator for routine work.
- Read before write: get/list, then show the agent, rule or action and get approval before restart, scan, upgrade or delete.
- Destructive calls (delete agent, remove agent from group, change rules, decoders or API users, restart the manager) need explicit confirmation and a named target.
- Bound every indexer search with `size`, a time range and a sort; never run a wildcard query across all indices on production.
- Never disable the manager, indexer or agent logging; treat alerts and inventory as sensitive and redact before quoting.

## Dirgha here

Dirgha gates each Wazuh API call before it runs, records a signed receipt of the allowed or denied action, and scans API users, rules and agent configuration for over-broad roles, exposed credentials and missing coverage.
