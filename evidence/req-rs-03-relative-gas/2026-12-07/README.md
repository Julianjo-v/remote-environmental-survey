# BME680 relative-gas response — 2026-12-07

The user supplied a [Serial Monitor screenshot](serial-gas-resistance.png) of a BME680 `gas_ohms` stream during a reported isopropyl alcohol exposure. Visible readings start near 55,000 ohms, drop to roughly 3,800–6,400 ohms, and then recover toward roughly 33,000 ohms. This is evidence of a large change in this sensor's gas-resistance output during this bench observation, not identification or quantification of isopropyl alcohol.

The [CSV transcription](../../../experiments/bme680-edge-impulse/2026-12-07/real_gas_response_from_screenshot.csv) contains the visible gas-resistance values with elapsed millisecond timestamps calculated from the screenshot clock. The screenshot does not show simultaneous temperature, humidity, or pressure, and the device/sample calibration was not independently verified here. The sequence is insufficient for three location-tagged map readings under `REQ-RS-03`, and it does not by itself verify the `REQ-RS-04` 125% baseline decision rule.

The separate `synthetic_*.csv` files in the experiments directory are fabricated model-input examples and must not be cited as physical sensor observations.
