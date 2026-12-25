---
name: saas-sqlite
description: Use when an agent needs to inspect or change a SQLite database - check integrity, read schema and rows, back up before a write, run a reviewed transaction, use the sqlite3 CLI or Python sqlite3, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SQLite

SQLite is an embedded single-file database. The `sqlite3` CLI and the Python `sqlite3` module read and write the same file; WAL mode, transactions and the backup API are the tools for safe concurrent access and recovery.

## When to use

- Check the database file, schema, integrity and journal mode.
- Read rows with a bounded query in read-only mode.
- Back up the database before a reviewed write.
- Run a reviewed insert, update or migration inside a transaction.
- Not for: dropping tables or deleting rows without a WHERE clause and approval, editing a production database file directly, or storing secrets in plaintext.

## Preconditions

- Confirm the database path, file permissions and backup location first; never print a connection string or file path that contains a secret.
- Check the version and integrity first: `sqlite3 --version` and `PRAGMA integrity_check;`.
- Least privilege: open the database read-only for reads (`-readonly` or `mode=ro`); use a separate OS user and file permissions `600` for writes; never run as root.
- CLI: `sqlite3` (`sqlite3 --version`). API: Python `sqlite3` module (`python3 -c "import sqlite3; print(sqlite3.sqlite_version)"`).

## Commands

### CLI

```bash
sqlite3 --version
sqlite3 <db-file> ".tables"
sqlite3 <db-file> ".schema <table>"
sqlite3 <db-file> "PRAGMA integrity_check;"
sqlite3 <db-file> "PRAGMA journal_mode=WAL;"
sqlite3 -readonly <db-file> "SELECT count(*) FROM <table>;"
sqlite3 -json <db-file> "SELECT * FROM <table> LIMIT 10;"
sqlite3 <db-file> ".backup <backup-file>"
```

### API

```bash
# Read-only connection with a bounded query.
python3 - <<'PY'
import sqlite3
con = sqlite3.connect("file:<db-file>?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
print([r["name"] for r in rows])
con.close()
PY
# Reviewed write inside a transaction with a busy timeout.
python3 - <<'PY'
import sqlite3
con = sqlite3.connect("<db-file>")
con.execute("PRAGMA busy_timeout = 5000")
with con:
    con.execute("UPDATE <table> SET <column> = ? WHERE id = ?", ("<value>", 1))
con.close()
PY
```

## Safety rules

- Never print secrets: no credentials, personal data or full row dumps containing secrets in output or logs.
- Least privilege: open read-only for reads; use a separate OS user and file permissions `600` for writes; never run as root.
- Read before write: check integrity, read the schema and the target rows, then take a backup with `.backup` before any write or migration. Show the SQL, row count and backup path and get approval before a write.
- Destructive calls (`DROP`, `DELETE` without a WHERE clause, `TRUNCATE`, overwriting a database file) need explicit confirmation and a named target.
- Wrap writes in a transaction, set `PRAGMA busy_timeout`, and verify the row count after the commit; never disable foreign keys or integrity checks to make a write succeed.
- Never store secrets or personal data in plaintext; encrypt at rest or keep them out of the database.

## Dirgha here

Dirgha gates each SQLite action before it runs, records a signed receipt of the allowed or denied query or write, and scans SQL, schema and outputs for leaked secrets, unbounded deletes and unsafe pragmas.
