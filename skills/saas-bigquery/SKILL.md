---
name: saas-bigquery
description: Use when an agent needs to inspect or query BigQuery - confirm the project and dataset, list tables, run bounded SQL with the bq CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# BigQuery

BigQuery runs SQL over columnar datasets in a Google Cloud project. The `bq` CLI runs queries and manages datasets and tables; the BigQuery REST API runs jobs and reads metadata over HTTPS.

## When to use

- Confirm the project, dataset and identity before running SQL.
- List datasets, tables and jobs, and read table schema and metadata.
- Run a bounded read query or a reviewed write statement.
- Not for: deleting datasets or tables, changing IAM or dataset access, or exporting sensitive data without a human owner.

## Preconditions

- Credentials come from `gcloud auth login` or a service account with BigQuery roles. Never print access tokens, service-account keys or query results with personal data.
- Confirm the project and identity first: `gcloud config get-value project` and `bq ls --project_id <project>`.
- Least privilege: `roles/bigquery.dataViewer` and `roles/bigquery.jobUser` for reads; never use `roles/owner` for routine work.
- CLI: BigQuery CLI (`bq version`). API: BigQuery REST API (`https://bigquery.googleapis.com/bigquery/v2/projects/<project>/...`).

## Commands

### CLI

```bash
bq version
gcloud config get-value project
bq ls --project_id <project>
bq ls <dataset>
bq show <project>:<dataset>.<table>
bq ls -j --max_results=10
bq query --use_legacy_sql=false --maximum_bytes_billed=<bytes> 'SELECT * FROM `<project>.<dataset>.<table>` LIMIT 20'
bq query --use_legacy_sql=false --dry_run 'SELECT * FROM `<project>.<dataset>.<table>`'
# Destructive: read the table first; bq rm deletes the table or dataset.
bq rm -t <project>:<dataset>.<table>
```

### API

```bash
# Use an access token with BigQuery scopes; never echo it.
TOKEN=$(gcloud auth print-access-token)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/datasets"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/datasets/<dataset>/tables"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/datasets/<dataset>/tables/<table>"
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -X POST "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/queries" \
  -d '{"query":"SELECT 1","useLegacySql":false,"maximumBytesBilled":"1000000000","timeoutMs":30000}'
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/queries/<job-id>"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://bigquery.googleapis.com/bigquery/v2/projects/<project>/jobs/<job-id>"
```

## Safety rules

- Never print secrets: no access token, service-account key or query results with personal data in output or logs.
- Least privilege: `roles/bigquery.dataViewer` and `roles/bigquery.jobUser` for reads; never use `roles/owner` for routine work.
- Read before write: list and show the dataset or table, then run a reviewed statement. Show the SQL, bytes bound and target and get approval before writing.
- Destructive calls (delete a dataset or table, `bq rm`, truncate) need explicit confirmation and a named target.
- Always set `maximum_bytes_billed` and a `LIMIT`; run `--dry_run` first on an unfamiliar query; never run `SELECT *` on a full table without a limit.
- Mask or exclude personal data; never export data to an untrusted destination or copy production data into a conversation.

## Dirgha here

Dirgha gates each BigQuery call before it runs, records a signed receipt of the allowed or denied action, and scans datasets for public access, over-broad IAM bindings and tables without a partition or retention policy.
