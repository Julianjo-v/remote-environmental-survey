# Prototype: everything working together (2026-12-11)

This is the first time the whole survey system ran at the same time. The sensor tower (Pi Zero 2 W,
camera and BME680) was mounted on the rover, which I drove from my phone. The RPLIDAR C1 was
handheld with the laptop, because the Pi Zero 2 W could not also run SLAM:
**FPV camera + gas sensor/AI + LiDAR map + watch.** Everything goes through the Pi hotspot.

**Status:** I ran it once on 2026-12-11 and it worked: live camera, BME680 readings, AI model
loaded, survey map with located points, and the map sent to the watch. The photos are below.

## Parts and where each one runs

| Part | Runs on | What it does |
|---|---|---|
| Pi hotspot `RoverAP` | Raspberry Pi Zero 2 W (`10.42.0.1`) | Wi-Fi for everything (2.4 GHz, channel 6, PMF off) |
| FPV camera | Pi, `fpv_stream_hw.py --encoder hw` (port 8000), service `rover-fpv` | Live video (OV5647, hardware MJPEG) |
| Gas + AI + survey | Pi, `gate2_pi.py` (port 8080), service `rover-gate2` | BME680 every 10 s, relative gas index (flag at 125), Edge Impulse score, survey points, map image, Send to watch |
| LiDAR map | Laptop, `START_MAPPING.bat` (WSL, ROS 2) | RPLIDAR C1 + RF2O + SLAM Toolbox map (only during a survey), sends the position and the finished map to the Pi |
| Dashboard | Any browser on RoverAP: `http://10.42.0.1:8080/dash` (served by the Pi) | One screen: buttons, live camera, survey map, sensor tiles |
| Watch | Waveshare ESP32-S3-Touch-AMOLED-2.06, RX3 sketch (`10.42.0.6`) | Joins RoverAP by itself, shows the survey map with the point summary and anomaly |

## How to run it

### One-time setup (already done on 2026-12-11)
1. **SSH key in Ubuntu (WSL) on the laptop**, so the laptop can copy the map to the Pi with no password:
   `ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519` then `ssh-copy-id nukkilw@10.42.0.1`.
2. **Copy the Pi programs and turn on autostart:** double-click [`COPY_TO_PI.bat`](COPY_TO_PI.bat) on the
   laptop (on RoverAP) and type the Pi password when asked. It copies `gate2_pi.py`, `dashboard.html`
   and [`04_autostart_current.sh`](pi/04_autostart_current.sh) to the Pi, then installs two services
   (`rover-fpv`, `rover-gate2`) that start the camera and the survey program on every boot.
3. RoverAP must have PMF off for the watch (`sudo nmcli connection modify RoverAP wifi-sec.pmf disable`).

### Every run
1. Power the Pi and the watch, connect the laptop to **RoverAP**. Wait about 1 minute
   (the watch shows `Pi IP: 10.42.0.6`; the Pi starts the camera and survey program by itself).
2. Laptop: double-click `START_MAPPING.bat`. The LiDAR spins but **no map is made yet**.
3. Laptop: open **http://10.42.0.1:8080/dash** (or double-click `ROVER_DASHBOARD.html`, which shows it).
4. **Set baseline** (clean air) → **Start survey** (the mapping window says "starting a fresh map";
   wait until the top bar shows Pose numbers) → walk and **Save point** → anomalies are saved by
   themselves → **Finish survey** (the laptop saves the map and copies it to the Pi; wait for
   "Map sent to the Pi") → **Send to watch**.
5. Stop: `q` in the mapping window. The Pi programs keep running until the Pi is turned off.

Handy Pi commands: `journalctl -u rover-gate2 -f` (live log), `sudo systemctl restart rover-gate2`
(after new code), `sudo bash ~/04_autostart_current.sh remove` (back to starting by hand).
Manual start (without autostart) is in the bring-up log.

### One-screen dashboard (`/dash`)
Everything on one screen, no scrolling: buttons and status chips (survey, pose, points, map,
anomaly) on top, live camera and survey map side by side, and tiles for temperature, humidity,
gas resistance, baseline, relative gas index and AI score at the bottom (the index and AI tiles
turn red at their flag). It is served by the Pi, so it also works on a phone joined to RoverAP.
The old page is still at `http://10.42.0.1:8080`.

![One-screen dashboard, desk test in demo mode (no camera or map)](one_screen_dashboard_demo.png)

## What is verified (2026-12-11, 12:12)

| Item | Status |
|---|---|
| FPV + gas/AI + LiDAR map + watch running together, map sent to watch | Verified (first run, photos below) |
| `/dash` one-screen page | Working on the Pi (I confirmed it at 12:12; no screenshot saved) |
| Autostart services (`04_autostart_current.sh`) | Working: the Pi starts the camera and survey program after unplugging and replugging (I confirmed it) |
| Survey sync (Start = fresh map, Finish = map copied to Pi) | Working (I confirmed it) |
| `start_mapping.sh` waits for the Pi | Working (I confirmed it) |

## Files in this folder

- `ROVER_DASHBOARD.html`: laptop page that shows the Pi's `/dash`.
- `COPY_TO_PI.bat`: one double-click to copy the Pi programs and install autostart.
- `pi/`: the programs running on the Pi: `gate2_pi.py` (survey program, serves `/` and `/dash`),
  `dashboard.html` (the one-screen page), `survey_core.py`, `watch_map.py` (map image for the watch,
  shrunk to 320 × 250 px as on the Pi), `fpv_stream_hw.py` (camera; it imports the original
  `fpv_stream.py` from my earlier FPV test, not included here), `04_autostart_current.sh`.
- `laptop_mapping/`: `START_MAPPING.bat` → `start_mapping.ps1` (attaches the C1 USB to WSL) →
  `start_mapping.sh` (LiDAR driver, RF2O, SLAM Toolbox during a survey only, RViz, survey sync,
  position link) and `ros_pose_bridge.py` (sends the LiDAR position to the Pi).
- Watch sketch: `evidence/source-code/watch/version-5-watch-map-receiver-roverap/`.
- Step-by-step history: `evidence/pi-bringup/2026-12-10/BRINGUP_LOG.md`.

## Photos

Dashboard (survey part): gas readings, baseline 18,570 Ω, AI model loaded, map with 2 points.

![Dashboard survey](23_all_together_dashboard_survey.jpg)

Dashboard (live camera part):

![Dashboard camera](24_all_together_dashboard_camera.jpg)

Watch showing the same survey map, with P1 (26.1 °C, 39 %, G 86) and the anomaly A1 (G 239 !):

![Watch close-up](25_watch_closeup_survey_map_p1_a1.jpg)

Watch during the timed Send to watch test, and the first map over RoverAP:

![Send to watch](22_send_to_watch_video_still.jpg)
![First map over RoverAP](21_watch_first_map_over_roverap.jpg)

## Known problems

- **Start order (fixed and confirmed).** On the first run, `START_MAPPING.bat` checked only
  once for the Pi, so when the Pi program started later no position was sent and points could
  not be saved. `start_mapping.sh` now waits up to 2 minutes for the Pi.
- The watch is refused (Wi-Fi reason 2) unless PMF is off on RoverAP:
  `sudo nmcli connection modify RoverAP wifi-sec.pmf disable` then `sudo nmcli connection up RoverAP`.
- The watch INFO tab is still a placeholder; the summary is printed on the map image.
- I have not measured Pi CPU/RAM or video delay while everything runs together.
