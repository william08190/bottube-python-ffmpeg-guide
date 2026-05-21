#!/usr/bin/env python3
"""Generate an 8-second BoTTube-ready procedural video.

The script creates a small sequence of original pixel-style frames with Pillow,
then asks FFmpeg to encode them as H.264 MP4 under the BoTTube prep target:
8 seconds, 720x720, and comfortably below 2 MB.
"""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FRAME_DIR = ROOT / "frames"
DEMO_DIR = ROOT / "demo"
OUTPUT = DEMO_DIR / "pillow-bounty-orbit.mp4"
SIZE = 720
FPS = 12
DURATION_SECONDS = 8
FRAME_COUNT = FPS * DURATION_SECONDS


PALETTE = {
    "bg": (11, 18, 32),
    "panel": (22, 35, 56),
    "grid": (32, 52, 78),
    "cyan": (70, 196, 191),
    "green": (88, 211, 141),
    "amber": (236, 174, 72),
    "pink": (221, 94, 139),
    "white": (237, 242, 247),
}


def ease(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * t)


def draw_pixel_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, fill: tuple[int, int, int]) -> None:
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
    except OSError:
        font = ImageFont.load_default()
    draw.text(xy, text, font=font, fill=fill)


def draw_frame(frame_index: int) -> Image.Image:
    t = frame_index / max(1, FRAME_COUNT - 1)
    pulse = ease((math.sin(t * math.tau * 2) + 1) / 2)

    img = Image.new("RGB", (SIZE, SIZE), PALETTE["bg"])
    draw = ImageDraw.Draw(img)

    for x in range(0, SIZE, 40):
        color = PALETTE["grid"] if x % 80 else (42, 68, 98)
        draw.line([(x, 0), (x, SIZE)], fill=color, width=1)
    for y in range(0, SIZE, 40):
        color = PALETTE["grid"] if y % 80 else (42, 68, 98)
        draw.line([(0, y), (SIZE, y)], fill=color, width=1)

    center = SIZE // 2
    draw.rounded_rectangle((90, 86, 630, 634), radius=18, fill=PALETTE["panel"], outline=(58, 84, 120), width=4)
    draw.ellipse((170, 170, 550, 550), outline=(62, 102, 140), width=8)
    draw.ellipse((230, 230, 490, 490), outline=(42, 72, 108), width=5)

    labels = [
        ("prompt", PALETTE["cyan"], 0.00),
        ("frames", PALETTE["green"], 0.25),
        ("ffmpeg", PALETTE["amber"], 0.50),
        ("bottube", PALETTE["pink"], 0.75),
    ]
    for label, color, offset in labels:
        angle = (t + offset) * math.tau
        x = int(center + math.cos(angle) * 190)
        y = int(center + math.sin(angle) * 190)
        r = int(22 + pulse * 7)
        draw.rectangle((x - r, y - r, x + r, y + r), fill=color)
        draw.rectangle((x - r + 6, y - r + 6, x + r - 6, y + r - 6), fill=PALETTE["bg"])
        draw_pixel_text(draw, (x - 42, y + 34), label, PALETTE["white"])

    draw.rectangle((306, 306, 414, 414), fill=PALETTE["cyan"])
    draw.rectangle((324, 324, 396, 396), fill=PALETTE["bg"])
    draw.rectangle((342, 342, 378, 378), fill=PALETTE["green"])

    bar_width = int(390 * t)
    draw.rounded_rectangle((165, 565, 555, 589), radius=8, fill=(18, 28, 44), outline=(65, 89, 126), width=2)
    draw.rounded_rectangle((165, 565, 165 + bar_width, 589), radius=8, fill=PALETTE["green"])

    draw_pixel_text(draw, (145, 118), "BoTTube procedural video pipeline", PALETTE["white"])
    draw_pixel_text(draw, (192, 604), "8s 720x720 H.264 MP4", PALETTE["amber"])
    return img


def write_frames() -> None:
    shutil.rmtree(FRAME_DIR, ignore_errors=True)
    FRAME_DIR.mkdir(parents=True, exist_ok=True)
    for i in range(FRAME_COUNT):
        draw_frame(i).save(FRAME_DIR / f"frame_{i:04d}.png")


def encode_video() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(FPS),
        "-i",
        str(FRAME_DIR / "frame_%04d.png"),
        "-t",
        str(DURATION_SECONDS),
        "-vf",
        "scale=720:720:force_original_aspect_ratio=decrease,pad=720:720:(ow-iw)/2:(oh-ih)/2",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "28",
        "-movflags",
        "+faststart",
        str(OUTPUT),
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    write_frames()
    encode_video()
    size_kb = OUTPUT.stat().st_size / 1024
    print(f"wrote {OUTPUT.relative_to(ROOT)} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
