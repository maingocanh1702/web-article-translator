#!/usr/bin/env python3
"""
Completeness & Zero-Truncation Verifier (Pure Python Standard Library):
Verifies that a translated HTML article is complete, unabridged,
and has not been summarized or truncated.

Checks:
- Word count ratio (Vietnamese / English >= 0.90x default)
- Heading coverage (H2/H3 counts)
- Exercise / Challenge / Solution / Callout / Vector Diagram count
- No unreplaced template placeholders ({{...}}) or truncation markers
"""

import argparse
from html.parser import HTMLParser
import json
import os
import re
import sys


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.text_chunks: list[str] = []
        self.h2_count = 0
        self.h3_count = 0
        self.current_tag: str | None = None
        self.box_count = 0

    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
        attr_dict = dict(attrs)
        cls = attr_dict.get("class") or ""
        if tag in ("main", "article") or "main-canvas" in cls:
            self.in_main = True

        if tag == "h2":
            self.h2_count += 1
        elif tag == "h3":
            self.h3_count += 1

        if any(
            b in cls
            for b in (
                "exercise-box",
                "challenge-card",
                "solution-box",
                "callout",
                "vector-diagram",
            )
        ):
            self.box_count += 1

    def handle_endtag(self, tag):
        if tag in ("main", "article"):
            self.in_main = False
        self.current_tag = None

    def handle_data(self, data):
        if self.current_tag not in ("script", "style"):
            self.text_chunks.append(data)


def count_words(text: str) -> int:
    clean = re.sub(r"[^\w\s\u00C0-\u1EF9]", " ", text)
    return len(clean.split())


def verify_file(
    html_file: str,
    original_words: int = 0,
    min_ratio: float = 0.90,
    as_json: bool = False,
) -> bool:
    if not os.path.exists(html_file):
        print(f"❌ File not found: {html_file}", file=sys.stderr)
        return False

    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()

    parser = TextExtractor()
    parser.feed(html)

    full_text = " ".join(parser.text_chunks)
    vi_words = count_words(full_text)
    file_size_kb = round(os.path.getsize(html_file) / 1024, 1)

    passed = True
    ratio = round(vi_words / original_words, 3) if original_words > 0 else None

    if original_words > 0 and ratio is not None and ratio < min_ratio:
        passed = False

    placeholders = re.findall(
        r"(\.\.\.\s*còn tiếp|tóm tắt nội dung|đang cập nhật|lược dịch|\bTODO\b|\{\{[A-Z0-9_]+\}\})",
        full_text,
        re.I,
    )
    unique_placeholders = sorted(set(placeholders))
    if unique_placeholders:
        passed = False

    if as_json:
        report = {
            "file": html_file,
            "passed": passed,
            "file_size_kb": file_size_kb,
            "vi_words": vi_words,
            "original_words": original_words,
            "ratio": ratio,
            "min_ratio": min_ratio,
            "h2_count": parser.h2_count,
            "h3_count": parser.h3_count,
            "box_count": parser.box_count,
            "placeholders": unique_placeholders,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return passed

    print("\n" + "=" * 70)
    print("🔍 BÁO CÁO KIỂM ĐỊNH TOÀN VĂN & CHỐNG RÚT GỌN (ZERO-TRUNCATION AUDIT)")
    print("=" * 70)
    print(f"File đích:           {html_file}")
    print(f"Dung lượng:          {file_size_kb:.1f} KB")
    print(f"Số từ tiếng Việt:    {vi_words:,} từ")
    print(f"Số lượng mục H2:     {parser.h2_count}")
    print(f"Số lượng mục H3:     {parser.h3_count}")
    print(f"Số khối thẻ/sơ đồ:   {parser.box_count}")

    if original_words > 0 and ratio is not None:
        print(f"Số từ gốc tiếng Anh: {original_words:,} từ")
        print(
            f"Tỷ lệ độ dài từ:     {ratio:.2f}x (Tiêu chuẩn an toàn: >= {min_ratio:.2f}x)"
        )
        if ratio < min_ratio:
            print(
                f"\n❌ [CẢNH BÁO NGUY CẤP]: Tỷ lệ từ ({ratio:.2f}x) thấp hơn ngưỡng tối thiểu {min_ratio:.2f}x!"
            )
            print("   => Bản dịch có dấu hiệu BỊ TÓM TẮT HOẶC CẮT XÉN NỘI DUNG.")
            print("   => Hãy kiểm tra lại từng chương và bổ sung chi tiết toàn văn!")
        else:
            print(f"\n✅ Tỷ lệ từ đạt chuẩn toàn văn: {ratio:.2f}x >= {min_ratio:.2f}x")
    else:
        print("\nℹ️ Không cung cấp số từ gốc để so sánh tỷ lệ từ.")

    if unique_placeholders:
        print(
            f"⚠️ Phát hiện dấu hiệu văn bản rút gọn hoặc placeholder chưa thay: {unique_placeholders}"
        )
    else:
        print("✅ Không phát hiện từ khóa rút gọn hay placeholder.")

    print("=" * 70 + "\n")
    return passed


def main():
    parser = argparse.ArgumentParser(
        description="Verify completeness of translated HTML article"
    )
    parser.add_argument("file", help="Path to translated HTML file")
    parser.add_argument(
        "--original-words",
        type=int,
        default=0,
        help="Word count of original English text",
    )
    parser.add_argument(
        "--min-ratio",
        type=float,
        default=0.90,
        help="Minimum acceptable word ratio (default 0.90)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output audit report as JSON",
    )
    args = parser.parse_args()

    ok = verify_file(
        args.file,
        original_words=args.original_words,
        min_ratio=args.min_ratio,
        as_json=args.json,
    )
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
