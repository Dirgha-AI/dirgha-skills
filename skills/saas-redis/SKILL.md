---
name: saas-redis
description: Use when an agent needs to inspect or operate Redis - confirm the instance and ACL user, read keys and server info, inspect memory and slowlog, call the Redis API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Redis

Redis is an in-memory data store used for caching, queues, sessions and real-time data. `redis-cli` connects over RESP (TCP 6379 or TLS 6380) and runs commands such as `INFO`, `SCAN`, `GET`, `TTL`, `MEMORY USAGE`, `SLOWLOG` and `ACL LIST`; Redis client libraries and the Redis Cloud API expose the same operations to applications.

## When to use

- Confirm the instance, database, ACL user and TLS settings before any call.
- Read server info, keyspace statistics, key values and TTLs, memory usage and slowlog.
- Inspect ACL users, client connections and replication status.
- Set or delete a key, or change a TTL, after review and explicit approval.
- Not for: running `FLUSHDB` or `FLUSHALL`, changing `CONFIG`, deleting production keys or changing ACLs without a human owner.

## Preconditions

- Credentials come from a dedicated Redis ACL user and password in the environment; use TLS (`--tls --cacert <ca-file>`) in production. Never print passwords, ACL secrets, key values containing personal data or session tokens.
- Confirm the instance and user first: `redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" PING` and `ACL WHOAMI`.
- Least privilege: use an ACL user with read access to the exact key patterns and commands the task needs; prefer read-only for investigation; never use the `default` user or an administrator for routine reads.
- CLI: `redis-cli` (`redis-cli --help`). API: RESP over TCP/TLS and Redis client libraries; Redis Cloud API (`https://api.redislabs.com/v1/...`) for Cloud accounts, authenticated with an account key and a user secret key.

## Commands

### CLI

```bash
redis-cli --version
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" PING
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" ACL WHOAMI
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" INFO server
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" DBSIZE
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" \
  --scan --pattern '<prefix>:*' --count 100
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" TYPE <key>
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" TTL <key>
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" MEMORY USAGE <key>
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" SLOWLOG GET 10
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" ACL LIST
# Writes: read the key first; show the change and get approval.
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" \
  SET <key> '<value>' EX 3600
redis-cli -h <host> -p 6380 --tls --cacert <ca-file> --user <user> --pass "$REDIS_PASSWORD" DEL <key>
```

### API

```bash
# Redis Cloud API: account key plus user secret key; never echo either.
curl -s -H "x-api-key: $REDIS_CLOUD_ACCOUNT_KEY" -H "x-api-secret-key: $REDIS_CLOUD_SECRET_KEY" \
  -H "Accept: application/json" "https://api.redislabs.com/v1/subscriptions"
curl -s -H "x-api-key: $REDIS_CLOUD_ACCOUNT_KEY" -H "x-api-secret-key: $REDIS_CLOUD_SECRET_KEY" \
  -H "Accept: application/json" "https://api.redislabs.com/v1/subscriptions/<subscription-id>/databases"
# RESP over TLS: use a client library with a dedicated ACL user and bounded scans.
python3 -c '
import os, redis
client = redis.Redis(host="<host>", port=6380, ssl=True, ssl_ca_certs="<ca-file>",
                     username="<user>", password=os.environ["REDIS_PASSWORD"], decode_responses=True)
print(client.ping(), client.info("server").get("redis_version"))
for key in client.scan_iter(match="<prefix>:*", count=100):
    print(key, client.type(key), client.ttl(key))
    break
'
```

## Safety rules

- Never print secrets: no password, ACL secret, session token or key value containing personal data in output or logs.
- Least privilege: use an ACL user with read access to the exact key patterns and commands the task needs; prefer read-only for investigation; never use the `default` user or an administrator for routine reads.
- Read before write: read the key type, value and TTL, then set, expire or delete. Show the instance, key, value and TTL and get approval before writing.
- Destructive calls (`FLUSHDB`, `FLUSHALL`, `DEL` on production keys, `CONFIG SET`, `ACL SETUSER`, `SHUTDOWN`) erase data or change server behavior; they need explicit confirmation and a named target.
- Never run `KEYS *` or `MONITOR` on a production instance; use `SCAN` with `MATCH` and `COUNT`, and bound every read.
- Treat cached values, sessions and tokens as sensitive; redact before sharing and never copy production keys into a test instance or conversation.

## Dirgha here

Dirgha gates each Redis call before it runs, records a signed receipt of the allowed or denied action, and scans ACL users and server config for over-broad permissions, dangerous commands and keys without a TTL.
