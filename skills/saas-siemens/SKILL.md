---
name: saas-siemens
description: Use when an agent needs to inspect or operate Siemens TIA Portal or S7 PLCs - confirm the CPU and interface, read diagnostics and data blocks with snap7, review TIA Portal Openness changes, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Siemens TIA Portal and S7

Siemens S7-1200, S7-1500 and S7-300/400 PLCs expose the S7 protocol over ISO-on-TCP port 102; `python-snap7` reads CPU info, diagnostics, data blocks and I/O areas, and TIA Portal Openness is the .NET API for project automation. TIA Portal itself is a Windows engineering tool; there is no first-party CLI for S7 reads.

## When to use

- Confirm the CPU model, firmware, IP, rack/slot and PUT/GET or OPC UA access before any call.
- Read CPU info, order number, diagnostics, data blocks, inputs, outputs and merker areas.
- Read a bounded data block or tag for a reviewed operational task.
- Write a data block, I/O area or TIA Portal project change after review and explicit approval.
- Not for: writing control outputs, changing safety logic, downloading to a production PLC or editing a TIA project without a human owner at the e-stop.

## Preconditions

- Credentials come from the PLC network and any configured S7 protection or OPC UA user; snap7 uses the S7 protocol with no built-in auth. Never print passwords, certificates, private keys or production process data.
- Confirm the CPU and connection first: `python3 -c 'import snap7; c = snap7.client.Client(); c.connect("<plc-ip>", 0, 1); print(c.get_cpu_info(), c.get_order_code())'`.
- Least privilege: use a read-only connection for inspection; enable PUT/GET only on a test PLC; use a test project for TIA Portal Openness; never use a production PLC for tests; never disable safety.
- CLI: `python-snap7` (`pip install python-snap7`) or TIA Portal Openness via .NET. API: S7 protocol over TCP 102, S7-1500 OPC UA server and TIA Portal Openness (`Siemens.Engineering`).

## Commands

### CLI

```bash
python3 -c '
import snap7
client = snap7.client.Client()
client.connect("<plc-ip>", 0, 1)
print("connected:", client.get_connected())
print("cpu:", client.get_cpu_info())
print("order:", client.get_order_code())
client.disconnect()
'
python3 -c '
import snap7
from snap7.util import get_int, get_real
client = snap7.client.Client()
client.connect("<plc-ip>", 0, 1)
data = client.db_read(1, 0, 8)
print("db1.int:", get_int(data, 0), "db1.real:", get_real(data, 4))
client.disconnect()
'
```

### API

```bash
# snap7: read a bounded area, then write only after review and approval.
python3 -c '
import snap7
from snap7.types import Areas
client = snap7.client.Client()
client.connect("<plc-ip>", 0, 1)
data = client.read_area(Areas.DB, 1, 0, 4)
print("db1 bytes:", data.hex())
client.disconnect()
'
# TIA Portal Openness: read a project and list devices without downloading; run on a test project.
powershell -NoProfile -Command '
Add-Type -Path "<TIA_PORTAL_PUBLIC_API>\Siemens.Engineering.dll"
$tia = New-Object Siemens.Engineering.TiaPortal([Siemens.Engineering.TiaPortalMode]::WithoutUserInterface)
$project = $tia.Projects.Open("<project-path>")
$project.Devices | ForEach-Object { $_.Name }
$project.Close()
$tia.Dispose()
'
```

## Safety rules

- Never print secrets: no password, certificate, private key, safety configuration or production process data in output or logs.
- Least privilege: use a read-only connection for inspection; enable PUT/GET only on a test PLC; use a test project for TIA Portal Openness; never use a production PLC for tests; never disable safety.
- Read before write: read the CPU, data block or tag, then act. Show the PLC, block, address, value and process impact and get approval before any write or download.
- Destructive calls (write a data block or I/O, download to a PLC, change safety logic, delete a project) can move machinery or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every read and write with a block address, a byte count and a timeout; never scan the full PLC memory or leave a connection open.
- Treat process data and project files as sensitive; never connect a test client to a production PLC without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each Siemens S7 or TIA Portal action before it runs, records a signed receipt of the allowed or denied action, and scans PLC connections, data-block writes and project changes for unapproved downloads, safety-logic edits and production access without an owner.
