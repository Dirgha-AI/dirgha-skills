---
name: saas-netsuite
description: Use when an agent needs to inspect or operate Oracle NetSuite - confirm the account and role, run SuiteQL queries, read and update records, inspect saved searches, call the SuiteTalk REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Oracle NetSuite

NetSuite exposes records, saved searches and SuiteQL queries through SuiteTalk REST Web Services and SuiteQL over REST. The SuiteCloud CLI for Node.js (`suitecloud`) manages account setup, SDF projects and file uploads; record reads and writes go through the REST API with OAuth 2.0 or token-based authentication.

## When to use

- Confirm the NetSuite account, environment and role before any call.
- Run bounded SuiteQL queries and read customers, vendors, invoices, sales orders, journal entries and items.
- Read saved searches, record metadata and account information.
- Create or update a record, or deploy an SDF project, after review and explicit approval.
- Not for: deleting records, posting or reversing journal entries, changing roles or permissions, or closing an accounting period without a human owner.

## Preconditions

- Credentials come from an OAuth 2.0 machine-to-machine (M2M) token or token-based authentication (TBA) in the environment; the SuiteCloud CLI stores its auth in its project config. Never print the token, consumer secret, token secret or private key.
- Confirm the account and role first: `GET https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/account/<account-id>` or a `SELECT` on `account` via SuiteQL.
- Least privilege: use a dedicated integration role scoped to the records and operations the task needs; prefer read-only for investigation; never use an administrator role for routine reads.
- CLI: SuiteCloud CLI for Node.js (`suitecloud --version`). API: SuiteTalk REST Web Services (`https://<account>.suitetalk.api.netsuite.com/services/rest/...`) and SuiteQL (`/services/rest/query/v1/suiteql`).

## Commands

### CLI

```bash
suitecloud --version
suitecloud account:setup
suitecloud account:manageauth --list
suitecloud project:validate --project <project-dir>
suitecloud project:deploy --project <project-dir> --dryrun
suitecloud file:upload --paths <file-path>
suitecloud file:list --folder <folder-path>
```

### API

```bash
# Use a scoped integration token; never echo it.
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" -H "Prefer: transient" \
  "https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/customer?limit=10"
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" \
  "https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/customer/<record-id>"
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" \
  "https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/salesOrder?limit=10"
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" \
  "https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/invoice?limit=10"
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<account>.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql?limit=100&offset=0" \
  -d '{"q":"SELECT id, companyname, email FROM customer WHERE rownum <= 10"}'
# Writes: read the record first; show the change and get approval.
curl -s -H "Authorization: Bearer $NETSUITE_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://<account>.suitetalk.api.netsuite.com/services/rest/record/v1/customer/<record-id>" \
  -d '{"email":"<email>"}'
```

## Safety rules

- Never print secrets: no access token, consumer secret, token secret, private key or customer financial data in output or logs.
- Least privilege: use a dedicated integration role scoped to the records and operations the task needs; prefer read-only for investigation; never use an administrator role for routine reads.
- Read before write: read the record, its subsidiary and currency, then write. Show the record type, ID, fields and reason and get approval before writing.
- Destructive calls (delete a record, post or reverse a journal entry, close a period, change roles or permissions) need explicit confirmation and a named target.
- Bound every SuiteQL query with `rownum` or `LIMIT` and a page size; never run an unbounded query or a bulk update against production records.
- Treat financial, vendor and customer data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each NetSuite call before it runs, records a signed receipt of the allowed or denied action, and scans integration roles and SuiteQL usage for over-broad permissions, unbounded queries and record changes without an owner.
