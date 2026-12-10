# REQ-RS-01 — user-reported rover drive and control range

Recorded on 2026-12-10 from the user's test description, also preserved in
shared logbook entry L-28. The actual test time was not specified.

| Observation reported by the user | Distance | Meaning |
| --- | --- | --- |
| Rover drove while the user controlled it from outside a room | At least 258 in = 6.5532 m | Reported rover travel; exceeds the 2 m REQ-RS-01 target if confirmed by the original path record. |
| Phone still controlled the rover farther away | 800 + 20 = 820 in = 20.828 m | Reported operator-to-rover control separation. This is not an additional distance driven or a measured maximum radio range. |

## Test setup and procedure

The user reports standing outside a room and controlling the rover from a
phone over the ESP32 Wi-Fi link. The rover
reportedly travelled at least 258 inches while responding to commands. In a
separate range check, the user reported that control still worked at an
operator-to-rover separation of 820 inches. The path markings, measuring
instrument, exact route, room boundary, repeats, and speed setting were not
recorded here. The recording below is associated with the 258-inch run; it is
not evidence of a maximum radio range.

## Available code and settings

The currently prepared [drive-only Wi-Fi source](../../source-code/rover/version-3-drive-only-wifi-control/README.md)
is included for reproducibility. In that sketch, the ESP32 creates the
`ESP32-Robot-Test` access point; the phone joins it and opens
`http://192.168.4.1`. The browser provides hold-to-drive arrows, a STOP button,
and a speed slider from 0 to 255 with a default of 150. The sketch uses 20 kHz,
8-bit motor PWM and stops the motors after 400 ms without a command. Its motor
driver pins are GPIO 26/27 (right) and GPIO 32/33 (left). This revision also
inverts both motor polarities to correct the user's earlier report that
Forward drove backward. The exact flashed firmware and actual settings during
the recorded run were not supplied; these are *available-code settings*, not
verified test settings.

The user subsequently supplied the original
[outside-room rover test recording](rover-outside-room-258in.mov) for this
test. The file is 14,414,262 bytes with SHA-256
`864343FC85636899F92F4C41505B0103A5766A017E8D928C90344671EB417241`.
It has not been visually reviewed here. Its filename and the user's account
associate it with the reported 258-inch test, but they do not independently
establish a measured path length, operator position, or exact flashed sketch.

## REQ-RS-01 assessment

`REQ-RS-01` requires a remotely commanded path of at least 2 m with the
operator outside the room. The reported 6.5532 m travel and phone control from
outside the room are consistent with that target. Formal acceptance remains
**open**: confirm whether the video shows the operator position and a measured
path of at least 2 m, then identify the flashed sketch and test conditions.
