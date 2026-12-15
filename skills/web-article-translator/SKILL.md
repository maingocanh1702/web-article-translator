---
name: web-article-translator
description: >-
  Dịch bài viết web, tài liệu kỹ thuật, sách trắng và kiến trúc hệ thống (Anthropic, OpenAI, Stripe, Spotify, Google, Substack...)
  sang tiếng Việt chuẩn xuất bản toàn văn (Zero-Truncation) và đóng gói thành trang tài liệu hiện đại (Modern Documentation / Whitepaper Reader).
  Tự động mở rộng canvas 980px, tạo thanh mục lục cây Anthropic Tree TOC, nhúng 100% ảnh/sơ đồ Base64 offline, tích hợp Click-to-Zoom Lightbox,
  kiểm định tỷ lệ từ cơ học và sổ cái chống dịch trùng. Kích hoạt khi người dùng nhập '/web-article-translator', '/translate',
  'dịch bài viết này', 'dịch article', hoặc yêu cầu chuyển ngữ bài viết kỹ thuật web/HTML/PDF sang tiếng Việt.
metadata:
  version: "1.5.0"
  keywords: [web-article-translator, translate, translation, article, whitepaper, documentation, vietnamese, dich-bai, dich-ky-thuat, html-reader, claude-dev]
---

# Web Article Translator & claude.dev Editorial Reader (v1.5)
## Hệ Thống Dịch Bài Viết Web & Đóng Gói Tài Liệu Kỹ Thuật Chuẩn Xuất Bản

Kỹ năng này giải quyết triệt để bài toán: **Dịch một bài viết công nghệ / tài liệu kỹ thuật / sách chuyên đề (Whitepaper, Playbook) từ web, file HTML hoặc PDF sang tiếng Việt chuẩn xuất bản mà vẫn bảo toàn 100% nội dung không rút gọn (Unabridged), giữ nguyên vẹn 100% hình ảnh/sơ đồ kiến trúc dưới dạng Base64 tự chứa, đồng thời nâng cấp giao diện thành dạng Tài Liệu Hiện Đại (Modern Documentation / Whitepaper Reader)**.

---

## ⚠️ NGUYÊN TẮC BẤT BIẾN: BẢN DỊCH TOÀN VĂN — TUYỆT ĐỐI KHÔNG RÚT GỌN (ZERO-TRUNCATION INVARIANT)

> [!CAUTION]
> **BẮT BUỘC TUÂN THỦ: KHÔNG TÓM TẮT, KHÔNG RÚT GỌN, KHÔNG BỎ SÓT BẤT KỲ ĐOẠN VĂN NÀO!**
>
> Một lỗi phổ biến khi dịch các tài liệu dài (như sách trắng, cẩm nang, playbook 30–40 trang, 5.000–15.000 từ) là mô hình AI có xu hướng **tự động tóm tắt hoặc rút gọn** từng chương chỉ còn vài đoạn văn ngắn để tiết kiệm token đầu ra. Điều này làm mất đi 80% giá trị cốt lõi của tài liệu gốc!

### 3 Rào Chắn Kiểm Soát Bắt Buộc:
1. **Ánh xạ Cấu trúc 1:1 (Structural 1:1 Parity):**
   - Mọi tiêu đề (`H1`, `H2`, `H3`, `H4`), mọi đoạn văn phân tích, mọi khối mã nguồn (`pre/code`), mọi bài tập thực chiến (`exercises`), mọi khung kịch bản lỗi (`failure modes / challenges`), mọi giải pháp (`remedies`), mọi bảng số liệu và mọi câu chuyện nghiên cứu tình huống (`case studies`) trong bản gốc **BẮT BUỘC PHẢI CÓ MẶT ĐẦY ĐỦ TRONG BẢN DỊCH TIẾNG VIỆT**.
   - Tuyệt đối không được gộp 4 thách thức thành 1 đoạn tóm tắt, không được bỏ qua các bài tập thực chiến (`Exercises`).
2. **Kiểm Định Cơ Học Tỷ Lệ Độ Dài Từ (Word Count Ratio Check):**
   - Tiếng Việt dịch từ tiếng Anh chuyên ngành luôn có độ dài tương đương hoặc dài hơn bản gốc: **Tỷ lệ từ tiếng Việt / tiếng Anh gốc phải đạt từ `0.95x` đến `1.35x`** (ngưỡng chặn cứng tối thiểu `0.90x`).
   - Nếu bản gốc có 12.000 từ tiếng Anh mà bản dịch tiếng Việt chỉ có 3.000–4.000 từ → **ĐÂY LÀ LỖI HỎNG NẶNG (Catastrophic Truncation)**. Bắt buộc phải chia nhỏ và dịch lại toàn bộ.
3. **Quy Trình Phân Mảnh Cho Tài Liệu Dài (> 3.000 từ hoặc PDF Đa Trang):**
   - **Tuyệt đối KHÔNG sinh mã HTML một lần duy nhất (one-shot generation)** đối với tài liệu dài trên 3.000 từ hoặc tài liệu PDF nhiều trang vì áp lực giới hạn token đầu ra sẽ ép mô hình cắt xén nội dung.
   - **Bắt buộc phân mảnh (Partition & Assemble):** Tách tài liệu gốc thành các tệp phân đoạn (`ch1.txt`, `ch2.txt`...), chuyển ngữ từng phân đoạn thành file HTML thành phần (`ch1.html`, `ch2.html`...), sau đó mới ghép nối vào khung `templates/reader-template.html` hoàn chỉnh.

---

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?

Kích hoạt khi:
* Người dùng cung cấp link một bài viết (URL) hoặc đính kèm file HTML/PDF/Markdown và yêu cầu: *"dịch bài viết này"*, *"dịch article này sang tiếng Việt"*, *"dịch bài blog giữ nguyên giao diện/hình ảnh"*, *"trình bày bài dịch theo form tài liệu rõ ràng, dễ nhìn"*.
* Các bài blog kỹ thuật, cẩm nang kiến trúc hệ thống, sách trắng từ các tổ chức công nghệ hàng đầu: **Anthropic, OpenAI, Stripe Engineering, Spotify Engineering, Google Cloud, AWS, Cloudflare, Substack, Medium...**

---

## 2. Các Trụ Cột Nâng Cấp Giao Diện (Layout Principles)

Sử dụng bộ khung chuẩn [`templates/reader-template.html`](templates/reader-template.html) tái tạo nguyên bản hệ thống thiết kế 12 cột của **Anthropic `claude.dev/blog` (`building-effective-agent-automations`)**:

1. **Kiến Trúc Lưới 12 Cột & Khối Hero Tách Biệt Chuẩn `claude.dev/blog` (`.hero` + `.body-grid`):**
   - **Thanh điều hướng phím tắt (`nav.grid-nav`):** Lưới 12 cột tích hợp huy hiệu Pixelgram đất nung (`#D97757`), các nút phím tắt `[ O ] BÀI GỐC`, `[ C ] SAO CHÉP URL`, `[ T ] GIAO DIỆN` (hỗ trợ nhấn phím `O`, `C`, `T` trực tiếp trên bàn phím) và nút mở nhanh nguồn gốc.
   - **Khối `.hero` trải rộng phía trên đường kẻ mảnh toàn khung nhìn (`1px` full-bleed hairline):** Căn thẳng hàng cột `5 / 13` với phần nội dung chính, hiển thị ô Pixelgram `56x56px`, nhãn chuyên mục `.cat-chip`, tiêu đề `H1` cân đối, đoạn dẫn `.standfirst`, dải siêu dữ liệu 4 cột có nhánh cây Unix `└ ` (`TÁC GIẢ`, `ĐƠN VỊ`, `NGÀY XUẤT BẢN`, `THỜI LƯỢNG`) và thanh `#source-url-bar` truy xuất URL bài gốc.
   - **Chế độ Sáng / Tối nguyên bản `claude.dev` (`Light #FAF9F5` ⇋ `Dark #141413`):** Tự động khớp `prefers-color-scheme` của hệ điều hành và cho phép chuyển đổi tức thì qua nút `[ T ] GIAO DIỆN` (lưu `localStorage`), với 100% mã màu khai báo tập trung duy nhất trong `:root`.
2. **Thanh Mục Lục Dạng Cây Kỹ Thuật (Anthropic `TREE` Rail — Cột `1 / 5`):**
   - Phông chữ lập trình `JetBrains Mono`, các nhánh cây Unix `└` và thẻ định danh `TREE` tối giản không viền hộp thừa, nổi bật mục đang đọc bằng độ tương phản mực in (`var(--ink)`) và nhánh màu đất nung (`var(--accent)`).
   - **Tự động phân cấp H2 và H3:** Tiêu đề con (`H3`) nằm trong khối `.subs` đóng/mở mượt bằng CSS Grid (`grid-template-rows: 0fr` ↔ `1fr`) tự động bung ra khi cuộn tới chương tương ứng.
   - **Thanh Tiến Độ Đọc Retro ASCII (28-Char Bitmap Progress Bar):** `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░ 86%`, đồng bộ cùng thanh tiến độ mảnh trên cùng (`#topProg`), thời gian đọc `XX MIN READ · X.XXX TỪ`, tiêu đề trôi `#railTitle` và cụm công cụ `SHARE & TOOLS` ghim đáy rail.
   - **Responsive 3 Breakpoints chuẩn mực:** Desktop (`>1024px`) lưới 12 cột sticky rail → Tablet (`≤1024px`) thu gọn `64px` icon strip kèm nút bung drawer → Mobile (`≤768px`) ẩn hoàn toàn và mở qua nút hamburger `#menu-toggle` + `#sidebar-backdrop`.
3. **Thẩm Mỹ Góc Vuông `0px` & Khung Hình Ảnh Base64 Tự Chứa 100% (`.figure-card` & Lightbox):**
   - Toàn bộ khung mã nguồn `.code-panel` (thanh tiêu đề in hoa `38px` + nút `COPY`), khung sơ đồ `.figure-card`, bảng dữ liệu `.table-wrap`, lưới chỉ số `1px-gap` `.stats-grid` và sơ đồ vector `.vector-diagram` đều dùng góc vuông kiến trúc `0px` (`border: 1px solid var(--line-soft)`), không đổ bóng rườm rà, tiêu đề chương `H2` in hoa `JetBrains Mono` sắc nét.
   - **Nhúng Base64 Data URI (`data:image/...;base64,...`)** và tự động gỡ `srcset` ngoài để file HTML hoạt động **100% offline**, kèm **Click-to-Zoom Fullscreen Lightbox** (`[ ESC ] Đóng`).
4. **Sơ Đồ Vector Tương Tác & Hệ Thống Thẻ Ngữ Nghĩa (Semantic Cards):**
   - Sơ đồ kiến trúc vector `.vector-diagram` (chọn và copy được văn bản bên trong).
   - Khối mã nguồn `.code-panel` có thanh tiêu đề và nút `copyCodeBlock(this)`.
   - Thẻ đỏ `.challenge-card` cho *Các Dạng Thức Thất Bại / Thách Thức*, thẻ xanh lá `.solution-box` cho *Giải Pháp Khắc Phục*, hộp tím `.exercise-box` cho *Bài Tập Thực Chiến*, và hộp xanh dương `.callout` cho *Ghi Chú Trọng Tâm*.
5. **Sổ Cái Bản Dịch & Bộ Lọc Chống Trùng Lặp (Deduplication Ledger):**
   - Tự động lưu lịch sử dịch tại `<SKILL_DIR>/data/translations-ledger.json` (tự động fallback sang thư mục tạm nếu `<SKILL_DIR>` ở chế độ read-only trong sandbox).
   - Chuẩn hóa URL (loại bỏ `utm_*`, `fbclid`, `gclid`, `ref`, dấu `/` cuối và `#anchor`) để chặn dịch trùng, tiết kiệm tối đa token và thời gian.

---

## 3. Quy Trình 6 Bước Chuẩn Mực (End-to-End Pipeline)

> **Định nghĩa `<SKILL_DIR>` trên các nền tảng:**
> - **Claude Code:** `~/.claude/skills/web-article-translator` (hoặc đường dẫn plugin trong marketplace cache)
> - **Claude.ai / Claude Desktop / Cowork:** thư mục skill được mount cho phiên hiện tại
> - **OpenAI Codex:** `~/.agents/skills/web-article-translator` hoặc `.agents/skills/web-article-translator`
> - **Google Antigravity IDE:** `~/.gemini/config/skills/web-article-translator` hoặc `.agents/skills/web-article-translator`

### Bước 1: Kiểm Tra Sổ Cái & Bóc Tách DOM (Deduplication & Extraction)

Chạy script trích xuất nội dung (tự động dùng `BeautifulSoup4` nếu có, hoặc tự động fallback sang bộ phân tích `html.parser` chuẩn của Python mà không cần cài thêm thư viện):

```bash
python3 "<SKILL_DIR>/scripts/extract-article.py" \
    "https://example.com/article-url" \
    -o /tmp/article_data.json
```

* **Nếu máy có `uv` và muốn dùng `beautifulsoup4` tối ưu:** có thể chạy `uv run --with beautifulsoup4 python3 "<SKILL_DIR>/scripts/extract-article.py" ...`.
* **Nếu bài viết đã có trong Sổ cái** và file HTML đích vẫn tồn tại, script lập tức in đường dẫn file cũ và dừng lại (exit `0`). Thêm `--force` nếu người dùng yêu cầu dịch lại từ đầu.
* **Trong môi trường sandbox không có mạng (như Claude.ai / Cowork bị chặn outbound domain):** nhờ người dùng tải trang HTML/PDF đính kèm vào phiên chat và truyền đường dẫn file cục bộ đó thay cho URL.

### Bước 2: Kiểm Toán Cấu Trúc & Phân Mảnh Tài Liệu Dài
* Đọc trường `"word_count"` ($W_{en}$) và danh sách `"headings"` từ `/tmp/article_data.json`.
* **Nếu $W_{en} > 3.000$ từ hoặc là PDF nhiều trang:**
  - Tách nội dung thành các phân đoạn theo chương/mục (`/tmp/article_sections/`).
  - Lập checklist toàn bộ các mục `H2`, `H3`, khối mã nguồn, bảng biểu, bài tập và case studies để đối soát 1:1.

### Bước 3: Dịch Thuật Kỹ Thuật Toàn Văn (Unabridged Translation)
* **Tuyệt đối không tóm tắt:** Dịch đầy đủ từng đoạn văn, từng câu phân tích, từng chú thích hình ảnh và từng bài tập.
* **Bảo tồn thuật ngữ kỹ thuật chuẩn xác:** Giữ nguyên các thuật ngữ kỹ thuật cốt lõi hoặc mở ngoặc giải nghĩa lần đầu xuất hiện:
  - *agent loop, subagent, tool call, progressive disclosure, MCP tools, evals, context window, failure modes, prompt engineering, zero trust, idempotency, latency, throughput, CAC, LTV, payback period, unit economics, CLAUDE.md*.
* **Xoá bỏ hoàn toàn văn phong dịch máy (Translationese):** Viết tiếng Việt kỹ thuật gãy gọn, tự nhiên, đúng văn phong xuất bản chuyên ngành.

### Bước 4: Đóng Gói Thành Single-File HTML Tự Chứa & Nhúng Base64 Ảnh
* Dựng file HTML hoàn chỉnh dựa trên khung [`templates/reader-template.html`](templates/reader-template.html), điền đầy đủ nội dung và thay sạch toàn bộ biến `{{...}}`.
* Nếu các ảnh trong `article_data.json` đã có sẵn `data_uri`, nhúng trực tiếp vào `src="..."` và `openLightbox(...)`.
* Chạy script `embed-images.py` để quét, tải và nhúng toàn bộ ảnh HTTP/HTTPS còn sót lại thành chuỗi `data:image/...;base64,...` (đồng thời tự động xóa `srcset` ngoài):

```bash
python3 "<SKILL_DIR>/scripts/embed-images.py" \
    "/path/to/{slug}-vi.html"
```

### Bước 5: Kiểm Định Toàn Văn & Chống Cắt Xén (Completeness Verification)
* **BẮT BUỘC** chạy script kiểm định cơ học so với tổng số từ tiếng Anh gốc ($W_{en}$):

```bash
python3 "<SKILL_DIR>/scripts/verify-completeness.py" \
    "/path/to/{slug}-vi.html" \
    --original-words <SO_TU_GOC> \
    --require-source-url
```

* Nếu tỷ lệ từ `< 0.90x` hoặc còn sót từ khóa rút gọn / biến `{{...}}`, script trả mã lỗi (`exit code 1`). **Bắt buộc bổ sung đầy đủ phần bị thiếu cho tới khi script báo PASS (`exit code 0`).**

### Bước 6: Ghi Nhận Vào Sổ Cái Bản Dịch (Record to Ledger)
Ngay sau khi vượt qua bước kiểm định toàn văn, ghi nhận vào Sổ cái để chống dịch trùng về sau:

```bash
python3 "<SKILL_DIR>/scripts/ledger.py" record \
    "https://example.com/article-url" \
    --file "/path/to/{slug}-vi.html" \
    --title "Original English Title" \
    --vi-title "Tiêu đề tiếng Việt chuẩn xuất bản" \
    --words <SO_TU_TIENG_VIET>
```

---

## 4. Bảng Tra Cứu Thuật Ngữ Chuẩn (AI & Software Engineering)

| Thuật ngữ gốc | Dịch chuẩn trong bài | Tránh dịch thô |
| :--- | :--- | :--- |
| **Main agent loop** | Vòng lặp tác tử chính (main agent loop) | Vòng lặp đại lý |
| **Subagents** | Tác tử phụ / Subagent | Đại lý con |
| **Progressive disclosure** | Tiết lộ lũy tiến (tải ngữ cảnh theo nhu cầu) | Tiết lộ tiến bộ |
| **Fold subagents into...** | Thu gọn / Hợp nhất subagent vào... | Gấp tác tử |
| **Context bloat / Context rot** | Phình to ngữ cảnh / Thối ngữ cảnh | Ngữ cảnh sưng phù |
| **Task-completion evals** | Bộ đánh giá mức độ hoàn thành tác vụ | Đánh giá công việc |
| **Failure modes** | Các dạng thức thất bại / Kịch bản lỗi | Chế độ hỏng |
| **Tool call / Tool use** | Lời gọi công cụ / Sử dụng công cụ | Dùng đồ dùng |
| **Lossy handoffs** | Bàn giao hao hụt ngữ cảnh | Trao tay mất mát |
| **Frankenprompt** | Quái vật prompt (chắp vá xung đột) | Lời nhắc Frankenstein |
| **Technical debt** | Nợ kỹ thuật | Nợ công nghệ |
| **Founder bottleneck** | Nút thắt cổ chai ở nhà sáng lập | Cổ chai người sáng lập |
| **Payback period** | Thời gian hoàn vốn | Thời kỳ trả tiền |
| **Unit economics** | Kinh tế đơn vị (unit economics) | Kinh tế học đơn vị |
| **Workflow lock-in** | Khóa chặt quy trình vận hành | Khóa quy trình |

---

## 5. Lệnh Mở Nhanh & Danh Mục Kiểm Tra Bàn Giao (Pre-Flight Audit)

Trước khi bàn giao kết quả cho người dùng, kiểm tra nhanh:
- [ ] `verify-completeness.py --require-source-url` trả về `✅` với tỷ lệ từ `>= 0.90x`, `0` placeholder còn sót và xác nhận có đầy đủ URL bài viết gốc?
- [ ] Thanh `#source-url-bar` ở đầu bài viết, nút trên Header, nút trên Sidebar và `.article-footer` đều hiển thị và trỏ đúng tới URL bài viết gốc?
- [ ] Mọi thẻ `<img>` đều là chuỗi `data:image/...;base64,...` (hoặc SVG nội tuyến), không còn URL ảnh ngoài hay `srcset` ngoài?
- [ ] Bấm vào hình ảnh mở được Fullscreen Lightbox và đóng được bằng phím `Esc`?
- [ ] Thanh mục lục `#tree` hiển thị đầy đủ các mục `H2`/`H3`, tự động cuộn mượt và cập nhật thanh tiến độ ASCII 28 ký tự?
- [ ] Đã ghi nhận bài dịch vào `ledger.py`?

Luôn cung cấp lệnh mở xem ngay trên trình duyệt khi hoàn tất:
```bash
open "/path/to/{slug}-vi.html"
```

---

## 6. Tra Cứu & Quản Lý Sổ Cái Bản Dịch (Ledger CLI)

```bash
# Xem danh sách toàn bộ các bài viết đã dịch
python3 "<SKILL_DIR>/scripts/ledger.py" list

# Kiểm tra thủ công một URL đã có trong sổ cái chưa
python3 "<SKILL_DIR>/scripts/ledger.py" check "https://example.com/article"

# Xóa một bản ghi khỏi sổ cái nếu muốn dịch lại từ đầu
python3 "<SKILL_DIR>/scripts/ledger.py" remove "https://example.com/article"
```
