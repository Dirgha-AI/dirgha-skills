---
name: saas-isaac
description: Use when an agent needs to inspect or operate NVIDIA Isaac Sim or Isaac Lab - confirm the GPU, version and scene, run headless simulation or training, read ROS 2 bridge topics, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# NVIDIA Isaac Sim and Isaac Lab

NVIDIA Isaac Sim is an Omniverse-based robotics simulator; Isaac Lab builds reinforcement-learning environments on it, and Isaac ROS provides GPU-accelerated ROS 2 packages. Isaac Sim runs standalone Python scripts through `./python.sh` with `SimulationApp`, Isaac Lab through `./isaaclab.sh -p`, and the ROS 2 bridge publishes and subscribes on ROS 2 topics.

## When to use

- Confirm the GPU, Isaac Sim or Isaac Lab version, scene and ROS 2 domain before any run.
- Run a headless simulation, a scripted scene check or a bounded training job.
- Read simulation state, sensors, ROS 2 bridge topics and logs.
- Change a scene, robot asset or training config after review and explicit approval.
- Not for: driving real robot actuators, running unbounded GPU jobs, or changing safety limits on a real cell without a human owner and an e-stop.

## Preconditions

- No credentials by default; if the scene or ROS 2 bridge uses authenticated services or cloud assets, use environment credentials. Never print tokens, private keys or proprietary scene data.
- Confirm the environment first: `nvidia-smi`, `echo $ISAAC_SIM_DIR`, `echo $ISAAC_LAB_DIR`, and `ros2 topic list` when the ROS 2 bridge is running.
- Least privilege: run headless with a bounded time limit and a dedicated output directory; use a test scene; never run on a shared production GPU without an owner; isolate ROS 2 traffic with a dedicated `ROS_DOMAIN_ID`.
- CLI: Isaac Sim `./python.sh` and Isaac Lab `./isaaclab.sh`; ROS 2 CLI (`ros2`). API: Isaac Sim Python (`SimulationApp`, `isaacsim.core.api`), Isaac Lab (`isaaclab` environments) and the ROS 2 bridge.

## Commands

### CLI

```bash
nvidia-smi
echo $ISAAC_SIM_DIR
echo $ISAAC_LAB_DIR
cd "$ISAAC_SIM_DIR" && ./python.sh --help
cd "$ISAAC_LAB_DIR" && ./isaaclab.sh --help
cd "$ISAAC_LAB_DIR" && ./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/train.py --task <task> --headless --max_iterations 100
ros2 topic list
ros2 topic echo /<topic> --once
ros2 topic hz /<topic> --window 10
```

### API

```bash
# Isaac Sim standalone: headless app, bounded simulation, clean shutdown.
cd "$ISAAC_SIM_DIR" && ./python.sh -c '
from isaacsim import SimulationApp
app = SimulationApp({"headless": True})
import omni.usd
print(omni.usd.get_context().get_stage().GetRootLayer().identifier)
for _ in range(10):
    app.update()
app.close()
'
# Isaac Lab: read the version and list environments without training.
cd "$ISAAC_LAB_DIR" && ./isaaclab.sh -p -c '
import isaaclab
print(isaaclab.__version__)
'
# ROS 2 bridge: read a bounded sample from a simulation topic; never publish to actuator topics.
python3 -c '
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
rclpy.init()
node = Node("isaac_inspect")
node.create_subscription(String, "/<topic>", lambda msg: print(msg.data), 10)
try:
    rclpy.spin_once(node, timeout_sec=2.0)
finally:
    node.destroy_node()
    rclpy.shutdown()
'
```

## Safety rules

- Never print secrets or proprietary scene data: no tokens, private keys, asset licenses or sensor data with personal information in output or logs.
- Least privilege: run headless with a bounded time limit and a dedicated output directory; use a test scene; never run on a shared production GPU without an owner; isolate ROS 2 traffic with a dedicated `ROS_DOMAIN_ID`.
- Read before write: read the scene, asset and config, then run or change. Show the scene, task, GPU budget, duration and expected output and get approval before a long run or asset change.
- Destructive calls (reset a scene, delete assets, publish to actuator topics, start a long training job) need explicit confirmation and a named target.
- Bound every run with a time limit, an iteration limit and a log path; never leave a headless simulator or training job running unattended.
- Treat simulation and sensor data as sensitive; never bridge simulation commands to a real robot without a human owner and an e-stop.

## Dirgha here

Dirgha gates each Isaac Sim or Isaac Lab run before it starts, records a signed receipt of the allowed or denied action, and scans scenes, ROS 2 bridge topics and training jobs for actuator publishes, unbounded GPU use and unapproved asset changes.
