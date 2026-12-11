"""Send a PNG or JPEG map to the watch from a laptop or Raspberry Pi.

Requires Pillow: python -m pip install Pillow
Uses only Python's standard library for the HTTP request.
"""

import argparse
import secrets
import struct
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

MAX_W = 320
MAX_H = 300


def make_wimg(path: Path) -> bytes:
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
        image.thumbnail((MAX_W, MAX_H), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", image.size, (0, 0, 0, 255))
        canvas.alpha_composite(image)
        rgb = canvas.convert("RGB")
    width, height = rgb.size
    packet = bytearray(8 + width * height * 2)
    packet[:4] = b"WIMG"
    struct.pack_into("<HH", packet, 4, width, height)
    for i, (r, g, b) in enumerate(rgb.getdata()):
        pixel = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        struct.pack_into("<H", packet, 8 + i * 2, pixel)
    return bytes(packet)


def send(packet: bytes, watch_url: str) -> str:
    boundary = "watch" + secrets.token_hex(12)
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="image"; filename="map.wimg"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode("ascii") + packet + f"\r\n--{boundary}--\r\n".encode("ascii")
    url = watch_url.rstrip("/") + "/upload"
    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read().decode("utf-8", errors="replace")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="PNG/JPEG/WebP map or photo")
    parser.add_argument(
        "--watch-url",
        default="http://192.168.4.1",
        help="Watch address; use the STA IP shown on the watch when joined to Pi Wi-Fi",
    )
    args = parser.parse_args()
    try:
        packet = make_wimg(args.image)
        width, height = struct.unpack_from("<HH", packet, 4)
        print(f"Sending {width} x {height} image ({len(packet)} bytes)")
        print(send(packet, args.watch_url))
    except (OSError, ValueError, urllib.error.URLError) as exc:
        parser.exit(1, f"Upload failed: {exc}\n")


if __name__ == "__main__":
    main()
