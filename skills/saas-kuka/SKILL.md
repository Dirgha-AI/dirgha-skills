---
name: saas-kuka
description: Use when an agent needs to inspect or operate KUKA robots - confirm the controller and interface, read state through Ethernet KRL, RSI or FRI, run a reviewed program, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# KUKA

KUKA KRC4 and KRC5 controllers and Sunrise cabinets expose robot data through KUKA.Ethernet KRL XML (TCP, default ports 54600-54615), KUKA.RobotSensorInterface (RSI, UDP 49152), KUKA.Sunrise.FRI (Fast Robot Interface, UDP 30200 by default), KUKA Connect and the Sunrise Java SDK; `kuka_eki` and ROS-Industrial `kuka_experimental` wrap the interfaces. No first-party CLI exists; use `nc`, a socket script or a controller SDK.

## When to use

- Confirm the controller model, KSS or Sunrise version, interface package and cell before any call.
- Read robot state, position, joints, I/O and program status through Ethernet KRL, RSI or FRI.
- Send a reviewed XML request to a test controller or simulator.
- Start, stop or write a variable or I/O after review and explicit approval.
- Not for: moving a production robot, writing motion or safety I/O, or changing RSI or FRI cycle data without a human owner at the e-stop.

## Preconditions

- Credentials come from the controller network and any configured user account; Ethernet KRL, RSI and FRI have no built-in auth. Never print passwords, safety configuration or production data.
- Confirm the controller and interface first: `ping <robot-ip>`, `nc -vz <robot-ip> 54600`, and read the installed technology packages on the controller.
- Least privilege: use a read-only XML endpoint or simulator for inspection; use a test cell for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- CLI: no first-party KUKA CLI; use `nc`, a socket script, `kuka_eki` or a controller SDK. API: KUKA.Ethernet KRL XML (TCP 54600-54615), KUKA.RobotSensorInterface (UDP 49152), KUKA.Sunrise.FRI (UDP 30200) and the Sunrise Java SDK.

## Commands

### CLI

```bash
ping -c 1 <robot-ip>
nc -vz -w 3 <robot-ip> 54600
nc -vz -w 3 <robot-ip> 49152
# Ethernet KRL: send a bounded XML request to a test controller and read the reply.
python3 -c '
import socket
xml = b"<Robot><Read><Var>AXIS_ACT</Var></Read></Robot>"
with socket.create_connection(("<robot-ip>", 54600), timeout=5) as s:
    s.sendall(xml)
    print(s.recv(4096).decode("utf-8", "replace"))
'
```

### API

```bash
# Ethernet KRL XML: confirm the XML schema on the controller before sending a request.
python3 -c '
import socket
request = b"<Robot><Read><Var>AXIS_ACT</Var></Read></Robot>"
with socket.create_connection(("<robot-ip>", 54600), timeout=5) as s:
    s.sendall(request)
    print(s.recv(4096).decode("utf-8", "replace"))
'
# RSI: receive a bounded UDP packet on the configured port; never send motion commands without an owner.
python3 -c '
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("0.0.0.0", 49152))
s.settimeout(5)
data, addr = s.recvfrom(4096)
print(addr, data[:200])
s.close()
'
# FRI: connect with the Sunrise Java SDK or a ROS 2 FRI client on UDP 30200; read state only.
```

## Safety rules

- Never print secrets: no password, safety configuration, program contents or production data in output or logs.
- Least privilege: use a read-only XML endpoint or simulator for inspection; use a test cell for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- Read before write: read the controller state, variable or I/O, then act. Show the controller, program, variable or I/O change and expected motion and get approval before any write.
- Destructive calls (start or stop a program, write an I/O or variable, send RSI or FRI motion data, change safety settings) can move a robot or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every connection, packet and session with a timeout and a data allowlist; never leave an XML server, RSI or FRI session running.
- Treat robot state and program files as sensitive; never connect a test client to a production controller without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each KUKA call before it runs, records a signed receipt of the allowed or denied action, and scans Ethernet KRL, RSI and FRI traffic for unapproved motion, safety I/O changes and production access without an owner.
