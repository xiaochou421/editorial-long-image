#!/usr/bin/env python3
"""Extract a WCAG-verified editorial palette from a cover image.

Usage:
    python3 analyze_palette.py <cover_image> [output.json]
"""
from __future__ import annotations

import argparse
import colorsys
import json
import math
from pathlib import Path
from PIL import Image


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (x / 255.0 for x in rgb)
    return (
        0.2126 * srgb_to_linear(r)
        + 0.7152 * srgb_to_linear(g)
        + 0.0722 * srgb_to_linear(b)
    )


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def hls_to_rgb255(h: float, l: float, s: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(
        h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s))
    )
    return (round(r * 255), round(g * 255), round(b * 255))


def hue_distance_deg(h1: float, h2: float) -> float:
    d = abs(h1 - h2) * 360.0
    return min(d, 360.0 - d)


def extract_palette(cover_path: Path, target_lum: float = 0.036) -> dict:
    img = Image.open(cover_path).convert("RGB")
    small = img.resize((160, 90), Image.Resampling.LANCZOS)
    quantized = small.quantize(colors=12, method=Image.Quantize.MEDIANCUT)
    palette_raw = quantized.getpalette()
    counts = sorted(quantized.getcolors(), key=lambda x: x[0], reverse=True)
    total_pixels = sum(c for c, _ in counts)

    clusters = []
    for count, idx in counts:
        rgb = tuple(palette_raw[idx * 3 : idx * 3 + 3])
        r, g, b = (x / 255.0 for x in rgb)
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        _, s_hsv, v_hsv = colorsys.rgb_to_hsv(r, g, b)
        clusters.append(
            {
                "rgb": rgb,
                "hex": rgb_to_hex(rgb),
                "share": round(count / total_pixels, 4),
                "h": h,
                "l": l,
                "s": s,
                "s_hsv": s_hsv,
                "v_hsv": v_hsv,
            }
        )

    # 1. Dominant chromatic cluster (HSV sat >= 0.15; fallback to most saturated)
    chromatic = [c for c in clusters if c["s_hsv"] >= 0.15 and c["v_hsv"] >= 0.08]
    if not chromatic:
        chromatic = sorted(clusters, key=lambda c: c["s_hsv"], reverse=True)
    dominant = chromatic[0] if chromatic else clusters[0]

    # 2. Dark editorial --bg from dominant hue (luminance in [0.025, 0.055], white contrast >= 11:1)
    bg_h = dominant["h"]
    bg_s = max(0.22, min(0.42, dominant["s"] if dominant["s"] >= 0.18 else 0.30))

    low, high = 0.02, 0.35
    best_bg = hls_to_rgb255(bg_h, 0.14, bg_s)
    best_diff = 999.0
    for _ in range(40):
        mid = (low + high) / 2.0
        cand = hls_to_rgb255(bg_h, mid, bg_s)
        lum = relative_luminance(cand)
        if abs(lum - target_lum) < best_diff:
            best_diff = abs(lum - target_lum)
            best_bg = cand
        if lum < target_lum:
            low = mid
        else:
            high = mid

    white = (255, 255, 255)
    bg_lum = relative_luminance(best_bg)
    _, bg_l_cur, _ = colorsys.rgb_to_hls(*(x / 255.0 for x in best_bg))
    while (bg_lum > 0.055 or contrast_ratio(white, best_bg) < 11.0) and bg_l_cur > 0.04:
        bg_l_cur -= 0.005
        best_bg = hls_to_rgb255(bg_h, bg_l_cur, bg_s)
        bg_lum = relative_luminance(best_bg)
    while bg_lum < 0.025 and bg_l_cur < 0.30:
        bg_l_cur += 0.005
        best_bg = hls_to_rgb255(bg_h, bg_l_cur, bg_s)
        bg_lum = relative_luminance(best_bg)

    # 3. High-contrast --accent from a distinct vivid cluster or warm sunlit highlights
    accent_candidates = [
        c
        for c in clusters
        if hue_distance_deg(c["h"], bg_h) >= 35.0
        and c["s_hsv"] >= 0.30
        and c["v_hsv"] >= 0.25
    ]
    if not accent_candidates:
        accent_candidates = [
            c
            for c in clusters
            if hue_distance_deg(c["h"], bg_h) >= 45.0
            and c["s_hsv"] >= 0.12
            and c["v_hsv"] >= 0.35
        ]

    if not accent_candidates:
        px_list = list(small.getdata())
        warm_hits = []
        for rgb in px_list:
            r, g, b = (x / 255.0 for x in rgb)
            h, s_hsv, v_hsv = colorsys.rgb_to_hsv(r, g, b)
            if v_hsv >= 0.50 and s_hsv >= 0.16 and hue_distance_deg(h, bg_h) >= 60.0:
                warm_hits.append((h, s_hsv, v_hsv, rgb))
        if warm_hits:
            sin_sum = sum(math.sin(h * 2 * math.pi) * s * v for h, s, v, _ in warm_hits)
            cos_sum = sum(math.cos(h * 2 * math.pi) * s * v for h, s, v, _ in warm_hits)
            accent_h = (math.atan2(sin_sum, cos_sum) / (2 * math.pi)) % 1.0
            avg_rgb = (
                round(sum(rgb[0] for _, _, _, rgb in warm_hits) / len(warm_hits)),
                round(sum(rgb[1] for _, _, _, rgb in warm_hits) / len(warm_hits)),
                round(sum(rgb[2] for _, _, _, rgb in warm_hits) / len(warm_hits)),
            )
            accent_s = 0.78
            accent_origin = rgb_to_hex(avg_rgb)
        else:
            # Monochromatic fallback: sample brightest highlight pixels for warm cream/brass accent
            bright_px = [
                rgb
                for rgb in px_list
                if colorsys.rgb_to_hsv(*(x / 255.0 for x in rgb))[2] >= 0.55
                and colorsys.rgb_to_hsv(*(x / 255.0 for x in rgb))[1] >= 0.14
            ]
            if bright_px:
                avg_rgb = (
                    round(sum(c[0] for c in bright_px) / len(bright_px)),
                    round(sum(c[1] for c in bright_px) / len(bright_px)),
                    round(sum(c[2] for c in bright_px) / len(bright_px)),
                )
                ah, _, _ = colorsys.rgb_to_hls(*(x / 255.0 for x in avg_rgb))
                accent_h = (ah + 0.035) % 1.0
                accent_s = 0.72
                accent_origin = rgb_to_hex(avg_rgb)
            else:
                accent_h = (bg_h + 0.08) % 1.0
                accent_s = 0.70
                accent_origin = "derived"
    else:
        accent_source = max(
            accent_candidates,
            key=lambda c: (c["share"] ** 0.45) * (c["s_hsv"] ** 0.9) * (0.35 + 0.65 * c["v_hsv"]),
        )
        accent_h = accent_source["h"]
        accent_s = max(0.76, min(0.92, max(accent_source["s"], 0.76)))
        accent_origin = accent_source["hex"]

    # Raise accent lightness until contrast vs --bg >= 6.4:1 (vivid, crisp, never washed-out)
    accent_l = 0.52
    accent_rgb = hls_to_rgb255(accent_h, accent_l, accent_s)
    while contrast_ratio(accent_rgb, best_bg) < 6.4 and accent_l < 0.86:
        accent_l += 0.01
        accent_rgb = hls_to_rgb255(accent_h, accent_l, accent_s)

    # 4. --accent-ink (deepest shade of --bg hue) with contrast >= 7:1 on --accent
    ink_l = 0.07
    accent_ink = hls_to_rgb255(bg_h, ink_l, min(0.42, bg_s + 0.06))
    while contrast_ratio(accent_ink, accent_rgb) < 7.0 and ink_l > 0.02:
        ink_l -= 0.005
        accent_ink = hls_to_rgb255(bg_h, ink_l, min(0.42, bg_s + 0.06))

    return {
        "cover_path": str(cover_path),
        "dominant_cluster": {
            "hex": dominant["hex"],
            "share": dominant["share"],
            "hue_deg": round(dominant["h"] * 360, 1),
        },
        "accent_source_hex": accent_origin,
        "accent_source_hue_deg": round(accent_h * 360, 1),
        "palette": {
            "bg": rgb_to_hex(best_bg),
            "accent": rgb_to_hex(accent_rgb),
            "accent_ink": rgb_to_hex(accent_ink),
            "ink_primary": "#FFFFFF",
        },
        "metrics": {
            "bg_luminance": round(relative_luminance(best_bg), 4),
            "accent_luminance": round(relative_luminance(accent_rgb), 4),
            "accent_ink_luminance": round(relative_luminance(accent_ink), 4),
            "contrast_white_on_bg": round(contrast_ratio(white, best_bg), 2),
            "contrast_accent_on_bg": round(contrast_ratio(accent_rgb, best_bg), 2),
            "contrast_accent_ink_on_accent": round(contrast_ratio(accent_ink, accent_rgb), 2),
        },
        "top_clusters": [
            {
                "hex": c["hex"],
                "share": c["share"],
                "hue_deg": round(c["h"] * 360, 1),
                "s_hsv": round(c["s_hsv"], 2),
            }
            for c in clusters[:8]
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze a cover image and output a WCAG-verified editorial palette JSON."
    )
    parser.add_argument("cover", help="Path to the cover image (PNG/JPG/WebP).")
    parser.add_argument(
        "output",
        nargs="?",
        default="palette.json",
        help="Output JSON file path (default: palette.json).",
    )
    args = parser.parse_args()

    cover_path = Path(args.cover).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()
    result = extract_palette(cover_path)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
