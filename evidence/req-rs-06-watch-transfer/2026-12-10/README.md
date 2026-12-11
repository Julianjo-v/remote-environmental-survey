# REQ-RS-06 — phone photo upload to the watch

I tested the Waveshare ESP32-S3-Touch-AMOLED-2.06 watch on 2026-12-10. I connected a phone to the watch's Wi-Fi upload page, sent a new photo, and saw the photo displayed on the watch. I recorded the test in [watch-photo-upload-transfer-test.mov](watch-photo-upload-transfer-test.mov). I reported approximately **20 ms** for the transfer from my recording. The record does not specify the timing method or the start and end events used for that figure, so it is a reported estimate rather than a repeatable end-to-end survey-delivery measurement.

## Test setup and procedure

1. I ran a standalone photo receiver on the watch, joined its Wi-Fi network from a phone, and opened its local upload page.
2. I selected and uploaded a new photo from the phone.
3. I saw the uploaded photo on the watch and recorded the demonstration.

The exact firmware revision flashed during this recording, the photo's original format and size, and any separate upload/display timings were not recorded. The [current map receiver prototype](../../source-code/watch/version-4-watch-map-receiver/README.md) documents the available `WatchMapSetup` access point, browser upload at `http://192.168.4.1`, image conversion to RGB565, and PSRAM-only storage. Its latest RX2 source is included as a reproducible code reference; source presence does not establish that this exact revision was flashed for the recording. Its documented Arduino settings are ESP32S3 Dev Module, 32 MB flash, OPI PSRAM, Huge APP partition, and 240 MHz CPU.

## Recording

The MOV is an unchanged copy of my `IMG_1014.mov` file: **15,009,611 bytes**, SHA-256 `7455B2A94BB58FC2F7EC33E4CF84EB9848A9A112BD786CD328E53B4129DAE058`. The source and repository-copy hashes matched. The file was copied without a separate frame-by-frame review for this note.

## Requirement assessment

The successful phone-to-watch photo upload supports **image-transfer feasibility** for `REQ-RS-06`. That requirement asks for the **completed rover survey summary** to reach the watch within **5 seconds of survey completion**. This test did not send a finished rover survey or record its completion-to-watch timing, so `REQ-RS-06` remains **open**. The photo display also does not establish the required map, survey summary, and anomaly indication together on the exact watch under `REQ-RS-09`.
