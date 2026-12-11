# Watch Source Code

This directory contains five preserved watch prototypes for the required
Waveshare ESP32-S3-Touch-AMOLED-2.06. Each version supplements the earlier
tests without silently redefining their evidence.

## Version 1: basic Wi-Fi scanner

- [`version-1-basic-wifi/`](version-1-basic-wifi/) preserves the historical
  basic scanner and its setup notes.
- [`version-1-basic-wifi/watch_wifi_scan_test.cpp`](version-1-basic-wifi/watch_wifi_scan_test.cpp)
  is the basic Arduino_GFX scanner.
- [`version-1-basic-wifi/pin_config.h`](version-1-basic-wifi/pin_config.h)
  contains its board pin and display definitions.
- It scans nearby 2.4 GHz networks and displays SSID, RSSI, and channel results
  in automatically changing pages.
- Version 1 documentation and photos are in [`../../photos/`](../../photos/).

## Version 2: SquareLine/LVGL interface

- [`version-2-squareline-wifi/`](version-2-squareline-wifi/) contains the
  byte-identical tested Arduino sketch, a noncompiled clearly named C++
  reference copy, generated UI source, and project-local board/LVGL
  configuration.
- The interface uses touch input, a Wi-Fi enable switch, asynchronous scanning,
  and a scrollable, clickable list of up to 24 results.
- I flashed Version 2 to the physical watch and ran it;
  the searching and result screens are supported by the supplied photos.
- A non-broadcast SSID may correctly appear as `<hidden>`. Passive scanning
  cannot recover a name that the access point does not advertise.
- Exact observed dependencies, board options, and build instructions are in
  [`version-2-squareline-wifi/LIBRARIES.md`](version-2-squareline-wifi/LIBRARIES.md).
- A fresh isolated Arduino CLI build using that documented target and dependency
  set succeeded. The tested original `.ino`, packaged `.ino`, and reference
  `.cpp` hashes match. The sketch used 1,223,571 bytes (93%) of the 1,310,720-byte
  program partition and 112,992 bytes (34%) of global memory, leaving 214,688
  bytes. The 1,223,712-byte binary SHA-256 is
  `0BB18CE51CBFF62930D69B09DE29FA36F207B979F052ED6290AAF53D2D5C6CB5`.

## Version 3: standalone phone photo upload

- [`version-3-phone-photo-upload-test/`](version-3-phone-photo-upload-test/README.md) contains a watch-hosted Wi-Fi photo-transfer test and a sample photo.
- On 2026-11-13, I uploaded a photo from my phone and displayed it on the physical watch with the original local sketch. The repository copy replaces the fixed demonstration AP password with a placeholder and compiled successfully; it has not itself been reflashed and retested.
- This is image-transfer subsystem evidence. It does not demonstrate a completed rover survey summary or five-second delivery.

## Version 4: map image receiver and INFO placeholder

- [`version-4-watch-map-receiver/`](version-4-watch-map-receiver/README.md)
  contains the standalone watch sketch, pin header, and optional Python sender.
  The MAP screen is intended for browser-uploaded images held in PSRAM; INFO is
  a placeholder for later sensor and survey data.
- I flashed an earlier layout on 2026-12-10 and saw `No map image yet` on the
  MAP screen. A later photo confirmed INFO did switch; both tabs had clipped
  headings and missing smaller text/password. I subsequently uploaded a new
  photo from my phone and saw it on the watch; the [dated evidence note and
  recording](../../req-rs-06-watch-transfer/2026-12-10/README.md) document the
  subsystem result. I did not record which layout revision was flashed. The
  latest source confines drawing and touch targets to a centered 320 × 412
  viewport and limits images to 320 × 250 pixels. This revision has not been
  compiled or flashed, and the full rover survey transfer remains untested.

These versions are watch-subsystem evidence only. The final rover connection,
survey-summary transfer, map display, anomaly display, five-second delivery,
and clean one-command build of the integrated system remain unfinished.

## Version 5: RX3 receiver that joins the Pi hotspot

- [`version-5-watch-map-receiver-roverap/`](version-5-watch-map-receiver-roverap/README.md)
  is RX2 changed to join the Pi hotspot `RoverAP` at power-on with the fixed address `10.42.0.6`.
- I flashed it for the [2026-12-11 send-to-watch test](../../req-rs-06-watch-transfer/2026-12-11/README.md).
  The repository copy has the hotspot password removed.
