---
name: saas-kafka
description: Use when an agent needs to inspect or operate Apache Kafka - confirm the cluster and topic, list topics and consumer groups, read bounded messages, produce a reviewed record, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Apache Kafka

Apache Kafka is a distributed event log for streaming data. The Kafka CLI tools (`kafka-topics.sh`, `kafka-console-consumer.sh`, `kafka-console-producer.sh`, `kafka-consumer-groups.sh`, `kafka-configs.sh`, `kafka-acls.sh`) and `kcat` read and change topics, consumer groups and ACLs; the Kafka protocol, AdminClient and REST Proxy expose the same operations to applications.

## When to use

- Confirm the cluster, bootstrap servers, security protocol and topic before any call.
- List and describe topics, partitions, offsets, consumer groups and lag.
- Read a bounded number of messages from a topic or inspect a schema.
- Produce a reviewed record to a test topic, or create a topic after explicit approval.
- Not for: deleting topics, resetting consumer group offsets, changing ACLs or producing to a production topic without a human owner.

## Preconditions

- Credentials come from the cluster's SASL credentials or TLS certificates in the environment; use `SASL_SSL` with a dedicated principal. Never print passwords, JAAS config, certificates or message payloads containing personal data.
- Confirm the cluster and topic first: `kafka-topics.sh --bootstrap-server <broker>:9093 --command-config <client.properties> --list` and `kafka-consumer-groups.sh --bootstrap-server <broker>:9093 --command-config <client.properties> --list`.
- Least privilege: use a principal with read access to the exact topics and consumer groups the task needs; prefer read-only for investigation; never use a cluster administrator principal for routine reads.
- CLI: Apache Kafka CLI tools (`kafka-topics.sh`, `kafka-console-consumer.sh`, `kafka-console-producer.sh`, `kafka-consumer-groups.sh`) and `kcat`. API: Kafka protocol (SASL_SSL), AdminClient, Producer/Consumer APIs and REST Proxy (`https://<rest-proxy-host>:8082/...`).

## Commands

### CLI

```bash
kafka-topics.sh --bootstrap-server <broker>:9093 --command-config <client.properties> --list
kafka-topics.sh --bootstrap-server <broker>:9093 --command-config <client.properties> \
  --describe --topic <topic>
kafka-console-consumer.sh --bootstrap-server <broker>:9093 --consumer.config <client.properties> \
  --topic <topic> --from-beginning --max-messages 10 --timeout-ms 10000
kafka-consumer-groups.sh --bootstrap-server <broker>:9093 --command-config <client.properties> --list
kafka-consumer-groups.sh --bootstrap-server <broker>:9093 --command-config <client.properties> \
  --describe --group <group>
kafka-configs.sh --bootstrap-server <broker>:9093 --command-config <client.properties> \
  --describe --entity-type topics --entity-name <topic>
kafka-acls.sh --bootstrap-server <broker>:9093 --command-config <client.properties> --list
kcat -b <broker>:9093 -X security.protocol=sasl_ssl -X sasl.mechanism=SCRAM-SHA-256 \
  -X sasl.username=<user> -X "sasl.password=$KAFKA_PASSWORD" -L
kcat -b <broker>:9093 -X security.protocol=sasl_ssl -X sasl.mechanism=SCRAM-SHA-256 \
  -X sasl.username=<user> -X "sasl.password=$KAFKA_PASSWORD" -C -t <topic> -c 10 -o beginning
# Writes: read the topic and schema first; show the record and get approval.
kafka-console-producer.sh --bootstrap-server <broker>:9093 --producer.config <client.properties> \
  --topic test.<topic> <<< '{"<field>":"<value>"}'
```

### API

```bash
# REST Proxy: use a scoped principal; never echo credentials.
curl -s -H "Accept: application/vnd.kafka.json.v2+json" \
  "https://<rest-proxy-host>:8082/topics"
curl -s -H "Accept: application/vnd.kafka.json.v2+json" \
  "https://<rest-proxy-host>:8082/topics/<topic>/partitions"
# Produce to a test topic: read the schema first; show the record and get approval.
curl -s -H "Content-Type: application/vnd.kafka.json.v2+json" \
  -X POST "https://<rest-proxy-host>:8082/topics/test.<topic>" \
  -d '{"records":[{"value":{"<field>":"<value>"}}]}'
# Consumer group lag through the Admin API is read with kafka-consumer-groups.sh; see CLI.
```

## Safety rules

- Never print secrets: no password, JAAS config, certificate, SASL credentials or message payloads containing personal data in output or logs.
- Least privilege: use a principal with read access to the exact topics and consumer groups the task needs; prefer read-only for investigation; never use a cluster administrator principal for routine reads.
- Read before write: read the topic, schema and consumer group, then produce or create. Show the cluster, topic, partition, key and payload and get approval before producing.
- Destructive calls (delete a topic, reset consumer group offsets, change ACLs, alter replication or retention) need explicit confirmation and a named target.
- Bound every consume with `--max-messages`, `--timeout-ms` and a specific topic; never consume a full production topic or leave a consumer running.
- Treat message payloads as sensitive; redact personal data before quoting and never produce test data to a production topic without an owner.

## Dirgha here

Dirgha gates each Kafka call before it runs, records a signed receipt of the allowed or denied action, and scans cluster ACLs and producers for over-broad principals, unapproved topic changes and payloads that carry secrets or personal data.
