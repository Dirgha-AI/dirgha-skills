---
name: saas-grafana
description: Use when an agent needs to inspect or change Grafana - confirm the instance and organization, read dashboards, datasources, alert rules and alerts, call the Grafana HTTP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Grafana

Grafana visualizes metrics, logs and traces and evaluates alert rules. Dashboards, datasources, alert rules and annotations live behind the Grafana HTTP API; the `grafana cli` binary manages plugins and local admin tasks on the server host.

## When to use

- Confirm the Grafana instance, organization and user behind the credentials.
- Read dashboards, datasources, alert rules, contact points and active alerts.
- Create or update a dashboard, annotation or alert rule after review.
- Not for: deleting dashboards or datasources, changing org settings or auth providers without a human owner.

## Preconditions

- Credentials come from a Grafana service account token in the environment or `grafana cli` on the server host. Never print the token, datasource password or API key.
- Confirm the instance and identity first: `GET https://<grafana-host>/api/health`, `GET /api/org`, `GET /api/user`.
- Least privilege: use a service account with the Viewer role for reads and Editor only for reviewed writes; never use the admin account for routine work.
- CLI: Grafana server CLI (`grafana cli -v`). API: Grafana HTTP API (`https://<grafana-host>/api/...`).

## Commands

### CLI

```bash
grafana cli -v
grafana cli -h
grafana cli plugins list
grafana cli plugins install <plugin-id>
grafana cli plugins update <plugin-id>
# admin reset-admin-password is a local recovery command; never run it without a human owner.
```

### API

```bash
# Use a service account token; never echo it.
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/health"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/org"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/user"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/search?type=dash-db&limit=20"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/dashboards/uid/<dashboard-uid>"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/datasources"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/v1/provisioning/alert-rules"
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" "https://<grafana-host>/api/alertmanager/grafana/api/v2/alerts"
# Writes: read the dashboard or rule first, then POST the reviewed change.
curl -s -H "Authorization: Bearer $GRAFANA_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<grafana-host>/api/dashboards/db" \
  -d '{"dashboard":{"uid":"<dashboard-uid>","title":"<title>"},"overwrite":false,"message":"<change-note>"}'
```

## Safety rules

- Never print secrets: no service account token, datasource password, API key or secret variable in output or logs.
- Least privilege: use a service account with Viewer for reads and Editor only for reviewed writes; never use the admin account for routine work.
- Read before write: get the dashboard, rule or datasource, then create or update. Show the target and the change and get approval before writing.
- Destructive calls (delete a dashboard, datasource or alert rule, silence an alert) need explicit confirmation and a named target.
- Never change org settings, auth providers, admin users or datasource credentials without a human owner.
- Never put secrets in dashboard variables, annotations or panel queries; treat rendered dashboards as shareable.

## Dirgha here

Dirgha gates each Grafana call before it runs, records a signed receipt of the allowed or denied action, and scans dashboards and datasources for exposed credentials, anonymous access and alert rules without a contact point.
