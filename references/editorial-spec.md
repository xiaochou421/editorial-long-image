# Mode A: Swiss Editorial Brief (`editorial-v2`) Design Spec

## Aesthetic Principles
- **Swiss minimalism & digital magazine craft**: Clean grid discipline, unequal vertical rhythm, thin `1px` hairlines, generous breathing room.
- **Strictly avoid**: color gradients, decorative blobs, heavy card nesting, drop-shadow overload, emoji clutter, flashy glow effects.
- **Tactile print polish**: 3% pure SVG turbulence matte grain (`opacity: 0.03; mix-blend-mode: overlay`) over flat solid `--bg`; `1px rgba(255,255,255,0.14)` gallery hairline rim on the `16:9` cover instead of heavy black shadows.

## Canvas & Typography
- **CSS width**: `744px`, rendered at `2×` DPR → exact **`1488px`** PNG width.
- **Height**: adaptive (`height: auto`), targeting **`1:2.50 – 1:2.75`** (`3720–4090px` PNG height).
- **Horizontal margins**: strict `6%` left and `6%` right (`padding: 42px 6% 42px`).
- **Alignment**: strictly left-aligned across all content blocks.
- **Font stack**: `"Helvetica Neue", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Source Han Sans SC", sans-serif` with `font-variant-numeric: tabular-nums` on numbers and timestamps.

## Cover-Driven Color Extraction (`scripts/analyze_palette.py`)
Every image gets its own palette—**never hardcode fixed presets across different covers**:
1. Quantize resized cover (`160×90`) into 12 clusters via median-cut.
2. Pick the dominant chromatic cluster (HSV saturation ≥ 0.15) to define `--bg` hue, clamp HSL saturation to `[0.22, 0.42]`, and adjust lightness until relative luminance is in `[0.025, 0.055]` (target `0.036`). White text `#FFFFFF` contrast is guaranteed **`≥ 11:1`**.
3. Pick `--accent` from a secondary distinct hue (`hue distance ≥ 35°`). For monochromatic warm photos (e.g., terracotta/wood interiors), fall back to the brightest warm highlight pixels rather than inventing an unrelated complementary hue. Raise lightness until `--accent` vs `--bg` contrast is **`≥ 6.4:1`**.
4. Pick `--accent-ink` as the deepest shade of the `--bg` hue with contrast **`≥ 7:1`** against `--accent`.

## 8-Module Architecture & Copy Budgets

| Module | Element | Layout & Style Notes | Copy Budget & Anti-Orphan Rule |
| :--- | :--- | :--- | :--- |
| `01` | Top Navigation | Flex row: left `NO. XX / 深度精读` (`NO. XX` in `--accent`), right white hairline rounded pill | Series code + 4–8 char category pill |
| `02` | Original Cover | `16:9` `object-fit: cover`, `8px` radius, hairline border, micro caption strip below | Left `FIG. XX — ...`, right duration/year + `16:9` |
| `03` | Title Block | Bold `#FFFFFF` `36px`, `line-height: 1.24`, byline `13px` below | Title **strictly ≤ 2 lines** |
| `04` | Key Metrics | 3 equal columns, `1px` vertical dividers, `16×2px` accent tick, big numeral + bold lead + 1-line desc | Real data only (or concise keywords). Target **single-line descriptions** across all 3 columns |
| `05` | Core Thesis | Magazine Lead Deck (`18.5px`, `2.5px` `--accent` left rule, extra vertical breathing room) | **60–90 Chinese characters**, 3 balanced lines, zero trailing 1–2 char orphan line |
| `06` | Key Breakdown | 5 items. Left rounded badge (`01` solid `--accent`, `02–05` hollow white hairline w/ solid `--bg` fill). Continuous `1px` vertical thread behind badge centers. Right bold title + 1–2 lines prose (`68%` white) with **exactly 1 highlighted phrase** (`<span class="kw">`) | Use `.points-list--time` (`72px`, `MM:SS`) for videos/podcasts or `.points-list--index` (`56px`, `01–05`) for articles/essays. Aim for **1–2 crisp lines** per body |
| `07` | Action List | 3 items with `15×15px` hollow square checkbox aligned to line 1 cap height | Bold imperative headline on line 1 + 1-line concrete detail on line 2 |
| `08` | Colophon Footer | Left: original title, author, source. Right: two `9×9px` swatches (`--bg` + `--accent`) + hex codes | Exact verified attribution + exact hex values from `palette.json` |
