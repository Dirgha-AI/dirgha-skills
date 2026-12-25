---
name: saas-postgres
description: Use when an agent needs to inspect or change PostgreSQL - confirm the database and role, read schema, statistics and query plans, run bounded SQL with psql or a driver, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# PostgreSQL

PostgreSQL exposes SQL, schema metadata, statistics and replication state through the wire protocol; `psql` is the CLI client and every language driver speaks the same protocol. There is no default HTTP API.

## When to use

- Confirm the database, role and search path before running SQL.
- Read schema, indexes, table sizes, active queries, locks and replication state.
- Run a bounded read query or a reviewed migration inside a transaction.
- Not for: dropping databases or tables, changing roles or replication settings, or running `VACUUM FULL` on production without a human owner.

## Preconditions

- Credentials come from `DATABASE_URL` or a `.pgpass`/service file in the environment. Never print the connection string, password or SSL key.
- Confirm the session first: `psql "$DATABASE_URL" -c "SELECT current_database(), current_user, version();"`.
- Least privilege: use a role scoped to the schema and operation the task needs; read-only for investigation; never use a superuser for routine work.
- CLI: `psql --version`. API: the PostgreSQL wire protocol through a driver (`psycopg`, `pgx`, `node-postgres`) or `COPY` for bulk data.

## Commands

### CLI

```bash
psql --version
psql "$DATABASE_URL" -c "SELECT current_database(), current_user, version();"
psql "$DATABASE_URL" -c "\dt"
psql "$DATABASE_URL" -c "\d+ <table>"
psql "$DATABASE_URL" -c "SELECT pid, state, wait_event_type, left(query, 80) FROM pg_stat_activity WHERE state <> 'idle';"
psql "$DATABASE_URL" -c "SELECT relname, n_live_tup, n_dead_tup FROM pg_stat_user_tables ORDER BY n_dead_tup DESC LIMIT 20;"
psql "$DATABASE_URL" -c "EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM <table> WHERE <column> = '<value>' LIMIT 20;"
pg_isready -d "$DATABASE_URL"
pg_dump --schema-only "$DATABASE_URL"
```

### API

```bash
# Wrap writes in a transaction with a statement timeout; use a driver for parameterised queries.
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "BEGIN; SET LOCAL statement_timeout = '5s'; UPDATE <table> SET <column> = '<value>' WHERE id = <id>; COMMIT;"
# Bulk export uses COPY; keep the output out of logs and chat.
psql "$DATABASE_URL" -c "\copy (SELECT id, created_at FROM <table> LIMIT 100) TO STDOUT WITH (FORMAT csv, HEADER true)"
```

## Safety rules

- Never print secrets: no `DATABASE_URL`, password, SSL key or connection string in output or logs.
- Least privilege: use a role scoped to the schema and operation; read-only for investigation; never use a superuser for routine work.
- Read before write: `\d`, `SELECT`, `EXPLAIN` first, then a reviewed write inside a transaction. Show the SQL and the affected rows and get approval before `INSERT`, `UPDATE`, `DELETE` or DDL.
- Destructive calls (`DROP`, `TRUNCATE`, `DELETE` without a `WHERE`, `ALTER SYSTEM`) need explicit confirmation and a named target.
- Bound every query with a `LIMIT` and `SET statement_timeout`; never run `VACUUM FULL`, `REINDEX` or a large `UPDATE` on production without a human owner.
- Take a backup or verify a recent one before a migration; never edit migration history after it has run.

## Dirgha here

Dirgha gates PostgreSQL queries and schema changes before they run, records a signed receipt of each allowed or denied action, and scans schemas and connection configuration for exposed credentials and unmasked sensitive columns.
