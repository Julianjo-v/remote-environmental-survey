# Prototype: everything working together (2026-12-11)

This is the first time the whole survey system ran at the same time, without the mobile robot:
**FPV camera + gas sensor/AI + LiDAR map + watch.** Everything goes through the Pi hotspot.

**Status:** I ran it once on 2026-12-11 and it worked: live camera, BME680 readings, AI model
loaded, survey map with located points, and the map sent to the watch. The photos are below.

## Parts and where each one runs

| Part | Runs on | What it does |
|---|---|---|
| Pi hotspot `RoverAP` | Raspberry Pi Zero 2 W (`10.42.0.1`) | Wi-Fi for everything (2.4 GHz, channel 6, PMF off) |
| FPV camera | Pi, `fpv_stream_hw.py --encoder hw` (port 8000) | Live video (OV5647, hardware MJPEG) |
| Gas + AI + survey | Pi, `gate2_pi.py` (port 8080) | BME680 every 10 s, relative gas index (flag at 125), Edge Impulse score, survey points, map image, Send to watch |
| LiDAR map | Laptop, `START_MAPPING.bat` (WSL, ROS 2) | RPLIDAR C1 + RF2O + SLAM Toolbox map, sends the position to the Pi |
| Dashboard | Laptop browser, `ROVER_DASHBOARD.html` | One page with the survey page (live camera, gas, map, buttons) |
| Watch | Waveshare ESP32-S3-Touch-AMOLED-2.06, RX3 sketch (`10.42.0.6`) | Joins RoverAP by itself, shows the survey map with the point summary and anomaly |

## How to run it (in this order)

1. Power the Pi and the watch. Connect the laptop to **RoverAP**. The watch should show `Pi IP: 10.42.0.6`.
2. **Pi first.** Open PowerShell, run `ssh nukkilw@10.42.0.1`, then paste these one at a time:
   ```
   source ~/gate2-venv/bin/activate
   nohup python3 ~/pi_zero2w_integration/fpv/fpv_stream_hw.py --encoder hw > ~/fpv.log 2>&1 &
   python3 ~/pi_gate2_controller/gate2_pi.py --model ~/pi_zero2w_integration/model/gas_model_armv7.eim --ei-threshold 3 --map-yaml ~/laptop_map/map.yaml --watch-url http://10.42.0.6
   ```
3. **Then the laptop:** double-click `START_MAPPING.bat`. It now waits up to 2 minutes for the
   Pi program, then its window must say *"Pi reachable ... live position is being sent"*.
   If it says *"Pi not reachable"*, quit with `q`, start the Pi program, and run it again.
4. Open `ROVER_DASHBOARD.html`. Check that *Pose* shows numbers (not "unavailable").
5. Survey: **Set baseline** (clean air) → **Start survey** → walk and **Save point** → anomalies
   are saved by themselves → **Finish survey** → **Send finished map to watch**.
6. Stop: `s` then `q` in the mapping window; `Ctrl+C` for gate2 on the Pi; `pkill -f fpv_stream_hw` for the camera.

## Files in this folder

- `ROVER_DASHBOARD.html`: the one-page laptop dashboard.
- `laptop_mapping/`: `START_MAPPING.bat` → `start_mapping.ps1` (attaches the C1 USB to WSL) →
  `start_mapping.sh` (LiDAR driver, RF2O, SLAM Toolbox, RViz, position link to the Pi).
- Watch sketch: `evidence/source-code/watch/version-5-watch-map-receiver-roverap/` in the repo
  (`SEM 5 PROJECT\watch_map_receiver_roverap\` on my laptop).
- The full step-by-step log is `BRINGUP_LOG.md` (sections from 2026-12-11 morning).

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

- **Start order (fixed, not yet re-tested).** On the first run, `START_MAPPING.bat` checked only
  once for the Pi, so when the Pi program started later no position was sent and points could
  not be saved. `start_mapping.sh` now waits up to 2 minutes for the Pi.
- The watch is refused (Wi-Fi reason 2) unless PMF is off on RoverAP:
  `sudo nmcli connection modify RoverAP wifi-sec.pmf disable` then `sudo nmcli connection up RoverAP`.
- The watch INFO tab is still a placeholder; the summary is printed on the map image.
- I have not measured Pi CPU/RAM or video delay while everything runs together.
