# REQ-RS-03 and REQ-RS-04 — gas readings and anomaly on the room map

I ran this test on the morning of 2026-12-11 (Toronto time). I combined the
laptop LiDAR map with the gas sensor and AI model on the Pi, so every reading is
saved at the position where it was taken.

| Record | Type | Temperature | Humidity | Relative gas index | Flag |
| --- | --- | --- | --- | --- | --- |
| P1 | saved point | shown on map | | | |
| P2 | saved point | 26.2 °C | 42 % | 95 | no |
| P3 | saved point | 26.2 °C | 42 % | 94 | no |
| A1 | automatic anomaly | 26.2 °C | 42 % | **152** | **yes (≥ 125)** |

The Pi page showed **Located points: 4**, and the
[survey map](survey-map-3-points-1-anomaly.jpg) shows P1, P2, P3 and A1 in the
room with 0.5 m display circles. The map legend lists P2, P3 and A1; P1 is drawn
on the map but is not in the legend.

## Setup and settings

| Part | Setting |
| --- | --- |
| Gas sensor | BME680 (CJMCU-680) on the Pi Zero 2 W, I2C address 0x77, one reading every 10 s |
| Pi program | `gate2_pi.py --model gas_model_armv7.eim --ei-threshold 3 --map-yaml ~/laptop_map/map.yaml` |
| AI model | my Edge Impulse anomaly model (Linux ARMv7 `.eim`), threshold 3 |
| Network | Pi hotspot `RoverAP`, Pi at `10.42.0.1` |
| Map | RPLIDAR C1 on my laptop (WSL 2, ROS 2 Jazzy, RF2O, SLAM Toolbox) started with `START_MAPPING.bat`, 0.05 m per pixel |
| Position | `ros_pose_bridge.py` sends the C1 map position to the Pi (`/api/pose`) |
| Baseline | "Set baseline" button: mean of the last 10 readings in clean air = **14,979 Ω** |
| Anomaly rule | relative gas index = 100 × baseline ÷ gas resistance; flag when index ≥ 125 |

## How I did it

I set the baseline in clean air, then pressed **Start survey**. I carried the C1
next to the BME680. At three spots I stood still and pressed **Save point at
current pose** (P1–P3). At a fourth spot I held a gas stimulus near the BME680,
and the Pi saved **A1** automatically when the gas index went above 125. I then
saved the map on the laptop, copied the newest `room_map_*` files to the Pi with
`scp`, and pressed **Finish survey**, which drew the points on the map.

On my first try the anomaly rule already worked: A1 (index 275, Edge Impulse
score 519), A2 (index 151) and A3 (index 136) were all flagged
(`baseline_125`). But the Pi showed *Pose: unavailable*, so those events were
saved as UNLOCATED ([screenshot](anomalies-first-try-unlocated.jpg)). After
restarting the laptop mapping so the position reached the Pi, the final run
above had all four records located.

The saved map shows some doubled wall outlines, which I think is SLAM drift from
walking with the C1.

File checksums (SHA-256):

- `survey-map-3-points-1-anomaly.jpg`: `6F7910693E95B123B94593E4DD80E5FCA753A57BE898F80870346AA83C914F00`
- `anomalies-first-try-unlocated.jpg`: `AD8A9AAA4A1A44F15F1198B494BCD2D6081BB90E73C36597F27928CB3D080178`

Both are resized copies of my screenshots.

## Assessment

`REQ-RS-03` requires at least three map records with temperature, humidity and
relative gas. My survey map has four located records (P1–P3 and A1), each with
temperature, humidity and relative gas. **REQ-RS-03 passed.**

`REQ-RS-04` requires flagging a potential gas anomaly at 125 % or more of the
baseline. A1 was flagged at index 152 (152 % of baseline on the relative gas
index), while the normal points stayed near 95. **REQ-RS-04 passed.**
