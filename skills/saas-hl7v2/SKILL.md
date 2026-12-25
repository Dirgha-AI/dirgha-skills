---
name: saas-hl7v2
description: Use when an agent needs to inspect or operate HL7 v2 - confirm the interface and MLLP endpoint, parse and validate messages, read segments and fields, send a reviewed message, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# HL7 v2

HL7 v2 is the dominant healthcare messaging standard for ADT, orders, results and billing. Messages are pipe-delimited ER7 text carried over MLLP (TCP port 2575, framed by 0x0B and 0x1C 0x0D) or files; `hl7apy` is a Python library for parsing, validating and building messages, and interface engines route them between systems.

## When to use

- Confirm the interface, message type, version and MLLP endpoint before any call.
- Parse and validate an HL7 v2 message, read segments and fields, and inspect the message structure.
- Build a reviewed ADT, ORM or ORU message and send it to a test interface.
- Not for: sending messages to a production interface, changing patient identifiers or orders, or exporting PHI without a human owner.

## Preconditions

- Credentials come from the interface's TLS certificate or VPN in the environment; HL7 v2 itself has no auth. Never print certificates, private keys, patient identifiers or clinical data.
- Confirm the interface and message first: parse the message with `hl7apy` and check `MSH-9` (message type), `MSH-12` (version) and `MSH-3`/`MSH-5` (sending/receiving applications).
- Least privilege: use a test interface and synthetic messages for development; use a read-only or test feed for inspection; never connect a test client to a production MLLP port without an owner.
- CLI: no first-party CLI; use the `hl7apy` Python library (`pip install hl7apy`) or a short Python script. API: HL7 v2 ER7 over MLLP (TCP 2575) and the `hl7apy` parser and validator.

## Commands

### CLI

```bash
python3 -m pip install hl7apy
python3 -c '
from hl7apy.parser import parse_message
msg = parse_message(open("<message.hl7>").read())
print(msg.msh.msh_9.to_er7(), msg.msh.msh_12.to_er7())
for segment in msg.children:
    print(segment.name, segment.to_er7())
'
python3 -c '
from hl7apy.parser import parse_message
from hl7apy.validation import Validator
msg = parse_message(open("<message.hl7>").read())
print(Validator.validate(msg))
'
# MLLP send to a test interface: frame with 0x0B ... 0x1C 0x0D and read the ACK.
python3 -c '
import socket
payload = open("<message.hl7>", "rb").read()
with socket.create_connection(("<host>", 2575), timeout=10) as s:
    s.sendall(b"\x0b" + payload + b"\x1c\x0d")
    print(s.recv(4096).decode("latin-1"))
'
```

### API

```bash
# hl7apy: build a reviewed ADT^A01 message and validate it before sending.
python3 -c '
from hl7apy.core import Message
from hl7apy.validation import Validator
msg = Message("ADT_A01", version="2.5")
msg.msh.msh_3 = "<sending-app>"
msg.msh.msh_5 = "<receiving-app>"
msg.msh.msh_9 = "ADT^A01^ADT_A01"
msg.pid.pid_3 = "<patient-id>"
msg.pv1.pv1_2 = "<patient-class>"
print(Validator.validate(msg))
print(msg.to_er7())
'
# Read a message from a file and extract fields without printing PHI.
python3 -c '
from hl7apy.parser import parse_message
msg = parse_message(open("<message.hl7>").read())
print("type:", msg.msh.msh_9.to_er7(), "version:", msg.msh.msh_12.to_er7())
print("segments:", [s.name for s in msg.children])
'
```

## Safety rules

- Never print secrets or PHI: no certificates, private keys, patient name, MRN, date of birth, address or clinical data in output or logs.
- Least privilege: use a test interface and synthetic messages for development; use a read-only or test feed for inspection; never connect a test client to a production MLLP port without an owner.
- Read before write: parse and validate the message, check the sending and receiving applications, then send. Show the message type, control ID, patient context and destination and get approval before sending.
- Destructive calls (send a message to a production interface, change a patient identifier or order, replay a message) need explicit confirmation, a named target and a human owner.
- Bound every read and send with a message count, a timeout and a test endpoint; never replay a production message stream or export PHI into a conversation or an unapproved file.
- Treat all HL7 v2 messages as protected health information; log only message type, control ID and status, redact before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each HL7 v2 send before it runs, records a signed receipt of the allowed or denied action, and scans messages and interfaces for unvalidated payloads, PHI leaving the boundary and production sends without an owner.
