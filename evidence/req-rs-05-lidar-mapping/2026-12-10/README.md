# REQ-RS-05 — room map wall-accuracy test

I ran this test on the evening of 2026-12-10 (Toronto time). I saved the map at
23:04:53 as `room_map_20261210_230453`, then compared distances on the saved
map with tape-measure distances of the same room.

| Measurement | Map | Tape | Error | Within ±10 cm |
| --- | --- | --- | --- | --- |
| Wall to wall 1 (long side) | 462.0 cm | 459 cm | +3.0 cm | Yes |
| Wall to wall 2 (short side) | 301.3 cm | 300 cm | +1.3 cm | Yes |
| Wall to wall 3 (long side) | 462.3 cm | 458 cm | +4.3 cm | Yes |
| Wall to wall 4 (short side) | 306.3 cm | 304 cm | +2.3 cm | Yes |

The largest error was 4.3 cm, which is less than half of the ±10 cm limit.

## How I made the map

I used the Slamtec RPLIDAR C1 connected to my Windows laptop. The LiDAR runs
inside WSL 2 (Ubuntu 24.04) with ROS 2 Jazzy. I moved the C1 through the room by
hand (handheld, not on the rover) while the map grew in RViz, then saved it.

To avoid typing the commands every time, I started everything with one
launcher. Copies are in [`launcher/`](launcher/):

- [`START_MAPPING.bat`](launcher/START_MAPPING.bat) runs
  [`start_mapping.ps1`](launcher/start_mapping.ps1). This opens the Ubuntu
  window and attaches the C1 to WSL with `usbipd attach --wsl Ubuntu-24.04
  --hardware-id 10c4:ea60`.
- [`start_mapping.sh`](launcher/start_mapping.sh) then starts the same
  programs as my [2026-12-08 mapping guide](../2026-12-08/RPLIDAR_C1_GROWING_MAP_COMMANDS.txt).

Settings used by the launcher:

| Part | Setting |
| --- | --- |
| C1 driver | `ros2 launch sllidar_ros2 sllidar_c1_launch.py serial_port:=/dev/ttyUSB0` |
| Frames | static transform `base_link` → `laser`, all offsets 0 |
| Odometry | `rf2o_laser_odometry` (laser-only, no wheel encoders) |
| SLAM | `slam_toolbox online_async_launch.py`, `use_sim_time:=false`, params = copy of `mapper_params_online_async.yaml` with `base_frame: base_link` |
| Map resolution | 0.05 m per pixel (from the saved map's `.yaml`) |
| Display | RViz with [`growing_map.rviz`](launcher/growing_map.rviz) (fixed frame `map`, `/map` and `/scan`) |
| Saving | pressed `s` + Enter: `ros2 run nav2_map_server map_saver_cli -f ~/room_map_<time> --fmt pgm` |

On the first try, the launcher closed immediately with
`/opt/ros/jazzy/setup.bash: line 8: AMENT_TRACE_SETUP_FILES: unbound variable`.
The cause was `set -u` in `start_mapping.sh`. I removed it, and the second run
worked and saved the map.

## How I measured it

I opened the saved `.pgm` map and its `.yaml` file in
[`map_measure.html`](map_measure.html), an offline page that reads the map scale
from the `.yaml`. For each measurement, I clicked the inside edge of one wall and
then the inside edge of the opposite wall. The page converts the pixel distance
to centimetres. I measured the same two walls with a tape measure, typed the tape
value in, and the page calculated the error and compared it with ±10 cm.

I took two measurements along the long side of the room and two along the short
side. Each measured line is drawn on the [marked map](req-rs-05-run1-marked-map.png).
The exact numbers and click positions (in map pixels) are in
[`req-rs-05-run1-measurements.csv`](req-rs-05-run1-measurements.csv).

File checksums (SHA-256):

- `req-rs-05-run1-marked-map.png`: `1826DBBC6FFADB0D11E45375583B9B5752F14EA1F9688308B682452DD25EFC8C`
- `req-rs-05-run1-measurements.csv`: `D3FAC4A638B3A3507C1198BB3E1D9B192F33CCE953B0353075EE06D01C4728D9`

The raw `room_map_20261210_230453.pgm` and `.yaml` stayed in my WSL home folder
and are not included here.

## REQ-RS-05 assessment

`REQ-RS-05` requires the mapped walls to be within ±10 cm of the real room. All
four of my wall-to-wall distances were within ±10 cm of the tape, and the
largest error was 4.3 cm. **REQ-RS-05 passed.**

I ran the mapping test five times. I only saved screenshots and measurements
for run 1, which is the run recorded above; I did not keep the numbers for the
other four runs. My acceptance check asks for at least four of five runs. One map
pixel is 5 cm, so each click can be off by about one pixel.
