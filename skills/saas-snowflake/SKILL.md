---
name: saas-snowflake
description: Use when an agent needs to inspect or query Snowflake - confirm the account, role and warehouse, run bounded SQL with the snow CLI or SQL REST API, read metadata, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Snowflake

Snowflake exposes databases, warehouses, roles and query history through SQL and the SQL REST API. The `snow` CLI runs SQL and manages connections; the REST API runs statements asynchronously and returns handles.

## When to use

- Confirm the account, user, role and warehouse before running SQL.
- Read metadata: databases, schemas, tables, columns, grants, query history.
- Run a bounded read query or a reviewed write statement.
- Not for: dropping databases or tables, changing grants or account settings, or exporting sensitive data without a human owner.

## Preconditions

- Credentials come from `snow connection add` (key-pair or OAuth) or a key-pair JWT in the environment. Never print passwords, private keys or session tokens.
- Confirm the session first: `snow sql -q "SELECT CURRENT_ACCOUNT(), CURRENT_USER(), CURRENT_ROLE(), CURRENT_WAREHOUSE();"`.
- Least privilege: use a role scoped to the database, schema and operation the task needs; read-only for investigation; never use `ACCOUNTADMIN` for routine work.
- CLI: Snowflake CLI (`snow --version`). API: Snowflake SQL REST API (`https://<account>.snowflakecomputing.com/api/v2/statements`).

## Commands

### CLI

```bash
snow --version
snow connection list
snow connection test
snow sql -q "SELECT CURRENT_ACCOUNT(), CURRENT_USER(), CURRENT_ROLE(), CURRENT_WAREHOUSE();"
snow sql -q "SHOW DATABASES;"
snow sql -q "SHOW SCHEMAS IN DATABASE <database>;"
snow sql -q "SHOW TABLES IN SCHEMA <database>.<schema>;"
snow sql -q "SELECT * FROM <database>.<schema>.<table> LIMIT 20;"
snow sql -f query.sql
```

### API

```bash
# Use a key-pair JWT or OAuth token; never echo it. Statements are asynchronous.
curl -s -H "Authorization: Bearer $SNOWFLAKE_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<account>.snowflakecomputing.com/api/v2/statements" \
  -d '{"statement":"SELECT CURRENT_ACCOUNT(), CURRENT_ROLE()","timeout":60,"database":"<database>","schema":"<schema>","warehouse":"<warehouse>","role":"<role>"}'
curl -s -H "Authorization: Bearer $SNOWFLAKE_TOKEN" \
  "https://<account>.snowflakecomputing.com/api/v2/statements/<handle>"
# Cancel a running statement by handle; never leave a large query running.
curl -s -H "Authorization: Bearer $SNOWFLAKE_TOKEN" \
  -X POST "https://<account>.snowflakecomputing.com/api/v2/statements/<handle>/cancel"
```

## Safety rules

- Never print secrets: no password, private key, JWT, OAuth token or connection string with credentials in output or logs.
- Least privilege: use a role scoped to the database and schema; read-only for investigation; never use `ACCOUNTADMIN` or `SECURITYADMIN` for routine work.
- Read before write: `SHOW`/`DESCRIBE`/`SELECT` first, then a reviewed write. Show the SQL and the affected objects and get approval before `INSERT`, `UPDATE`, `DELETE`, `MERGE` or DDL.
- Destructive calls (`DROP`, `TRUNCATE`, `DELETE` without a `WHERE`, revoke grants) need explicit confirmation and a named target.
- Bound every query with a `LIMIT`, a time filter and a right-sized warehouse; set a statement timeout; never run an unbounded scan on a production warehouse.
- Mask or exclude personal data; never copy production data into a development database or a conversation.

## Dirgha here

Dirgha gates Snowflake queries and schema changes before they run, records a signed receipt of each allowed or denied action, and scans schemas and connection configuration for exposed credentials and unmasked sensitive columns.
