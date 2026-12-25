---
name: saas-mqtt
description: Use when an agent needs to inspect or operate MQTT - confirm the broker and TLS settings, subscribe to bounded topics, publish reviewed messages, inspect retained topics, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# MQTT

MQTT is a publish-subscribe messaging protocol for IoT, telemetry and OT devices. Brokers accept connections over TCP 1883 or TLS 8883 and WebSocket 9001; `mosquitto_sub` and `mosquitto_pub` are the reference CLI clients, and `paho-mqtt` and MQTT.js are common client libraries.

## When to use

- Confirm the broker host, port, TLS settings, client ID and topic namespace before any call.
- Subscribe to a bounded topic filter for a short window and read telemetry.
- Inspect retained messages and topic trees.
- Publish a reviewed message to a test or command topic after explicit approval.
- Not for: publishing to command, actuator or firmware topics, clearing retained messages or changing broker ACLs without a human owner and an e-stop.

## Preconditions

- Credentials come from a dedicated MQTT user and password or client certificate in the environment; use TLS on port 8883 with a pinned CA. Never print passwords, private keys, certificates or device payloads containing personal data.
- Confirm the broker and TLS first: `mosquitto_sub -h <broker> -p 8883 --cafile <ca-file> -u <user> -P "$MQTT_PASSWORD" -t '$SYS/broker/version' -C 1 -W 5`.
- Least privilege: use a read-only MQTT user and a topic ACL scoped to the exact topics the task needs; never use an administrator or device-provisioning account for routine reads.
- CLI: Eclipse Mosquitto clients (`mosquitto_sub --help`, `mosquitto_pub --help`). API: MQTT 3.1.1 or 5.0 over TLS (`mqtts://<broker>:8883`) with `paho-mqtt` or MQTT.js.

## Commands

### CLI

```bash
mosquitto_sub --help
mosquitto_pub --help
mosquitto_sub -h <broker> -p 8883 --cafile <ca-file> -u <user> -P "$MQTT_PASSWORD" \
  -t '$SYS/broker/version' -C 1 -W 5 -v
mosquitto_sub -h <broker> -p 8883 --cafile <ca-file> -u <user> -P "$MQTT_PASSWORD" \
  -t 'sensors/<site>/+/telemetry' -C 10 -W 30 -v
mosquitto_sub -h <broker> -p 8883 --cafile <ca-file> -u <user> -P "$MQTT_PASSWORD" \
  -t 'devices/<device-id>/status' -C 1 -W 5 -v
# Writes: read the topic and current state first; show the message and get approval.
mosquitto_pub -h <broker> -p 8883 --cafile <ca-file> -u <user> -P "$MQTT_PASSWORD" \
  -t 'test/<site>/<device-id>' -q 1 -m '{"<field>":"<value>"}'
```

### API

```bash
# paho-mqtt: TLS, dedicated user, bounded subscription; never echo credentials.
python3 -c '
import os, time, paho.mqtt.client as mqtt
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="inspect-<id>")
client.username_pw_set(os.environ["MQTT_USER"], os.environ["MQTT_PASSWORD"])
client.tls_set(ca_certs="<ca-file>")
received = []
client.on_message = lambda c, u, msg: received.append((msg.topic, msg.payload.decode()))
client.connect("<broker>", 8883, keepalive=30)
client.subscribe("sensors/<site>/+/telemetry", qos=1)
client.loop_start()
time.sleep(5)
client.loop_stop()
client.disconnect()
print(received[:10])
'
# MQTT over WebSocket: same broker on port 9001 with TLS.
python3 -c '
import os, paho.mqtt.client as mqtt
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, transport="websockets")
client.username_pw_set(os.environ["MQTT_USER"], os.environ["MQTT_PASSWORD"])
client.tls_set(ca_certs="<ca-file>")
client.connect("<broker>", 9001, keepalive=30)
client.disconnect()
'
```

## Safety rules

- Never print secrets: no passwords, private keys, certificates or device payloads containing personal data in output or logs.
- Least privilege: use a read-only MQTT user and a topic ACL scoped to the exact topics the task needs; never use an administrator or device-provisioning account for routine reads.
- Read before write: read the topic, retained state and device status, then publish. Show the broker, topic, QoS, retain flag and payload and get approval before publishing.
- Destructive calls (publish to a command or actuator topic, clear a retained message, change broker ACLs, disconnect a device) can move machinery or break telemetry; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every subscription with a message count (`-C`), a timeout (`-W`) and a specific topic filter; never subscribe to `#` on a production broker or leave a client connected.
- Treat telemetry and device data as operational data; redact before sharing and never publish a test message to a production command topic without an owner.

## Dirgha here

Dirgha gates each MQTT publish before it runs, records a signed receipt of the allowed or denied action, and scans broker configuration for anonymous access, wildcard subscriptions and command-topic publishes without an owner.
