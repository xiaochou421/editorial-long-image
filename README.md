# editorial-long-image

[中文文档](./README.zh-CN.md) · MIT License

An open-source **Agent Skill** and **zero-dependency rendering toolkit** for turning articles, keynotes, podcasts, X/Twitter threads, design styles, and AI prompt recipes into **publication-grade vertical editorial PNGs**—complete with editable HTML+CSS sources.

Built with **two complementary long-image design systems** in one skill:

1. **Mode A — Swiss Editorial Brief (`1488px`, adaptive `~1:2.6`)**: Automatically extracts a WCAG-verified dark palette from every cover image (no fixed color cards!), lays out an 8-module Swiss grid with bilingual section headers, Lead Deck pull-quote, timeline-linked key takeaways, action checklist, matte 3% paper grain, and a 2-swatch colophon footer.
2. **Mode B — 1:3 Archive Specimen Card (`1080×3240 px`)**: Seamless hero/footer gradient dissolves, 6 curated themes (`cream`, `obsidian`, `parchment`, `ice`, `pop`, `blueprint`), 4 swatch geometries, 3-up diagram cards, copyable AI prompt recipe box, and an interactive browser workbench for point-and-click editing.

---

## Showcase

### Mode A: Swiss Editorial Brief Series (auto-extracted from each cover)
![Mode A Swiss Editorial Brief 4-theme gallery](./examples/editorial-gallery.png)

### Mode A: Real X Post → Open-Source Engineering Breakdown (`NO. 05`)
![Unit 05 Cold Start AI 3D pipeline reading card](./examples/no05-unit05-pipeline.png)

### Mode B: 1:3 Archive Specimen Cards (`cream` · `obsidian` · `parchment` · `blueprint`)
![Mode B 1:3 Archive Specimen Card gallery](./examples/archive-gallery.png)

---

## Requirements

- **Python 3.10+** with `Pillow` (`pip install pillow`) — for palette extraction & gallery stitching.
- **Node.js 22+** — uses built-in `WebSocket` over Chrome DevTools Protocol (**zero `npm install` needed**).
- Local **Google Chrome / Chromium / Edge** (override path with `CHROME_PATH` if installed elsewhere).

---

## Installation (as an Agent Skill)

Compatible with **Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting `SKILL.md`:

```bash
# Global install
git clone https://github.com/xiaochou421/editorial-long-image.git \
  ~/.agents/skills/editorial-long-image

# Or install into a single project
git clone https://github.com/xiaochou421/editorial-long-image.git \
  .agents/skills/editorial-long-image

# Or via skills CLI
npx skills add xiaochou421/editorial-long-image
```

---

## Usage

### With an AI Agent
Just paste an article, transcript, URL, or design topic and attach (or ask for) a cover image:

- *"Turn this X post into a Swiss editorial reading long image (Mode A)."*
- *"Make a 1:3 Archive Specimen Card (Mode B, `obsidian` theme) breaking down brutalist UI aesthetics with a copyable Midjourney prompt."*

The agent automatically reads `SKILL.md`, extracts the cover palette (Mode A), respects all typography & anti-orphan copy budgets, renders the HD PNG, and runs visual QA.

### Standalone CLI Usage

```bash
# 1. Extract a cover-driven WCAG palette (Mode A)
python3 scripts/analyze_palette.py cover.png palette.json

# 2. Render Mode A HTML → exact 1488px HD PNG (zero npm install)
node scripts/render_png.mjs my-brief.html my-brief.png

# 3. Render Mode B Archive Card → exact 1080×3240 HD PNG
node scripts/render_png.mjs templates/archive-card.html out.png \
  --width=540 --scale=2 --selector=.archive-card

# 4. Stitch a horizontal exhibition gallery from multiple cards
python3 scripts/make_gallery.py gallery.png card1.png card2.png card3.png \
  --card-width=520 --labels="NO.01,NO.02,NO.03"
```

### Mode B Interactive Browser Workbench
Open `templates/archive-workbench.html` directly in your browser to:
- Switch between **6 themes** & **4 swatch shapes**
- Edit any text inline with live overflow warnings
- Click any image slot to swap local PNG/JPG/WebP files
- Copy clean sanitized card HTML or download a standalone HTML file

---

## Repository Structure

```text
editorial-long-image/
├── SKILL.md                          # Agent Skill manifest & dual-mode runbook
├── scripts/
│   ├── analyze_palette.py            # Cover color extractor w/ WCAG contrast guardrails
│   ├── render_png.mjs                # Zero-dependency Node 22+ Chrome CDP 2× PNG renderer
│   └── make_gallery.py               # Horizontal series gallery generator
├── templates/
│   ├── editorial-v2.html             # Mode A: 1488px Swiss Editorial Brief template
│   ├── archive-card.html             # Mode B: 1080×3240 Archive Specimen Card skeleton
│   └── archive-workbench.html        # Mode B: Interactive 6-theme visual workbench
├── references/
│   ├── editorial-spec.md             # Mode A full design grammar & copy budgets
│   ├── archive-spec.md               # Mode B 8-slot redlines & AI illustration prompts
│   └── qa-checklist.md               # Pre-delivery visual & factual QA checklist
└── examples/                         # Rendered galleries & case studies
```

## License

MIT © 2026 editorial-long-image contributors
