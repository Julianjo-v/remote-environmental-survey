"""FPV stream with a choice of JPEG encoder, reusing the existing fpv_stream.py.

The original pi_zero2w_fpv_test/fpv_stream.py (the one used in the reported
~0.23 s iPhone test) uses picamera2's JpegEncoder, which compresses every frame
in software on the Zero 2 W's CPU. When mapping and the gas model share that
CPU, the hardware MJPEG encoder (MJPEGEncoder, VideoCore V4L2) should leave
more headroom. That benefit is expected, NOT measured yet: compare both with
plan step 8 before relying on it.

The HTTP page and stream handler are imported from the original file, which
is not modified. Same URL as before: http://PI_IP:8000 and /stream.mjpg
"""

from __future__ import annotations

import argparse
import os
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path


def load_original(fpv_dir: Path):
    sys.path.insert(0, str(fpv_dir))
    import fpv_stream  # noqa: E402  (the unmodified original)
    return fpv_stream


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--width", type=int, default=480)
    parser.add_argument("--height", type=int, default=360)
    parser.add_argument("--fps", type=float, default=15.0)
    parser.add_argument("--encoder", choices=["hw", "sw"], default="hw")
    parser.add_argument("--quality", type=int, default=70,
                        help="software JPEG quality (sw only)")
    parser.add_argument("--fpv-dir", type=Path,
                        default=Path(os.environ.get("FPV_DIR", Path.home() / "pi_zero2w_fpv_test")))
    args = parser.parse_args()
    if not (0 < args.port < 65536) or args.width < 64 or args.height < 64 or not 1 <= args.fps <= 60:
        parser.error("Invalid port, size or fps")

    original = load_original(args.fpv_dir)
    from picamera2 import Picamera2
    from picamera2.outputs import FileOutput

    output = original.StreamingOutput()
    camera = Picamera2()
    camera.configure(camera.create_video_configuration(
        main={"size": (args.width, args.height)},
        controls={"FrameRate": args.fps},
        buffer_count=4,
    ))
    if args.encoder == "hw":
        from picamera2.encoders import MJPEGEncoder
        encoder = MJPEGEncoder()  # VideoCore hardware encoder
    else:
        from picamera2.encoders import JpegEncoder
        encoder = JpegEncoder(q=args.quality)

    server = ThreadingHTTPServer(("0.0.0.0", args.port), original.make_handler(output))
    server.daemon_threads = True
    recording = False
    try:
        camera.start_recording(encoder, FileOutput(output))
        recording = True
        print(f"FPV ({args.encoder} encoder) on port {args.port}", flush=True)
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
