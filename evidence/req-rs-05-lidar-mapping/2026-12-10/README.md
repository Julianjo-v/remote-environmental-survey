# REQ-RS-05 — room map wall-accuracy test

I ran this test on the evening of 2026-12-10 (Toronto time). I saved the map at
23:04:53 as `room_map_20261210_230453`, then compared distances on the map with
tape-measure distances of the same room. I did this five times.

| Run | Distances checked | Largest error | All within ±10 cm | File |
| --- | --- | --- | --- | --- |
| 1 | 4 | +4.3 cm | Yes | [run 1](req-rs-05-run1-measurements.csv) |
| 2 | 5 | +6.9 cm | Yes | [run 2](req-rs-05-run2-measurements.csv) |
| 3 | 4 | +6.2 cm | Yes | [run 3](req-rs-05-run3-measurements.csv) |
| 4 | 2 | +6.5 cm | Yes | [run 4](req-rs-05-run4-measurements.csv) |
| 5 | 2 | +6.3 cm | Yes | [run 5](req-rs-05-run5-measurements.csv) |

All 17 distances in the five runs were within ±10 cm. The largest error was
6.9 cm. Every error was positive, so the map came out slightly bigger than the
tape (+1.3 to +6.9 cm).

Run 1 in detail:

| Measurement | Map | Tape | Error | Within ±10 cm |
| --- | --- | --- | --- | --- |
| Wall to wall 1 (long side) | 462.0 cm | 459 cm | +3.0 cm | Yes |
| Wall to wall 2 (short side) | 301.3 cm | 300 cm | +1.3 cm | Yes |
| Wall to wall 3 (long side) | 462.3 cm | 458 cm | +4.3 cm | Yes |
| Wall to wall 4 (short side) | 306.3 cm | 304 cm | +2.3 cm | Yes |

Runs 2 to 5:

| Run | Measurement | Map | Tape | Error |
| --- | --- | --- | --- | --- |
| 2 | Wall to wall 1 (short) | 307.8 cm | 301.9 cm | +5.9 cm |
| 2 | Wall to wall 2 (short) | 309.7 cm | 305.0 cm | +4.7 cm |
| 2 | Wall to wall 3 (short) | 310.5 cm | 308.2 cm | +2.3 cm |
| 2 | Wall to wall 4 (long) | 457.9 cm | 453.0 cm | +4.9 cm |
| 2 | Wall to wall 5 (long) | 457.9 cm | 451.0 cm | +6.9 cm |
| 3 | Wall to wall 1 (long) | 459.3 cm | 453.3 cm | +6.0 cm |
| 3 | Wall to wall 2 (long) | 454.6 cm | 450.6 cm | +4.0 cm |
| 3 | Wall to wall 3 (short) | 307.5 cm | 301.3 cm | +6.2 cm |
| 3 | Wall to wall 4 (short) | 299.6 cm | 294.7 cm | +4.9 cm |
| 4 | Wall to wall 1 (short) | 302.9 cm | 296.7 cm | +6.2 cm |
| 4 | Wall to wall 2 (long) | 454.7 cm | 448.2 cm | +6.5 cm |
| 5 | Wall to wall 1 (long) | 460.5 cm | 454.2 cm | +6.3 cm |
| 5 | Wall to wall 2 (short) | 308.4 cm | 302.2 cm | +6.2 cm |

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
The exact numbers and click positions (in map pixels) for each run are in the
`req-rs-05-run<N>-measurements.csv` files. Only run 1 has a saved marked-map
image. Each of the five runs was a separate mapping run. In every CSV the
`map_file` column shows `room_map_20261210_230453.pgm`, and the saved maps for
runs 2 to 5 are not included here. The run 5 file has `4` in
its `run` column because I did not change the run number in the page before
saving; the file name and save time (04:49:55 UTC) show that it is run 5.

File checksums (SHA-256):

- `req-rs-05-run1-marked-map.png`: `1826DBBC6FFADB0D11E45375583B9B5752F14EA1F9688308B682452DD25EFC8C`
- `req-rs-05-run1-measurements.csv`: `D3FAC4A638B3A3507C1198BB3E1D9B192F33CCE953B0353075EE06D01C4728D9`
- `req-rs-05-run2-measurements.csv`: `3243FEAAAF2E5520B947FF1F8C379B6E108F7C71120B15F525C0B0A6F9C9CE12`
- `req-rs-05-run3-measurements.csv`: `0FF421B80166079E4FF7B5DB57A0779A25B286BA3F13241F6E489D73DB3E5633`
- `req-rs-05-run4-measurements.csv`: `51FED4C570177C0E8E7AF461639D0B117CEBC0DDB2B438A95ED895303E0F0D55`
- `req-rs-05-run5-measurements.csv`: `847676EC19D823D8AD2CAB961EE590F0A635774092E1230DF9A2960F5F5C3E35`

The raw `room_map_20261210_230453.pgm` and `.yaml` stayed in my WSL home folder
and are not included here.

## REQ-RS-05 assessment

`REQ-RS-05` requires the mapped walls to be within ±10 cm in at least four of
five runs. All five of my runs had every distance within ±10 cm (5 of 5), and
the largest error was 6.9 cm. **REQ-RS-05 passed.**

One map pixel is 5 cm, so each click can be off by about one pixel. The map was
always a few centimetres bigger than the tape, which suggests a small constant
scale or wall-edge offset rather than random error.
