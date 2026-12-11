# Pi Zero 2 W bring-up log

Record of what was actually done on the Pi while following `STEP_BY_STEP_GUIDE.md`,
what went wrong, how it was fixed, and the settings in use. Everything here comes
from my own terminal output, screenshots and photos, unless it is marked otherwise.
Updated as I progress. Photos/screenshots are in `bringup_images/`. Times are Toronto (UTC−5); dashboard timestamps are UTC.

## Setup in use

| Item | Value |
| --- | --- |
| Pi | Raspberry Pi Zero 2 W, hostname `JUJU`, user `nukkilw` |
| OS | Raspbian GNU/Linux 13, kernel 6.18.65+rpt-rpi-v7, `armv7l` (32-bit) |
| Python | 3.13, venv `~/gate2-venv` |
| Network during bring-up | Dec 10: home Wi-Fi (`netplan-wlan0-GOOBER`), Pi IP `10.0.0.197`, laptop `10.0.0.56` |
| Camera | OV5647 (Camera Module v1), CSI |
| Gas sensor | BME680 (CJMCU-680) on I2C bus 1, address **0x77** |
| AI model | `pi_zero2w_integration/model/gas_model_armv7.eim` (Edge Impulse, Linux ARMv7, SHA-256 `feddf3c9…37d21014`) |
| LiDAR | RPLIDAR C1, not yet tested |

**How I control the Pi:** SSH from Windows Terminal (`ssh nukkilw@10.0.0.197`) so I
can paste commands. Every new SSH window needs `source ~/gate2-venv/bin/activate`
first. The prompt must start with `(gate2-venv)`.

---

## 2026-12-10 (evening)

### Stage 3: Install
- **Problem:** `bash ~/pi_zero2w_integration/setup/01_install.sh` gave "Is a directory".
- **Fix:** exact cause not recorded (likely a path or space typo). The install later completed
  (the venv, BME680 library and Edge Impulse SDK were present).

### Stage 4a: Camera ✅
- `rpicam-hello --list-cameras` → `0 : ov5647 [2592x1944 10-bit GBRG]`.
- **Problem 1:** `--encoder hw` failed with "unrecognized arguments: -- encoder hw".
  **Fix:** I had typed a space. The correct flag is `--encoder` (no space).
- **Problem 2:** I didn't know which Wi-Fi/IP to use. **Fix:** used
  `nmcli connection show --active` (shows the Wi-Fi name) and the IP shown at login
  (`10.0.0.197`). The laptop must be on the same Wi-Fi.
- **Result:** `python3 ~/pi_zero2w_integration/fpv/fpv_stream_hw.py --encoder hw` printed
  `FPV (hw encoder) on port 8000`. The laptop opened `http://10.0.0.197:8000`, and the Pi log
  showed `GET /stream.mjpg 200`. **Hardware encoder works.** (Video delay not measured yet.)

  ![Camera detected, encoder typo](bringup_images/01_camera_detected_and_encoder_typo.jpg)
  ![Stream served to laptop; first I2C scan empty](bringup_images/02_camera_stream_ok_i2c_empty.jpg)

### Stage 4b: BME680 ✅
- **Problem 1:** `sudo i2cdetect -y 1` showed an empty grid.
  **Cause:** SDA and SCL wires were swapped. **Fix:** SDA → pin 3, SCL → pin 5
  (VCC → pin 1, GND → pin 6). After that, the grid showed **77**.

  ![I2C scan shows 0x77, gate2 running](bringup_images/04_i2c_0x77_found_gate2_running.jpg)
- **Problem 2:** the `gate2_pi.py` page stayed on "Waiting for sensor..." even though
  the program ran. **Cause:** bug in the page code (`join('\n')` inside a Python
  string turned into a real line break, so the page's JavaScript never ran).

  ![Page stuck on Waiting for sensor](bringup_images/03_dashboard_waiting_for_sensor.jpg)

  **Fix (on the Pi copy):**
  ```bash
  cd ~/pi_gate2_controller
  python3 - <<'EOF'
  p='gate2_pi.py'; s=open(p).read()
  s=s.replace("join('\\n')", "join('\\\\n')"); open(p,'w').write(s)
  EOF
  ```
  ✅ Windows copy fixed too (2026-12-10, same one-line change).
- **Problem 3:** `ModuleNotFoundError: No module named 'board'`.
  **Cause:** new SSH window without the venv. **Fix:** `source ~/gate2-venv/bin/activate`.
- **Result:** `python3 gate2_pi.py --i2c-address 0x77 --port 8080` showed live readings,
  e.g. **26.47 °C, 43.27 %, 995.84 hPa, 6393 Ω** (02:54 UTC).

  ![BME680 live readings](bringup_images/05_bme680_live_readings.jpg)

### Stage 4c: Edge Impulse model ✅ (loads and scores; threshold not validated)
- `file` → `ELF 32-bit LSB executable, ARM, EABI5 ... ld-linux-armhf.so.3` (correct build).
- **Problem:** the Edge Impulse Python library failed to import. First it was
  `No module named 'pyaudio'`, then `No module named 'six'`. The library loads its audio and
  camera helpers even for a gas model.
  **Fix:** `sudo apt install -y python3-pyaudio python3-opencv python3-six`
  (now also added to `setup/01_install.sh`).
- **Model parameters printed on the Pi:**
  `axis_count 1` (gas only), `input_features_count 5`, `interval_ms 10009`
  (5 readings × 10 s ≈ 50 s window), `has_anomaly 2` (anomaly score, no labels).
- **Run command:**
  ```bash
  python3 ~/pi_gate2_controller/gate2_pi.py --i2c-address 0x77 --sample-seconds 10 \
    --model ~/pi_zero2w_integration/model/gas_model_armv7.eim --ei-threshold 3 --port 8080
  ```
  The page showed `Edge Impulse: loaded (1 axes, 5 samples)`.
- **Observed scores (dashboard screenshots, UTC):**

  | Time | Gas (Ω) | Score | Condition |
  | --- | --- | --- | --- |
  | 03:04:02 | 6,777 | 17.55 | sensor still warming up, normal air |
  | 03:06:22 | 10,339 | 1.09 | normal air |
  | 03:07:52 | 7,919 | 38.03 | after I held a stimulus near the sensor |

  ![Score 17.55 during warm-up](bringup_images/06_model_score_17_warmup.jpg)
  ![Score 1.09 in normal air](bringup_images/07_model_score_1_normal_air.jpg)
  ![Score 38.03 after stimulus](bringup_images/08_model_score_38_stimulus.jpg)

- **Notes:** the high score during warm-up means the BME680 needs ~20–30 min of warm-up
  before a survey. Only **one** stimulus trial so far. Threshold 3 is still provisional
  (it came from synthetic training data). The model was trained on synthetic data
  (~37 kΩ), while this sensor reads ~7–10 kΩ, so it may need retraining with real data
  from this sensor.

### Stage 4d: LiDAR, scan-only ✅
- Command: `python3 ~/pi_gate2_controller/c1_pi_mapper.py --serial /dev/ttyUSB0 --scan-only`
- **Result:** the C1 spun and reported steady revolutions (146+ seen), each with
  **264–281 of 360** valid angle bins. No resets or errors were seen in the screenshot.
  (Some bins are empty, which is normal for open space or out-of-range directions.)

  ![C1 scan-only revolutions](bringup_images/09_c1_scan_only_ok.jpg)

### Stage 4d: LiDAR, growing map 🔧 (fix applied, retest pending)
- Command: `python3 c1_pi_mapper.py --serial /dev/ttyUSB0 --port 8081 --output ~/c1_test_map`
- **Problem:** with the sensor **stationary**, the map was full of streaks and dotted
  lines near the edges (375 scans, 268 valid rays, pose steady at 7.49, 7.51 m).

  ![Map with fake 12 m walls](bringup_images/10_c1_map_fake_12m_walls_bug.jpg)

- **Cause (bug in `c1_pi_mapper.py`):** directions with no reading (~90 of 360 per
  turn) were filled with 12,000 mm. BreezySLAM treats any non-zero value as an obstacle
  (`coreslam.c`: only `0` means no obstacle), so it drew fake walls 12 m away.
- **Fix (applied to the Pi copy):** empty directions are now `0`, and the no-detection
  range is `Laser(360, 10, 360, 4000)` (4 m, room scale) instead of 12000.
  ```bash
  cd ~/pi_gate2_controller
  python3 - <<'EOF'
  p='c1_pi_mapper.py'; s=open(p).read()
  s=s.replace("[max_mm] * 360","[0] * 360").replace("[self.max_mm] * 360","[0] * 360")
  s=s.replace("Laser(360, 10, 360, 12000)","Laser(360, 10, 360, 4000)")
  open(p,'w').write(s)
  EOF
  ```
  ✅ Windows copy fixed too (2026-12-10). Retest of the Pi map is still pending. Decided to map on
  the laptop instead for now (see `LAPTOP_MAPPING_WITH_PI_GAS.md`).

### Laptop growing map: one-press launcher (new, not yet run)
- **Problems while starting by hand:** `usbipd attach` said "There is no WSL 2 distribution
  running" (Ubuntu must be open first); `--1-1` was missing `busid`; `source ...` was typed in
  PowerShell instead of Ubuntu.
- **Fix:** new `SEM 5 PROJECT\laptop_mapping\START_MAPPING.bat`. Double-click it and it opens
  the Ubuntu window first, attaches the C1 by hardware ID `10c4:ea60` (asks for admin once if
  not shared), then `start_mapping.sh` starts the C1 driver, frames, RF2O, SLAM Toolbox and
  RViz (pre-set to `map` + `/map` + `/scan`), and sends the pose to the Pi if
  `http://10.0.0.197:8080` answers. In that window, `s`+Enter saves the map and `q`+Enter stops.
  Logs go to `~/mapping_logs/<time>/`.

- **First run (Dec 11):** the C1-mapping tab closed at once with
  `/opt/ros/jazzy/setup.bash: line 8: AMENT_TRACE_SETUP_FILES: unbound variable`, exit code 1.

  ![start_mapping.sh set -u error](bringup_images/11_start_mapping_set_u_error.jpg)

- **Cause:** `start_mapping.sh` had `set -u` (stop on any unset variable), and the ROS setup
  file reads variables that are normally unset. **Fix:** removed `set -u` (line 8). ✅ Re-run worked (see next section).

### Laptop growing map: first saved room map + REQ-RS-05 measurement ✅
- **What I did (Dec 10, ~23:04):** double-clicked `START_MAPPING.bat` again after the fix. The C1
  attached, RViz showed the growing map, and I walked the C1 around the room. Pressed `s`+Enter and
  it saved `/home/nukkilw/room_map_20261210_230453.pgm` + `.yaml`
  (Windows: `\\wsl$\Ubuntu-24.04\home\nukkilw\`). Pi was not used for this run.
- **Settings:** `sllidar_c1_launch.py serial_port:=/dev/ttyUSB0`, static TF `base_link`→`laser` (0 offsets),
  RF2O laser odometry, SLAM Toolbox online async with `~/mapper_params_handheld.yaml`
  (`base_frame: base_link`), map resolution 0.05 m/px, saved with `map_saver_cli --fmt pgm`.
- **How I measured it:** opened the `.pgm` + `.yaml` in `laptop_mapping\map_measure.html`, clicked
  the inside edges of opposite walls, and typed in the tape-measure distance for the same walls.

  ![Measured laptop map, run 1](bringup_images/12_laptop_map_req_rs_05_measured.jpg)

| Measurement | Map | Tape | Error |
|---|---|---|---|
| Wall to wall 1 (long) | 462.0 cm | 459 cm | +3.0 cm |
| Wall to wall 2 (short) | 301.3 cm | 300 cm | +1.3 cm |
| Wall to wall 3 (long) | 462.3 cm | 458 cm | +4.3 cm |
| Wall to wall 4 (short) | 306.3 cm | 304 cm | +2.3 cm |

- **Result:** all within ±10 cm (max 4.3 cm).
- **Runs 2–5:** I did four more separate mapping runs, measured each one with the tool and saved a CSV each time
  (`req_rs_05_run2…run5_*.csv`). Largest error per run: run 2 +6.9 cm, run 3 +6.2 cm,
  run 4 +6.5 cm, run 5 +6.3 cm. All 17 distances in the 5 runs were within ±10 cm, so
  **REQ-RS-05 passed (5 of 5 runs)**. The map always came out a few cm bigger than the tape.
  Note: the run 5 CSV says `4` in its run column (run number not changed before saving).
  CSV + marked map in `laptop_mapping\req_rs_05_evidence\`. Pushed as evidence to GitHub in
  `evidence/req-rs-05-lidar-mapping/2026-12-10/`.

## 2026-12-11 (after midnight)

### Stage 6: Pi hotspot ✅
- **What I did:** ran `sudo bash ~/pi_zero2w_integration/setup/02_hotspot.sh "RoverAP" "<password>"`
  then `sudo nmcli connection up RoverAP`. The SSH window froze (expected, the Pi left home Wi-Fi).
  The laptop joined Wi-Fi **RoverAP**.
- **Problem:** `http://10.42.0.1:8000` did not load at first. **Cause:** the FPV program had been
  started from the old SSH window, which died when the network switched. **Fix:** SSH again with
  `ssh nukkilw@10.42.0.1`, activate the venv and start `fpv_stream_hw.py --encoder hw` again.
- **Settings:** SSID `RoverAP`, 2.4 GHz channel 6, Wi-Fi power saving off, Pi = `10.42.0.1`,
  autoconnects on every boot (home Wi-Fi back with `sudo nmcli connection down RoverAP`).

### REQ-RS-02 video delay test (stopwatch method) ✅ passed
- **What I did:** pointed the Pi camera at the Windows Clock stopwatch on my monitor and opened the
  stream `http://10.42.0.1:8000` in the browser (Opera GX) on the **same laptop**, beside the
  stopwatch. I took 6 photos of the screen with my phone. Delay = stopwatch time − time shown in the
  video. Pi and laptop were close together on the Pi hotspot.
- **Settings:** `fpv_stream_hw.py --encoder hw` (hardware MJPEG), OV5647 camera, hotspot RoverAP.

| Photo | Stopwatch | Video | Delay |
|---|---|---|---|
| 1 | 22.05 s | 21.88 s | ≈0.17 s |
| 2 | 20.98 s | 20.88 s | 0.10 s |
| 3 | 20.10 s | 19.95 s | ≈0.15 s |
| 4 | 19.16 s | 18.98 s | ≈0.18 s |
| 5 | 18.13 s | 17.98 s | 0.15 s |
| 6 | 16.69 s | 16.58 s | 0.11 s |

  The last digit is sometimes blurred because it was changing when the photo was taken (≈±0.04 s).
  Largest delay ≈0.19 s, far under the 1 s limit.

  ![Delay photo 1](bringup_images/13_fpv_delay_photo_1.jpg)
  ![Delay photo 2](bringup_images/14_fpv_delay_photo_2.jpg)
  ![Delay photo 3](bringup_images/15_fpv_delay_photo_3.jpg)
  ![Delay photo 4](bringup_images/16_fpv_delay_photo_4.jpg)
  ![Delay photo 5](bringup_images/17_fpv_delay_photo_5.jpg)
  ![Delay photo 6](bringup_images/18_fpv_delay_photo_6.jpg)

- **Result: REQ-RS-02 passed** (my assessment). I viewed it in the laptop browser at short range;
  in my POC the stream is a web page any wireless device on the hotspot can open (phone shown on Dec 4).

### Laptop map stalled after one scan (morning of Dec 11) 🔧 fixed
- **Problem 1:** the C1 did not spin. Ubuntu showed `ttyUSB0`, `ttyUSB1` and `ttyUSB2` and the
  driver used `ttyUSB0`, which was not the C1. **Fix:** unplugged other USB boards,
  `wsl --shutdown`, replugged the C1, then `START_MAPPING.bat`.
- **Problem 2:** the map showed one scan and then froze (red scan dots did not move).
  The C1 driver log was healthy (10 Hz, health OK) but `/scan` stopped flowing after a few
  seconds; RF2O logged "Waiting for laser_scans" the whole time and `/odom_rf2o` never existed.
  `q` no longer stopped the C1 and `usbipd` said the C1 was "already attached" while Ubuntu had
  no `ttyUSB` at all, so the USB link to WSL was stuck. **Fix:** restarted the laptop, plugged in
  only the C1, ran `START_MAPPING.bat` again, and the map grew normally.
- **Change:** `start_mapping.sh` now sets `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` and sends the
  pose to `http://10.42.0.1:8080` (Pi on the hotspot).

### REQ-RS-03 + REQ-RS-04: gas readings and anomaly on the map ✅
- **Setup:** Pi on hotspot RoverAP running
  `gate2_pi.py --model gas_model_armv7.eim --ei-threshold 3 --map-yaml ~/laptop_map/map.yaml`
  (BME680 every 10 s). Laptop running `START_MAPPING.bat` (C1 + RF2O + SLAM Toolbox), which also
  sends the C1 position to the Pi. I held the C1 next to the BME680 while walking.
- **Baseline:** pressed *Set baseline* in clean air → **14,979 Ω** (mean of last 10 readings).
  Anomaly rule: relative gas index = 100 × baseline ÷ gas resistance, flag at **≥ 125**.
- **First try:** the anomaly rule worked (A1 index 275 + Edge Impulse score 519, A2 151, A3 136),
  but *Pose* was "unavailable", so the events were saved as UNLOCATED.

  ![Anomalies flagged, first try (unlocated)](bringup_images/19_gas_anomalies_baseline_125_unlocated_run.jpg)

- **Final run:** Start survey → saved P1, P2, P3 at three spots → held a gas stimulus near the
  BME680 at a fourth spot → **A1** saved automatically → `s` to save the map → copied the
  newest `room_map_*` to the Pi with `scp` → Finish survey.
- **Result:** *Located points: 4*. The survey map shows P1–P3 and the anomaly A1 with 0.5 m
  display circles. Legend: P2 26.2 °C 42 % index 95, P3 26.2 °C 42 % index 94,
  **A1 26.2 °C 42 % index 152 !** (above 125).

  ![Survey map with 3 points and 1 anomaly](bringup_images/20_survey_map_3_points_1_anomaly.jpg)

- **REQ-RS-03 passed** (3+ located records with temperature, humidity and relative gas on the
  map) and **REQ-RS-04 passed** (anomaly flagged at index 152 ≥ 125), my assessment.
  Note: the saved map shows some doubled wall outlines, which is SLAM drift from walking.

---

## 2026-12-11 (morning)

### Watch joins the Pi hotspot by itself (RX3 sketch) ✅
- **Goal:** the watch must be on RoverAP so the Pi can send it the survey map.
- **Problem 1:** with the RX2 sketch, the `/wifi` page said "Saved. Watch is joining Wi-Fi..."
  but the watch stayed on "Setup IP". **Fix:** made a new sketch
  `SEM 5 PROJECT\watch_map_receiver_roverap\` (header "MAP RX3") that joins RoverAP at power-on
  with the fixed address **10.42.0.6** (gateway 10.42.0.1) and retries every 20 s. The old RX2
  sketch is unchanged.
- **Problem 2:** the watch saw RoverAP (−57 dBm, channel 6) and the password `ROVER_PASS` was
  right, but the serial monitor showed `RoverAP refused/dropped, reason 2` (auth expired) again
  and again. Lowering the watch TX power (8.5 dBm) and moving its backup AP to channel 6 did not
  fix it. **Fix (on the Pi):**
  `sudo nmcli connection modify RoverAP wifi-sec.pmf disable` then
  `sudo nmcli connection up RoverAP` (PMF = protected management frames, off).
- **Result:** the watch shows **`Pi IP: 10.42.0.6`**. The watch upload page also works at
  `http://10.42.0.6` from the laptop on RoverAP; first map over the hotspot:

  ![First map on the watch over RoverAP](bringup_images/21_watch_first_map_over_roverap.jpg)

- **Settings:** RoverAP now has `wifi-sec.pmf disable`. Pi map image shrunk to 320 × 250
  (`sed` on `watch_map.py`) because the watch rejects images taller than 250 px.

### REQ-RS-06 + REQ-RS-09: survey map sent from the Pi to the watch ✅ passed
- **Setup:** Pi `gate2_pi.py ... --watch-url http://10.42.0.6`; laptop `START_MAPPING.bat`.
- **Run (Pi server log):** survey 10:48:35 → 5 points → Finish 10:49:32, then **Send to watch
  7 times**, all HTTP 200. Marks at 10:46 failed (HTTP 400) because the pose was not reaching the
  Pi yet.
- **Timing (my reading of the stopwatch video):** about **1.1 s** and **1.0 s** (limit 5 s).

  ![Watch next to the stopwatch during Send to watch](bringup_images/22_send_to_watch_video_still.jpg)

- **Close-up (second run, 2 points):** the watch shows the survey map, P1 (26.1 °C, 39 %, G 86)
  and **A1 (26.1 °C, 39 %, G 239 !)** in red, same as the dashboard.

  ![Watch close-up with P1 and A1](bringup_images/25_watch_closeup_survey_map_p1_a1.jpg)

- **REQ-RS-06 passed, REQ-RS-09 passed** (my assessment). Evidence pushed to GitHub main
  (`bc266f3`, `fd77b62`).

### Everything together: FPV + gas/AI + LiDAR map + watch ✅ (first run)
- **What runs:** Pi: `fpv_stream_hw.py --encoder hw` in the background (port 8000) and
  `gate2_pi.py` (port 8080, BME680 + AI model + survey + Send to watch). Laptop: `START_MAPPING.bat`
  (C1 LiDAR map + position to the Pi) and `ROVER_DASHBOARD.html` (one page with the survey page,
  which already shows the live camera). Watch: RX3 on RoverAP.
- **Result:** live camera, BME680 readings (baseline 18,570 Ω), Edge Impulse loaded, survey map
  with 2 located points, and the map sent to the watch.

  ![Dashboard: survey part](bringup_images/23_all_together_dashboard_survey.jpg)
  ![Dashboard: live camera part](bringup_images/24_all_together_dashboard_camera.jpg)

- **Problem:** on the first try the LiDAR position never reached the Pi, so no points could be
  saved. **Cause:** `start_mapping.sh` checks once if the Pi is up; if gate2 is not running yet it
  skips the position link ("NOTE: Pi not reachable"). **Fix:** start the Pi program first, then
  `START_MAPPING.bat`, and check that the page shows *Pose: x, y m* before Start survey.
- **Problem:** the separate FPV box I put on the left of `ROVER_DASHBOARD.html` stayed black.
  **Fix:** removed it; the survey page's own live camera works.
- Full run steps: `SEM 5 PROJECT\prototype_all_together\README.md`.

### One-screen dashboard, autostart and survey sync (around noon) ✅
- **Why:** on the laptop page I had to scroll down to see the readings and map, I had to paste
  3 commands on the Pi every time, and the map had to be saved with `s` and copied with `scp`.
- **One-screen page:** new `dashboard.html` next to `gate2_pi.py`, served by the Pi at
  **http://10.42.0.1:8080/dash** (old page still at `:8080`). Buttons + status on top, camera and
  map side by side, sensor tiles at the bottom (index/AI tiles turn red at the flag). Tested on a
  desk in demo mode only:

  ![One-screen dashboard, demo mode](bringup_images/26_one_screen_dashboard_demo.png)

- **Autostart:** `setup/04_autostart_current.sh` installs `rover-fpv` and `rover-gate2` services with
  the same commands that worked by hand. Installed with `COPY_TO_PI.bat` (double-click on the
  laptop). **Problem:** I first ran the `scp` copy inside the Pi's SSH window, so it could not find
  `C:\...` files. **Fix:** the copy runs on the laptop; `COPY_TO_PI.bat` does it in one go.
- **Survey sync (`start_mapping.sh`):** the LiDAR spins but SLAM only runs during a survey.
  *Start survey* starts a fresh map, *Finish survey* saves it and copies it to the Pi
  (`~/laptop_map/map.pgm/.yaml`). Needs the SSH key made once in Ubuntu (`ssh-keygen` +
  `ssh-copy-id`). The script also waits up to 2 min for the Pi.
- **Result (12:12):** I confirmed everything works: `/dash` on one screen, the Pi starts the
  camera and survey program by itself after a power cycle, and Start/Finish survey control the
  map and copy it to the Pi. (No screenshot saved of this run.)
- Full run steps: `prototype_all_together\README.md`.

---

## Still to do
- [x] 4d LiDAR scan-only
- [ ] 4d LiDAR growing map on the Pi (optional now; laptop map used instead)
- [x] Laptop growing map saved + REQ-RS-05 measured (5 runs, all pass)
- [ ] Repeat stimulus test 3–5× and record clean vs stimulus scores
- [ ] Stage 5 settings (`rover.env`: `BME680_ADDR=0x77`, `FPV_ENCODER=hw`, `MODEL_ARGS=...`)
- [x] Stage 6 hotspot
- [x] REQ-RS-02 delay test (≈0.10–0.19 s), passed
- [x] Stage 7 services, Stage 8 laptop dashboard (replaced by `04_autostart_current.sh` + `/dash`, confirmed)
- [ ] Stage 9 combined load + video delay with mapping running
- [x] Watch joins RoverAP (RX3 + PMF off) and Pi sends map: REQ-RS-06 + 09 passed
- [x] Everything together (FPV + gas/AI + laptop LiDAR + watch), first run
- [x] START_MAPPING now waits up to 2 min for the Pi (start order no longer matters; confirmed)
- [x] Fix the `join('\n')` bug in the Windows copy of `gate2_pi.py`
- [x] Fix the empty-direction bug in the Windows copy of `c1_pi_mapper.py`
- [x] Laptop mapping + Pi gas run: REQ-RS-03 + 04 passed
