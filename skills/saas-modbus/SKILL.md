---
name: saas-modbus
description: Use when an agent needs to inspect or operate Modbus - confirm the unit ID, transport and register map, read coils and registers with mbpoll or pymodbus, write a reviewed value, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Modbus

Modbus is an industrial protocol for PLCs, meters, drives and sensors over TCP (port 502), RTU serial or TLS. `mbpoll` is a command-line master for reads and writes; `pymodbus` is a Python client for TCP, RTU and TLS; register maps define whether an address is a coil, discrete input, input register or holding register.

## When to use

- Confirm the unit ID, transport, port, register map and address base (0-based or 1-based) before any call.
- Read coils, discrete inputs, input registers and holding registers with `mbpoll` or `pymodbus`.
- Read a bounded block for a reviewed operational task.
- Write a coil or register after review and explicit approval.
- Not for: writing control coils or setpoint registers, changing drive parameters or safety limits on a production line without a human owner and an e-stop.

## Preconditions

- Credentials come from the device network and any Modbus TLS certificate or gateway account; Modbus TCP and RTU have no built-in auth. Never print passwords, certificates, private keys or process data.
- Confirm the endpoint and register map first: `mbpoll -m tcp -a <unit> -r <start> -c 1 -t 4 <host>` and the device's register map.
- Least privilege: use a read-only gateway or read-only register block for inspection; use a test device or simulator for writes; never use a production PLC for tests; never disable interlocks.
- CLI: `mbpoll` (`apt install mbpoll` or build from source) or `pymodbus` (`pip install pymodbus`). API: Modbus TCP (port 502), Modbus RTU over serial and Modbus TLS via `pymodbus`.

## Commands

### CLI

```bash
mbpoll -h
mbpoll -m tcp -a <unit> -r <start> -c 10 -t 4 <host>
mbpoll -m tcp -a <unit> -r <start> -c 10 -t 3 <host>
mbpoll -m tcp -a <unit> -r <start> -c 8 -t 0 <host>
mbpoll -m rtu -b 9600 -d 8 -s 1 -p none -a <unit> -r <start> -c 10 -t 4 /dev/ttyUSB0
```

### API

```bash
# pymodbus: read holding registers and coils; never echo credentials or process data.
python3 -c '
from pymodbus.client import ModbusTcpClient
client = ModbusTcpClient("<host>", port=502)
client.connect()
holding = client.read_holding_registers(<start>, count=10, slave=<unit>)
coils = client.read_coils(<start>, count=8, slave=<unit>)
print("holding:", holding.registers)
print("coils:", coils.bits[:8])
client.close()
'
# pymodbus: write a reviewed register or coil only after reading it and getting approval.
python3 -c '
from pymodbus.client import ModbusTcpClient
client = ModbusTcpClient("<host>", port=502)
client.connect()
print(client.write_register(<address>, <value>, slave=<unit>))
client.close()
'
# Modbus TLS: pass the certificate and key paths from the environment; never print them.
python3 -c '
from pymodbus.client import ModbusTlsClient
client = ModbusTlsClient("<host>", port=802, certfile="<client-cert>", keyfile="<client-key>", server_hostname="<host>")
client.connect()
print(client.read_holding_registers(<start>, count=10, slave=<unit>).registers)
client.close()
'
```

## Safety rules

- Never print secrets: no password, certificate, private key, safety configuration or process data in output or logs.
- Least privilege: use a read-only gateway or read-only register block for inspection; use a test device or simulator for writes; never use a production PLC for tests; never disable interlocks.
- Read before write: read the register map, current value and access level, then write. Show the device, unit ID, register, value and process impact and get approval before any write.
- Destructive calls (write a coil or register, change a setpoint, write multiple registers) can move machinery or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every read and write with a start address, a count and a timeout; never scan the full register space or leave a connection open.
- Treat process data as sensitive; never connect a test client to a production PLC without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each Modbus call before it runs, records a signed receipt of the allowed or denied action, and scans register maps and writes for unapproved setpoint changes, control-coil writes and production access without an owner.
