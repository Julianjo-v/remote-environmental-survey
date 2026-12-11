# Workspace Memory

This is curated long-term context for work under `SCHOOL/`. It is not a chat
log. Current user instructions, assignment requirements, and project files
always take precedence.

## User preferences

- 2026-10-23 — The GITHUB REPO agent's standing role is GitHub Repository
  Maintainer. Its job is to organize, commit, push, and verify requested GitHub
  repository updates; this does not replace the other registered agents' roles.
- 2026-10-23 — For school reports, use natural, professional CEGEP-level
  student writing.
- 2026-10-23 — Do not invent measurements, experimental results, logbook
  entries, citations, or technical evidence. Clearly separate planned work
  from completed and verified work.

## Communication and learning preferences

- 2026-10-23 — Every registered agent must open and read the complete shared
  `AGENTS.md` and `MEMORY.md` at the start of every new user turn, and repeat
  this preflight after compaction, resumption, handoff, or uncertainty. Agents
  must not claim the preflight occurred unless both files were actually opened.
- 2026-10-23 — Keep the GITHUB REPO agent focused on GitHub repository
  maintenance. Do not route that agent to hardware engineering, research,
  report writing, or other specialist roles unless the user explicitly changes
  its scope.
- 2026-10-23 — The Logbook agent gathers verified work and research completed
  across the project and compiles it into clearly organized, concise entries
  with short sections that are practical to copy by hand into a paper logbook.
- 2026-10-23 — Do not create, append, or increment an `L-0x` logbook entry for
  background research, agent messages, or normal discussion. Append the next
  sequential entry only when the user directly asks for a logbook output or
  explicitly asks to add an entry.

## Active projects and stable decisions

- 2026-10-23 — Shared agent instructions and durable memory are stored in
  `SCHOOL/GAS ROBOT AGENTS/AGENTS.md` and
  `SCHOOL/GAS ROBOT AGENTS/MEMORY.md`. The GENERAL QUESTION, Hardware,
  watchesp32, GITHUB REPO, Document Reader/Maker, Planning, and Logbook chats
  use this shared location.
- 2026-10-23 — Planning is the primary owner of material project-status
  updates in `MEMORY.md`; GENERAL QUESTION coordinates requests and delegates
  specialist work.
- 2026-10-23 — Only the GITHUB REPO agent may run Git commands or declare code
  ready to commit, and it must verify any relevant build before staging.
- 2026-10-23 — All remote-environmental-survey planning, design, documentation,
  implementation, and verification work must preserve and trace to requirement
  IDs `REQ-RS-01` through `REQ-RS-08`.
- 2026-10-23 — The research log is stored at
  `SCHOOL/GAS ROBOT AGENTS/LOGBOOK.md`. It is append-only: corrections are new
  dated entries, and unsupported research, measurements, sources, or results
  must never be recorded as fact.
- 2026-10-23 — The active remote-environmental-survey project is stored at
  `SCHOOL/remote-environmental-survey` and in the private GitHub repository
  `Julianjo-v/remote-environmental-survey`.
- 2026-12-08 — The repository's proof-of-concept watch and rover source packages
  were relocated from `src/` to `evidence/source-code/`, preserving their
  watch/ and rover/ child layout. These remain subsystem evidence, not a final
  integrated implementation or a new acceptance-test pass.
- 2026-12-10 — The user flashed the standalone
  `SEM 5 PROJECT/watch_map_receiver/` sketch to the Waveshare watch. Its MAP
  screen showed “No map image yet.” A later user photo confirmed the INFO tab
  does switch, superseding the initial report that it did not respond; both
  tabs had clipped headings and missing smaller text/password. A subsequent
  layout edit moved content higher and aligned the tabs. INFO remains a
  placeholder without sensor values. The sketch serves an image-upload page at
  `http://192.168.4.1`
  through its `WatchMapSetup` hotspot and keeps uploaded PNG/JPEG/WebP images
  in PSRAM until reboot. The user subsequently confirmed a successful phone
  photo upload and image display on the physical watch and supplied a video
  for repository evidence. They estimated 20 ms from the recording, but the
  timing endpoints and method are unspecified; do not treat this as verified
  transfer latency. The exact flashed layout revision is unconfirmed, and a
  completed rover map or anomaly summary transfer has not been demonstrated
  for REQ-RS-06/09.
- 2026-12-10 — The GITHUB REPO agent pushed and remotely verified rover evidence
  commits `5ac31f53c5c3a964e6d0b841217d6aecfca096e2` (ESP32 Wi-Fi drive-only
  sketch and dated note), `80035d342fcf63469a646d7eca97c79b47b531e8`
  (original 14,414,262-byte video at
  `evidence/req-rs-01-rover-drive/2026-12-10/rover-outside-room-258in.mov`,
  SHA-256 `864343FC85636899F92F4C41505B0103A5766A017E8D928C90344671EB417241`),
  and `c05a605e3e4a7f7611bd26fff69eb375f493656f` (rover evidence README
  updates documenting the REQ-RS-01 assessment, test procedure, and code
  settings) on `origin/main`. The sketch compiled with ESP32 core 3.3.6. The
  user reports 258 inches (6.5532 m) of remotely commanded travel with the
  operator outside a room at maximum speed, exceeding the REQ-RS-01 numerical
  2 m target, and control at 820 inches (20.828 m) of separation. The user
  personally reviewed the 258-inch video and considers REQ-RS-01 passed. This
  is a user-confirmed result, not an independently verified acceptance test:
  path measurement, operator position, exact flashed sketch, and repeatability
  have not been independently checked. The GITHUB REPO agent subsequently
  pushed the separate 800-inch range video in verified commit `864cb76` and
  a first-person sweep video in verified commit `2ff0c18`; these recordings
  do not independently establish the distance or acceptance result.
- 2026-10-23 — For the remote-environmental-survey project, preserve the
  original project scope and requirement IDs `REQ-RS-01` through `REQ-RS-08`.
- 2026-10-23 — Two non-negotiable hardware constraints apply to the
  remote-environmental-survey project: the exact Waveshare
  ESP32-S3-Touch-AMOLED-2.06 watch must be used as the output that displays the
  project map, and the final system must include a custom PCB.
- 2026-10-23 — Current planned but unverified components include the “Fully 3D
  Printed TANK” tracked-rover design as the mechanical platform and the Bosch
  BME688 as the environmental and relative-gas sensor. Neither is yet approved
  as proven compatible with the complete system.
- 2026-10-23 — The verified current literature folder is
  `remote-environmental-survey/paper/`. The user supplied `papers/` as the
  desired name, but no rename has occurred; do not create a duplicate folder.
- 2026-11-10 — The current gas-sensing scope is relative air-change anomaly
  indication under `REQ-RS-03` and `REQ-RS-04`; identifying gas species and
  certifying room safety remain out of scope.
- 2026-11-10 — The Bosch BME680 breakout is the preferred low-cost prototype
  candidate, while the active Bosch BME688 is the preferred final custom-PCB
  candidate. Neither is approved as proven until baseline stability, humidity
  influence, warm-up, repeatability, and the 125% anomaly rule are bench-tested.
- 2026-12-06 — The user reported that a CJMCU-680 breakout began responding to
  an ESP32-S3 N16R8 after removing its CS and SDO jumper wires, with SDA on
  GPIO15 and SCL on GPIO16. Post-change chip ID and sensor readings have not
  been inspected, so this is a reported bench observation, not a completed
  gas-sensing verification for `REQ-RS-03` or `REQ-RS-04`.
- 2026-12-10 — For the Gate 2 prototype, the user chose to move the BME680
  from the separate ESP32-S3 to the Raspberry Pi Zero 2 W I2C bus. This is a
  planned wiring and data-path change; Pi wiring, readings, and combined
  mapping/inference operation have not yet been tested.
- 2026-12-06 — A standalone BME680 data-collection sketch is at
  `SEM 5 PROJECT/bme680_discord_logger/`. It was compiled for ESP32 core 3.3.6
  and is designed to sample every 10 seconds and send hourly CSV attachments to
  Discord for later Edge Impulse work. On-device logging and webhook delivery
  remain unverified.
- 2026-12-10 — Supplied Edge Impulse screenshots show a gas-resistance-only
  anomaly-model training workflow: dataset duration 58h44m37s with a 79/21
  train/test split; training subset 46h32m51s, 16,558 ROOM windows; 60 s
  windows with 10 s stride; Flatten standard-deviation, skewness, and kurtosis
  features; and a four-cluster GMM. Synthetic JSON with artificial gas drops
  produced pasted anomaly-score peaks of 527.66 and 740.35. This supports a
  software training/response proof of concept, not physical location-tagged
  readings, the exact baseline-100 threshold test (124 versus 125), or Pi
  inference execution for REQ-RS-03/04.
- 2026-12-04 — In a user-reported FPV prototype test, the Raspberry Pi Zero 2 W
  streamed CSI-camera video to an iPhone over its direct `PiCameraTest` Wi-Fi
  hotspot. Short-range viewing had no noticeable stutters and a prior typical
  delay sample was about 0.23 s. Delay reportedly increased near 20 m, but its
  stated unit was unclear; at about 29 m through five walls, a frame froze.
  `REQ-RS-02` remains open pending repeatable latency measurements.
- 2026-12-08 — The user reported a Slamtec RPLIDAR C1 scanning in Windows
  RoboStudio and a Windows laptop with WSL 2, Ubuntu 24.04, and usbipd-win
  passing its CP210x adapter (BUSID 1-1) into Ubuntu as `/dev/ttyUSB0`.
  The user added the Ubuntu account to `dialout` and showed `ros2 --help`
  responding after sourcing the ROS 2 Jazzy setup file. A screenshot of the
  Slamtec C1 view launch in RViz shows LiDAR points and LaserScan `Status: Ok`
  on `/scan`; RViz also reports no TF data. This confirms live scan display,
  while handheld odometry and a stitched growing map were not yet verified in
  that first screenshot.
- 2026-12-08 — The user subsequently reported walking through a house with
  the handheld C1 mapping pipeline and supplied an RViz screenshot showing an
  occupied/free-space house-like map, `Map` display enabled, fixed frame `map`,
  and global status OK. This supports a working live 2D mapping demonstration
  on the laptop. The user reported overlapping map shapes when walking too
  quickly and plans a slower repeat. No tape measurements or five-run accuracy
  record were supplied, so `REQ-RS-05` remains open.
- 2026-12-04 — The GITHUB REPO agent pushed and remotely verified FPV evidence
  commit `db4d926fb460dd12c2d1be79745bd1daa70d3ca1` on `origin/main`.
  It includes three user-selected video originals, a local Pi camera script,
  and dated notes. The recordings were not visually reviewed, and the evidence
  does not close `REQ-RS-02`.

- 2026-12-10 — The user clarified that the Pi Zero 2 W + RPLIDAR C1 unit is a
  separate handheld system (carried while walking; no wheel odometry needed).
  The Pi should map, run the gas model inference and FPV, and send the output
  to the laptop over Wi-Fi via a dashboard. The ESP32 rover is driven separately.
- 2026-12-10 — PLANNED, not run on the Pi: the laptop joins the Pi hotspot
  `RoverAP` (Pi 10.42.0.1; watch reserved 10.42.0.6) and opens
  `http://10.42.0.1`. Pi services: laptop dashboard :80, FPV :8000,
  `gate2_pi.py` :8080, C1 live map :8081 (only during a survey). ROS 2 Jazzy is
  judged unrealistic on 32-bit Pi OS with 512 MB; the plan uses the existing
  `c1_pi_mapper.py` (BreezySLAM scan matching). Estimated RAM use is 250–340 MB
  of 512 (estimate, not measured).
- 2026-12-10 — Desk simulation only (Linux PC, no Pi, no sensors, fake mapper,
  demo data): the planned `--slam-start`/`--map-save` wiring produced
  `survey_map.yaml` and a 320×330 `watch_map.png` with posed points. The
  laptop dashboard showed the live map, gas panel, survey buttons, and run .zip
  download without script errors. The camera panel was not tested. This is
  simulated data, not project evidence.

## Documents made so far

- 2026-10-23 — `C:\Users\Admin\Downloads\project_idea_form (3).pdf` is the
  user's completed two-page Project Idea Form titled “AI Hazard Inspection
  Rover,” dated 2026-09-30. It presents the original PoC concept, motivation,
  stakeholders, hardware allocation, execution stack, prototype scope, and
  acceptance measures for a remotely controlled environmental-hazard rover.
- 2026-10-23 — `C:\Users\Admin\Downloads\PROJECT_PROPOSAL.pdf` is the user's
  three-page Project 1 proposal titled “Remote Environmental Survey and
  Mapping of an Unseen Room,” submitted 2026-10-16. It defines stakeholder
  needs, scope, system context, watch constraints, custom hardware, requirements
  `REQ-RS-01` through `REQ-RS-08`, risks, the PoC plan, assumptions, and AI-use
  disclosure.
- 2026-12-10 — `SEM 5 PROJECT\pi_zero2w_integration\` (new, untested on
  hardware): `INTEGRATION_PLAN.md`, `rover.env`, `setup/01_install.sh`,
  `setup/02_hotspot.sh`, `setup/03_install_services.sh`, systemd units
  (`rover.target`, `rover-fpv`, `rover-dashboard`, `rover-portal` = laptop
  dashboard, `rover-webrtc`), `dashboard/laptop_dashboard.py`,
  `fpv/fpv_stream_hw.py` (hardware MJPEG option), `save_c1_map.sh`. Optional
  and unused for the handheld setup: `portal/portal.py` and
  `rover_drive_pi_hotspot.ino` (not compiled). Existing files were not modified.
- 2026-12-10 — `SEM 5 PROJECT\pi_zero2w_integration\STEP_BY_STEP_GUIDE.md`
  (new): one stage-by-stage guide (wiring, copy, install, test camera / BME680
  / Edge Impulse model / C1 alone, settings, hotspot, services, laptop
  dashboard, combined load test, optional watch). Not yet followed on the Pi.
- 2026-12-10 — The user re-sent the BME680 Edge Impulse model. It is byte-identical
  to the earlier `johny-projext-linux-armv7-v1-impulse-#1.eim` (SHA-256
  `feddf3c9…37d21014`, 10,671,552 bytes, ELF 32-bit ARM armhf). Its strings show
  project "JOHNY PROJEXT", input axis `gas_ohms`, and a GMM anomaly block. A copy is
  stored as `SEM 5 PROJECT\pi_zero2w_integration\model\gas_model_armv7.eim`,
  and the guide and rover.env now point there. The model has still not been run on the Pi.

## Reusable workspace knowledge

- 2026-10-23 — This workspace contains multiple school and software project
  folders. Identify the target project from the request and inspect it before
  making changes.
- 2026-10-23 — `AGENTS.md` defines the Remote Environmental Survey multi-agent
  roles, routing protocol, evidence rules, anti-amnesia preflight, memory
  protocol, and the GITHUB REPO workflow.

## Corrections and lessons

- No verified recurring corrections or lessons recorded yet.

## Needs confirmation

- The user's preferred name, program, courses, citation style, explanation
  depth, and default deliverable formats are not yet confirmed.
- 2026-11-10 — Amazon Canada ASIN `B0DVR7QWTX` appears seller-listed as a
  CJMCU-680 BME680 development module suitable for prototype evaluation, but
  the installed chip identity, pinout, electrical compatibility, and seller
  authenticity must be verified on receipt before use.

## Memory update format

Add only concise, durable entries using this pattern:

  `- YYYY-MM-DD — Confirmed fact, preference, decision, correction, or reusable lesson.`

When an entry is no longer true, edit or remove it instead of keeping a
contradiction. Never store passwords, API keys, tokens, student numbers,
addresses, grades, health information, or other sensitive personal data here.
