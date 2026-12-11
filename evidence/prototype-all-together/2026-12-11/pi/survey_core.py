"""Small, testable parts of the Gate 2 Pi survey controller."""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any


@dataclass(frozen=True)
class Reading:
    timestamp: str
    temperature_C: float
    humidity_pct: float
    pressure_hPa: float
    gas_ohms: float

    def json(self) -> dict[str, Any]:
        return asdict(self)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def relative_gas_index(baseline_ohms: float | None, gas_ohms: float) -> float | None:
    """Proposed rising index for falling BME680 resistance; baseline = 100.

    This is a project metric to test, not a gas concentration or gas identity.
    """
    if baseline_ohms is None or baseline_ohms <= 0 or gas_ohms <= 0:
        return None
    return 100.0 * baseline_ohms / gas_ohms


def baseline_from(readings: list[Reading], minimum: int = 10) -> float:
    valid = [r.gas_ohms for r in readings if r.gas_ohms > 0]
    if len(valid) < minimum:
        raise ValueError(f"Need at least {minimum} valid room readings for baseline")
    return float(median(valid[-minimum:]))


class BME680Reader:
    def __init__(self, address: int = 0x77):
        import board
        import adafruit_bme680

        self.sensor = adafruit_bme680.Adafruit_BME680_I2C(board.I2C(), address=address)

    def read(self) -> Reading:
        sensor = self.sensor
        return Reading(
            timestamp=now_iso(),
            temperature_C=round(float(sensor.temperature), 2),
            humidity_pct=round(float(sensor.relative_humidity), 2),
            pressure_hPa=round(float(sensor.pressure), 2),
            gas_ohms=float(sensor.gas),
        )


class DemoReader:
    """Clearly simulated values for testing the web UI without Pi hardware."""

    def __init__(self):
        self.count = 0

    def read(self) -> Reading:
        self.count += 1
        gas = 40000.0 if self.count % 20 < 15 else 30000.0
        return Reading(now_iso(), 22.0, 40.0, 1000.0, gas)


class EdgeImpulseGasModel:
    """Optional ARMv7 model; accept gas-only or logged four-axis raw windows."""

    def __init__(self, model_path: Path, sample_seconds: float):
        from edge_impulse_linux.runner import ImpulseRunner

        self.runner = ImpulseRunner(str(model_path))
        try:
            info = self.runner.init()
            params = info["model_parameters"]
            self.axis_count = int(params["axis_count"])
            feature_count = int(params["input_features_count"])
            if self.axis_count not in (1, 4) or feature_count < self.axis_count or feature_count % self.axis_count:
                raise ValueError("Expected a gas-only or four-axis BME680 time-series model")
            self.count = feature_count // self.axis_count
            interval_seconds = float(params.get("interval_ms", 0)) / 1000.0
            if interval_seconds > 0 and abs(interval_seconds - sample_seconds) > max(0.5, interval_seconds * 0.05):
                raise ValueError(
                    f"Model expects {interval_seconds:g}s samples, controller uses {sample_seconds:g}s"
                )
        except Exception:
            self.runner.stop()
            raise
        self.values: deque[Reading] = deque(maxlen=self.count)
        self.drop_in_window = False

    def add(self, reading: Reading) -> float | None:
        self.values.append(reading)
        self.drop_in_window = False
        if len(self.values) != self.count:
            return None
        self.drop_in_window = reading.gas_ohms < self.values[0].gas_ohms
        if self.axis_count == 1:
            features = [row.gas_ohms for row in self.values]
        else:
            # Order recorded in the user's Edge Impulse training log.
            features = [value for row in self.values for value in (
                row.temperature_C, row.humidity_pct, row.pressure_hPa, row.gas_ohms
            )]
        response = self.runner.classify(features)
        score = response.get("result", {}).get("anomaly")
        if score is None:
            raise ValueError("Model returned no anomaly score; check the deployed impulse")
        return float(score)

    def close(self) -> None:
        self.runner.stop()
