# REQ-RS-02: Raspberry Pi camera to phone — 2026-12-04

This is proof-of-concept evidence for the phone video subsystem. The user reports that a Raspberry Pi Zero 2 W with a CSI camera served MJPEG video to an iPhone browser. The first tests used an existing Wi-Fi network. A later test used the Pi's own `PiCameraTest` hotspot, so that video viewing did not require a router or internet connection. The camera stream and phone viewing were separate from rover driving and mapping.

## Source file

- [`fpv_stream.py`](fpv_stream.py) is a copy of the local Python prototype from `SEM 5 PROJECT/pi_zero2w_fpv_test/`, SHA-256 `4D03C238DA6F110952E65423E3DB5841DB3DE251F8E39B3F7D4F32ED5ABFC239`. It serves an MJPEG stream on port 8000 using Picamera2. The identity of this local copy with the exact file deployed on the Pi was not established.

## Recordings

These are unchanged copies of the three files the user selected from Downloads. Durations are Windows file metadata, not measurements of uninterrupted video. The recordings have not been visually reviewed in this record, so their contents and what each frame proves are not asserted here.

| File | Metadata duration | Size | SHA-256 of copied file |
| --- | ---: | ---: | --- |
| [`fpv-local-test.mp4`](fpv-local-test.mp4) | 14 s | 2,159,345 bytes | `B78FB8660F113C95A87CC5C505792E400B21E14024C50E021C709E7B33FF69F7` |
| [`fpv test-2.mov`](fpv%20test-2.mov) | 25 s | 7,662,847 bytes | `CE32F3A839A9514A59913478B7E3BB5DBF9C2BD5B7B7FD1263CBCE188D3A7E22` |
| [`fpv-range-test.mov`](fpv-range-test.mov) | 40 s | 12,203,241 bytes | `9C38E7C956856923EC19D2FD5139CC4968705027DA742747762874B6B13A3437` |

The source and repository-copy SHA-256 values matched for each recording. Review the videos for visible people, private surroundings, or identifying details before sharing them beyond the project team.

## Observations reported by the tester

- On the earlier ordinary Wi-Fi connection, one stopwatch comparison was 8.71 s at the source versus 8.48 s in the phone image: a 0.23 s frame age at that instant. During a visible freeze, the source read 11.63 s while the displayed frame still read 10.45 s: a 1.18 s frame age. The image then caught up.
- On the direct Pi hotspot, the user reported smooth viewing nearby, with no noticeable stutters and an estimated typical delay of about 0.23 s. This was an estimate, not a timed maximum across a full trial.
- At roughly 20 m, the user reported increased delay, but the unit in the reported “0.50ms” value is unresolved. At an estimated 29 m through five walls, the displayed frame froze. Neither the freeze duration nor the age of that frame was measured. Distances and wall layout were not independently measured.

These observations are traceable to shared logbook entries L-15 and L-16. The presence of these recordings does not by itself establish maximum latency or the exact separation distance.

## Repeat the acceptance check

Use the intended Pi camera, phone, and network setup. Put a stopwatch with rapidly changing digits in the camera view and make one recording that shows both the source stopwatch and the phone stream. For each trial, note the source time and displayed time at several instants, the largest difference, and any frame freeze duration. Repeat at the intended operating distances and record wall count and approximate layout. Test alongside rover control when that subsystem is ready.

**Status: partly supported, REQ-RS-02 still open.** Phone video from the Pi has been reported, including over a direct hotspot. A repeatable measured maximum at or below the 1 s requirement has not been established. The earlier 1.18 s stale frame during a freeze is evidence that smoothness can fail under at least one tested condition.
