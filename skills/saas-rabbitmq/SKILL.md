---
name: saas-rabbitmq
description: Use when an agent needs to inspect or operate RabbitMQ - confirm the node, vhost and user, read queues, exchanges, bindings and consumers, get or publish a reviewed message, call rabbitmqctl or the HTTP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# RabbitMQ

RabbitMQ is a message broker with queues, exchanges, bindings and streams. `rabbitmqctl`, `rabbitmq-diagnostics`, `rabbitmq-queues` and `rabbitmqadmin` manage the node and the HTTP API; the Management HTTP API on port 15672 exposes the same objects to applications. An agent confirms the node, vhost and user before reading or changing anything.

## When to use

- Confirm the node, vhost, user and permissions before any call.
- Read queues, exchanges, bindings, consumers, connections, channels, policies and cluster status.
- Get a bounded number of messages or inspect queue depth and consumer lag.
- Publish a reviewed message to a test queue or purge a queue after approval.
- Not for: deleting queues or exchanges, changing users or permissions, or purging a production queue without a human owner.

## Preconditions

- Credentials come from a RabbitMQ user and password in the environment or a local `.erlang.cookie`; never print passwords, the Erlang cookie, connection strings or message payloads containing personal data.
- Confirm the node and vhost first: `rabbitmq-diagnostics -q ping`, `rabbitmqctl cluster_status`, and `rabbitmqctl list_vhosts`.
- Least privilege: use a user with read permissions on the exact vhost and queues; prefer read-only for investigation; never use the `guest` user remotely or an administrator for routine reads.
- CLI: `rabbitmqctl`, `rabbitmq-diagnostics`, `rabbitmq-queues`, `rabbitmq-plugins` and `rabbitmqadmin` v2. API: Management HTTP API (`https://<host>:15672/api/...`) with HTTP Basic auth, and Prometheus metrics on port 15692.

## Commands

### CLI

```bash
rabbitmqctl version
rabbitmq-diagnostics -q ping
rabbitmq-diagnostics -q check_running
rabbitmqctl cluster_status
rabbitmqctl list_vhosts
rabbitmqctl list_queues -p <vhost> name messages consumers memory --formatter json
rabbitmqctl list_exchanges -p <vhost> name type
rabbitmqctl list_bindings -p <vhost>
rabbitmqctl list_consumers -p <vhost>
rabbitmqctl list_connections -p <vhost> name user peer_host state
rabbitmqctl list_channels -p <vhost>
rabbitmqctl list_users
rabbitmqctl list_permissions -p <vhost>
rabbitmqctl list_policies -p <vhost>
rabbitmq-queues quorum_status --vhost <vhost> <queue>
rabbitmq-plugins list -e
rabbitmqadmin --vhost <vhost> queues list
rabbitmqadmin --vhost <vhost> queues show --name <queue>
rabbitmqadmin --vhost <vhost> exchanges list
rabbitmqadmin --vhost <vhost> bindings list
rabbitmqadmin show overview
```

### API

```bash
# Management HTTP API: Basic auth; never echo the password.
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" "https://<host>:15672/api/overview"
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" "https://<host>:15672/api/vhosts"
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" "https://<host>:15672/api/queues/<vhost>?page_size=20"
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" "https://<host>:15672/api/queues/<vhost>/<queue>"
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" "https://<host>:15672/api/health/checks/alarms"
# Bounded get: read one message and requeue it.
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" -H "Content-Type: application/json" \
  -X POST "https://<host>:15672/api/queues/<vhost>/<queue>/get" \
  -d '{"count":1,"ackmode":"ack_requeue_true","encoding":"auto"}'
# Publish: read the exchange and routing key first; show the message and get approval.
curl -s -u "$RABBITMQ_USER:$RABBITMQ_PASSWORD" -H "Content-Type: application/json" \
  -X POST "https://<host>:15672/api/exchanges/<vhost>/<exchange>/publish" \
  -d '{"properties":{},"routing_key":"<key>","payload":"<payload>","payload_encoding":"string"}'
```

## Safety rules

- Never print secrets: no password, Erlang cookie, connection string or message payload containing personal data in output or logs.
- Least privilege: use a user with read permissions on the exact vhost and queues; prefer read-only for investigation; never use `guest` remotely or an administrator for routine work.
- Read before write: list/show, then show the queue, exchange, routing key and payload and get approval before publish, declare, purge or delete.
- Destructive calls (purge or delete a queue or exchange, delete a binding, change users, permissions or policies, close connections) need explicit confirmation and a named target.
- Bound every get with `count` and `ackmode`; never consume a full production queue or leave a consumer running.
- Treat message payloads as sensitive; redact personal data before quoting and never publish test data to a production exchange without an owner.

## Dirgha here

Dirgha gates each RabbitMQ call before it runs, records a signed receipt of the allowed or denied action, and scans users, permissions, policies and queues for over-broad access, missing TLS and unbounded consumers.
