"""Stream a Raspberry Pi CSI camera to a phone on the same local Wi-Fi.

Requires Raspberry Pi OS with python3-picamera2. Run on the Pi, not on Windows.
"""

from __future__ import annotations

import argparse
import io
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Condition


class StreamingOutput(io.BufferedIOBase):
    def __init__(self) -> None:
        self.frame: bytes | None = None
        self.sequence = 0
        self.condition = Condition()

    def write(self, buffer: bytes) -> int:
        with self.condition:
            self.frame = bytes(buffer)
            self.sequence += 1
            self.condition.notify_all()
        return len(buffer)


def make_handler(output: StreamingOutput) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/":
                page = (
                    "<!doctype html><html><head><meta name='viewport' "
                    "content='width=device-width,initial-scale=1'></head>"
                    "<body style='margin:0;background:#000;color:#fff;"
                    "font-family:sans-serif'><h1 style='font-size:1rem;"
                    "text-align:center'>Rover FPV prototype</h1>"
                    "<img src='/stream.mjpg' alt='Live camera' "
                    "style='display:block;width:100%;height:auto;max-height:90vh;"
                    "object-fit:contain'></body></html>"
                ).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(page)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(page)
                return

            if self.path != "/stream.mjpg":
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            self.send_response(HTTPStatus.OK)
            self.send_header(
                "Content-Type", "multipart/x-mixed-replace; boundary=FRAME"
            )
            self.send_header("Cache-Control", "no-store, max-age=0")
            self.end_headers()
            last_sequence = 0
            try:
                while True:
                    with output.condition:
                        output.condition.wait_for(
                            lambda: output.sequence != last_sequence, timeout=5
                        )
                        if output.sequence == last_sequence or output.frame is None:
                            continue
                        frame = output.frame
                        last_sequence = output.sequence
                    self.wfile.write(b"--FRAME\r\n")
                    self.wfile.write(b"Content-Type: image/jpeg\r\n")
                    self.wfile.write(
                        f"Content-Length: {len(frame)}\r\n\r\n".encode("ascii")
                    )
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass  # The phone closed or refreshed the stream.

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    parser.add_argument("--fps", type=float, default=15.0)
    args = parser.parse_args()
    if not (0 < args.port < 65536):
        parser.error("--port must be between 1 and 65535")
    if args.width < 64 or args.height < 64 or not (1 <= args.fps <= 60):
        parser.error("Use dimensions of at least 64 pixels and 1–60 fps")

    # Import here so the HTTP code can be checked without Pi camera hardware.
    from picamera2 import Picamera2
    from picamera2.encoders import JpegEncoder
    from picamera2.outputs import FileOutput

    output = StreamingOutput()
    camera = Picamera2()
    camera.configure(
        camera.create_video_configuration(
            main={"size": (args.width, args.height)},
            controls={"FrameRate": args.fps},
        )
    )
    server = ThreadingHTTPServer(("0.0.0.0", args.port), make_handler(output))
    server.daemon_threads = True
    recording = False
    try:
        camera.start_recording(JpegEncoder(), FileOutput(output))
        recording = True
        print(f"FPV server listening on port {args.port}; press Ctrl+C to stop")
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        if recording:
            camera.stop_recording()
        camera.close()


if __name__ == "__main__":
    main()
