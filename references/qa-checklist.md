# Pre-Delivery QA Checklist (Both Modes)

Inspect **every rendered PNG visually** (not just HTML source) before delivering.

## Accuracy & Integrity
- [ ] Every statistic, date, quote, author handle, and URL matches verified source material—zero fabricated numbers or hallucinated details.
- [ ] Missing numerical metrics in Mode A are replaced cleanly with short keywords (never invented percentages or fake benchmarks).
- [ ] Original attribution / license credits are preserved accurately in the footer.

## Mode A (`editorial`) Visual Checks
- [ ] Exact PNG width is **`1488px`** and height/width ratio is roughly **`1:2.50 – 1:2.75`**.
- [ ] `--bg`, `--accent`, and `--accent-ink` came from `scripts/analyze_palette.py` on the actual cover image (WCAG white/bg ≥ 11:1, accent/bg ≥ 6.4:1, ink/accent ≥ 7:1).
- [ ] Title sits strictly within **2 lines** with balanced break.
- [ ] Zero single-character orphan lines across `04 · 核心数据`, `05 · 核心观点`, `06 · 重点拆解`, and `07 · 行动清单`.
- [ ] Timeline thread in `06 · 重点拆解` runs dead-center behind the badge column and breaks cleanly behind hollow badge fills.
- [ ] Bottom colophon hex label matches the actual CSS `--bg` / `--accent` values.

## Mode B (`archive`) Visual Checks
- [ ] Exact PNG dimensions are **`1080 × 3240 px`**.
- [ ] Zero bottom clipping / overflow (no element pushed past the bottom edge; apply `.compact` if needed).
- [ ] Topbar text (`data-topbar="dark|light"`) is clearly legible over the top edge of the hero artwork.
- [ ] Hero bottom fade and footer top fade blend invisibly into `--bg` with zero hard edge seam.
- [ ] All 4 palette swatches show crisp `1px` borders so light/dark chips never disappear into the background.
- [ ] All 3 `BEST FOR` tags fit on one line without ugly truncation.

## Output Cleanliness
- [ ] Delivered both the editable HTML file and the rendered HD PNG.
- [ ] No broken images (`naturalWidth > 0` verified during render).
- [ ] No hardcoded personal paths left inside open-source templates or scripts.
