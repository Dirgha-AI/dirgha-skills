---
name: saas-duckdb
description: Use when an agent needs to inspect or change a DuckDB database - confirm the file and access mode, read schema, tables and sizes, run bounded SQL with the duckdb CLI or a client library, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# DuckDB

DuckDB is an in-process analytical database that reads and writes a single database file or remote files through extensions. The `duckdb` CLI and client libraries (Python, Node, JDBC, ODBC) run SQL directly; there is no server by default. An agent confirms the database file, access mode and extensions before running anything.

## When to use

- Confirm the database file, access mode and extensions before any query.
- Read schema, tables, columns, sizes, extensions and query plans.
- Run a bounded read query over local or Parquet data.
- Create or update a reviewed table or row after approval.
- Not for: overwriting or deleting a production database file, installing unsigned extensions, or running `DROP` without a human owner.

## Preconditions

- Credentials for remote object storage come from the environment or a DuckDB secret; never print secret values, access keys or row data containing personal data.
- Confirm the database and mode first: `duckdb -readonly <file.duckdb> -c "SELECT version();"` and `duckdb -readonly <file.duckdb> -c "SHOW TABLES;"`.
- Least privilege: open the database with `-readonly` or `read_only=True` for investigation; use a copy for experiments; never load unsigned extensions.
- CLI: `duckdb` (`duckdb --version`). API: the DuckDB client libraries (Python `duckdb`, Node `@duckdb/node-api`, JDBC, ODBC) and the `-serve`/`-connect` remote mode introduced in DuckDB 2.0.

## Commands

### CLI

```bash
duckdb --version
duckdb -readonly -c "SELECT version();"
duckdb -readonly <file.duckdb> -c "SHOW TABLES;"
duckdb -readonly <file.duckdb> -c "DESCRIBE SELECT * FROM <table>;"
duckdb -readonly <file.duckdb> -c "SELECT COUNT(*) FROM <table>;"
duckdb -readonly <file.duckdb> -c "SELECT * FROM <table> LIMIT 10;"
duckdb -readonly <file.duckdb> -c "SELECT table_name, estimated_size, column_count FROM duckdb_tables() LIMIT 20;"
duckdb -readonly <file.duckdb> -c "PRAGMA database_size;"
duckdb -readonly <file.duckdb> -c "SELECT extension_name, loaded, installed FROM duckdb_extensions() LIMIT 20;"
duckdb -readonly <file.duckdb> -c "EXPLAIN SELECT * FROM <table> WHERE <column> = '<value>' LIMIT 10;"
duckdb -readonly <file.duckdb> -json -c "SELECT * FROM <table> LIMIT 10;"
duckdb -readonly <file.duckdb> -c "SELECT * FROM read_parquet('<path>') LIMIT 10;"
```

### API

```bash
# Python: open read-only, bound memory and threads, fetch a bounded result.
python3 -c '
import duckdb
con = duckdb.connect("<file.duckdb>", read_only=True)
con.execute("SET memory_limit = '\''2GB'\''")
con.execute("SET threads = 2")
rows = con.execute("SELECT * FROM <table> LIMIT 10").fetchmany(10)
print(rows)
con.close()
'
# Writes: open read-write only after review; show the statement and get approval.
duckdb <file.duckdb> -c "CREATE TABLE <table> (<column> VARCHAR);"
duckdb <file.duckdb> -c "INSERT INTO <table> VALUES ('<value>');"
```

## Safety rules

- Never print secrets: no cloud access key, DuckDB secret value, connection string or row data containing personal data in output or logs.
- Least privilege: open with `-readonly` or `read_only=True` for investigation; use a copy for experiments; never load unsigned extensions or `-unsigned`.
- Read before write: `DESCRIBE`, `SELECT` and `EXPLAIN` first, then show the statement and get approval before `CREATE`, `INSERT`, `UPDATE`, `DELETE` or `COPY`.
- Destructive calls (`DROP`, `DELETE` without a `WHERE`, `TRUNCATE`, overwriting a database file) need explicit confirmation and a named target.
- Bound every query with `LIMIT` and set `memory_limit` and `threads`; never run an unbounded scan over a large Parquet dataset on a shared machine.
- Treat database files and query results as sensitive; redact personal data before quoting.

## Dirgha here

Dirgha gates DuckDB queries and file writes before they run, records a signed receipt of each allowed or denied action, and scans database files, extensions and queries for exposed secrets, unsigned extensions and unbounded reads.
