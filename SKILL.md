---
name: editorial-long-image
description: >-
  Generate publication-grade Chinese editorial long images (1488px Swiss Editorial Brief or 1080×3240 Style Atlas Card) using HTML+CSS and zero-dependency headless Chrome rendering. Use when the user asks to turn an article, video, podcast, X/Twitter post, design style, game mechanic, or prompt recipe into a high-craft vertical reading infographic, magazine-style knowledge card (知识精读长图 / 瑞士平面长图), or collectible Style Atlas card (风格图鉴卡 / 1:3 图鉴卡 / 拆解卡 / 提示词配方卡).
---

# Editorial Long Image (`editorial-long-image`)

Turn raw knowledge—articles, talks, podcasts, X threads, design systems, game mechanics, or AI prompt recipes—into collectible, mobile-ready vertical editorial PNGs with clean, editable HTML+CSS source files.

## Choose a Mode

| Mode | Format | Best For | Key Signature |
| :--- | :--- | :--- | :--- |
| **Mode A: `editorial`** (瑞士杂志精读长图) | `1488px` wide, adaptive height (`~1:2.5–1:2.75`) | Articles, keynotes, podcasts, X posts, engineering reports | Auto cover-driven WCAG palette (no fixed presets), 8-section Swiss grid, bilingual headers, Lead Deck, timeline breakdown, 2-swatch colophon |
| **Mode B: `archive`** (风格图鉴卡 · `Style Atlas`) | Fixed `1080×3240 px` (`540×1620` at 2×) | Visual styles, game mechanics, aesthetic dossiers, prompt collections | Seamless hero/footer dissolve, 6 curated themes, 4 swatch shapes, 3-up diagram cards, copyable prompt box, visual browser workbench |

Default to **Mode A** for narrative/analytical knowledge content and **Mode B** for specimen/aesthetic/recipe cards. Ask only if the user's intent is genuinely ambiguous.

---

## Mode A Runbook — Swiss Editorial Brief (`editorial`)

Read [./references/editorial-spec.md](./references/editorial-spec.md) before drafting HTML.

1. **Gather & verify source material** — Collect original text/transcript/URL, author, source, date, and a horizontal `16:9` cover image. Never fabricate numbers, quotes, or claims. If a statistic does not exist, replace it with a concise keyword.
2. **Extract a cover-driven WCAG palette**:
   ```bash
   python3 scripts/analyze_palette.py <cover.png> <palette.json>
   ```
   Enforces white-on-`--bg` contrast ≥ 11:1, `--accent`-on-`--bg` ≥ 6.4:1, and `--accent-ink`-on-`--accent` ≥ 7:1. Never reuse a hardcoded color preset across unrelated covers.
3. **Populate [./templates/editorial-v2.html](./templates/editorial-v2.html)** — Use the exact hex values from `<palette.json>`, keep left-aligned 6% side margins, choose `.points-list--time` (video/podcast timestamps) or `.points-list--index` (`01`–`05`), highlight **1 core phrase** per breakdown item, and update the bottom colophon hex label.
4. **Render exact `1488px`-wide HD PNG**:
   ```bash
   node scripts/render_png.mjs <card.html> <card.png>
   ```
5. **Visual QA** — Follow [./references/qa-checklist.md](./references/qa-checklist.md). Inspect the full PNG (and cropped halves for tall cards) to eliminate single-character orphans, truncation, and misaligned timeline lines.

---

## Mode B Runbook — Style Atlas Card (`archive` / 风格图鉴卡)

Read [./references/archive-spec.md](./references/archive-spec.md) before drafting content or image prompts.

1. **Select theme & swatch geometry** — Choose `data-theme` (`cream | obsidian | parchment | ice | pop | blueprint`), `data-swatch` (`rect | circle | bevel | square`), and `data-topbar` (`dark | light`).
2. **Copy [./templates/archive-card.html](./templates/archive-card.html)** (for a single card) or open **[./templates/archive-workbench.html](./templates/archive-workbench.html)** in a browser for interactive point-and-click text editing, local image swapping, color picking, and live overflow warnings.
3. **Respect the 8-slot micro-copy redlines** — Keep every slot within the strict word counts in `./references/archive-spec.md` so content fits inside `540×1620` without clipping. Add `.compact` to `.archive-card` if copy runs slightly long.
4. **Optional illustrations** — Use the Hero / 3-up spot diagram / Footer strip prompt recipes in `./references/archive-spec.md`, anchored to the card's exact `--bg` hex for seamless edge blending.
5. **Render exact `1080×3240` HD PNG**:
   ```bash
   # Single card
   node scripts/render_png.mjs <card.html> <card.png> --width=540 --scale=2 --selector=.archive-card
   # Specific preset directly from workbench
   node scripts/render_png.mjs templates/archive-workbench.html <out.png> --width=540 --scale=2 --query=export=cream --selector=#card-cream
   ```
6. **Visual QA** — Follow [./references/qa-checklist.md](./references/qa-checklist.md).

---

## Shared Utilities

- **Automatic cover color extraction**: `python3 scripts/analyze_palette.py <cover> [output.json]`
- **Zero-dependency 2× PNG renderer** (Node 22+ native WebSocket CDP + local Chrome/Chromium): `node scripts/render_png.mjs <input.html> [output.png] [--selector=...] [--width=...] [--scale=2] [--query=export=1]`
- **Series exhibition gallery builder**: `python3 scripts/make_gallery.py <out.png> <img1.png> <img2.png> ... [--card-width=520] [--gap=36] [--bg=#121417] [--labels="A,B"]`
