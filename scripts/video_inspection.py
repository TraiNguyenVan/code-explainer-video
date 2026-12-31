#!/usr/bin/env python3
"""Extract evenly-spaced or custom timestamps from an MP4 into a labeled contact sheet PNG."""

import argparse
import math
import os
import subprocess
import tempfile
from PIL import Image, ImageDraw


def probe_duration(video_path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            video_path,
        ],
        text=True,
    ).strip()
    return float(out)


def extract_frame(video_path: str, ts: float, out_png: str) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            f"{ts:.3f}",
            "-i",
            video_path,
            "-frames:v",
            "1",
            "-q:v",
            "2",
            out_png,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def build_contact_sheet(
    video_path: str,
    out_path: str,
    timestamps: list[float],
    cols: int = 2,
    tile_width: int = 640,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    tiles: list[tuple[float, Image.Image]] = []

    with tempfile.TemporaryDirectory() as tmp:
        for idx, ts in enumerate(timestamps):
            frame_path = os.path.join(tmp, f"frame_{idx:02d}.png")
            extract_frame(video_path, ts, frame_path)
            img = Image.open(frame_path).convert("RGB")
            ratio = tile_width / img.width
            tile_h = int(img.height * ratio)
            img = img.resize((tile_width, tile_h), Image.Resampling.LANCZOS)
            tiles.append((ts, img))

    if not tiles:
        raise RuntimeError("No frames extracted.")

    tile_h = tiles[0][1].height
    header_h = 26
    pad = 8
    rows = math.ceil(len(tiles) / cols)
    sheet_w = cols * tile_width + (cols + 1) * pad
    sheet_h = rows * (tile_h + header_h) + (rows + 1) * pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)

    for idx, (ts, img) in enumerate(tiles):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tile_width + pad)
        y = pad + r * (tile_h + header_h + pad)
        draw.text((x + 4, y + 6), f"t = {ts:.1f}s", fill=(20, 20, 20))
        sheet.paste(img, (x, y + header_h))

    sheet.save(out_path)
    print(f"Saved contact sheet ({len(tiles)} frames) -> {out_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a contact sheet from an MP4.")
    parser.add_argument("video", help="Input MP4 video path")
    parser.add_argument("output", help="Output contact sheet PNG path")
    parser.add_argument("--count", type=int, default=6, help="Number of evenly spaced frames")
    parser.add_argument("--timestamps", type=str, default="", help="Comma-separated timestamps in seconds")
    parser.add_argument("--cols", type=int, default=2, help="Number of grid columns")
    args = parser.parse_args()

    dur = probe_duration(args.video)
    if args.timestamps.strip():
        ts_list = [max(0.0, min(dur - 0.1, float(x.strip()))) for x in args.timestamps.split(",") if x.strip()]
    else:
        n = max(1, args.count)
        ts_list = [dur * (i + 0.5) / n for i in range(n)]

    build_contact_sheet(args.video, args.output, ts_list, cols=args.cols)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
