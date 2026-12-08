# REQ-RS-05: RPLIDAR C1 scan and handheld house map — 2026-12-08

The user reports running a Slamtec RPLIDAR C1 on a Windows laptop through WSL 2, Ubuntu 24.04, and ROS 2 Jazzy. The USB serial device appeared in Ubuntu as `/dev/ttyUSB0`. The user reported that the following commands opened the live LiDAR view:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch sllidar_ros2 view_sllidar_c1_launch.py serial_port:=/dev/ttyUSB0
```

The supplied [RViz screenshot](c1-ros2-live-scan.png) shows LiDAR points, a `LaserScan` display with `Status: Ok` on topic `/scan`, and fixed frame `laser`. It also shows a global warning about missing TF data. This demonstrates a live scan display in the user's setup; it does not show laser odometry, pose tracking, a stitched or growing map, a saved occupancy grid, or measured wall accuracy.

The PNG is an unchanged copy of the supplied screenshot. Source and copied-file SHA-256: `64638A9D4E3A017F5BBEDCF65A3512B5B3778D7727208BDE01299FAA916247A9`.

**Status: REQ-RS-05 remains open.** Its acceptance check requires wall positions within ±10 cm of tape measurements in at least four of five runs. This screenshot contains no tape measurements or run-to-run accuracy data.

## Walking map demonstration

Later on 2026-12-08, the user reported walking with the handheld C1 and producing a map of their house. The supplied [RViz map screenshot](c1-rviz-house-map.png) shows an occupancy-grid-like floor layout with `Map` enabled, fixed frame `map`, and RViz `Global Status: Ok`. This supports that a map was generated and displayed during the walking test. The image does not independently establish the exact floor layout, mapped scale, RF2O pose quality, or wall-position accuracy. The user first observed duplicated outlines while walking quickly and reported that pace as a likely contributor; a controlled comparison at slower speed was not recorded.

The house-map PNG is an unchanged copy of the supplied screenshot. Source and copied-file SHA-256: `D358C3F17991C21E93355376736945D4970B576B065FB8696BEC4949EFAACE4E`.

The local [mapping commands guide](RPLIDAR_C1_GROWING_MAP_COMMANDS.txt) records the WSL/ROS 2 Jazzy, C1, RF2O, SLAM Toolbox, RViz, and map-saving procedure used for this prototype. It is a reproduction guide, not a record that every diagnostic or map-saving command ran successfully. No native `.pgm`/`.yaml` saved map was supplied with the screenshot.

**Still open:** tape-measure eight wall points and compare them with mapped points across five runs; at least four runs must have every required point within ±10 cm. The walking demonstration by itself does not pass `REQ-RS-05`.
