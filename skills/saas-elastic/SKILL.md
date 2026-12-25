---
name: saas-elastic
description: Use when an agent needs to inspect or operate Elasticsearch or Kibana - confirm the cluster and index, read health, indices, mappings or logs, run bounded searches, call the Elasticsearch or Kibana API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Elasticsearch and Kibana

Elasticsearch stores and searches indexed data through a REST API; Kibana reads the same cluster and exposes data views, saved objects and alerting rules through its own API. An agent confirms the cluster, index pattern and space before reading or changing anything.

## When to use

- Confirm the cluster, index pattern and Kibana space before any call.
- Read cluster health, nodes, indices, mappings, ILM policies and bounded log searches.
- Read Kibana data views, saved objects and alerting rules.
- Index or update a reviewed document, or create an API key after approval.
- Not for: deleting indices or data streams, changing cluster settings, or editing security roles without a human owner.

## Preconditions

- Credentials come from an Elasticsearch API key (`Authorization: ApiKey <base64 id:key>`) or a least-privilege user in the environment; never print API keys, passwords, service tokens or document contents containing personal data.
- Confirm the cluster and identity first: `GET /` and `GET /_cluster/health`, and `GET /_security/_authenticate` when permitted.
- Least privilege: use a role scoped to the exact indices, aliases and Kibana spaces the task needs; prefer read-only for investigation.
- CLI: `curl` and `jq` against the Elasticsearch REST API (`https://<es-host>:9200/...`) and Kibana API (`https://<kibana-host>/api/...`). API: Elasticsearch REST API and Kibana REST API with the same API key.

## Commands

### CLI

```bash
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_cluster/health?pretty"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_cat/nodes?v"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_cat/indices?v&s=store.size:desc"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_cat/shards?v"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_index_template?pretty"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_ilm/policy?pretty"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_security/user?pretty"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<es-host>:9200/_nodes/stats?filter_path=nodes.*.name,nodes.*.jvm.mem"
```

### API

```bash
# Bounded search: size and terminate_after keep the query cheap.
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" -H "Content-Type: application/json" \
  "https://<es-host>:9200/<index>/_search" \
  -d '{"size":10,"terminate_after":1000,"query":{"bool":{"filter":[{"range":{"@timestamp":{"gte":"now-15m"}}}]}}}'
# Kibana: read data views, saved objects and alerting rules.
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<kibana-host>/api/status"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<kibana-host>/api/data_views"
curl -s -H "Authorization: ApiKey $ELASTIC_API_KEY" "https://<kibana-host>/api/alerting/rules/_find?per_page=20"
# Writes: read the index and mapping first; show the document and get approval.
curl -s -X PUT -H "Authorization: ApiKey $ELASTIC_API_KEY" -H "Content-Type: application/json" \
  "https://<es-host>:9200/<index>/_doc/<id>" -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no API key, password, service token, TLS key or document content containing personal data in output or logs.
- Least privilege: use a role scoped to the exact indices, aliases and Kibana spaces; prefer read-only for investigation; never use the `elastic` superuser for routine work.
- Read before write: get mapping, settings and a sample document, then show the change and get approval before index, update, delete or reindex.
- Destructive calls (delete index or data stream, `_reindex` with `dest`, delete by query, change ILM or security settings) need explicit confirmation and a named target.
- Bound every search with `size`, a time range and `terminate_after`; never run a wildcard `_search` across all indices on production.
- Never disable security, audit logging or snapshot repositories; redact sensitive fields before quoting results.

## Dirgha here

Dirgha gates each Elasticsearch and Kibana call before it runs, records a signed receipt of the allowed or denied action, and scans indices, mappings and Kibana configuration for exposed credentials, unmasked personal data and over-broad roles.
