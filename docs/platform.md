# Operations and sensing

The desktop simulator models a single Go2 EDU. Its mission loop runs locally on a workstation. A second worker can render an auxiliary camera view. The deployment diagram describes a possible division of work between the expansion computer and the planning server.

| Layer | Inputs | Output |
| --- | --- | --- |
| Mission | Operator request, station list, closures | Ordered targets, constrained by the task parser |
| Perception | Simulated XT-16 scan and depth | Occupancy, tracked obstacles, short-horizon motion |
| Vision | Selected forward images | YOLO26s detections and optional G2 box review |
| Navigation | Map, footprint, verified alternatives, camera | Global route or local splice with optional RoboBrain preference |
| Motion | Tracking error, swept envelope, moving objects | Speed limit, hold or stop |
| Inspection | Pose and station observation | Photograph and remaining stops |

A model may rank checked alternatives while the simulated clock is paused. Moving conflicts bypass the route reviewer. A visual label can increase caution. Neither output clears occupancy. When the local bypass cannot reconnect, the planner searches the full map to reach the current destination. If the goal is closed, the queue stays intact.

## Sensor rig

| XT-16 direct cable | Rear USB-A network adapter |
| --- | --- |
| ![Front M8 cable on the simulated rig](../assets/detail.jpg) | ![Rear adapter with green indicator](../assets/rear-fitted.jpg) |

The [Go2 specifications](https://www.unitree.com/go2/) list dual-band Wi-Fi 6. Access from a payload computer depends on the network topology. The simulated rig shows one option using the rear host port described in the [controller guide](https://www.docs.quadruped.de/projects/go2/html/controller.html). The adapter is visual geometry with the existing payload envelope. The simulation does not measure RF coverage, packet loss, power peaks or thermal behavior.

## Reproduction boundary

The Python yard is a portable planar implementation. The public model prompt and decision gate are shared with the articulated simulation. The latter uses site maps, a separate physics environment and local model files. The public records contain numeric decision inputs and outcomes, with camera data, machine identifiers, maps, mission coordinates and local paths excluded. Replaying a gate verifies the decision logic, not the sensor measurements or physical safety.
