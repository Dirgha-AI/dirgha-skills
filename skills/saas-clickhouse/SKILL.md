---
name: saas-clickhouse
description: Use when an agent needs to inspect or operate ClickHouse - confirm the cluster, database and user, read schema, parts, queries and settings, run bounded SQL with clickhouse-client or HTTP, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# ClickHouse

ClickHouse is a column-oriented database for analytics. `clickhouse-client` speaks the native protocol on port 9000 (9440 with TLS); the HTTP interface on port 8123 (8443 with TLS) accepts SQL over HTTPS. An agent confirms the host, database and user before running anything.

## When to use

- Confirm the host, database, user and TLS mode before any query.
- Read databases, tables, parts, active queries, query log and settings.
- Run a bounded read query or `EXPLAIN` for an investigation.
- Insert or alter a reviewed table or row after approval.
- Not for: dropping databases or tables, changing users or quotas, or running `OPTIMIZE` or mutations on production without a human owner.

## Preconditions

- Credentials come from `CLICKHOUSE_USER` and `CLICKHOUSE_PASSWORD` or an interactive prompt; never pass the password on the command line or print it, the TLS key or row data containing personal data.
- Confirm the host and user first: `clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password --query "SELECT version(), currentUser();"`.
- Least privilege: use a user with a read-only profile scoped to the database and tables the task needs; prefer read-only for investigation; never use `default` for routine work.
- CLI: `clickhouse-client` (`clickhouse-client --version`). API: the HTTP interface (`https://<host>:8443/?database=<db>`) with Basic auth or `X-ClickHouse-User` and `X-ClickHouse-Key` headers.

## Commands

### CLI

```bash
clickhouse-client --version
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --max_result_rows 1000 --query "SELECT version(), currentUser();"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SHOW DATABASES;"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SHOW TABLES FROM <db>;"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SELECT name, engine, total_rows, total_bytes FROM system.tables WHERE database='<db>' LIMIT 20 FORMAT PrettyCompact"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SELECT query_id, user, elapsed, read_rows, memory_usage FROM system.processes LIMIT 20"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SELECT event_time, query_duration_ms, query FROM system.query_log WHERE type='QueryFinish' ORDER BY event_time DESC LIMIT 10 FORMAT Vertical"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "SELECT * FROM <db>.<table> LIMIT 10 FORMAT JSONEachRow"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --max_execution_time 30 --query "EXPLAIN SELECT * FROM <db>.<table> WHERE <column> = '<value>' LIMIT 10"
clickhouse-client --host <host> --port 9440 --secure --user <user> --ask-password \
  --readonly 1 --query "SHOW CREATE TABLE <db>.<table>"
```

### API

```bash
# HTTP interface: Basic auth or X-ClickHouse-User and X-ClickHouse-Key; never echo the password.
curl -s "https://<host>:8443/ping"
curl -s --user "<user>:$CLICKHOUSE_PASSWORD" \
  "https://<host>:8443/?database=<db>&max_execution_time=30&max_result_rows=1000" \
  --data-binary "SELECT name, engine, total_rows FROM system.tables WHERE database='<db>' LIMIT 20 FORMAT JSONEachRow"
curl -s --user "<user>:$CLICKHOUSE_PASSWORD" \
  "https://<host>:8443/?database=<db>&max_execution_time=30" \
  --data-binary "SELECT * FROM <db>.<table> LIMIT 10 FORMAT JSONEachRow"
# Writes: read the table schema first; show the statement and get approval.
curl -s --user "<user>:$CLICKHOUSE_PASSWORD" \
  "https://<host>:8443/?database=<db>" \
  --data-binary "INSERT INTO <db>.<table> (<columns>) VALUES (<values>)"
```

## Safety rules

- Never print secrets: no password, TLS key or row data containing personal data in output or logs.
- Least privilege: use a read-only profile scoped to the database and tables; prefer read-only for investigation; never use `default` for routine work.
- Read before write: `SHOW CREATE TABLE`, `SELECT` and `EXPLAIN` first, then show the statement and get approval before `INSERT`, `ALTER`, `DELETE` or `OPTIMIZE`.
- Destructive calls (`DROP`, `TRUNCATE`, `ALTER TABLE ... DELETE`, `OPTIMIZE ... FINAL`, changing users or quotas) need explicit confirmation and a named target.
- Bound every query with `LIMIT`, `max_execution_time` and `max_result_rows`; use `--readonly 1` for investigation and never run an unbounded scan on production.
- Take a backup or verify a recent one before a migration; never edit migration history after it has run.

## Dirgha here

Dirgha gates ClickHouse queries and schema changes before they run, records a signed receipt of each allowed or denied action, and scans schemas, users and connection configuration for exposed credentials and unbounded queries.
