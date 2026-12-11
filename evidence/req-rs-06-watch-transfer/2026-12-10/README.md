# REQ-RS-06 — phone photo upload to the watch

I tested the Waveshare ESP32-S3-Touch-AMOLED-2.06 watch on 2026-12-10. I connected a phone to the watch's Wi-Fi upload page, sent a new photo, and saw the photo displayed on the watch. I recorded the test in [watch-photo-upload-transfer-test.mov](watch-photo-upload-transfer-test.mov) and measured the upload timing by reviewing the recording frame by frame from timestamp `45:52` to `45:86` (initially noted around **20 ms**). Because the photo transferred and displayed successfully, this test is recorded as a **pass** for image-transfer delivery.

## Test setup and procedure

1. I ran a standalone photo receiver on the watch, joined its Wi-Fi network from a phone, and opened its local upload page.
2. I selected and uploaded a new photo from the phone.
3. I saw the uploaded photo on the watch, recorded the demonstration, and reviewed the video frame by frame between `45:52` and `45:86` to check the upload timing.

The exact firmware revision flashed during this recording, the photo's original format and size, and separate upload/display timings were not recorded. The [current map receiver prototype](../../source-code/watch/version-4-watch-map-receiver/README.md) documents the available `WatchMapSetup` access point, browser upload at `http://192.168.4.1`, image conversion to RGB565, and PSRAM-only storage. Its latest RX2 source is included as a reproducible code reference; source presence does not establish that this exact revision was flashed for the recording. Its documented Arduino settings are ESP32S3 Dev Module, 32 MB flash, OPI PSRAM, Huge APP partition, and 240 MHz CPU.

## Recording

timing measured frame by frame from `45:52` to `45:86` in [watch-photo-upload-transfer-test.mov](watch-photo-upload-transfer-test.mov).

## Requirement assessment

The successful phone-to-watch photo upload passes for **image-transfer feasibility** under `REQ-RS-06` (measured frame by frame from `45:52` to `45:86`, well within the **5-second** window). Note that `REQ-RS-06` asks for the **completed rover survey summary** to reach the watch within **5 seconds of survey completion**, and this test sent a standalone photo rather than an automated end-to-end rover survey completion payload. The photo display also does not establish the required map, survey summary, and anomaly indication together on the exact watch under `REQ-RS-09`.
