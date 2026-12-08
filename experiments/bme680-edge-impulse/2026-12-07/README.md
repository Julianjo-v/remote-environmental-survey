# BME680 Edge Impulse data preparation — 2026-12-07 to 2026-12-08

These files document data-format and model-input experiments. **All `synthetic_*.csv` files are fabricated examples, not BME680 measurements or physical validation.** They should remain outside the Training dataset and outside claims that `REQ-RS-03` or `REQ-RS-04` passed.

| File | Origin and intended use |
| --- | --- |
| `synthetic_normal.csv` | Fabricated four-axis steady-room example near 55 kΩ. |
| `synthetic_changed_air.csv` | Fabricated four-axis air-change example near 55 kΩ with a deliberate resistance drop and recovery. |
| `synthetic_changed_air_matched_37k.csv` | Fabricated four-axis example adjusted to the user's reported normal range near 37 kΩ, 21.7 °C, 28–29% humidity, and 995.9 hPa, with a deliberate resistance drop. |
| `real_gas_response_from_screenshot.csv` | Transcription of the separate [user-supplied Serial Monitor screenshot](../../../evidence/req-rs-03-relative-gas/2026-12-07/serial-gas-resistance.png), with `timestamp` calculated relative to its first visible clock time. It has gas resistance only. |

The synthetic files have columns `timestamp,temperature_C,humidity_pct,pressure_hPa,gas_ohms` at 10,000 ms intervals. The real transcription has only `timestamp,gas_ohms` at about 1.36 s intervals. It cannot be classified unchanged with the existing four-axis model trained around a 10 s sample interval. These files are model-testing materials, not proof of a selective gas detector or an accurate room map.
