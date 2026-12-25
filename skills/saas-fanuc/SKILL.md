---
name: saas-fanuc
description: Use when an agent needs to inspect or operate FANUC robots - confirm the controller and interface, read state, positions, registers and I/O, run a reviewed program, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# FANUC

FANUC R-30iB and newer controllers expose robot data through the FANUC Robot Interface option (Windows .NET module over Ethernet), the CGTP web server on port 80 or 3080 on newer firmware, PCDK, KAREL and TP programs, and fieldbus options such as EtherNet/IP, PROFINET and Modbus TCP. Robot Interface reads I/O, positions, registers, system variables, KAREL variables, program status and alarms, and writes I/O, registers and variables; it does not transfer files (use FTP or HTTP).

## When to use

- Confirm the controller model, firmware, interface option and robot cell before any call.
- Read robot state, alarms, mode, position, joints, registers and I/O.
- List programs and read controller variables through CGTP or the Robot Interface.
- Run a reviewed program or write a register or I/O after approval.
- Not for: running a production program, writing motion or safety I/O, or changing payload or safety settings without a human owner at the e-stop.

## Preconditions

- Credentials come from the controller's HTTP Basic or API key configuration or the Robot Interface account; CGTP may be unauthenticated on a trusted network. Never print passwords, API keys or production data.
- Confirm the controller and interface first: `ping <robot-ip>`, `nc -vz <robot-ip> 80` or `nc -vz <robot-ip> 3080`, and read the controller's interface option list.
- Least privilege: use a read-only account or read-only endpoints for inspection; use ROBOGUIDE or a test cell for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- CLI: no first-party FANUC CLI; use `curl` against CGTP, the FANUC Robot Interface .NET SDK or a wrapper library. API: CGTP HTTP endpoints (`http://<robot-ip>:80/...` or `:3080`), FANUC Robot Interface (`FRRJIF.Core`) and fieldbus (EtherNet/IP, PROFINET, Modbus TCP).

## Commands

### CLI

```bash
ping -c 1 <robot-ip>
nc -vz -w 3 <robot-ip> 80
nc -vz -w 3 <robot-ip> 3080
curl -s --max-time 5 "http://<robot-ip>/" | head -c 500
curl -s --max-time 5 -u "$FANUC_USER:$FANUC_PASSWORD" "http://<robot-ip>/" | head -c 500
```

### API

```bash
# FANUC Robot Interface .NET (FRRJIF.Core): read-only refresh, then disconnect.
# Build this as a small .NET console app referencing RobotInterfaceDotNet.dll and bridgeRobotIF.dll.
cat > <read_robot.cs> <<'EOF'
using System;
using FRRJIF;
var core = new Core();
var table = core.DataTable;
var alarm = table.AddAlarm(FRIF_DATA_TYPE.ALARM_CURRENT, 1, 0);
core.Connect("<robot-ip>");
table.Refresh();
Console.WriteLine($"alarm={alarm}");
core.Disconnect();
EOF
# CGTP: confirm the web server responds before any program or register call.
curl -s --max-time 5 "http://<robot-ip>/" | head -c 500
# Fieldbus: read I/O through the PLC or gateway that owns the interlock; never write safety I/O directly.
```

## Safety rules

- Never print secrets: no password, API key, safety configuration, program contents or production data in output or logs.
- Least privilege: use a read-only account or read-only endpoints for inspection; use ROBOGUIDE or a test cell for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- Read before write: read the controller state, alarm, register or I/O, then act. Show the controller, program, register or I/O change and expected motion and get approval before any write.
- Destructive calls (run a program, write an I/O or register, change payload or safety settings, clear an alarm) can move a robot or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every connection and read with a timeout and a data allowlist; Robot Interface supports a limited number of concurrent connections, so close sessions cleanly.
- Treat robot state and program files as sensitive; never connect a test client to a production controller without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each FANUC call before it runs, records a signed receipt of the allowed or denied action, and scans controller connections, register writes and program runs for unapproved motion, safety I/O changes and production access without an owner.
