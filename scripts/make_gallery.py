#!/usr/bin/env python3
"""Combine 2 or more rendered long-image PNGs into a horizontal gallery sheet.

Usage:
    python3 make_gallery.py <out.png> <img1.png> <img2.png> ...
        [--card-width=520] [--gap=36] [--pad=52] [--bg=#121417] [--labels="A,B"]
"""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    h = value.strip().lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a horizontal series gallery PNG.")
    parser.add_argument("output", help="Output gallery PNG path.")
    parser.add_argument("images", nargs="+", help="Input PNG images in order.")
    parser.add_argument("--card-width", type=int, default=520)
    parser.add_argument("--gap", type=int, default=36)
    parser.add_argument("--pad", type=int, default=52)
    parser.add_argument("--bg", default="#121417")
    parser.add_argument("--labels", default="", help="Comma-separated top labels matching image order.")
    args = parser.parse_args()

    labels = [s.strip() for s in args.labels.split(",") if s.strip()] if args.labels else []
    header_h = 44 if labels else 0

    resized = []
    for p in args.images:
        im = Image.open(p).convert("RGB")
        target_h = round(im.height * args.card_width / im.width)
        resized.append(im.resize((args.card_width, target_h), Image.Resampling.LANCZOS))

    max_h = max(r.height for r in resized)
    total_w = args.pad * 2 + args.card_width * len(resized) + args.gap * (len(resized) - 1)
    total_h = args.pad * 2 + header_h + max_h

    canvas = Image.new("RGB", (total_w, total_h), hex_to_rgb(args.bg))
    draw = ImageDraw.Draw(canvas)
    font = load_font(18)

    x = args.pad
    for i, r in enumerate(resized):
        if labels and i < len(labels):
            draw.text((x, args.pad), labels[i], fill=(210, 214, 220), font=font)
        canvas.paste(r, (x, args.pad + header_h))
        x += args.card_width + args.gap

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")
    print(f"Saved gallery: {out_path} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
