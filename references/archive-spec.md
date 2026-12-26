# Mode B: 1:3 Archive Specimen Card (`archive`) Design Spec

> Distilled from `archive-card-template/` — ideal for visual style dossiers, game mechanics teardowns, product aesthetics, and collectible AI prompt recipe decks.

## Canvas & Visual Grammar
- **Strict 1:3 ratio**: `540px × 1620px` CSS, rendered at `2×` DPR → exact **`1080×3240 px`** PNG.
- **Seamless edge blending**: Full-bleed Hero visual dissolves into `--bg` via a multi-stop linear gradient over the lower 50%; full-bleed footer strip dissolves upward over the top 44%. Zero harsh rectangular cutout edges.
- **Bilingual archival hierarchy**: Chinese handles fast scanning; tracked uppercase monospace English (`COLOR PALETTE`, `BEST FOR`, `01 / 10`) provides specimen-catalog rigor.
- **Interactive workbench**: Open `templates/archive-workbench.html` in any modern browser to edit text inline, click slots to swap local images, tweak swatch colors, switch themes/swatch shapes, and inspect live overflow banners before exporting.

## Six Curated Themes (`data-theme`)
- `cream` — Warm editorial paper (`#F8F4EC`, terracotta accent `#C9603B`)
- `obsidian` — Dark museum archive (`#11151D`, muted brass `#E4B36E`)
- `parchment` — Vintage monograph (`#F3EBD8`, vermilion `#B83A32`)
- `ice` — Cool clinical minimal (`#F0F5F9`, slate blue `#3C7FA6`)
- `pop` — High-energy graphic zine
- `blueprint` — Technical cyan engineering sheet

Pair with `data-swatch="rect | circle | bevel | square"` and `data-topbar="dark | light"` (use `dark` text on bright sky headers, `light` text on moody dark headers).

## 8-Slot Structure & Strict Copy Redlines (Anti-Overflow)

| Slot | Module | Style Notes | Strict Copy Redline |
| :--- | :--- | :--- | :--- |
| `[SLOT 01]` | Top Archive Bar | Overlaid on hero top, `10px` uppercase monospace, tracking `0.14em` | Left ≤ 28 chars; right `01 / 10` |
| `[SLOT 02]` | Hero + Title Block | `496px` height (`396px` in `.compact`), bottom 50% fade, title overlaps `-70px` at `46px` | Main title 2–6 Chinese chars or 1–2 English words; 3 short meta segments |
| `[SLOT 03]` | Archetype Headline + Emblem | Left `25px` bold Chinese + `10px` English subtitle; right `48×48px` line-art SVG box | Chinese **5–8 chars**; English 2–4 words |
| `[SLOT 04]` | 4-Color Palette Matrix | Fixed 4 columns with `1px` swatch border | Per swatch: Chinese 2–4 chars / English 1–2 words / `#HEX` |
| `[SLOT 05]` | Breakdown + 3-Up Cards | Split bilingual header + short summary + 3 `4:3` rounded diagram thumbnails | Chinese **55–85 chars**; English **15–28 words**; card titles **4–6 chars** |
| `[SLOT 06]` | Prompt / Recipe Box | Rounded tinted box + accent pill badge + `</>` mark | Chinese recipe **80–125 chars**; footer 1-line spec or English 18–30 words |
| `[SLOT 07]` | Best For Tags | Left bilingual label, right 3 short tags divided by vertical hairlines | Fixed **3 tags**, **4–6 chars** each |
| `[SLOT 08]` | Footer Decorative Strip | `176px` (`128px` in `.compact`), top 44% fade | Visual only, no text |

> If content runs slightly taller than `1620px`, add class `.compact` to `.archive-card` to trim vertical padding cleanly without clipping.

## Companion AI Illustration Prompt Recipes
Replace `{BG_HEX}` with the exact `--bg` color of your chosen theme so illustrations fuse seamlessly into the card:

### 1. Hero Header (`6:5` or `1080×904`)
```text
Editorial illustration for a vertical archive card header depicting {SUBJECT}.
Color palette strictly anchored in {HEX_1}, {HEX_2}, {HEX_3}, and {HEX_4}.
Art direction: {STYLE, e.g., clean Japanese editorial flat vector with subtle grain}.
Composition rule: main subject centered in the upper two-thirds, clean uncluttered lower 30% gently fading toward solid {BG_HEX} background so a title can sit cleanly at the bottom edge.
No text, no logo, no watermark, no border frame.
```

### 2. 3-Up Spot Diagram (`4:3`, shared style prefix across all 3)
```text
Spot diagram illustration #{01/02/03} for an infographic card showing {BREAKDOWN_POINT}.
Unified style with the hero artwork: {STYLE}, crisp silhouette, clean neutral {THUMB_BG_HEX} background, matching palette ({HEX_1}, {HEX_2}, {HEX_3}).
Iconic minimal composition, instantly readable at small thumbnail size, generous padding around the subject.
No text, no numbers, no watermark.
```

### 3. Panoramic Footer Strip (`16:5` or `1080×296`)
```text
Panoramic decorative footer banner strip featuring scattered iconic props and layered silhouettes related to {SUBJECT}.
Keep the top 35% completely clean solid {BG_HEX} so it dissolves smoothly from the card body above; pack all visual richness into the bottom 65%.
Matching palette: {HEX_1}, {HEX_2}, {HEX_3}, {HEX_4}. Same art style as the hero artwork.
No text, no watermark.
```
