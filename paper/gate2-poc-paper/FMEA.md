# FMEA: Remote Environmental Survey system (Project I)

Compiled 2026-12-15 from the repository evidence and `BRINGUP_LOG.md`, after the Gate 2 tests.
All S, O and D ratings are **estimates** (1 = best, 10 = worst), not measured failure rates.
RPN = S × O × D. "Seen" means the failure happened during bring-up and is recorded in the log or evidence.
Risk IDs (R1–R5) are from the Gate 1 risk register.

**Scale.** S (severity): 10 = survey result wrong or lost with no warning; 1 = cosmetic.
O (occurrence): 10 = almost every run; 1 = not expected again after a fix.
D (detection): 10 = would not be noticed during a survey; 1 = obvious right away.

| ID | Subsystem | Failure mode | Effect | Cause | S | O | D | RPN | Mitigation / status | Risk |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Laptop mapping (C1 + RF2O + SLAM Toolbox) | Wall positions off by more than 10 cm | Readings drawn in the wrong place on the map (REQ-RS-05 fails) | SLAM drift, doubled outlines when walking fast (Dec 8, seen); constant positive bias +1.3 to +6.9 cm (Dec 10, seen) | 8 | 4 | 6 | 192 | Walk slowly; check two tape distances per survey; repeat REQ-RS-05 with C1 on the rover and 5 separate maps (Project II) | R1 |
| F2 | Pi mapping (BreezySLAM) | False walls drawn about 12 m away | Map unusable | Empty scan directions filled with 12 000 mm, read as obstacles (Dec 10, seen) | 8 | 2 | 2 | 32 | Code fixed (empty = 0, range 4 m); mapping moved to laptop; Pi retest pending | R1 |
| F3 | Pi Zero 2 W | CPU or RAM overload with camera, sensor, AI model and survey running together | Video lag, missed readings or crash | 512 MB RAM and 4 small cores shared by all programs; load never measured | 6 | 5 | 6 | 180 | Mapping kept on laptop; measure CPU/RAM with `top` during a full survey (Project II) | R4 |
| F4 | Pose link (laptop → Pi) | Pose does not reach the Pi | Points saved UNLOCATED or refused (HTTP 400) | Launcher checked for the Pi only once at start (Dec 11, seen) | 7 | 3 | 2 | 42 | `start_mapping.sh` now waits up to 2 min for the Pi (confirmed Dec 11); dashboard shows Pose status | R3 |
| F5 | Map copy (laptop → Pi) | Finished map not copied to the Pi | Survey map missing on dashboard and watch | SSH key made on the Pi instead of in laptop Ubuntu; unknown host key (Dec 11, seen) | 6 | 5 | 4 | 120 | Map-copy fix written (auto key setup, retries, banner on failure); not yet tested on the laptop | R3 |
| F6 | Hotspot RoverAP ↔ watch | Watch refused by hotspot | No map on watch (REQ-RS-06/09 fail) | Wi-Fi reason 2 with PMF on (Dec 11, seen) | 8 | 2 | 2 | 32 | PMF disabled on RoverAP; add to setup script | R3 |
| F7 | FPV video | Video freezes or lags over distance | Operator drives blind | Weak signal through walls; 1.18 s stale frame, freeze at about 29 m through 5 walls (Dec 4, seen) | 7 | 5 | 3 | 105 | Hotspot on channel 6, power saving off; test doorway range with phone (Project II) | R3 |
| F8 | FPV service | Stream stops when the SSH window closes | No video | Program started from an SSH session (Dec 11, seen) | 6 | 2 | 2 | 24 | Autostart services `rover-fpv`, `rover-gate2` (confirmed Dec 11) | — |
| F9 | BME680 (I²C) | Sensor not detected | No temperature, humidity or gas data | SDA and SCL swapped (Dec 10, seen) | 7 | 2 | 2 | 28 | Label wires; check `i2cdetect` shows 0x77 before a survey; fixed pins on the PCB | — |
| F10 | BME680 gas reading | Baseline wrong after power-up or drift | False or missed anomaly flags (REQ-RS-04) | Sensor warm-up: AI score 17.5 during warm-up (Dec 10, seen); humidity drift | 6 | 6 | 5 | 180 | Warm up 20–30 min; set baseline in clean air just before survey; test at two humidity levels | R2 |
| F11 | Edge Impulse model | Wrong anomaly score on real data | False alarms or missed anomalies | Model trained on data near 37 kΩ, this sensor read about 7–19 kΩ in our tests; threshold 3 not validated | 6 | 6 | 7 | 252 | Flag decision uses the 125 % index rule, not the model alone; retrain with real sensor data (Project II) | R2 |
| F12 | Watch firmware | Map image or UI does not fit in memory | Watch shows no map or crashes | Earlier V2 build used 93 % of its program partition; images held in PSRAM | 5 | 3 | 4 | 60 | Huge APP partition; map shrunk to 320 × 250 px; build-size check each release | R5 |
| F13 | Rover drive link | Rover loses Wi-Fi command link inside the room | Rover stops in the room | Range and walls; failsafe stops motors after 400 ms without a command | 7 | 4 | 3 | 84 | Stop failsafe kept; drive back toward the door to reconnect; range test at doorway | R3 |
| F14 | Rover motors | Wrong drive direction | Operator confusion, collision | Motor polarity reversed (seen; Forward drove backward) | 4 | 2 | 2 | 16 | Polarity inverted in V3 drive sketch | — |
| F15 | Laptop launcher | Mapping launcher closes at start | No map | `set -u` stopped on an unset ROS variable (Dec 10, seen); usbipd errors when Ubuntu was not open (seen) | 5 | 2 | 1 | 10 | `set -u` removed; launcher opens Ubuntu first and attaches C1 by hardware ID | — |
| F16 | Power (Pi power bank, rover battery) | Battery runs out during a survey | Survey stops; data lost if not saved | Run time never measured | 7 | 4 | 5 | 140 | Measure run time on a full survey; save points as they are taken (Project II) | R4 |

## Highest RPN (estimates)

1. F11 Edge Impulse model mismatch (252)
2. F1 mapping wall error (192)
3. F3 Pi overload and F10 gas baseline drift (180 each)
4. F16 power run time (140)

## Links used in the Gate 2 paper

- Risk R1 (wall error) → **F1** (and F2 for the Pi mapper fault)
- Risk R4 (controller load) → **F3**
