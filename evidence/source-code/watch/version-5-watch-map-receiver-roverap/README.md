# Version 5: watch map receiver RX3 (joins the Pi hotspot)

This is a copy of the [Version 4 RX2 receiver](../version-4-watch-map-receiver/README.md), changed so the watch joins the Raspberry Pi hotspot by itself. I flashed this exact sketch for the [2026-12-11 send-to-watch test](../../../req-rs-06-watch-transfer/2026-12-11/README.md). The only difference is the password, which I removed from the repository copy.

## What changed from RX2

- At power-on the watch joins `RoverAP` with the fixed address `10.42.0.6` (gateway `10.42.0.1`), so the Pi can always send to `http://10.42.0.6`. If the hotspot is not up yet, it retries every 20 s.
- The backup setup access point (`WatchMapSetup`, `192.168.4.1`) still runs, now on channel 6 (the same channel as `RoverAP`).
- It prints the Wi-Fi disconnect reason code on the serial monitor, which helps with debugging.
- Wi-Fi transmit power is set to 8.5 dBm and Wi-Fi sleep is turned off.
- The header shows `MAP RX3`, and the status line shows `Pi IP: ...` or `Joining RoverAP...`.

## Before flashing

Put the hotspot password in `#define ROVER_PASS` (the same one used with `02_hotspot.sh`). On the Pi, PMF must be off for the hotspot (`sudo nmcli connection modify RoverAP wifi-sec.pmf disable`), otherwise the watch is refused with reason code 2.

Arduino settings are the same as Version 4 (ESP32S3 Dev Module, OPI PSRAM, 240 MHz). I used the 16 MB flash "3MB APP/9.9MB FATFS" partition, and it worked.
