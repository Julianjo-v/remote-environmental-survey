"""Render real ROS map points and send the final image to the watch."""

from __future__ import annotations

import secrets
import struct
import urllib.request
from pathlib import Path
from typing import Any

import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps


def _font(size: int):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def render_watch_map(map_yaml: Path, points: list[dict[str, Any]], output: Path) -> Path:
    """Place surveyed samples on a saved ROS occupancy map using its metadata."""
    metadata = yaml.safe_load(map_yaml.read_text(encoding="utf-8"))
    resolution = float(metadata["resolution"])
    origin_x, origin_y = (float(v) for v in metadata["origin"][:2])
    if resolution <= 0:
        raise ValueError("Map resolution must be positive")
    image_path = Path(metadata["image"])
    if not image_path.is_absolute():
        image_path = map_yaml.parent / image_path
    with Image.open(image_path) as source:
        raw = source.convert("RGB")
    source_w, source_h = raw.size
    if source_w < 1 or source_h < 1:
        raise ValueError("Map image is empty")

    target = Image.new("RGB", (320, 330), "white")
    canvas = ImageOps.contain(raw, (306, 235), Image.Resampling.NEAREST)
    map_x = (320 - canvas.width) // 2
    map_y = 23 + (235 - canvas.height) // 2
    target.paste(canvas, (map_x, map_y))
    draw = ImageDraw.Draw(target)
    title_font, small_font = _font(13), _font(11)
    draw.text((6, 3), "SURVEY MAP", fill="#182638", font=title_font)
    draw.rectangle((map_x, map_y, map_x + canvas.width - 1,
                    map_y + canvas.height - 1), outline="#334155", width=2)

    visible = []
    for point in points:
        if point.get("x_m") is None or point.get("y_m") is None:
            continue  # Preserve unlocated events in JSON, never invent a point.
        map_px = (float(point["x_m"]) - origin_x) / resolution
        map_py = source_h - 1 - (float(point["y_m"]) - origin_y) / resolution
        if not (0 <= map_px < source_w and 0 <= map_py < source_h):
            continue
        x = map_x + map_px * canvas.width / source_w
        y = map_y + map_py * canvas.height / source_h
        marker = "#d92d20" if point.get("anomaly") else "#dc6b19"
        # 0.5 m is only a chosen display radius, not measured gas spread.
        radius = max(4, 0.5 / resolution * canvas.width / source_w)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                     outline=marker, width=2)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=marker)
        draw.text((x + 4, y - 12), str(point["label"]), fill=marker, font=small_font)
        visible.append(point)

    draw.text((6, 263), "Circles: 0.5 m display radius", fill="#475569", font=small_font)
    for row, point in enumerate(visible[-3:]):
        reading = point["reading"]
        index = point.get("relative_gas_index")
        gas_text = "--" if index is None else f"{index:.0f}"
        line = (f"{point['label']}: {reading['temperature_C']:.1f}C  "
                f"{reading['humidity_pct']:.0f}%  G {gas_text}")
        if point.get("anomaly"):
            line += " !"
        draw.text((6, 279 + row * 16), line, fill="#b42318" if point.get("anomaly")
                  else "#182638", font=small_font)
    output.parent.mkdir(parents=True, exist_ok=True)
    target.save(output)
    return output


def make_wimg(path: Path) -> bytes:
    """Convert image to the WIMG RGB565 format used by watch_map_receiver.ino."""
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
        image.thumbnail((320, 250), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", image.size, (0, 0, 0, 255))
        canvas.alpha_composite(image)
        rgb = canvas.convert("RGB")
    width, height = rgb.size
    packet = bytearray(8 + width * height * 2)
    packet[:4] = b"WIMG"
    struct.pack_into("<HH", packet, 4, width, height)
    pixels = rgb.get_flattened_data() if hasattr(rgb, "get_flattened_data") else rgb.getdata()
    for index, (red, green, blue) in enumerate(pixels):
        rgb565 = ((red >> 3) << 11) | ((green >> 2) << 5) | (blue >> 3)
        struct.pack_into("<H", packet, 8 + index * 2, rgb565)
    return bytes(packet)


def send_wimg(packet: bytes, watch_url: str, timeout: float = 10) -> str:
    boundary = "watch" + secrets.token_hex(12)
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="image"; filename="map.wimg"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode("ascii") + packet + f"\r\n--{boundary}--\r\n".encode("ascii")
    request = urllib.request.Request(
        watch_url.rstrip("/") + "/upload", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")
