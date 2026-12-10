# ESP32 phone-controlled rover (drive only)

This proof-of-concept drive-only sketch uses the motor wiring from
`sketch_oct31b`. It has no ToF sensor, I2C, encoder, mapping, or camera code.
The older mapping-and-ToF source remains in the adjacent Version 2 folder as
historical evidence. The user's December 10 drive report does not identify
the exact flashed sketch, so it does not verify this Version 3 revision.

## Wiring

- Right motor driver inputs: GPIO 26 and GPIO 27.
- Left motor driver inputs: GPIO 32 and GPIO 33.
- Use the motor driver's rated motor supply and a common ground with the ESP32.
  Do not power motors from ESP32 GPIO pins.

## Run

1. Replace `REPLACE_WITH_PRIVATE_PASSWORD` in the sketch with a private Wi-Fi
   password of at least eight characters. This repository copy differs from
   the local working sketch only at that password value.
2. Open [`rover_wifi_drive/rover_wifi_drive.ino`](rover_wifi_drive/rover_wifi_drive.ino)
   in Arduino IDE. Select your **rover ESP32** (not the ESP32-S3 watch), the
   correct port, and ESP32 Arduino core 3.3.6.
3. Upload and first test with the wheels raised off the table.
4. Connect the phone to Wi-Fi **ESP32-Robot-Test** using the password you set.
   This is a local hotspot; Internet access is not needed.
5. Open **http://192.168.4.1** in the phone browser. Set the speed slider from
   0 to 255 (default 150), hold an arrow to move, release to stop, or press STOP.
   The slider changes PWM duty cycle, not a measured ground speed. Both motor
   output polarities were inverted in this revision after the user reported
   that Forward previously moved the rover backward. Check all four directions
   with the wheels raised before a floor run.

The sketch sends the selected 0–255 PWM value with each drive command. If the
phone stops sending commands, the ESP32 stops the motors after 400 ms. The
December 10 [drive test note and recording](../../../req-rs-01-rover-drive/2026-12-10/README.md)
document the student's REQ-RS-01 pass at 258 inches from outside the room.
The exact flashed firmware remains unidentified, so this test does not verify
that the Version 3 revision was used.

The repository sketch compiled with Arduino CLI, `esp32:esp32:esp32`, and
ESP32 Arduino core 3.3.6 on December 10: 947,763 bytes of program storage
and 45,832 bytes of global variables. This verifies the build only; it does
not verify the physical speed slider or corrected direction.
