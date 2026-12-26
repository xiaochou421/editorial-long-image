# editorial-long-image（杂志级中文知识长图 Skill）

[English](./README.md) · MIT License

一个开源的 **AI Agent Skill** 与**零依赖高清渲染工具集**，把文章、演讲、播客、X 帖子、设计风格或 AI 提示词配方，直接生成**高级杂志感竖版 PNG 长图**与**可编辑 HTML+CSS 源文件**。

仓库内集成**两套互补的出版级长图设计系统**：

1. **Mode A · 瑞士杂志精读长图（`1488px` 宽，自适应约 `1:2.6`）**：每张图自动分析封面主色与高光亮色（无固定色卡），自动校验 WCAG 对比度；8 模块瑞士网格、双端锚定中英眉标、杂志导语竖线、纵向时间轴拆解、3% 哑光特种纸颗粒与底部双色块版权栏。
2. **Mode B · 1:3 设定集档案卡（固定 `1080×3240 px`）**：头图与底带多段渐变无缝融底、6 大预设主题（`cream` / `obsidian` / `parchment` / `ice` / `pop` / `blueprint`）、4 种色卡形态、3 连图解小卡、可直接复制的 AI 提示词配方盒，并附带**浏览器点选改字换图可视化工作台**。

---

## 效果展示

### Mode A：瑞士杂志精读长图系列（每张独立从封面自动取色）
![Mode A 瑞士杂志精读长图四连展示](./examples/editorial-gallery.png)

### Mode A 实战案例：丢一条 X 链接 → 开源机甲大片管线精读（`NO. 05`）
![Unit 05 Cold Start 精读长图](./examples/no05-unit05-pipeline.png)

### Mode B：1:3 设定集档案卡（`cream` · `obsidian` · `parchment` · `blueprint`）
![Mode B 1:3 设定集档案卡四连展示](./examples/archive-gallery.png)

---

## 环境要求

- **Python 3.10+** + `Pillow`（`pip install pillow`）：用于封面取色与合图总览。
- **Node.js 22+**：直接调用原生 `WebSocket` 连接本机 Chrome CDP，**无需 `npm install` 任何依赖**。
- 本机安装任意 **Google Chrome / Chromium / Edge**（如路径非默认可设置环境变量 `CHROME_PATH`）。

---

## 安装为 Agent Skill

兼容 **Antigravity**、**Claude Code**、**Cursor**、**Codex** 等支持 `SKILL.md` 规范的 Agent：

```bash
# 全局安装
git clone https://github.com/xiaochou421/editorial-long-image.git \
  ~/.agents/skills/editorial-long-image

# 或安装到单个项目目录
git clone https://github.com/xiaochou421/editorial-long-image.git \
  .agents/skills/editorial-long-image

# 或使用 skills CLI 一键安装
npx skills add xiaochou421/editorial-long-image
```

---

## 使用方法

### 1. 在 AI Agent 中一句话调用
直接发文章/视频逐字稿/X 链接 + 封面图（或让 Agent 配封面）：

- 「用瑞士杂志精读长图（Mode A）把这篇内容做成 1488px 长图。」
- 「用 1:3 设定集档案卡（Mode B，`obsidian` 主题）拆解一下赛博朋克像素美术风格，并给出可复制提示词。」

Agent 会自动读取 `SKILL.md` 完成取色、排版、防孤字控制、高清导出与视觉自检。

### 2. 独立命令行使用

```bash
# 自动分析封面并生成符合 WCAG 对比度的配色 JSON（Mode A）
python3 scripts/analyze_palette.py cover.png palette.json

# 导出 Mode A 瑞士精读长图（精确 1488px 宽，零 npm 依赖）
node scripts/render_png.mjs my-brief.html my-brief.png

# 导出 Mode B 1:3 设定集档案卡（精确 1080×3240 px）
node scripts/render_png.mjs templates/archive-card.html out.png \
  --width=540 --scale=2 --selector=.archive-card

# 多张长图一键合成横排展示总览图
python3 scripts/make_gallery.py gallery.png card1.png card2.png card3.png \
  --card-width=520 --labels="NO.01,NO.02,NO.03"
```

### 3. 可视化改字换图工作台（Mode B）
直接用浏览器双击打开 `templates/archive-workbench.html`，即可：
- 一键切换 **6 套预设主题**与 **4 种色卡形态**；
- 点击文字原地编辑，内置防爆版溢出检测；
- 点击头图、3 连小图或底带直接替换本地图片预览融底效果；
- 一键复制干净 HTML 片段或下载独立单文件。

---

## 开源协议

MIT License © 2026 editorial-long-image contributors
