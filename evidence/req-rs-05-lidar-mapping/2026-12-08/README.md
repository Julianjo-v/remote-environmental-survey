# REQ-RS-05: RPLIDAR C1 live scan — 2026-12-08

The user reports running a Slamtec RPLIDAR C1 on a Windows laptop through WSL 2, Ubuntu 24.04, and ROS 2 Jazzy. The USB serial device appeared in Ubuntu as `/dev/ttyUSB0`. The user reported that the following commands opened the live LiDAR view:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch sllidar_ros2 view_sllidar_c1_launch.py serial_port:=/dev/ttyUSB0
```

The supplied [RViz screenshot](c1-ros2-live-scan.png) shows LiDAR points, a `LaserScan` display with `Status: Ok` on topic `/scan`, and fixed frame `laser`. It also shows a global warning about missing TF data. This demonstrates a live scan display in the user's setup; it does not show laser odometry, pose tracking, a stitched or growing map, a saved occupancy grid, or measured wall accuracy.

The PNG is an unchanged copy of the supplied screenshot. Source and copied-file SHA-256: `64638A9D4E3A017F5BBEDCF65A3512B5B3778D7727208BDE01299FAA916247A9`.

**Status: REQ-RS-05 remains open.** Its acceptance check requires wall positions within ±10 cm of tape measurements in at least four of five runs. This screenshot contains no tape measurements or run-to-run accuracy data.
