# REQ-RS-06 + REQ-RS-09 — survey map sent from the Pi to the watch (2026-12-11)

On 2026-12-11 I ran a short survey and sent the finished survey map from the Raspberry Pi Zero 2 W to the Waveshare ESP32-S3-Touch-AMOLED-2.06 watch over the Pi hotspot (`RoverAP`, Pi at `10.42.0.1`). This time the map came from the system itself (the Pi's **Send to watch** button), not from a phone upload like the [2026-12-10 photo test](../2026-12-10/README.md).

**My assessment: REQ-RS-06 passed** (two timed sends of about 1.1 s and 1.0 s, limit 5 s). **REQ-RS-09: map display shown; the summary and anomaly marker still need a close-up photo of the watch.**

## Setup

- **Watch:** [RX3 RoverAP receiver](../../source-code/watch/version-5-watch-map-receiver-roverap/README.md). At power-on it joins `RoverAP` by itself with the fixed address `10.42.0.6` and shows `MAP RX3` / `Pi IP: 10.42.0.6`.
- **Pi:** `gate2_pi.py --ei-threshold 3 --map-yaml ~/laptop_map/map.yaml --watch-url http://10.42.0.6` (BME680 + AI model, survey page on port 8080). Before sending, the Pi shrinks the map to fit 320 × 250 px.
- **Laptop:** C1 LiDAR mapping (`START_MAPPING.bat`), sending the pose to the Pi.

## What happened (Pi server log)

The full log is [pi-server-log-full.txt](pi-server-log-full.txt). [pi-server-log-actions.txt](pi-server-log-actions.txt) is the same log with the page refreshes and pose updates removed.

| Time (local) | Action | Result |
|---|---|---|
| 10:46:01–10:46:46 | Mark point | HTTP 400 (the laptop pose was not reaching the Pi yet) |
| 10:48:24 | Laptop pose starts arriving | OK |
| 10:48:35 | Start survey | OK |
| 10:49:00–10:49:23 | 5 points marked | all HTTP 200 |
| 10:49:32 | Finish survey | OK |
| 10:50:04–10:51:56 | **Send to watch, 7 times** | **all 7 HTTP 200** (the watch accepted the map each time) |

## Timing (REQ-RS-06)

I filmed the watch next to a stopwatch ([send-to-watch-video.mov](send-to-watch-video.mov)) and read the times by looking through the video frame by frame.

| Send | Start (stopwatch) | Map shown on the watch | Time |
|---|---|---|---|
| A | 1:17.70 | 1:18.78 | about 1.1 s |
| B | 1:27.58 | 1:28.62 | about 1.0 s |

Both are far below the 5 s limit. These are my own visual readings, so they are only approximate (about ±0.1 s). The Pi also saves its own transfer time for each send in `transfer.jsonl`, but I did not copy that file for this test.

## Display (REQ-RS-09)

In the video, the watch MAP tab shows the map image sent by the Pi, and the image counter goes up after each send (for example Image 2/4 then Image 3/4). The video is too small to read the point labels, so I still need a close-up photo of the watch screen showing the survey points and the anomaly marker before I count REQ-RS-09 as fully passed. [watch-map-manual-upload-over-roverap.jpg](watch-map-manual-upload-over-roverap.jpg) shows an earlier manual upload (a LiDAR map image) through the watch's page at `http://10.42.0.6`, which proved the watch was reachable on the hotspot.

## Problem I fixed on the way

At first the watch could see `RoverAP` (about −57 dBm, channel 6) but the Pi kept refusing it with Wi-Fi reason code 2 ("auth expired"). The password was correct. The fix was on the Pi. I turned off PMF (protected management frames) for the hotspot:

```
sudo nmcli connection modify RoverAP wifi-sec.pmf disable
sudo nmcli connection up RoverAP
```

After this, the watch joined right away and showed `Pi IP: 10.42.0.6`.

## Limits

- One session in one room, with only two sends timed from the video.
- The times come from a video, not from a logged clock.
- The close-up of the watch showing the summary and anomaly is still missing (REQ-RS-09).
