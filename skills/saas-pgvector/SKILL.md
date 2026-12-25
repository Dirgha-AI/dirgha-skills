---
name: saas-pgvector
description: Use when an agent needs to inspect or change pgvector in PostgreSQL - confirm the database and extension, read vector columns and indexes, run bounded similarity queries, create or update embeddings, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# pgvector

pgvector is a PostgreSQL extension for storing and searching vectors. It adds vector column types, distance operators (`<->`, `<#>`, `<=>`, `<+>`) and HNSW and IVFFlat indexes to PostgreSQL; `psql` and every PostgreSQL driver can use it. An agent confirms the database, extension version and table before running anything.

## When to use

- Confirm the database, role and pgvector extension version before any query.
- Read vector columns, indexes, row counts and index settings.
- Run a bounded similarity query or `EXPLAIN` for an investigation.
- Create an extension, index or embedding row after review and approval.
- Not for: dropping the extension or a table, rebuilding a production index without a human owner, or running an unbounded similarity scan.

## Preconditions

- Credentials come from `DATABASE_URL` or a `.pgpass`/service file in the environment; never print the connection string, password or embedding values containing personal data.
- Confirm the database and extension first: `psql "$DATABASE_URL" -c "SELECT current_database(), current_user, version();"` and `psql "$DATABASE_URL" -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"`.
- Least privilege: use a role scoped to the schema and operation the task needs; read-only for investigation; never use a superuser for routine work.
- CLI: `psql` (`psql --version`). API: the PostgreSQL wire protocol through a driver (`psycopg`, `asyncpg`, `pgvector-python`, `node-postgres`) with the `vector` type.

## Commands

### CLI

```bash
psql --version
psql "$DATABASE_URL" -c "SELECT current_database(), current_user, version();"
psql "$DATABASE_URL" -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
psql "$DATABASE_URL" -c "\dx vector"
psql "$DATABASE_URL" -c "\d+ <table>"
psql "$DATABASE_URL" -c "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = '<table>';"
psql "$DATABASE_URL" -c "SELECT COUNT(*) FROM <table>;"
psql "$DATABASE_URL" -c "SELECT id, embedding <=> '<vector>' AS distance FROM <table> ORDER BY embedding <=> '<vector>' LIMIT 10;"
psql "$DATABASE_URL" -c "SELECT id, 1 - (embedding <=> '<vector>') AS cosine_similarity FROM <table> ORDER BY embedding <=> '<vector>' LIMIT 10;"
psql "$DATABASE_URL" -c "SET hnsw.ef_search = 40; SET ivfflat.probes = 10;"
psql "$DATABASE_URL" -c "EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM <table> ORDER BY embedding <=> '<vector>' LIMIT 10;"
```

### API

```bash
# Python driver: register the vector type and use a parameterised query.
python3 -c '
import os, psycopg
from pgvector.psycopg import register_vector
conn = psycopg.connect(os.environ["DATABASE_URL"])
register_vector(conn)
with conn.cursor() as cur:
    cur.execute("SET hnsw.ef_search = 40")
    cur.execute("SELECT id, embedding <=> %s::vector AS distance FROM <table> ORDER BY embedding <=> %s::vector LIMIT 10", (query_vec, query_vec))
    print(cur.fetchall())
conn.close()
'
# Writes: read the schema and index first; show the statement and get approval.
psql "$DATABASE_URL" -c "CREATE EXTENSION IF NOT EXISTS vector;"
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "BEGIN; SET LOCAL statement_timeout = '5s'; UPDATE <table> SET embedding = '<vector>' WHERE id = <id>; COMMIT;"
psql "$DATABASE_URL" -c "CREATE INDEX CONCURRENTLY ON <table> USING hnsw (embedding vector_cosine_ops);"
```

## Safety rules

- Never print secrets: no `DATABASE_URL`, password, SSL key or embedding values containing personal data in output or logs.
- Least privilege: use a role scoped to the schema and operation; read-only for investigation; never use a superuser for routine work.
- Read before write: `\d+`, `SELECT`, `EXPLAIN` first, then show the SQL and affected rows and get approval before `INSERT`, `UPDATE`, `DELETE` or DDL.
- Destructive calls (`DROP EXTENSION`, `DROP TABLE`, `TRUNCATE`, `REINDEX`, `DELETE` without a `WHERE`) need explicit confirmation and a named target.
- Bound every similarity query with `LIMIT` and `SET statement_timeout`; set `hnsw.ef_search` or `ivfflat.probes` deliberately and never run an unbounded scan on production.
- Build indexes with `CREATE INDEX CONCURRENTLY` outside a transaction; take a backup or verify a recent one before a migration.

## Dirgha here

Dirgha gates pgvector queries and schema changes before they run, records a signed receipt of each allowed or denied action, and scans vector tables, indexes and connection configuration for exposed credentials, unmasked personal data and unbounded similarity scans.
