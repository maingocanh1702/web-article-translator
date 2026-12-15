# Web Article Translator & Modern Documentation Reader 📖

[![Release](https://img.shields.io/badge/release-v1.4.0-blue.svg)](CHANGELOG.md)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Interactive%20HTML-success.svg)](https://maingocanh1702.github.io/web-article-translator/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20AI%20Agents-green.svg)](#-cài-đặt-installation)

> **AI Agent Skill dịch toàn văn (Zero-Truncation) các bài viết kỹ thuật, engineering blogs và sách trắng (Anthropic, OpenAI, Stripe, Spotify, Google, Substack...) sang tiếng Việt chuẩn xuất bản và đóng gói thành trang tài liệu HTML hiện đại tự chứa 100% offline.**

[🇬🇧 English](README.en.md) · **🇻🇳 Tiếng Việt** · 🌐 **[Trải Nghiệm Live Demo](https://maingocanh1702.github.io/web-article-translator/)** · 🚀 **[Agent Skills Hub](https://github.com/maingocanh1702/agent-skills)**

---

## 🌟 Giải Quyết Triệt Để Bài Toán Gì?

Khi nhờ AI dịch các bài viết kỹ thuật sâu hoặc sách trắng dài (3.000 – 15.000 từ), người đọc thường gặp 3 nỗi đau lớn:
1. **Bị tự động tóm tắt / cắt xén nội dung:** AI tự rút gọn 4 kịch bản lỗi hoặc cả chương bài tập thành vài dòng tóm tắt để tiết kiệm token đầu ra, làm mất 80% giá trị thực chiến của tài liệu gốc.
2. **Vỡ hình ảnh & sơ đồ kiến trúc:** Nhiều blog kỹ thuật (như `claude.dev`, CDN nội bộ) bật chính sách `Cross-Origin-Resource-Policy: same-origin` hoặc token ảnh hết hạn khiến file lưu về bị vỡ trắng hình minh họa.
3. **Khung đọc hẹp, thiếu điều hướng:** Văn bản dài hàng chục trang không có cây mục lục theo dõi tiến độ đọc, hình sơ đồ bé không phóng to được.

**`web-article-translator`** giải quyết trọn vẹn bằng một quy trình 6 bước khép kín từ bóc tách DOM, phân mảnh dịch toàn văn, nhúng ảnh Base64 tự chứa, đóng gói giao diện **Modern Documentation Reader 980px**, kiểm định tỷ lệ từ cơ học cho đến ghi sổ cái chống dịch trùng.

---

## ✨ Điểm Nổi Bật Vượt Trội

### 1. Rào Chắn Toàn Văn — Tuyệt Đối Không Rút Gọn (Zero-Truncation Invariant)
- **Ánh xạ cấu trúc 1:1 (Structural 1:1 Parity):** Bảo toàn đầy đủ mọi tiêu đề (`H1`–`H4`), đoạn phân tích, khối mã nguồn, bảng số liệu, kịch bản lỗi (`Failure Modes`), giải pháp (`Remedies`), bài tập thực chiến (`Exercises`) và `Case Studies`.
- **Phân mảnh tự động (Partition & Assemble):** Với tài liệu dài `> 3.000` từ hoặc PDF đa trang, skill bắt buộc chia nhỏ dịch theo từng chương rồi lắp ghép thay vì sinh HTML một lần (one-shot).
- **Kiểm định cơ học (`verify-completeness.py`):** Đo tỷ lệ số từ Tiếng Việt / Tiếng Anh gốc (`>= 0.90x`, thông thường đạt `0.95x – 1.35x`), xác thực thanh truy xuất URL bài viết gốc (`#source-url-bar` / `--require-source-url`) và quét từ khóa lược dịch / placeholder sót trước khi cho phép hoàn tất.

### 2. Giao Diện Modern Documentation Reader (`reader-template.html`)
- **Anthropic `claude.dev` Tree TOC (`#tree`):** Cây mục lục phông `JetBrains Mono` với nhánh Unix `└`, hộp active pill sắc nét, tự động bung/đóng tiểu mục `H3` mượt mà bằng CSS Grid (`.subs`).
- **Thanh Tiến Độ Đọc Retro ASCII 28 Ký Tự:** `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░ 86%` đồng bộ thời gian thực cùng thanh chỉ báo mảnh trên đỉnh trang (`#topProg`) và bộ đếm `XX MIN READ · X.XXX TỪ`.
- **Khung Đọc Rộng 980px & Responsive 3 Breakpoints:** Chữ nội dung `Lora` serif dịu mắt kết hợp tiêu đề `Plus Jakarta Sans`; sidebar tự động chuyển từ `240px` sticky rail (Desktop `>1024px`) → `64px` icon strip (Tablet `≤1024px`) → ngăn kéo hamburger overlay (Mobile `≤768px`).
- **Hệ Thống Thẻ Ngữ Nghĩa & Sơ Đồ Vector:** Tích hợp sẵn `.stats-grid`, `.code-panel` (có nút chép code 1 chạm), `.vector-diagram`, `.challenge-card`, `.solution-box`, `.exercise-box`, `.callout` và bảng dữ liệu cuộn ngang `.table-wrap`.

### 3. Tự Chứa 100% Offline Bằng Base64 & Click-to-Zoom Lightbox
- **`embed-images.py` (Zero-Dependency):** Tự động tải toàn bộ hình ảnh/GIF/SVG từ xa, nhận diện định dạng qua magic bytes, mã hóa thành `data:image/...;base64,...` nhúng thẳng vào file HTML và gỡ bỏ `srcset` ngoài.
- **Fullscreen Lightbox:** Bấm vào bất kỳ hình ảnh hay sơ đồ kiến trúc nào để phóng to toàn màn hình độ phân giải gốc (hỗ trợ phím `Esc` để đóng).

### 4. Sổ Cái Chống Dịch Trùng (`ledger.py`)
- Tự động chuẩn hóa URL (loại bỏ `utm_*`, `fbclid`, `gclid`, `ref`, `#anchor`, dấu `/` cuối) và đối chiếu lịch sử dịch.
- Nếu bài viết đã được dịch và file HTML vẫn còn trên máy, trả ngay đường dẫn kết quả trong tích tắc mà không tốn thêm một token nào.

---

## 🚀 Cài Đặt (Installation)

Skill tuân theo chuẩn mở chung (**thư mục chứa `SKILL.md` kèm `scripts/` và `templates/`**), chạy tương thích trên mọi nền tảng AI Agent hiện nay.

### Cách 1: Dùng cho Claude

#### Claude Code (đơn giản nhất)

**1. Cài đặt** (chạy trong terminal, chỉ một lần):

```bash
claude plugin marketplace add maingocanh1702/web-article-translator
claude plugin install web-article-translator@web-article-translator
```

**2. Sử dụng:** mở Claude Code và gửi link bài viết kỹ thuật hoặc đường dẫn file HTML/PDF:

```text
Dịch bài viết này sang tiếng Việt chuẩn xuất bản giúp mình:
https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90
```

**3. Cập nhật hoặc gỡ cài đặt:**

```bash
claude plugin update web-article-translator@web-article-translator
claude plugin uninstall web-article-translator@web-article-translator
```

> Máy chỉ cần có sẵn `python3` (các script chạy hoàn toàn bằng thư viện chuẩn Python; nếu có thêm `beautifulsoup4` thì trình bóc tách tự động ưu tiên dùng). Không thấy skill kích hoạt thì gõ `/reload-plugins` hoặc khởi động lại Claude Code.
> Cài thủ công không qua marketplace: `cp -r skills/web-article-translator ~/.claude/skills/`.

#### Claude.ai / Claude Desktop / Cowork

1. Vào **Settings → Capabilities** và bật *Code execution and file creation*.
2. Vào **Customize → Skills → `+` → Upload a skill**, chọn file [`packages/web-article-translator.skill`](packages/web-article-translator.skill) (nếu trình tải yêu cầu đuôi `.zip`, đổi tên thành `.zip`).
3. Nếu gói tài khoản có mục **Customize → Plugins**, bạn cũng có thể thêm trực tiếp marketplace GitHub `maingocanh1702/web-article-translator`.

> Nếu môi trường sandbox trên Claude.ai / Cowork chặn kết nối mạng tới domain bài viết, hãy lưu trang web thành file `.html` hoặc `.pdf` rồi đính kèm trực tiếp vào khung chat để Claude dịch và đóng gói.

### Cách 2: Dùng cho Codex / ChatGPT (OpenAI)

**Codex: cài trực tiếp từ GitHub bằng `$skill-installer`**

```text
$skill-installer Cài skill skills/web-article-translator từ https://github.com/maingocanh1702/web-article-translator
```

Hoặc cài thủ công từ bản clone vào `~/.agents/skills/` (cho mọi dự án) hoặc `.agents/skills/` (cho dự án hiện tại):

```bash
mkdir -p ~/.agents/skills
cp -r skills/web-article-translator ~/.agents/skills/
```

Khi sử dụng trong Codex CLI / IDE, chọn qua `/skills` hoặc gọi trực tiếp bằng `$web-article-translator`:

```text
$web-article-translator Dịch toàn văn bài viết này và xuất file HTML reader: https://claude.dev/blog/building-effective-agent-automations
```

**ChatGPT / ChatGPT Work**

Nếu workspace có `@skill-creator`:

```text
@skill-creator Tạo skill từ skills/web-article-translator trong repo
https://github.com/maingocanh1702/web-article-translator.
Giữ nguyên đầy đủ scripts/ và templates/reader-template.html.
```

### Cách 3: Dùng cho Google Antigravity IDE

Copy thư mục skill vào cấu hình toàn cục hoặc từng workspace:

```bash
# Cài toàn cục (macOS / Linux)
mkdir -p ~/.gemini/config/skills
cp -r skills/web-article-translator ~/.gemini/config/skills/

# Hoặc cài riêng cho dự án hiện tại
mkdir -p .agents/skills
cp -r skills/web-article-translator .agents/skills/
```

Gọi nhanh trong khung chat bằng slash command `/web-article-translator <URL_HOẶC_FILE>`.

### Cách 4: Nhập Bằng File Đóng Gói `.skill`

Các gói đóng sẵn nằm trong thư mục [`packages/`](packages/):
- 📦 [`packages/web-article-translator.skill`](packages/web-article-translator.skill) *(Bản mới nhất)*
- 📦 [`packages/web-article-translator-v1.4.0.skill`](packages/web-article-translator-v1.4.0.skill) *(Ghim phiên bản v1.4.0)*

---

## 🔒 Plugin Chạy Gì Và Truy Cập Gì

- **Chạy cục bộ:** Chỉ gồm 4 script Python gọn nhẹ trong `skills/web-article-translator/scripts/` (`extract-article.py`, `embed-images.py`, `verify-completeness.py`, `ledger.py`). Không có daemon ngầm, không có hook, không có MCP server hay binary lạ.
- **Kết nối mạng:** Chỉ tải HTML và các file ảnh minh họa trực tiếp từ đúng URL bài viết mà bạn yêu cầu dịch. Không thu thập telemetry, không dùng cookie trình duyệt.
- **Ghi file:** Ghi file JSON bóc tách tạm (theo cờ `-o`), ghi file HTML bản dịch đầu ra tại đường dẫn bạn chỉ định, và lưu sổ cái lịch sử dịch tại `<SKILL_DIR>/data/translations-ledger.json` (tự chuyển sang thư mục tạm của hệ điều hành nếu thư mục skill ở chế độ chỉ đọc).
- **File HTML xuất ra:** Tự chứa 100% nội dung văn bản, CSS, JS điều hướng và toàn bộ hình ảnh Base64. Khi mở có kết nối mạng, trang chỉ tải thêm phông chữ hiển thị (`Plus Jakarta Sans`, `Lora`, `JetBrains Mono`) từ Google Fonts (vẫn đọc hoàn toàn bình thường bằng phông fallback hệ thống khi offline).

---

## 🛠️ Hướng Dẫn Sử Dụng Bằng CLI (Standalone)

Bạn có thể chạy độc lập từng công cụ trong bộ pipeline từ Terminal mà không cần qua AI Agent:

### 1. Bóc tách cấu trúc bài viết & nhúng trước ảnh Base64
```bash
python3 skills/web-article-translator/scripts/extract-article.py \
  "https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90" \
  -o /tmp/article_data.json
```

### 2. Nhúng toàn bộ ảnh HTTP/HTTPS trong file HTML thành Base64 offline
```bash
python3 skills/web-article-translator/scripts/embed-images.py "output/article-vi.html"
```

### 3. Kiểm định toàn văn & chống cắt xén (Zero-Truncation Audit)
```bash
python3 skills/web-article-translator/scripts/verify-completeness.py \
  "output/article-vi.html" \
  --original-words 3400
```

### 4. Quản lý Sổ cái bản dịch (Deduplication Ledger)
```bash
# Xem danh sách các bài đã dịch
python3 skills/web-article-translator/scripts/ledger.py list

# Kiểm tra một URL đã từng dịch chưa
python3 skills/web-article-translator/scripts/ledger.py check "https://example.com/post"

# Ghi nhận bài dịch mới hoàn tất
python3 skills/web-article-translator/scripts/ledger.py record \
  "https://example.com/post" \
  --file "output/post-vi.html" \
  --title "Original Title" \
  --vi-title "Tiêu đề tiếng Việt" \
  --words 3850
```

### 5. Chạy bộ kiểm thử tự động (Unit Tests)
```bash
python3 -m unittest discover -s skills/web-article-translator/scripts -p "test_*.py" -v
```

---

## 📁 Cấu Trúc Thư Mục

```text
web-article-translator/
├── .claude-plugin/                         # Cấu hình Claude Code Plugin Marketplace
│   ├── marketplace.json
│   └── plugin.json
├── docs/                                   # Trang Live Demo tương tác trên GitHub Pages
│   ├── .nojekyll
│   └── index.html
├── packages/                               # Gói .skill đóng sẵn để upload/import ngay
│   ├── web-article-translator.skill
│   └── web-article-translator-v1.4.0.skill
├── skills/
│   └── web-article-translator/             # Mã nguồn chuẩn của skill (v1.4.0)
│       ├── SKILL.md
│       ├── scripts/
│       │   ├── extract-article.py          # Bóc tách DOM + đếm từ + pre-encode Base64
│       │   ├── embed-images.py             # Nhúng ảnh Base64 tự chứa + dọn srcset
│       │   ├── verify-completeness.py      # Kiểm định tỷ lệ từ toàn văn >= 0.90x
│       │   ├── ledger.py                   # Sổ cái chống dịch trùng URL
│       │   └── test_web_article_translator.py
│       └── templates/
│           └── reader-template.html        # Khung Modern Documentation Reader 980px
├── CHANGELOG.md                            # Lịch sử phiên bản (Keep a Changelog)
├── LICENSE                                 # Giấy phép MIT
├── README.md                               # Tài liệu tiếng Việt
├── README.en.md                            # English documentation
└── .gitignore
```

---

## 📋 Yêu Cầu Môi Trường (Prerequisites)

- **Python**: `3.9+` (Hoạt động ngay lập tức với **0 thư viện ngoài** nhờ bộ phân tích chuẩn Python stdlib).
- **Tùy chọn tăng tốc bóc tách DOM (`beautifulsoup4`)**:
  ```bash
  pip install --user beautifulsoup4
  # Hoặc chạy tự động qua uv mà không cần cài toàn cục:
  uv run --with beautifulsoup4 python3 skills/web-article-translator/scripts/extract-article.py ...
  ```

---

## 🙏 Nguồn Cảm Hứng & Ghi Nhận

- **Anthropic Research (`claude.dev/blog`) · Stripe Docs · GitBook**: cảm hứng cho thiết kế thanh điều hướng cây `TREE` bằng phông mono, sub-accordion động theo cuộn trang và thanh tiến độ đọc bitmap 28 ký tự.
- **Spotify Engineering Blog**: bài viết gốc [*Portal by Spotify cut my Claude Code token usage by 90%*](https://engineering.atspotify.com/2026/09/portal-by-spotify-cut-my-claude-code-token-usage-by-90) của Dimitri Mazmanov được sử dụng làm bản dịch mẫu trên [Live Demo](https://maingocanh1702.github.io/web-article-translator/).
- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) và [Semantic Versioning](https://semver.org/spec/v2.0.0.html): chuẩn quản lý phiên bản và nhật ký thay đổi.

---

## 📄 License

Dự án được phát hành dưới giấy phép **[MIT License](LICENSE)**. Tự do sử dụng, tùy biến và tích hợp vào mọi quy trình AI Agent cá nhân hoặc doanh nghiệp.
