---
name: saas-abb
description: Use when an agent needs to inspect or operate ABB robots - confirm the controller and Robot Web Services access, read system, panel, RAPID and I/O state, start or stop a reviewed program, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# ABB

ABB IRC5 and OmniCore controllers expose Robot Web Services (RWS), a REST API over HTTP or HTTPS at `/rw/...` with HTTP Basic auth or session cookies; RWS covers system info, operation mode, RAPID tasks and execution, I/O signals and motion system state. RobotStudio SDK, `abb_libegm` (Externally Guided Motion) and ROS 2 `abb_robot_driver` cover other paths. No first-party CLI exists; use `curl` or a RWS client library.

## When to use

- Confirm the controller, RWS version, user and access mode before any call.
- Read system info, operation mode, RAPID tasks, execution state, I/O signals and motion state.
- Start, stop or reset RAPID execution or write a signal after review and explicit approval.
- Not for: starting a production program, writing motion or safety signals, or changing configuration without a human owner at the e-stop.

## Preconditions

- Credentials come from an RWS user account (HTTP Basic or session cookie) with the least role the task needs; use HTTPS when the controller supports it. Never print passwords, session cookies or production data.
- Confirm the controller and RWS first: `curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/system"` and `GET /rw/panel/opmode`.
- Least privilege: use a read-only RWS user for inspection; use a test controller or RobotStudio for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- CLI: no first-party ABB CLI; use `curl` or a RWS client library. API: ABB Robot Web Services (`http://<robot-ip>/rw/...`), RobotStudio SDK, `abb_libegm` and ROS 2 `abb_robot_driver`.

## Commands

### CLI

```bash
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/system" | head -c 1000
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/panel/opmode" | head -c 1000
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/rapid/tasks" | head -c 1000
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/rapid/execution?json=1" | head -c 1000
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/iosystem/signals?json=1" | head -c 1000
curl -s -u "$ABB_USER:$ABB_PASSWORD" "http://<robot-ip>/rw/motionsystem/mechunits" | head -c 1000
```

### API

```bash
# RWS: start RAPID execution after reading the task and execution state; never echo credentials.
curl -s -u "$ABB_USER:$ABB_PASSWORD" -X POST \
  -H "Content-Type: application/x-www-form-urlencoded;v=2.0" \
  -d "regain=continue&execmode=continue&cycle=once&condition=none&stopatbp=disabled&alltaskbytsp=false" \
  "http://<robot-ip>/rw/rapid/execution/start"
curl -s -u "$ABB_USER:$ABB_PASSWORD" -X POST \
  -H "Content-Type: application/x-www-form-urlencoded;v=2.0" \
  -d "action=stop&stopmode=stop" \
  "http://<robot-ip>/rw/rapid/execution/stop"
# RWS: read a signal, then write a reviewed value; read the signal first.
curl -s -u "$ABB_USER:$ABB_PASSWORD" \
  "http://<robot-ip>/rw/iosystem/signals/<network>/<device>/<signal>?json=1"
curl -s -u "$ABB_USER:$ABB_PASSWORD" -X POST \
  -H "Content-Type: application/x-www-form-urlencoded;v=2.0" \
  -d "lvalue=<value>&mode=value" \
  "http://<robot-ip>/rw/iosystem/signals/<network>/<device>/<signal>?action=set"
```

## Safety rules

- Never print secrets: no password, session cookie, safety configuration, program contents or production data in output or logs.
- Least privilege: use a read-only RWS user for inspection; use a test controller or RobotStudio for writes; never use a production controller for tests; never disable safety or fieldbus interlocks.
- Read before write: read the system, task, execution state and signal, then act. Show the controller, task, program or signal change and expected motion and get approval before any write.
- Destructive calls (start or stop RAPID execution, write a signal, reset a program pointer, change configuration) can move a robot or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every request with a timeout and a response size limit; never leave a session or subscription open.
- Treat robot state and program files as sensitive; never connect a test client to a production controller without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each ABB Robot Web Services call before it runs, records a signed receipt of the allowed or denied action, and scans RWS users, execution starts and signal writes for unapproved motion, safety I/O changes and production access without an owner.
