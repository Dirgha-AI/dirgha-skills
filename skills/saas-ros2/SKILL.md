---
name: saas-ros2
description: Use when an agent needs to inspect or operate ROS 2 - confirm the domain and namespace, list nodes, topics, services and actions, read parameters, record bags, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# ROS 2

ROS 2 is a robotics middleware built on DDS. The `ros2` CLI discovers nodes, topics, services, actions and parameters, records and replays bags, and launches packages; the `rclpy` and `rclcpp` client libraries expose the same interfaces to robot applications.

## When to use

- Confirm the ROS domain ID, namespace and robot target before any call.
- List nodes, topics, services, actions and parameters, and read topic samples or parameter values.
- Record a bag for a bounded window, or replay a bag in a test environment.
- Publish a test message, call a service or set a parameter after review and explicit approval.
- Not for: publishing to actuator, motion or safety topics, calling robot motion services, or changing safety parameters without a human owner and an e-stop.

## Preconditions

- No credentials by default; if the robot uses DDS security, use the provisioned certificates and governance files in the environment. Never print certificates, private keys or robot network secrets.
- Confirm the domain and namespace first: `echo $ROS_DOMAIN_ID`, `ros2 node list` and `ros2 topic list`.
- Least privilege: use a read-only ROS user and a dedicated `ROS_DOMAIN_ID` for inspection; never join the production robot domain for experiments; isolate test traffic in a separate domain.
- CLI: ROS 2 CLI (`ros2 --help`). API: `rclpy` (Python) and `rclcpp` (C++) client libraries over DDS.

## Commands

### CLI

```bash
ros2 --help
echo $ROS_DOMAIN_ID
ros2 node list
ros2 topic list -t
ros2 topic info /<topic>
ros2 topic echo /<topic> --once
ros2 topic hz /<topic> --window 10
ros2 service list -t
ros2 action list -t
ros2 param list /<node>
ros2 param get /<node> <param>
ros2 interface show <package>/msg/<Message>
ros2 bag record -o <bag-dir> /<topic>
ros2 bag info <bag-dir>
ros2 bag play <bag-dir> --rate 0.5
ros2 doctor
# Writes: read the topic or parameter first; show the action and get approval.
ros2 topic pub --once /<test-topic> std_msgs/msg/String "{data: '<payload>'}"
ros2 param set /<node> <param> <value>
```

### API

```bash
# rclpy: read-only discovery and a bounded subscription; never publish to actuator topics.
python3 -c '
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
rclpy.init()
node = Node("inspect_node")
node.create_subscription(String, "/<topic>", lambda msg: print(msg.data), 10)
try:
    rclpy.spin_once(node, timeout_sec=2.0)
finally:
    node.destroy_node()
    rclpy.shutdown()
'
# rclcpp: the same read-only subscription in C++.
cat > <inspect.cpp> <<'EOF'
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<rclcpp::Node>("inspect_node");
  auto sub = node->create_subscription<std_msgs::msg::String>(
    "/<topic>", 10, [](const std_msgs::msg::String::SharedPtr msg) { RCLCPP_INFO(rclcpp::get_logger("inspect"), "%s", msg->data.c_str()); });
  rclcpp::spin_some(node);
  rclcpp::shutdown();
  return 0;
}
EOF
```

## Safety rules

- Never print secrets: no DDS certificates, private keys, robot network credentials or sensor data containing personal information in output or logs.
- Least privilege: use a read-only ROS user and a dedicated `ROS_DOMAIN_ID` for inspection; never join the production robot domain for experiments; isolate test traffic in a separate domain.
- Read before write: read the node, topic, service or parameter, then publish, call or set. Show the topic, message type, payload and expected motion and get approval before any write.
- Destructive calls (publish to `/cmd_vel` or actuator topics, call a motion service, set a safety or limit parameter, stop a node) can move a robot or disable a safety limit; they need explicit confirmation, a named target and a human owner at the e-stop.
- Bound every subscription and bag with a message count, a duration and a topic allowlist; never record camera, lidar or personal data without approval.
- Treat robot state and sensor data as sensitive; redact before sharing and never replay a bag on a live robot without an owner.

## Dirgha here

Dirgha gates each ROS 2 action before it runs, records a signed receipt of the allowed or denied action, and scans the graph for unapproved publishers, actuator topics and parameters changed without an owner.
