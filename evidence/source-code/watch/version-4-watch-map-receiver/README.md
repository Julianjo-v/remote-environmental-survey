# Watch map/image receiver prototype

This is a standalone, no-SquareLine sketch for the exact Waveshare
ESP32-S3-Touch-AMOLED-2.06. It shows a **MAP** tab for an uploaded image and an
**INFO** tab that currently says no sensor values are available. The current
sketch confines text, images, tab graphics, and tab touch regions to a centered
320 × 412 pixel viewport with a 45-pixel black margin. That uses 131,840 of
205,820 display pixels and leaves 73,980 pixels in the outer ring. Touch the
bottom tabs to switch immediately; no transition animation is used. It keeps
up to four images in PSRAM and lets you select them by tapping left/right below
the image or at `/images` in a browser. Images disappear after a reboot; this
prototype does not write to the SD card.

## Arduino setup

- Board: ESP32S3 Dev Module, for the actual Waveshare watch.
- Flash: 32 MB. PSRAM: OPI PSRAM. Partition: Huge APP (3 MB No OTA/1 MB SPIFFS).
- CPU: 240 MHz. USB CDC on boot: Enabled if using the native USB serial port.
- Use ESP32 Arduino core 3.3.6, Arduino_GFX_Library and Arduino_DriveBus_Library
  as installed for the existing local watch test.
- Open `watch_map_receiver/watch_map_receiver.ino` in Arduino IDE and upload.

## Test status on 2026-12-10

I flashed the earlier local layout to the Waveshare watch. The MAP screen
showed `No map image yet`. A later photo confirmed that INFO did switch, but
both tabs had clipped headings and missing smaller text/password. The layout
earlier RX2 edit moved content higher and aligned the tabs. The current safe
viewport revision confines the interface to 320 × 412 pixels; it has not yet
been flashed or physically checked. The RX2 source also makes the setup
credentials available over Serial Monitor at
115200 baud. I later uploaded a new photo from my phone and saw it on the
watch; the [dated recording and assessment](../../../req-rs-06-watch-transfer/2026-12-10/README.md)
document that test. I did not record which layout revision was flashed for the
upload. This safe viewport revision has not been compiled or flashed. A
completed rover survey display remains untested.

The sketch, pin header, and Python sender are copies of the local
`SEM 5 PROJECT/watch_map_receiver/` prototype. The browser and Python sender
both cap images at 320 × 250 pixels to fit the current viewport. The upload
steps below describe the available
workflow, and the recording does not establish which steps were used.

## Upload from phone or laptop

1. On the watch, find the `WatchMapSetup` Wi-Fi password on the MAP screen when
   empty, or under **Password** on the INFO tab. It is generated on first boot
   and saved on the watch; no private password is in this source code. The RX2
   sketch also prints `Setup password` to Serial Monitor at 115200 baud.
2. Join `WatchMapSetup` from your phone or laptop. Open
   `http://192.168.4.1` in a browser. Local Wi-Fi works without Internet.
3. Choose a PNG, JPEG, or WebP. The page resizes/converts it to a maximum
   320 × 250 RGB565 image and uploads it. The watch switches to MAP.
4. The laptop can also send a file from a terminal:

   ```powershell
   python -m pip install Pillow
   python send_watch_image.py "C:\path\to\map.png"
   ```

   If `python` is unavailable on Windows, use a working Python executable or
   the browser upload page instead.

## Later: Pi hotspot with phone and watch

1. Bring up a **2.4 GHz** Raspberry Pi hotspot. On the phone, join
   `WatchMapSetup`, open `http://192.168.4.1/wifi`, and enter the Pi hotspot
   SSID/password. The watch stores these on-device and reconnects on restart.
2. Read the Pi-network IP displayed at the top of the watch. Rejoin the phone
   to the Pi hotspot. The watch's upload page is reachable at `http://WATCH_IP`
   when the Pi AP permits traffic between connected devices.
3. Run `send_watch_image.py` on the Pi or laptop with
   `--watch-url http://WATCH_IP`, or call its `send(make_wimg(path), url)`
   functions from the future Pi mapping controller after saving the finished
   map image. The Pi can POST this same packet to `/upload` when the phone's
   **Send finished map** button is pressed. Both Pi and watch must be on the
   same local network; Internet is not needed.

Wire format: multipart `POST /upload`, form field `image`; payload is four
bytes `WIMG`, little-endian 16-bit width and height, then row-major little-endian
RGB565 pixels. Maximum dimensions 320 × 250. The endpoint returns 200 when
accepted or 400 if invalid/PSRAM unavailable.

This code is a watch transport and display prototype only. The Pi-side live
video, LiDAR SLAM, BME680 sampling, location tagging, and anomaly inference
remain separate future integration tasks. A ring drawn around a map point
should be labeled a chosen display radius, not a measured gas plume or sensor
range. This sketch alone does not pass `REQ-RS-03`, `REQ-RS-04`, `REQ-RS-05`,
`REQ-RS-06`, or `REQ-RS-09`; transfer timing, physical data, and integrated
display still require tests.
