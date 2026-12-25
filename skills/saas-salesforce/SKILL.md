---
name: saas-salesforce
description: Use when an agent needs to inspect or operate Salesforce - confirm the org and user, run SOQL queries, read and update records, inspect metadata and Apex, call the REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Salesforce

Salesforce exposes org data, metadata and automation through the Salesforce CLI (`sf`), the REST API, the Tooling API and Bulk API 2.0. SOQL reads and record updates go through the REST API; metadata and Apex changes go through the CLI with a deploy preview first.

## When to use

- Confirm the target org, user, API version and edition before any call.
- Run bounded SOQL queries and read accounts, contacts, opportunities, cases and custom objects.
- Read org limits, metadata, Apex classes and permission sets.
- Create or update a record, or deploy metadata, after review and explicit approval.
- Not for: deleting records or metadata, changing profiles or permission sets, or running anonymous Apex in production without a human owner.

## Preconditions

- Credentials come from `sf org login web` (OAuth) or a connected app / JWT bearer flow; the CLI stores the org auth in its keychain. Never print the access token, refresh token, client secret or session ID.
- Confirm the org and user first: `sf org list` and `sf org display --target-org <alias>`.
- Least privilege: use a dedicated integration user with a permission set scoped to the objects and operations the task needs; prefer read-only for investigation; never use an admin session for routine reads.
- CLI: Salesforce CLI (`sf --version`). API: Salesforce REST API (`https://<instance>.salesforce.com/services/data/v68.0/...`), Tooling API and Bulk API 2.0.

## Commands

### CLI

```bash
sf --version
sf org list
sf org login web --alias <alias>
sf org display --target-org <alias>
sf org limits --target-org <alias>
sf data query --target-org <alias> --query "SELECT Id, Name, Type FROM Account LIMIT 10"
sf data query --target-org <alias> --use-tooling-api --query "SELECT Id, Name, Status FROM ApexClass LIMIT 10"
sf data get record --target-org <alias> --sobject Account --record-id <record-id>
sf data create record --target-org <alias> --sobject Case --values "Subject='<subject>' Status='New'"
sf data update record --target-org <alias> --sobject Case --record-id <record-id> --values "Status='Working'"
sf apex run --target-org <alias> --file <script-file>
sf project deploy preview --target-org <alias> --source-dir <source-dir>
sf project deploy start --target-org <alias> --source-dir <source-dir> --dry-run
```

### API

```bash
# Use a scoped integration-user token; never echo it.
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" \
  "https://<instance>.salesforce.com/services/data/v68.0/"
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" \
  "https://<instance>.salesforce.com/services/data/v68.0/limits"
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" \
  --get --data-urlencode "q=SELECT Id, Name, Type FROM Account LIMIT 10" \
  "https://<instance>.salesforce.com/services/data/v68.0/query"
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" \
  "https://<instance>.salesforce.com/services/data/v68.0/sobjects/Account/<record-id>"
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" \
  "https://<instance>.salesforce.com/services/data/v68.0/sobjects/Account/describe"
# Writes: read the record first, show the change and get approval.
curl -s -H "Authorization: Bearer $SALESFORCE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://<instance>.salesforce.com/services/data/v68.0/sobjects/Case/<record-id>" \
  -d '{"Status":"Working"}'
```

## Safety rules

- Never print secrets: no access token, refresh token, client secret, session ID or user personal data in output or logs.
- Least privilege: use a dedicated integration user with a scoped permission set; prefer read-only for investigation; never use an admin session for routine reads.
- Read before write: read the record, metadata or org limits, then write. Show the object, record ID, fields and reason and get approval before writing.
- Destructive calls (delete a record, delete metadata, change profiles or permission sets, run anonymous Apex in production) need explicit confirmation and a named target.
- Bound every SOQL query with `LIMIT` and selective filters; use Bulk API 2.0 for large exports and never run unbounded queries in production.
- Treat customer, contact and case data as personal data; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each Salesforce call before it runs, records a signed receipt of the allowed or denied action, and scans org configuration for over-broad integration users, unused connected apps and records exported without a scoped query.
