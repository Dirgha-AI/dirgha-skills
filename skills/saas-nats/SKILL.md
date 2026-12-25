---
name: saas-nats
description: Use when an agent needs to inspect or operate NATS - confirm the server, account and context, read streams, consumers, KV and server state, publish or request a reviewed message, call the nats CLI or monitoring API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# NATS

NATS is a messaging system with core publish-subscribe, request-reply and JetStream persistence. The `nats` CLI manages streams, consumers, key-value buckets and contexts; the monitoring HTTP endpoints on port 8222 expose server, connection and JetStream state. An agent confirms the server, account and context before reading or changing anything.

## When to use

- Confirm the server, account, context and subject before any call.
- Read server info, account limits, streams, consumers, KV buckets and JetStream state.
- Read a bounded message or subscribe with a count limit for an investigation.
- Publish or request a reviewed message, or create a stream after approval.
- Not for: deleting streams or KV buckets, purging a stream, or changing accounts or users without a human owner.

## Preconditions

- Credentials come from a NATS context (`nats context select`) with a user/password, NKey or credentials file; never print passwords, NKeys, credentials files or message payloads containing personal data.
- Confirm the context and server first: `nats context info`, `nats server list`, and `nats account info`.
- Least privilege: use a user with subscribe and publish permissions on the exact subjects and streams; prefer read-only for investigation; never use the system account for routine work.
- CLI: `nats` (`nats --version`). API: NATS protocol on port 4222 (TLS 4222/4443), WebSocket on 8080, the monitoring HTTP endpoints on port 8222 (`/varz`, `/connz`, `/routez`, `/subsz`, `/jsz`, `/healthz`) and the JetStream API subjects (`$JS.API.*`).

## Commands

### CLI

```bash
nats --version
nats context ls
nats context info
nats server list
nats server info
nats server check connection
nats server check jetstream
nats account info
nats stream ls
nats stream info <stream>
nats stream report
nats consumer ls <stream>
nats consumer info <stream> <consumer>
nats stream get <stream> <sequence>
nats sub <subject> --count 1
nats kv ls
nats kv get <bucket> <key>
# Writes: read the stream or subject first; show the message and get approval.
nats pub <subject> '<payload>'
nats req <subject> '<payload>'
nats stream add <stream>
```

### API

```bash
# Monitoring HTTP endpoints: read-only server and JetStream state.
curl -s "http://<host>:8222/varz"
curl -s "http://<host>:8222/connz?limit=20"
curl -s "http://<host>:8222/jsz?streams=true&consumers=true"
curl -s "http://<host>:8222/healthz"
# JetStream API is request-reply on $JS.API.* subjects; bound the reply.
nats req '$JS.API.INFO' ''
nats req '$JS.API.STREAM.LIST' ''
nats req '$JS.API.STREAM.INFO.<stream>' ''
nats req '$JS.API.CONSUMER.LIST.<stream>' ''
# Writes: read the stream and consumer first; show the change and get approval.
nats stream purge <stream>
nats stream rm <stream>
```

## Safety rules

- Never print secrets: no password, NKey, credentials file, token or message payload containing personal data in output or logs.
- Least privilege: use a user with permissions on the exact subjects and streams; prefer read-only for investigation; never use the system account for routine work.
- Read before write: stream info, consumer info and a bounded read first, then show the subject, stream and payload and get approval before publish, request, add or purge.
- Destructive calls (purge or delete a stream or consumer, delete a KV key or bucket, change accounts or users) need explicit confirmation and a named target.
- Bound every subscribe with `--count` and a timeout; never leave a subscriber running or consume a full production stream.
- Treat message payloads as sensitive; redact personal data before quoting and never publish test data to a production subject without an owner.

## Dirgha here

Dirgha gates each NATS call before it runs, records a signed receipt of the allowed or denied action, and scans accounts, subjects, streams and consumers for over-broad permissions, missing TLS and unbounded subscriptions.
