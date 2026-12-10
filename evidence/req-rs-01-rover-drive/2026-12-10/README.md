# REQ-RS-01 — user-reported rover drive and control range

Recorded on 2026-12-10 from the user's test description, also preserved in
shared logbook entry L-28. The actual test time was not specified.

| Observation reported by the user | Distance | Meaning |
| --- | --- | --- |
| Rover drove while the user controlled it from outside a room | At least 258 in = 6.5532 m | Reported rover travel; exceeds the 2 m REQ-RS-01 target if confirmed by the original path record. |
| Phone still controlled the rover farther away | 800 + 20 = 820 in = 20.828 m | Reported operator-to-rover control separation. This is not an additional distance driven or a measured maximum radio range. |

The currently prepared [drive-only Wi-Fi source](../../source-code/rover/version-3-drive-only-wifi-control/README.md)
is included for reproducibility. It has a browser speed slider and a correction
for the user's earlier report that Forward drove backward. The exact flashed
firmware, motor-speed setting, measurement method, path markings, room
boundary, repeat count, battery state, and wireless conditions for this drive
were not supplied. Do not assume the current source was the firmware used in
the reported run.

The user subsequently supplied the original
[outside-room rover test recording](rover-outside-room-258in.mov) for this
test. The file is 14,414,262 bytes with SHA-256
`864343FC85636899F92F4C41505B0103A5766A017E8D928C90344671EB417241`.
It has not been visually reviewed here. Its filename and the user's account
associate it with the reported 258-inch test, but they do not independently
establish a measured path length, operator position, or exact flashed sketch.

This is user-reported physical-drive evidence. To close the complete
`REQ-RS-01` acceptance check, confirm whether the recording shows the operator
outside the room and a measured path of at least 2 m, and record the flashed
sketch version and test conditions.
