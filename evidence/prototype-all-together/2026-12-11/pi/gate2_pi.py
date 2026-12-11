"""Local Pi dashboard for video, BME680 readings, survey points and watch maps.

The SLAM launcher and Edge Impulse .eim are optional until they are ready.
No fabricated map or sensor point is used in hardware mode.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shlex
import signal
import subprocess
import threading
import time
from collections import deque
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from survey_core import (
    BME680Reader, DemoReader, EdgeImpulseGasModel, Reading,
    baseline_from, relative_gas_index,
)
from watch_map import make_wimg, render_watch_map, send_wimg


PAGE = """<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gate 2 rover</title><style>
body{font:16px system-ui;background:#101820;color:#eef2f6;max-width:780px;margin:0 auto;padding:15px}
button,input{font:inherit;padding:9px;margin:4px}button{background:#2474bd;color:white;border:0;border-radius:7px}
.card{background:#1d2935;padding:14px;border-radius:10px;margin:12px 0}img{max-width:100%}
#video{width:100%;background:#000}.warn{color:#ffcc66}small{color:#b8c8d5}
</style></head><body>
<h1>Rover survey controller</h1><div id="mode" class="warn"></div>
<div class="card"><h2>Live camera</h2><img id="video" alt="Pi camera stream"><small>The camera stream runs separately on port CAMERA_PORT.</small></div>
<div class="card"><h2>BME680 live readings</h2><div id="readings">Waiting for sensor...</div>
<button onclick="action('/api/baseline')">Set baseline from last 10 room samples</button>
<div id="inference"></div></div>
<div class="card"><h2>Survey and map</h2><button onclick="action('/api/start')">Start survey</button>
<button onclick="action('/api/stop')">Finish survey</button>
<button onclick="action('/api/mark')">Save point at current pose</button>
<button onclick="action('/api/send-watch')">Send finished map to watch</button>
<p id="mapping"></p><img id="map" alt="Saved survey map">
<p><small>Points require a recent SLAM pose. An anomaly without one is saved as unlocated.</small></p></div>
<div class="card"><h2>Events</h2><pre id="events"></pre><small id="message"></small></div>
<script>
const cameraPort=CAMERA_PORT;
document.getElementById('video').src=`http://${location.hostname}:${cameraPort}/stream.mjpg`;
async function action(path){
 try{const r=await fetch(path,{method:'POST'});const data=await r.json();
 document.getElementById('message').textContent=data.message||data.error||JSON.stringify(data);
 await refresh();}catch(e){document.getElementById('message').textContent=e.message;}
}
async function refresh(){
 try{const r=await fetch('/api/status',{cache:'no-store'});const s=await r.json();
 document.getElementById('mode').textContent=s.demo?'SIMULATED DEMO — not project evidence':'PHYSICAL SENSOR MODE';
 const a=s.reading;
 document.getElementById('readings').textContent=a?
 `Temp ${a.temperature_C} °C | Humidity ${a.humidity_pct}% | Pressure ${a.pressure_hPa} hPa | Gas ${a.gas_ohms} Ω | ${a.timestamp}`:
 `No reading yet. ${s.sensor_error||''}`;
 document.getElementById('inference').textContent=
 `Baseline: ${s.baseline_ohms??'not set'} Ω | Relative gas index: ${s.relative_gas_index??'--'} (flag at 125) | `+
 `Edge Impulse: ${s.model_status}; score ${s.ei_score??'--'}; threshold ${s.ei_threshold??'not set'}`;
 document.getElementById('mapping').textContent=
 `Survey: ${s.survey_active?'running':'stopped'} | Mapping: ${s.mapping_mode} | Pose: ${s.pose?`${s.pose.x_m.toFixed(2)}, ${s.pose.y_m.toFixed(2)} m`:'unavailable'} | `+
 `Located points: ${s.located_points} | Map file: ${s.map_available?'ready':'not saved'} | ${s.mapping_error||''}`;
 document.getElementById('events').textContent=s.events.map(e=>
 `${e.label} ${e.reading.timestamp} ${e.x_m===null?'UNLOCATED':`(${e.x_m.toFixed(2)},${e.y_m.toFixed(2)})`}`+
 ` T=${e.reading.temperature_C}C H=${e.reading.humidity_pct}% G=${e.reading.gas_ohms}Ω`+
 ` index=${e.relative_gas_index??'--'} EI=${e.ei_score??'--'} ${e.reasons?.join(',')||''}`).join('\\n');
 if(s.map_available)document.getElementById('map').src='/api/map.png?t='+Date.now();
 }catch(e){document.getElementById('message').textContent=e.message;}
}
setInterval(refresh,2500);refresh();
</script></body></html>"""


def safe_float(value: Any) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Non-finite number")
    return result


class Controller:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.sensor = DemoReader() if args.demo else BME680Reader(args.i2c_address)
        self.model = EdgeImpulseGasModel(args.model, args.sample_seconds) if args.model else None
        self.model_status = (f"loaded ({self.model.axis_count} axes, {self.model.count} samples)"
                             if self.model else "model not loaded")
        self.sensor_error = ""
        self.mapping_error = ""
        self.readings: deque[Reading] = deque(maxlen=1000)
        self.latest: Reading | None = None
        self.baseline_ohms: float | None = None
        self.ei_score: float | None = None
        self.anomaly_active = False
        self.pose: dict[str, Any] | None = None
        self.pose_received = 0.0
        self.events: list[dict[str, Any]] = []
        self.points: list[dict[str, Any]] = []
        self.survey_active = False
        self.mapping_mode = "not configured"
        self.mapping_process: subprocess.Popen | None = None
        self.run_dir: Path | None = None
        self.map_yaml = args.map_yaml

    def _append(self, filename: str, row: dict[str, Any]) -> None:
        if self.run_dir is None:
            return
        target = self.run_dir / filename
        with target.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")

    def _current_pose(self) -> dict[str, Any] | None:
        if self.pose is None or time.monotonic() - self.pose_received > 5.0:
            return None
        return self.pose.copy()

    def set_pose(self, x_m: float, y_m: float, source: str = "slam_tf") -> None:
        with self.lock:
            self.pose = {"x_m": safe_float(x_m), "y_m": safe_float(y_m), "source": source}
            self.pose_received = time.monotonic()

    def sample_once(self) -> None:
        reading = self.sensor.read()
        if reading.gas_ohms <= 0:
            raise ValueError("BME680 gas resistance must be positive")
        with self.lock:
            self.latest = reading
            self.readings.append(reading)
            if self.survey_active:
                self._append("readings.jsonl", reading.json())
            score = self.model.add(reading) if self.model else None
            self.ei_score = score
            index = relative_gas_index(self.baseline_ohms, reading.gas_ohms)
            reasons = []
            if index is not None and index >= 125.0:
                reasons.append("baseline_125")
            if (score is not None and self.args.ei_threshold is not None
                    and score >= self.args.ei_threshold and self.model.drop_in_window):
                reasons.append("edge_impulse")
            is_anomaly = bool(reasons)
            if self.survey_active and is_anomaly and not self.anomaly_active:
                event = self._new_point(reading, True, reasons, score, index)
                self.events.append(event)
                self._append("events.jsonl", event)
                if event["x_m"] is not None:
                    self.points.append(event)
            self.anomaly_active = is_anomaly
            self.sensor_error = ""

    def sampler(self) -> None:
        while not self.stop_event.is_set():
            started = time.monotonic()
            try:
                self.sample_once()
            except Exception as exc:
                with self.lock:
                    self.sensor_error = f"{type(exc).__name__}: {exc}"
            self.stop_event.wait(max(0.05, self.args.sample_seconds - (time.monotonic() - started)))

    def set_baseline(self) -> float:
        with self.lock:
            self.baseline_ohms = baseline_from(list(self.readings), 10)
            self.anomaly_active = False
            return self.baseline_ohms

    def _new_point(self, reading: Reading, anomaly: bool, reasons: list[str],
                   score: float | None, index: float | None) -> dict[str, Any]:
        pose = self._current_pose()
        label = f"P{len(self.points) + 1}" if not anomaly else f"A{len(self.events) + 1}"
        return {
            "label": label, "x_m": pose["x_m"] if pose else None,
            "y_m": pose["y_m"] if pose else None,
            "pose_source": pose["source"] if pose else None,
            "reading": reading.json(), "relative_gas_index": index,
            "ei_score": score, "anomaly": anomaly, "reasons": reasons,
        }

    def mark_point(self) -> dict[str, Any]:
        with self.lock:
            if not self.survey_active or self.latest is None:
                raise ValueError("Start survey and wait for a sensor reading")
            latest_time = datetime.fromisoformat(self.latest.timestamp)
            if (datetime.now(timezone.utc) - latest_time).total_seconds() > max(30, 3 * self.args.sample_seconds):
                raise ValueError("Latest sensor reading is stale; wait for a new sample")
            if self._current_pose() is None:
                raise ValueError("No recent map pose; point was not invented")
            point = self._new_point(
                self.latest, False, [], self.ei_score,
                relative_gas_index(self.baseline_ohms, self.latest.gas_ohms),
            )
            self.points.append(point)
            self._append("points.jsonl", point)
            return point

    def start(self) -> str:
        with self.lock:
            if self.survey_active:
                raise ValueError("Survey is already running")
            self.args.output.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            self.run_dir = self.args.output / stamp
            self.run_dir.mkdir(exist_ok=False)
            self.points = []
            self.events = []
            self.anomaly_active = False
            self.mapping_error = ""
            if self.args.slam_start:
                command = shlex.split(self.args.slam_start)
                self.mapping_process = subprocess.Popen(command, cwd=self.run_dir)
                self.mapping_mode = "external SLAM launcher started"
            else:
                self.mapping_process = None
                self.mapping_mode = "recording only; SLAM launcher not configured"
            self.survey_active = True
            return f"Survey started ({self.mapping_mode}); files in {self.run_dir}"

    def finish(self) -> str:
        with self.lock:
            if not self.survey_active:
                raise ValueError("Survey is not running")
            self.survey_active = False
            process = self.mapping_process
            self.mapping_process = None
        if process and process.poll() is None:
            process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=5)
        if self.args.map_save:
            prefix = self.run_dir / "survey_map"
            command = [piece.replace("{prefix}", str(prefix))
                       for piece in shlex.split(self.args.map_save)]
            subprocess.run(command, check=True, timeout=40)
            self.map_yaml = prefix.with_suffix(".yaml")
        if self.map_available():
            image = self.render()
            return f"Survey stopped. Annotated watch map saved to {image}."
        return "Survey stopped; readings and events saved, no ROS map yet."

    def map_available(self) -> bool:
        return self.map_yaml is not None and self.map_yaml.is_file()

    def render(self) -> Path:
        with self.lock:
            if not self.map_available():
                raise ValueError("No saved ROS map YAML is available")
            points = [p.copy() for p in self.points]
            output = (self.run_dir or self.args.output) / "watch_map.png"
            return render_watch_map(self.map_yaml, points, output)

    def send_to_watch(self) -> str:
        if not self.args.watch_url:
            raise ValueError("Set --watch-url to the IP displayed on the watch")
        if self.survey_active:
            raise ValueError("Finish the survey before sending its map")
        image = self.render()
        started = time.monotonic()
        message = send_wimg(make_wimg(image), self.args.watch_url)
        elapsed = time.monotonic() - started
        with self.lock:
            self._append("transfer.jsonl", {"timestamp": datetime.now(timezone.utc).isoformat(),
                                          "seconds": round(elapsed, 3), "response": message})
        return f"{message} Transfer took {elapsed:.2f} s (measure end-to-end separately)."

    def status(self) -> dict[str, Any]:
        with self.lock:
            index = relative_gas_index(self.baseline_ohms, self.latest.gas_ohms) if self.latest else None
            pose = self._current_pose()
            return {
                "demo": self.args.demo, "reading": self.latest.json() if self.latest else None,
                "sensor_error": self.sensor_error,
                "baseline_ohms": self.baseline_ohms,
                "relative_gas_index": round(index, 2) if index is not None else None,
                "ei_score": self.ei_score, "ei_threshold": self.args.ei_threshold,
                "model_status": self.model_status, "survey_active": self.survey_active,
                "mapping_mode": self.mapping_mode,
                "pose": pose, "located_points": len(self.points),
                "events": self.events[-10:], "map_available": self.map_available(),
                "mapping_error": self.mapping_error,
            }


def make_handler(controller: Controller):
    class Handler(BaseHTTPRequestHandler):
        def reply_json(self, code: int, payload: dict[str, Any]):
            data = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                data = PAGE.replace("CAMERA_PORT", str(controller.args.camera_port)).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            elif path == "/dash":
                # One-screen dashboard (dashboard.html next to this file, read on each request)
                try:
                    html = (Path(__file__).with_name("dashboard.html")).read_text(encoding="utf-8")
                    data = html.replace("CAMERA_PORT", str(controller.args.camera_port)).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                except OSError as exc:
                    self.reply_json(404, {"error": f"dashboard.html missing: {exc}"})
            elif path == "/api/status":
                self.reply_json(200, controller.status())
            elif path == "/api/map.png":
                try:
                    image = controller.render().read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Content-Length", str(len(image)))
                    self.end_headers()
                    self.wfile.write(image)
                except (OSError, ValueError, KeyError) as exc:
                    self.reply_json(404, {"error": str(exc)})
            else:
                self.reply_json(404, {"error": "Not found"})

        def do_POST(self):
            path = urlparse(self.path).path
            try:
                if path == "/api/pose":
                    size = int(self.headers.get("Content-Length", "0"))
                    if size < 1 or size > 512:
                        raise ValueError("Invalid pose payload size")
                    body = json.loads(self.rfile.read(size))
                    controller.set_pose(body["x_m"], body["y_m"], "external_map_pose")
                    message = "Pose updated"
                elif path == "/api/baseline":
                    message = f"Baseline set to {controller.set_baseline():.0f} ohms"
                elif path == "/api/start":
                    message = controller.start()
                elif path == "/api/stop":
                    message = controller.finish()
                elif path == "/api/mark":
                    point = controller.mark_point()
                    message = f"Saved {point['label']} at ({point['x_m']:.2f}, {point['y_m']:.2f})"
                elif path == "/api/send-watch":
                    message = controller.send_to_watch()
                else:
                    self.reply_json(404, {"error": "Not found"})
                    return
                self.reply_json(200, {"message": message})
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
                self.reply_json(400, {"error": str(exc)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Simulated UI test, never physical evidence")
    parser.add_argument("--i2c-address", type=lambda s: int(s, 0), default=0x77)
    parser.add_argument("--sample-seconds", type=float, default=10.0)
    parser.add_argument("--model", type=Path, help="trained Edge Impulse Linux ARMv7 .eim")
    parser.add_argument("--ei-threshold", type=float, help="calibrated model anomaly score threshold")
    parser.add_argument("--slam-start", help="validated SLAM launch command on this computer")
    parser.add_argument("--map-save", help="validated map save command; use {prefix} for output prefix")
    parser.add_argument("--map-yaml", type=Path, help="existing saved ROS map YAML for testing")
    parser.add_argument("--watch-url", help="e.g. http://10.42.0.23 (watch STA IP)")
    parser.add_argument("--camera-port", type=int, default=8000)
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--output", type=Path, default=Path("survey_runs"))
    args = parser.parse_args()
    if args.sample_seconds <= 0 or args.port < 1 or args.port > 65535:
        parser.error("Invalid sample interval or port")
    if args.model and not args.model.is_file():
        parser.error("Model file does not exist")
    controller = Controller(args)
    thread = threading.Thread(target=controller.sampler, daemon=True)
    thread.start()
    server = ThreadingHTTPServer(("0.0.0.0", args.port), make_handler(controller))
    print(f"Open http://PI_IP:{args.port} on a phone or laptop joined to the Pi hotspot")
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        controller.stop_event.set()
        thread.join(timeout=3)
        if controller.model:
            controller.model.close()


if __name__ == "__main__":
    main()
