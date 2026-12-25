---
name: saas-servicenow
description: Use when an agent needs to inspect or change ServiceNow - query incidents, changes, requests or CMDB records, use the snc CLI or Table API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# ServiceNow

ServiceNow exposes incidents, changes, requests, problems and CMDB records through the Table API and the `snc` CLI. Records carry `sys_id` identifiers; queries use encoded query syntax.

## When to use

- Query incidents, change requests, requests or configuration items.
- Read a record, its journal fields and related tasks.
- Create or update an incident or change record after review.
- Not for: deleting records, changing workflows, ACLs or system properties without a human owner.

## Preconditions

- Credentials come from `snc` login or a least-privilege service account in the environment. Never print passwords, OAuth tokens or instance credentials.
- Confirm the instance and identity first: `GET /api/now/table/sys_user?sysparm_query=user_name=<user>&sysparm_limit=1`.
- Least privilege: use a role scoped to the tables and operations the task needs; read-only for investigation.
- CLI: ServiceNow CLI (`snc --help` prints usage). API: ServiceNow REST Table API (`https://<instance>.service-now.com/api/now/table/...`).

## Commands

### CLI

```bash
snc record query --table incident --query "active=true" --output json
snc record query --table change_request --query "state!=closed" --output json
snc record query --table cmdb_ci --query "name=<name>" --output json
snc record create --table incident --data "{short_description: '<summary>'}"
```

### API

```bash
# Basic auth or OAuth 2.0; never echo the password or token.
curl -s -u "$SN_USER:$SN_PASSWORD" -H "Accept: application/json" \
  "https://<instance>.service-now.com/api/now/table/incident?sysparm_query=active%3Dtrue&sysparm_limit=10"
curl -s -u "$SN_USER:$SN_PASSWORD" -H "Accept: application/json" \
  "https://<instance>.service-now.com/api/now/table/incident/<sys_id>"
curl -s -u "$SN_USER:$SN_PASSWORD" -H "Accept: application/json" \
  "https://<instance>.service-now.com/api/now/table/change_request?sysparm_query=state%21%3Dclosed&sysparm_limit=10"
# Writes: read the record first, then POST or PATCH with the exact sys_id.
curl -s -u "$SN_USER:$SN_PASSWORD" -H "Content-Type: application/json" \
  -X PATCH "https://<instance>.service-now.com/api/now/table/incident/<sys_id>" \
  -d '{"work_notes":"<note>"}'
```

## Safety rules

- Never print secrets: no password, OAuth token, client secret or `Authorization` header in output or logs.
- Least privilege: use a service account with only the table and operation permissions needed; read-only for investigation; never use an admin account for routine work.
- Read before write: query/get the record, read its state and journal, then write. Show the record number and the change and get approval before create, update or delete.
- Destructive calls (delete record, cancel a change, close an incident) need explicit confirmation and a named target.
- Never change ACLs, business rules, workflows or system properties without a human owner.
- Bound every query with `sysparm_query` and `sysparm_limit`; never export an entire table into a conversation.

## Dirgha here

Dirgha gates ServiceNow record and change actions before they run, records a signed receipt of each allowed or denied action, and scans the instance configuration for exposed credentials and over-broad integration users.
