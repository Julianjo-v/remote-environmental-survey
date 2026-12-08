# Prototype source code evidence

Source code is separated by target device:

- [`watch/`](watch/README.md) contains three proof-of-concept packages for the required Waveshare ESP32-S3-Touch-AMOLED-2.06.
- [`rover/`](rover/README.md) contains the phone-controlled ESP32 rover prototype.

These packages were moved here from the repository's former `src/` directory
without changing their firmware bytes. Their physical-test and build claims
remain scoped in each package README. Their presence here does not mean the
complete integrated system has passed its acceptance requirements.

Only inspected or tested behavior should be described as verified. Planned
integration and future code remain open until their evidence is recorded.
