# Web Article Translator & Modern Documentation Reader 📖

[![Release](https://img.shields.io/badge/release-v1.5.0-blue.svg)](CHANGELOG.md)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Interactive%20HTML-success.svg)](https://maingocanh1702.github.io/web-article-translator/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20AI%20Agents-green.svg)](#-installation)

**🇬🇧 English** · [🇻🇳 Tiếng Việt](README.md) · 🌐 **[Live Demo](https://maingocanh1702.github.io/web-article-translator/)** · 🚀 **[Agent Skills Hub](https://github.com/maingocanh1702/agent-skills)**

> **An AI agent skill that translates technical web articles, engineering blogs, and whitepapers (Anthropic, OpenAI, Stripe, Spotify, Google, Substack...) into unabridged, publication-grade Vietnamese — packaged as a 100% offline-ready Modern Documentation HTML Reader.**

Give your agent a technical blog URL, local HTML page, or whitepaper PDF. It extracts every text node and figure, translates 100% of the content without summarizing, embeds all remote images as offline Base64 Data URIs, wraps the article in a spacious 980px reader with an Anthropic-inspired `TREE` table of contents and fullscreen lightbox, verifies word-count parity mechanically, and records the URL in a local deduplication ledger.

---

## 🌟 Why This Skill Exists

Translating long-form engineering blogs and 3,000–15,000-word technical playbooks with LLMs usually fails in three ways:
1. **Silent summarization & truncation:** Models compress multi-page failure modes, exercises, and case studies into short summaries to save output tokens, destroying the practical value of the source document.
2. **Broken architecture diagrams:** Sites with strict `Cross-Origin-Resource-Policy: same-origin` headers or expiring CDN URLs break external `<img>` tags when saved locally.
3. **Cramped reading layout:** Long technical translations lacked hierarchical navigation, reading progress indicators, and high-resolution diagram zoom.

**`web-article-translator`** solves all three with a deterministic 6-step pipeline and zero required third-party Python dependencies.

---

## ✨ Highlights

### 1. The Zero-Truncation Invariant
- **1:1 Structural Parity:** Every heading (`H1`–`H4`), paragraph, code block, table, failure mode, remedy, hands-on exercise, and case study in the original must appear in full in the Vietnamese edition.
- **Partition & Assemble for Long Documents:** Documents exceeding `3,000` words or multi-page PDFs are partitioned into chapter segments and translated piece by piece rather than generated in one truncated pass.
- **Mechanical Completeness Verifier (`verify-completeness.py`):** Audits the Vietnamese-to-English word-count ratio (`>= 0.90x` hard floor; typically `0.95x – 1.35x`), validates original source URL attribution (`#source-url-bar` / `--require-source-url`), and scans for truncation markers or unreplaced `{{...}}` template placeholders.

### 2. Modern Documentation Reader (`reader-template.html`)
- **Anthropic `claude.dev`-Inspired Tree TOC (`#tree`):** `JetBrains Mono` navigation rail with Unix `└` branches, signature active pill box, and smooth CSS Grid sub-accordions (`.subs`) for `H3` sections.
- **28-Character Retro ASCII Progress Bar:** `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░ 86%` paired with a top reading bar (`#topProg`) and automatic `XX MIN READ · X,XXX WORDS` counter.
- **Wide 980px Canvas & 3-Breakpoint Responsive Sidebar:** `Lora` serif body copy paired with `Plus Jakarta Sans` headings and 100% CSS `:root` design tokens. The sidebar adapts smoothly from a `240px` sticky rail (`>1024px`) → `64px` collapsed icon strip (`≤1024px`) → off-canvas hamburger drawer (`≤768px`).
- **Rich Technical Components:** Ships with `.stats-grid`, `.code-panel` (with one-click copy), `.vector-diagram`, `.challenge-card`, `.solution-box`, `.exercise-box`, `.callout`, and responsive `.table-wrap` tables.

### 3. 100% Offline Base64 Images & Click-to-Zoom Lightbox
- **`embed-images.py` (Pure Python Stdlib):** Downloads remote PNG, JPEG, GIF, WebP, and SVG assets, detects MIME types via magic bytes, embeds `data:image/...;base64,...` directly into the HTML, and strips external `srcset` attributes so offline browsers never hit remote CDNs or CORP errors.
- **Fullscreen Lightbox:** Click any figure or architecture diagram to inspect it fullscreen (`Esc` to close).

### 4. Deduplication Translation Ledger (`ledger.py`)
- Normalizes URLs (stripping `utm_*`, `fbclid`, `gclid`, `ref`, `#anchors`, and trailing slashes) and checks local translation history before running extraction.
- Returns existing HTML deliverables immediately when an article has already been translated, saving tokens and time.

---

## 🚀 Installation

Every platform below uses the same open skill layout: **a folder with `SKILL.md` at its root**, alongside `scripts/` and `templates/`.

### Option 1: Claude

#### Claude Code (simplest)

**1. Install** (run once in your terminal):

```bash
claude plugin marketplace add maingocanh1702/web-article-translator
claude plugin install web-article-translator@web-article-translator
```

**2. Use it:** open Claude Code and send an article URL or local HTML/PDF path:

```text
Translate this engineering article into Vietnamese using web-article-translator:
https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90
```

**3. Update or remove:**

```bash
claude plugin update web-article-translator@web-article-translator
claude plugin uninstall web-article-translator@web-article-translator
```

> Only `python3` is required (`extract-article.py` uses `beautifulsoup4` if installed and automatically falls back to Python's built-in `html.parser` otherwise). If the skill doesn't appear immediately, run `/reload-plugins` or restart Claude Code.
> Manual installation without the marketplace: `cp -r skills/web-article-translator ~/.claude/skills/`.

#### Claude.ai / Claude Desktop / Cowork

1. Go to **Settings → Capabilities** and enable *Code execution and file creation*.
2. Go to **Customize → Skills → `+` → Upload a skill**, and upload [`packages/web-article-translator.skill`](packages/web-article-translator.skill) (rename `.skill` to `.zip` if the file picker requires `.zip`).
3. If your plan includes **Customize → Plugins**, you can also add the GitHub marketplace `maingocanh1702/web-article-translator` directly.

> If the Claude.ai / Cowork sandbox blocks outbound network access to the target blog domain, save the article as an `.html` or `.pdf` file and attach it directly to your chat message.

### Option 2: Codex / ChatGPT (OpenAI)

**Codex: install from GitHub with `$skill-installer`**

```text
$skill-installer Install skills/web-article-translator from https://github.com/maingocanh1702/web-article-translator
```

Or copy manually from a local clone into `~/.agents/skills/` (global) or `.agents/skills/` (per project):

```bash
mkdir -p ~/.agents/skills
cp -r skills/web-article-translator ~/.agents/skills/
```

Invoke it via `/skills` or `$web-article-translator`:

```text
$web-article-translator Translate this article unabridged into a Vietnamese HTML reader: https://claude.dev/blog/building-effective-agent-automations
```

**ChatGPT / ChatGPT Work**

If your workspace supports `@skill-creator`:

```text
@skill-creator Create a skill from skills/web-article-translator in
https://github.com/maingocanh1702/web-article-translator.
Keep all scripts/ and templates/reader-template.html intact.
```

### Option 3: Google Antigravity IDE

```bash
# Global (macOS / Linux)
mkdir -p ~/.gemini/config/skills
cp -r skills/web-article-translator ~/.gemini/config/skills/

# Or per project
mkdir -p .agents/skills
cp -r skills/web-article-translator .agents/skills/
```

Trigger directly in chat with `/web-article-translator <URL_OR_FILE>`.

### Option 4: Import a Packaged `.skill` Archive

Ready-to-import archives live in [`packages/`](packages/):
- 📦 [`packages/web-article-translator.skill`](packages/web-article-translator.skill) *(Latest)*
- 📦 [`packages/web-article-translator-v1.5.0.skill`](packages/web-article-translator-v1.5.0.skill) *(Pinned v1.5.0)*

---

## 🔒 What the Plugin Runs and Accesses

- **Runs locally:** Four auditable Python scripts in `skills/web-article-translator/scripts/` (`extract-article.py`, `embed-images.py`, `verify-completeness.py`, `ledger.py`). No background daemons, hooks, MCP servers, or compiled binaries.
- **Network:** Connects only to the exact article URL (and its embedded image URLs) you ask it to translate. Reads zero browser cookies and sends zero telemetry.
- **Files written:** Writes extracted JSON to the path passed via `-o`, writes the translated single-file HTML where requested, and updates `<SKILL_DIR>/data/translations-ledger.json` (falling back automatically to your OS temp folder when `<SKILL_DIR>` is read-only).
- **Generated HTML:** 100% self-contained text, CSS, navigation JS, and Base64 images. Loads `Plus Jakarta Sans`, `Lora`, and `JetBrains Mono` from Google Fonts when online, falling back cleanly to system fonts offline.

---

## 🛠️ Standalone CLI Usage

Every pipeline script works standalone from your terminal without an AI agent:

### 1. Extract article structure & pre-embed Base64 assets
```bash
python3 skills/web-article-translator/scripts/extract-article.py \
  "https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90" \
  -o /tmp/article_data.json
```

### 2. Embed remote images into an HTML file as offline Base64 Data URIs
```bash
python3 skills/web-article-translator/scripts/embed-images.py "output/article-vi.html"
```

### 3. Run the Zero-Truncation completeness audit
```bash
python3 skills/web-article-translator/scripts/verify-completeness.py \
  "output/article-vi.html" \
  --original-words 3400
```

### 4. Manage the Deduplication Ledger
```bash
python3 skills/web-article-translator/scripts/ledger.py list
python3 skills/web-article-translator/scripts/ledger.py check "https://example.com/post"
python3 skills/web-article-translator/scripts/ledger.py record \
  "https://example.com/post" \
  --file "output/post-vi.html" \
  --title "Original Title" \
  --vi-title "Vietnamese Title" \
  --words 3850
```

### 5. Run the unit test suite
```bash
python3 -m unittest discover -s skills/web-article-translator/scripts -p "test_*.py" -v
```

---

## 📁 Repository Layout

```text
web-article-translator/
├── .claude-plugin/                         # Claude Code Plugin Marketplace manifests
│   ├── marketplace.json
│   └── plugin.json
├── docs/                                   # GitHub Pages interactive Live Demo
│   ├── .nojekyll
│   └── index.html
├── packages/                               # Ready-to-import .skill archives
│   ├── web-article-translator.skill
│   └── web-article-translator-v1.5.0.skill
├── skills/
│   └── web-article-translator/             # Skill source (v1.5.0)
│       ├── SKILL.md
│       ├── scripts/
│       │   ├── extract-article.py
│       │   ├── embed-images.py
│       │   ├── verify-completeness.py
│       │   ├── ledger.py
│       │   └── test_web_article_translator.py
│       └── templates/
│           └── reader-template.html
├── CHANGELOG.md
├── LICENSE
├── README.md                               # Vietnamese
├── README.en.md                            # English
└── .gitignore
```

---

## 📋 Prerequisites

- **Python** `3.9+` (runs out of the box with **zero external dependencies** via Python's standard library).
- **Optional (`beautifulsoup4`)** for enhanced DOM container heuristics:
  ```bash
  pip install --user beautifulsoup4
  ```

---

## 🙏 Credits & Inspiration

- **Anthropic Research (`claude.dev/blog`) · Stripe Docs · GitBook**: visual inspiration for the mono `TREE` navigation rail, scroll-synced sub-accordions, and 28-character ASCII reading progress bar.
- **Spotify Engineering Blog**: Dimitri Mazmanov's [*Portal by Spotify cut my Claude Code token usage by 90%*](https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90), featured as the Vietnamese translation sample in the [Live Demo](https://maingocanh1702.github.io/web-article-translator/).
- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## 📄 License

Released under the **[MIT License](LICENSE)**. Free to use, customize, and integrate into personal or commercial AI agent workflows.
