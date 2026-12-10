# REQ-RS-01 — rover drive and control range test

I documented this test on 2026-12-10 and also recorded it in shared logbook
entry L-28. The actual test time was not specified.

| Test | Distance | Meaning |
| --- | --- | --- |
| I drove the rover while controlling it from outside a room | 258 in = 6.5532 m | Rover travel; exceeds the 2 m REQ-RS-01 target. |
| I controlled the rover farther away in a separate range test | 800 + 20 = 820 in = 20.828 m | Operator-to-rover control separation; this is not additional distance driven or a measured maximum radio range. |

## Test setup and procedure

I stood outside the room and controlled the rover from my phone over the
ESP32 Wi-Fi link. At the maximum speed setting, I drove it 258 inches. I also
tested control at an operator-to-rover separation of 820 inches in a separate
range check. I did not record the path markings, measuring instrument, exact
route, room boundary, or repeat count in this note. The recording below is for
the 258-inch run; it is not evidence of a maximum radio range.

## Available code and settings

The currently prepared [drive-only Wi-Fi source](../../source-code/rover/version-3-drive-only-wifi-control/README.md)
is included for reproducibility. In that sketch, the ESP32 creates the
`ESP32-Robot-Test` access point; the phone joins it and opens
`http://192.168.4.1`. The browser provides hold-to-drive arrows, a STOP button,
and a speed slider from 0 to 255 with a default of 150. The sketch uses 20 kHz,
8-bit motor PWM and stops the motors after 400 ms without a command. Its motor
driver pins are GPIO 26/27 (right) and GPIO 32/33 (left). This revision also
inverts both motor polarities to correct the user's earlier report that
Forward drove backward. I used maximum speed in the recorded test, but I did
not identify the exact flashed sketch or numerical PWM value. The settings
above describe the available source code, not confirmed settings for my run.

I supplied the original
[outside-room rover test recording](rover-outside-room-258in.mov) for this
test. The file is 14,414,262 bytes with SHA-256
`864343FC85636899F92F4C41505B0103A5766A017E8D928C90344671EB417241`.
I reviewed the recording of my 258-inch test.

## REQ-RS-01 assessment

`REQ-RS-01` requires a remotely commanded path of at least 2 m with the
operator outside the room. I controlled the rover from outside the room and
drove 258 inches (6.5532 m) at maximum speed. **REQ-RS-01 passed.** The
820-inch figure describes control separation in a different test; it is not
the `REQ-RS-01` travel distance.
