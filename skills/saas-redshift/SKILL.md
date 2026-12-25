---
name: saas-redshift
description: Use when an agent needs to inspect or query Amazon Redshift - confirm the cluster or workgroup, role and database, run bounded SQL with the Data API or psql, read metadata, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Amazon Redshift

Amazon Redshift is a managed data warehouse with provisioned clusters and serverless workgroups. The AWS CLI (`aws redshift`, `aws redshift-serverless`, `aws redshift-data`) and the Redshift Data API run SQL asynchronously; `psql` connects on port 5439; IAM controls access to the Data API and cluster.

## When to use

- Confirm the account, region, cluster or workgroup, database and role before any call.
- Read metadata: databases, schemas, tables, columns, grants and query history.
- Run a bounded read query with the Data API or `psql`.
- Run a reviewed write or DDL statement after approval.
- Not for: dropping tables or clusters, changing IAM or grants, or exporting sensitive data without a human owner.

## Preconditions

- Credentials come from an AWS profile or role with the exact Redshift and Redshift Data API permissions the task needs; use a database user or IAM role scoped to the task. Never print passwords, access keys, session tokens or query results with personal data.
- Confirm the account and cluster first: `aws sts get-caller-identity` and `aws redshift describe-clusters --cluster-identifier <cluster>` or `aws redshift-serverless list-workgroups`.
- Least privilege: use a read-only database user or IAM role for investigation; prefer the Data API with a scoped role; never use an administrator role for routine reads.
- CLI: AWS CLI (`aws redshift`, `aws redshift-data`, `aws redshift-serverless`) and `psql`. API: Amazon Redshift Data API (`https://redshift-data.<region>.amazonaws.com`) and Redshift Serverless API.

## Commands

### CLI

```bash
aws sts get-caller-identity
aws redshift describe-clusters --cluster-identifier <cluster> --query 'Clusters[0].{status:ClusterStatus,endpoint:Endpoint.Address,db:DBName}'
aws redshift describe-cluster-snapshots --cluster-identifier <cluster> --max-records 10
aws redshift-data list-databases --cluster-identifier <cluster> --database <database> --db-user <db-user>
aws redshift-data list-schemas --cluster-identifier <cluster> --database <database> --db-user <db-user>
aws redshift-data list-tables --cluster-identifier <cluster> --database <database> --db-user <db-user> --schema <schema>
psql "host=<cluster-endpoint> port=5439 dbname=<database> user=<db-user> sslmode=require" -c "SELECT current_user, current_database();"
```

### API

```bash
# Data API: execute a bounded read statement; never echo credentials or sensitive results.
aws redshift-data execute-statement \
  --cluster-identifier <cluster> --database <database> --db-user <db-user> \
  --sql "SELECT table_name FROM information_schema.tables WHERE table_schema = '<schema>' LIMIT 20"
aws redshift-data describe-statement --id <statement-id>
aws redshift-data get-statement-result --id <statement-id>
# Serverless: run the same bounded query against a workgroup.
aws redshift-data execute-statement \
  --workgroup-name <workgroup> --database <database> \
  --sql "SELECT current_user, current_database()"
# Writes: read the table and row count first; show the SQL and get approval.
aws redshift-data execute-statement \
  --cluster-identifier <cluster> --database <database> --db-user <db-user> \
  --sql "UPDATE <schema>.<table> SET <column> = <value> WHERE <key> = '<key>'"
```

## Safety rules

- Never print secrets: no password, access key, session token, connection string with credentials or query results with personal data in output or logs.
- Least privilege: use a read-only database user or IAM role for investigation; prefer the Data API with a scoped role; never use an administrator role for routine reads.
- Read before write: read the schema, table and row count, then run a reviewed write. Show the SQL, affected objects and expected row count and get approval before `INSERT`, `UPDATE`, `DELETE`, `MERGE` or DDL.
- Destructive calls (`DROP`, `TRUNCATE`, `DELETE` without a `WHERE`, revoke grants, delete a cluster or snapshot) need explicit confirmation and a named target.
- Bound every query with a `LIMIT`, a time filter and a statement timeout; never run an unbounded scan on a production warehouse.
- Mask or exclude personal data; never copy production data into a development database, a conversation or an unapproved file.

## Dirgha here

Dirgha gates Redshift queries and cluster changes before they run, records a signed receipt of each allowed or denied action, and scans SQL, IAM roles and query results for unbounded scans, unapproved DDL and unmasked sensitive columns.
