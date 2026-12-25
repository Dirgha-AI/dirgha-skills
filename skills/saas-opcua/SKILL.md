---
name: saas-opcua
description: Use when an agent needs to inspect or operate OPC UA - confirm the endpoint and security policy, browse the address space, read and write nodes, subscribe to changes, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OPC UA

OPC UA (IEC 62541) is an industrial interoperability standard for PLCs, SCADA, sensors and MES systems. Clients connect to an endpoint (`opc.tcp://<host>:4840`), open a secure channel and session, browse the address space, and read, write, call methods or subscribe to nodes; `asyncua` (`uaclient`) and `open62541` are common open-source client libraries.

## When to use

- Confirm the endpoint URL, security policy, security mode and user identity before any call.
- Browse the address space and read node values, attributes and references.
- Subscribe to a bounded set of nodes for a short window.
- Write a node value or call a method after review and explicit approval.
- Not for: writing control setpoints, calling actuator methods, changing safety limits or disabling security on a production line without a human owner and an e-stop.

## Preconditions

- Credentials come from a dedicated OPC UA user or certificate in the environment; use `SignAndEncrypt` with `Basic256Sha256` or stronger in production. Never print passwords, private keys, certificates or process data.
- Confirm the endpoint and security first: `uaclient -u opc.tcp://<host>:4840` (interactive shell) or a `get_endpoints()` call that lists security policies and modes.
- Least privilege: use a read-only OPC UA user for inspection; never use anonymous access or `SecurityPolicy.None` in production; never use an administrator or maintenance account for routine reads.
- CLI: `uaclient` from `asyncua` (`pip install asyncua`) or the `open62541` client examples. API: OPC UA Binary over TCP (`opc.tcp://<host>:4840`) with the `asyncua` or `open62541` client libraries.

## Commands

### CLI

```bash
# asyncua ships uaclient: connect, browse and read from an interactive shell.
python3 -m pip install asyncua
uaclient -u opc.tcp://<host>:4840
# Inside uaclient: browse the root, read a node, then exit.
# root = await client.get_root_node(); print(await root.get_children())
# node = client.get_node("ns=2;s=<node-id>"); print(await node.read_value())
```

### API

```bash
# asyncua: secure endpoint, read-only user, bounded reads; never echo credentials.
python3 -c '
import asyncio, os
from asyncua import Client, ua
async def main():
    url = "opc.tcp://<host>:4840"
    async with Client(url=url) as client:
        client.set_user(os.environ["OPCUA_USER"])
        client.set_password(os.environ["OPCUA_PASSWORD"])
        endpoints = await client.get_endpoints()
        print([(e.EndpointUrl, e.SecurityPolicyUri) for e in endpoints])
        node = client.get_node("ns=2;s=<node-id>")
        print(await node.read_value())
        print(await node.read_attribute(ua.AttributeIds.Value))
asyncio.run(main())
'
```

## Safety rules

- Never print secrets: no passwords, private keys, certificates or process data in output or logs.
- Least privilege: use a read-only OPC UA user for inspection; never use anonymous access or `SecurityPolicy.None` in production; never use an administrator or maintenance account for routine reads.
- Read before write: read the node, its data type, access level and current value, then write or call. Show the endpoint, node ID, value and process impact and get approval before any write.
- Destructive calls (write a setpoint, call an actuator method, change a safety limit, disable a security policy) can move machinery or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every subscription and browse with a node allowlist, a sampling interval and a duration; never subscribe to the whole address space or leave a subscription running.
- Treat process values and alarms as operational data; redact before sharing and never connect a test client to a production PLC without an owner.

## Dirgha here

Dirgha gates each OPC UA call before it runs, records a signed receipt of the allowed or denied action, and scans endpoints for anonymous access, weak security policies and writes to control nodes without an owner.
