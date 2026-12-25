---
name: saas-ur
description: Use when an agent needs to inspect or operate Universal Robots - confirm the robot IP and safety mode, read state through the Dashboard Server or RTDE, run a reviewed program, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Universal Robots

Universal Robots controllers expose a Dashboard Server on TCP 29999 for text commands, RTDE on TCP 30004 for real-time state and control, URScript sockets on TCP 30002/30003, and the `ur_rtde` and `urx` client libraries; the ROS 2 `ur_robot_driver` wraps the same interfaces. No first-party CLI exists; use `nc`, `ur_rtde` or `urx`.

## When to use

- Confirm the robot IP, PolyScope version, safety mode and program state before any call.
- Read robot mode, safety mode, program state, joint positions and I/O through the Dashboard Server or RTDE.
- Run a reviewed program or a bounded test motion in a simulator or test cell.
- Power on, brake release, play, pause or stop after review and explicit approval.
- Not for: moving a robot in production, releasing brakes, unlocking protective stops or changing safety limits without a human owner at the e-stop.

## Preconditions

- Credentials come from the robot's network and any configured user account; the Dashboard Server and RTDE have no built-in auth. Never print passwords, safety configuration or personal data.
- Confirm the robot and state first: `nc <robot-ip> 29999` then `robotmode`, `safetymode`, `programState`; or the `ur_rtde` receive interface.
- Least privilege: use a read-only RTDE receive interface for inspection; use a simulator or test cell for motion; never run a test program on a production robot; never disable safety limits.
- CLI: `nc` to the Dashboard Server, `ur_rtde` Python library (`pip install ur_rtde`) or `urx`. API: Dashboard Server (TCP 29999), RTDE (TCP 30004), URScript (TCP 30002/30003) and ROS 2 `ur_robot_driver`.

## Commands

### CLI

```bash
nc -vz <robot-ip> 29999
printf 'robotmode\nprogramState\nsafetymode\n' | nc -w 3 <robot-ip> 29999
printf 'get robot model\n' | nc -w 3 <robot-ip> 29999
python3 -c '
from ur_rtde import rtde_receive
r = rtde_receive.RTDEReceiveInterface("<robot-ip>")
print("safety:", r.getSafetyMode(), "robot:", r.getRobotMode())
print("joints:", r.getActualQ())
print("tcp:", r.getActualTCPPose())
'
```

### API

```bash
# Dashboard Server: read state, then run a reviewed program; never echo credentials.
printf 'load <program.urp>\nplay\n' | nc -w 3 <robot-ip> 29999
printf 'stop\n' | nc -w 3 <robot-ip> 29999
# URScript over TCP 30002: read-only query first; motion needs an e-stop owner.
python3 -c '
import socket
with socket.create_connection(("<robot-ip>", 30002), timeout=5) as s:
    s.sendall(b"textmsg(\"inspect\", get_actual_joint_positions())\n")
    print(s.recv(4096).decode("utf-8", "replace"))
'
# urx: read state and I/O without moving the robot.
python3 -c '
import urx
robot = urx.Robot("<robot-ip>")
try:
    print(robot.getj(), robot.getl(), robot.get_digital_in(0))
finally:
    robot.close()
'
```

## Safety rules

- Never print secrets: no passwords, safety configuration, program contents or personal data in output or logs.
- Least privilege: use a read-only RTDE receive interface for inspection; use a simulator or test cell for motion; never run a test program on a production robot; never disable safety limits.
- Read before write: read the robot mode, safety mode and program state, then act. Show the robot, program, motion or I/O change and expected motion and get approval before any write.
- Destructive calls (play, stop, power on, brake release, unlock protective stop, movej or movel) can move a robot or defeat a safety control; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every motion and test with a speed limit, a workspace limit and a timeout; never leave a program running or a socket open.
- Treat robot state and program files as sensitive; never replay a program on a live robot without an owner and never disable a safety input.

## Dirgha here

Dirgha gates each Universal Robots command before it runs, records a signed receipt of the allowed or denied action, and scans Dashboard Server, RTDE and URScript actions for unapproved motion, brake release and protective-stop changes without an owner.
