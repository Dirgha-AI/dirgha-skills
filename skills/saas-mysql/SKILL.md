---
name: saas-mysql
description: Use when an agent needs to inspect or change MySQL - confirm the instance, database and user, read schema, status and query plans, run bounded SQL with mysql or mysqlsh, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# MySQL

MySQL exposes SQL, schema metadata, status and replication state through the MySQL protocol; `mysql` and `mysqlsh` are the CLI clients and every language driver speaks the same protocol. There is no default HTTP API.

## When to use

- Confirm the instance, database, user and TLS mode before running SQL.
- Read schema, indexes, table sizes, active queries, grants and replica status.
- Run a bounded read query or a reviewed migration inside a transaction.
- Not for: dropping databases or tables, changing users or grants, or running `ALTER TABLE` on a large production table without a human owner.

## Preconditions

- Credentials come from a MySQL option file, `MYSQL_PWD` or an interactive prompt; never pass the password on the command line or print the connection string, password or TLS key.
- Confirm the session first: `mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SELECT VERSION(), CURRENT_USER();"`.
- Least privilege: use a user scoped to the schema and operation the task needs; read-only for investigation; never use `root` for routine work.
- CLI: `mysql`, `mysqlsh`, `mysqladmin`, `mysqldump` (`mysql --version`). API: the MySQL protocol through a driver (`PyMySQL`, `mysqlclient`, `mysql2`, JDBC) or the X Protocol on port 33060 through MySQL Shell.

## Commands

### CLI

```bash
mysql --version
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SELECT VERSION(), CURRENT_USER();"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SHOW DATABASES;"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SHOW TABLES FROM <db>;"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SELECT table_name, table_rows, data_length FROM information_schema.tables WHERE table_schema='<db>' LIMIT 20;"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SELECT id, user, host, db, command, time, state FROM information_schema.processlist LIMIT 20;"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SHOW GRANTS FOR CURRENT_USER();"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "EXPLAIN SELECT * FROM <table> WHERE <column> = '<value>' LIMIT 20;"
mysql -h <host> -P 3306 -u <user> -p --ssl-mode=VERIFY_IDENTITY -e "SHOW REPLICA STATUS\G"
mysqladmin -h <host> -u <user> -p ping
mysqldump --single-transaction --no-data -h <host> -u <user> -p <db> <table>
```

### API

```bash
# MySQL Shell: JSON output and a bounded query.
mysqlsh --sql --result-format=json/array --uri mysql://<user>@<host>:3306/<db> \
  --execute "SELECT id, created_at FROM <table> LIMIT 10"
# Wrap writes in a transaction with a statement timeout; use a driver for parameterised queries.
mysqlsh --sql --uri mysql://<user>@<host>:3306/<db> \
  --execute "START TRANSACTION; UPDATE <table> SET <column> = '<value>' WHERE id = <id>; COMMIT;"
# Python driver: parameterised query with TLS verification.
python3 -c '
import os, pymysql
conn = pymysql.connect(host="<host>", port=3306, user="<user>", password=os.environ["MYSQL_PWD"],
                       database="<db>", ssl={"ca": "<ca-file>"},
                       cursorclass=pymysql.cursors.DictCursor)
with conn.cursor() as cur:
    cur.execute("SELECT id, created_at FROM <table> WHERE id = %s LIMIT 10", (<id>,))
    print(cur.fetchall())
conn.close()
'
```

## Safety rules

- Never print secrets: no password, connection string, TLS key or row data containing personal data in output or logs.
- Least privilege: use a user scoped to the schema and operation; read-only for investigation; never use `root` for routine work.
- Read before write: `SHOW CREATE TABLE`, `SELECT`, `EXPLAIN` first, then a reviewed write inside a transaction. Show the SQL and affected rows and get approval before `INSERT`, `UPDATE`, `DELETE` or DDL.
- Destructive calls (`DROP`, `TRUNCATE`, `DELETE` without a `WHERE`, `ALTER TABLE` on a large table, `FLUSH`) need explicit confirmation and a named target.
- Bound every query with a `LIMIT` and a statement timeout (`SET SESSION MAX_EXECUTION_TIME=5000` or a `MAX_EXECUTION_TIME` hint); never run a large `UPDATE` or `ALTER TABLE` on production without a human owner.
- Take a backup or verify a recent one before a migration; never edit migration history after it has run.

## Dirgha here

Dirgha gates MySQL queries and schema changes before they run, records a signed receipt of each allowed or denied action, and scans schemas, grants and connection configuration for exposed credentials and unmasked sensitive columns.
