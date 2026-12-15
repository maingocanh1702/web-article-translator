# Changelog

All notable changes to the **Web Article Translator** skill will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [v1.5.0] - 2026-12-16

### Changed
- **Authentic `claude.dev/blog` 12-Column Editorial Architecture (`templates/reader-template.html`, `docs/index.html`)**:
  - Redesigned the entire reader layout to match `claude.dev/blog` (`building-effective-agent-automations`): flat full-canvas Warm Paper Light (`#FAF9F5`) and Obsidian Dark (`#141413`) themes with instant `[ T ] GIAO DIỆN` toggle (`localStorage` + `prefers-color-scheme`) and 100% of raw hex/rgba primitives centralized inside `:root`.
  - Replaced the enclosed rounded card with a full-bleed 12-column `.hero` section (`1px` full-viewport hairline divider) aligned to columns `5 / 13`, featuring a `56x56px` terracotta Pixelgram tile, `.cat-chip`, medium-weight `H1`, `.standfirst`, 4-column Unix `└ ` metadata strip, and terminal-ruled `#source-url-bar`.
  - Upgraded the sticky top header to a 12-column keyboard navigation bar (`[ O ] BÀI GỐC`, `[ C ] SAO CHÉP URL`, `[ T ] GIAO DIỆN`, keyboard shortcuts `O` / `C` / `T` / `Esc`), borderless high-contrast `TREE` rail, uppercase `JetBrains Mono` `H2` headings, and sharp `0px`-radius architectural `.code-panel`, `.figure-card`, `.table-wrap`, `1px`-gap `.stats-grid`, `.vector-diagram`, and optional `.audiobook-panel`.

---

## [v1.4.0] - 2026-12-16

### Added
- **Built-in Original Source URL Attribution (`templates/reader-template.html`)**:
  - Added prominent `#source-url-bar` at the top of `.main-canvas` displaying the full clickable original article URL alongside a one-click `Sao chép URL` button (`copyOriginalUrl()`) that copies the web origin URL even when opened offline via `file:///`.
  - Added `<link rel="canonical" href="{{ORIGINAL_URL}}"/>`, upgraded `.header-source` in the sticky top header into an interactive external link, and added `Mở bài viết gốc ↗` + `Sao chép URL gốc` actions to `#sidebar` (both desktop rail and 64px tablet icon strip).
- **Source URL Verification Gate (`scripts/verify-completeness.py`)**:
  - Automatically detects and prints `URL bài gốc:` in audit reports (and `"original_url"` / `"has_valid_source_url"` in `--json` output) and added `--require-source-url` flag to enforce valid `http(s)://` source attribution before handoff.
  - Expanded unit test suite to 23 tests covering `#source-url-bar` template invariants and `--require-source-url` enforcement.

---

## [v1.3.0] - 2026-12-10

### Added
- **Multi-Platform Open Agent Skill & Claude Marketplace Packaging**:
  - Added `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json` for two-command installation in Claude Code (`claude plugin marketplace add maingocanh1702/web-article-translator`).
  - Added pre-packaged `.skill` archives in `packages/` (`web-article-translator.skill`, `web-article-translator-v1.3.0.skill`) ready for Claude.ai, Claude Desktop, Cowork, and local AI assistants.
  - Added full Vietnamese (`README.md`) and English (`README.en.md`) documentation plus an interactive self-contained Live Demo in `docs/` for GitHub Pages.
- **Zero-Dependency HTML Extractor Fallback (`scripts/extract-article.py`)**:
  - Added `_StdlibArticleParser` built on Python's standard `html.parser` when `beautifulsoup4` is not installed, allowing extraction to run out of the box in any Python 3.9+ environment or sandbox without `uv` or `pip`.
  - Added automatic original English `"word_count"` and `"svg_count"` reporting directly in the extracted JSON payload, plus `--no-ledger` and `--ledger` CLI flags.
- **Responsive 3-Breakpoint Sidebar & Design Tokens (`templates/reader-template.html`)**:
  - Standardized 100% of colors, borders, and shadows onto CSS `:root` design tokens with zero hardcoded hex/rgba values in component rules.
  - Added 3-breakpoint responsive navigation (`#sidebar`, `#sidebar-backdrop`, `#menu-toggle`): fixed `240px` sticky rail on desktop (`>1024px`), collapsed `64px` icon strip with expandable drawer on tablet (`≤1024px`), and hidden off-canvas drawer with hamburger button on mobile (`≤768px`).
  - Added built-in styles and helpers for `.stats-grid`, `.code-panel` (with one-click `copyCodeBlock`), `.vector-diagram`, `.challenge-card`, `.solution-box`, `.exercise-box`, `.callout`, and `.table-wrap`.
- **Unit Test Suite (`scripts/test_web_article_translator.py`)**:
  - Added 22 unit tests covering URL normalization, ledger CRUD & read-only sandbox fallback, HTML extraction, Base64 image embedding & `srcset` stripping, zero-truncation completeness verification, Claude frontmatter validation, and CSS token invariants.

### Changed
- **Claude Skill Validator Compatibility**:
  - Moved `version` and `keywords` under `metadata:` in `SKILL.md` YAML frontmatter using a folded block scalar (`>-`) for `description`.
  - Replaced hardcoded `~/.gemini/config/skills/...` script invocations with portable `<SKILL_DIR>` paths across Claude Code, Claude.ai / Cowork, OpenAI Codex, and Google Antigravity IDE.
- **Portable Ledger Path Resolution (`scripts/ledger.py`)**:
  - Resolved ledger storage dynamically relative to `<SKILL_DIR>/data/translations-ledger.json` (with `WEB_ARTICLE_TRANSLATOR_LEDGER` env var and `--ledger` overrides), automatically falling back to `<TMPDIR>/web-article-translator/translations-ledger.json` when `<SKILL_DIR>` is mounted read-only.
- **Offline Image Reliability (`scripts/embed-images.py`)**:
  - Automatically strips external `srcset` attributes on `<img>` tags once their `src` is embedded as a `data:image/...;base64,...` URI so browsers never bypass offline Base64 images or trigger CORP errors.

---

## [v1.2.0] - 2026-11-10

### Added
- **Anthropic `claude.dev` Tree TOC & Retro ASCII Progress Bar**:
  - Adopted `JetBrains Mono` Unix tree navigation (`└`) with dynamic CSS Grid sub-accordions (`.subs`, `grid-template-rows: 0fr` ↔ `1fr`) for `H3` headings.
  - Added 28-character bitmap block reading progress bar (`▓▓▓░░░`), sticky top progress indicator (`#topProg`), automatic reading-time estimator, sticky rail title reveal, Copy URL action, and Scroll-to-Top action.
- **Zero-Truncation Mechanical Verifier (`scripts/verify-completeness.py`)**:
  - Added pure-stdlib word-count ratio audit enforcing Vietnamese/English word ratio `>= 0.90x`, heading/card counting, and truncation marker detection.
- **Partition & Assemble Rule for Long Whitepapers (> 3,000 words / multi-page PDFs)**:
  - Mandated chapter-by-chapter partitioning instead of one-shot HTML generation to prevent output token truncation on 5,000–15,000 word playbooks.

---

## [v1.1.0] - 2026-11-09

### Added
- **Translations Deduplication Ledger (`scripts/ledger.py`)**:
  - Added URL normalization (stripping `utm_*`, `fbclid`, `gclid`, `ref`, fragments, and trailing slashes) and centralized history tracking (`check`, `record`, `list`, `remove`) to prevent duplicate translations and save tokens.
- **Base64 Self-Contained Image Embedder (`scripts/embed-images.py`)**:
  - Added magic-byte MIME detection (`PNG`, `JPEG`, `GIF`, `WebP`, `SVG`) and automatic `data:image/...;base64,...` embedding for `<img src>` and `openLightbox(...)` to defeat `Cross-Origin-Resource-Policy: same-origin` blocking and enable 100% offline viewing.

---

## [v1.0.0] - 2026-11-09

### Added
- Initial `web-article-translator` skill with DOM article extraction (`scripts/extract-article.py`), 980px Modern Documentation / Whitepaper Reader template (`templates/reader-template.html`), Fullscreen Click-to-Zoom Lightbox, and AI/Software Engineering Vietnamese terminology table.
