# Edge Impulse gas-anomaly model training — 2026-12-10

I used Edge Impulse to train a gas-resistance anomaly model for the BME680 prototype. The screenshots in this folder record the dataset and impulse configuration. I then tested the trained model with a **synthetic** sample containing two edited gas-resistance drops. This is model-development evidence for `REQ-RS-04`; the sample is not a physical gas exposure, a mapped reading, or an on-device Pi inference test. Shared logbook entry L-30 records this session.

## Training setup shown in Edge Impulse

- [Dataset view](edge-impulse-dataset.png): the interface shows 58 h 44 min 37 s of dataset duration; the ROOM training set shows 46 h 32 min 51 s and 16,558 windows. The visible split is 79% training and 21% testing, with 46 training and 15 test samples shown. These are interface counts, not independently repeated training runs.
- [Impulse view](edge-impulse-impulse.png): time-series data feed a Flatten processing block and an anomaly detection learning block. The screenshot shows a 60 s window and 10 s window stride.
- [Feature view](edge-impulse-features.png) and [Flatten settings](edge-impulse-flatten-settings.png): I selected gas-resistance features, including standard deviation, skewness, and kurtosis. The screenshot shows no normalization. The JSON test file retains four input columns, but only `gas_ohms` features were selected for this anomaly model.
- [GMM settings](edge-impulse-gmm-settings.png): the anomaly block uses a Gaussian mixture model with four clusters. Any RAM or inference-performance figures in the interface are estimates for its selected target, not measurements on the Raspberry Pi Zero 2 W.

## Synthetic validation sample

The unchanged [test_sudden_gas_drops.json](test_sudden_gas_drops.json) is an Edge Impulse uploader-format sample with **360 rows**, a **10,009 ms** interval, and columns `temperature_C`, `humidity_pct`, `pressure_hPa`, and `gas_ohms`. I edited sudden drops into the gas-resistance series to challenge the trained model; the JSON is synthetic test input, not a sensor recording. Its gas-resistance values range from 2,662 to 14,804 ohms.

The unchanged [classification result text](synthetic-classification-results.txt) records timestamp/anomaly-score output. Notable peaks are **527.66 at 990,891 ms** and **740.35 at 2,392,151 ms**, near the two synthetic drop episodes. Smaller elevated scores appear around the recovery periods. These are model scores, not gas concentrations, error rates, or a defined alarm threshold. This run alone does not establish sensitivity, specificity, false-alarm rate, or performance on physical sensor data.

## Evidence status

This training and synthetic test show that the Edge Impulse model assigns large anomaly scores to the edited gas-resistance changes. `REQ-RS-04` specifically requires a physical baseline-relative decision that flags **125** and does not flag **124** when baseline is **100**; this GMM score test does not verify that boundary or the final alarm rule. `REQ-RS-03` still needs at least three **real, location-tagged** temperature, humidity, and relative-gas readings on a map. Neither requirement is passed by this synthetic sample. The model has not been demonstrated running on the Pi with the BME680 and mapping pipeline.

## Original-file record

The files below were copied without altering their contents. SHA-256 checks matched each source and repository copy.

| Repository file | Bytes | SHA-256 |
| --- | ---: | --- |
| [test_sudden_gas_drops.json](test_sudden_gas_drops.json) | 10,273 | `C1CBF4D70421B8F3CCEC92F7854B74B7021D5271336930DBA2383C4D382CDA6A` |
| [synthetic-classification-results.txt](synthetic-classification-results.txt) | 5,528 | `01C94EF50361FA93EB81C01853833CA27AB7B2ECE29ED2538FB9EFA55CD01DF6` |
| [edge-impulse-dataset.png](edge-impulse-dataset.png) | 208,905 | `805365E2D796FA6831B26310FF455D576204A3E89C2E012C188345AE5DD6499E` |
| [edge-impulse-impulse.png](edge-impulse-impulse.png) | 611,834 | `9B1295169A85DEF1DB4CD7F03C53A2D4CFA6C881CE88FE2FFAD9931B708D801B` |
| [edge-impulse-features.png](edge-impulse-features.png) | 403,340 | `4A314DB10B050B940A51512E4AA615AB065D625A39CA71A8CF3133F7BD2D9DBC` |
| [edge-impulse-flatten-settings.png](edge-impulse-flatten-settings.png) | 337,842 | `6DD26E704A198EBB415C530ED9A7A9E06BE9F9F04E41EB77C0665F93B0617AEB` |
| [edge-impulse-gmm-settings.png](edge-impulse-gmm-settings.png) | 308,054 | `AC6E20454FD802001C9C7AE10B8FC99AF56C1B59046CB6373AF4C7D8B79B57D8` |
