#!/usr/bin/env python3
"""
Article Extractor for web-article-translator:
Extracts metadata, word count, TOC headings, leaf text nodes, and media assets
from any technical article URL or local HTML file.

Features:
- Built-in deduplication check via translations-ledger
- Uses BeautifulSoup4 when installed, with a zero-dependency Python stdlib
  html.parser fallback so it runs out of the box in any sandbox (Claude.ai,
  Cowork, Codex, Claude Code, Antigravity)
- Automatic absolute URL resolution for relative image paths
- Automatic Base64 Data URI embedding for 100% offline self-containment
"""

import argparse
import base64
from html.parser import HTMLParser
import json
import mimetypes
import os
import re
import sys
from typing import Optional
import urllib.request
from urllib.parse import urljoin

try:
    from bs4 import BeautifulSoup  # type: ignore
    HAS_BS4 = True
except ImportError:
    BeautifulSoup = None
    HAS_BS4 = False

script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)
from ledger import check_article  # noqa: E402

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

LEAF_TAGS = ("h1", "h2", "h3", "h4", "p", "li", "blockquote", "figcaption", "pre")
IGNORED_CONTAINERS = {"script", "style", "noscript", "nav", "footer"}


def detect_mime(url: str, data: bytes) -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "image/gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    if b"<svg" in data[:200].lower() or data.strip().startswith(b"<?xml"):
        return "image/svg+xml"
    mime, _ = mimetypes.guess_type(url.split("?")[0])
    return mime or "image/png"


def download_as_data_uri(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = resp.read()
            mime = detect_mime(url, data)
            b64 = base64.b64encode(data).decode("utf-8")
            return f"data:{mime};base64,{b64}"
    except Exception as e:
        print(f"  ⚠️ Warning: Failed to pre-embed {url}: {e}", file=sys.stderr)
        return ""


def count_words(text: str) -> int:
    clean = re.sub(r"[^\w\s\u00C0-\u1EF9]", " ", text)
    return len(clean.split())


class _StdlibArticleParser(HTMLParser):
    """Zero-dependency HTML extractor fallback when BeautifulSoup4 is absent."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.ignored_depth = 0
        self.in_title = False
        self.title_chunks: list[str] = []
        self.first_h1: Optional[str] = None
        self.headings: list[dict] = []
        self.leaf_nodes: list[dict] = []
        self.raw_imgs: list[dict] = []
        self.svg_count = 0

        self._active_tag: Optional[str] = None
        self._active_attrs: dict = {}
        self._active_text: list[str] = []

    def _flush_active(self):
        if not self._active_tag:
            return
        text = re.sub(r"\s+", " ", "".join(self._active_text)).strip()
        tag = self._active_tag
        attrs = self._active_attrs
        self._active_tag = None
        self._active_attrs = {}
        self._active_text = []

        if not text:
            return
        if tag == "h1" and not self.first_h1:
            self.first_h1 = text
        if tag in ("h1", "h2", "h3"):
            h_id = attrs.get("id") or f"section-{len(self.headings)}"
            self.headings.append({"id": h_id, "level": int(tag[1]), "text": text})
        self.leaf_nodes.append({"tag": tag, "text": text, "html": text})

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]):
        tag = tag.lower()
        attr_dict = {k.lower(): (v or "") for k, v in attrs}
        self.stack.append(tag)

        if tag in IGNORED_CONTAINERS:
            self.ignored_depth += 1
            return
        if self.ignored_depth > 0:
            return

        if tag == "title":
            self.in_title = True
        elif tag == "svg":
            self.svg_count += 1
        elif tag == "img":
            self.raw_imgs.append(attr_dict)
        elif tag in LEAF_TAGS:
            # Nested block inside an outer block -> flush outer first
            if self._active_tag:
                self._flush_active()
            self._active_tag = tag
            self._active_attrs = attr_dict
            self._active_text = []

    def handle_endtag(self, tag: str):
        tag = tag.lower()
        if tag == "title":
            self.in_title = False
        if self.ignored_depth == 0 and tag == self._active_tag:
            self._flush_active()
        if tag in IGNORED_CONTAINERS and self.ignored_depth > 0:
            self.ignored_depth -= 1
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data: str):
        if self.in_title:
            self.title_chunks.append(data)
        if self.ignored_depth == 0 and self._active_tag:
            self._active_text.append(data)


def _parse_with_bs4(html: str) -> tuple[str, list[dict], list[dict], list[dict], int]:
    soup = BeautifulSoup(html, "html.parser")

    article_tag = (
        soup.find("article")
        or soup.find("main")
        or soup.find("div", class_=re.compile(r"content|article|post|body", re.I))
        or soup.body
        or soup
    )

    title_tag = soup.find("h1") or soup.find("title")
    page_title = title_tag.get_text().strip() if title_tag else "Technical Article"

    headings = []
    for idx, h in enumerate(article_tag.find_all(["h1", "h2", "h3"])):
        h_id = h.get("id") or f"section-{idx}"
        h["id"] = h_id
        headings.append(
            {"id": h_id, "level": int(h.name[1]), "text": h.get_text().strip()}
        )

    leaf_nodes = []
    for tag in article_tag.find_all(list(LEAF_TAGS)):
        if not tag.find_all(list(LEAF_TAGS)):
            text = tag.get_text().strip()
            if text:
                leaf_nodes.append(
                    {
                        "tag": tag.name,
                        "text": text,
                        "html": "".join(str(c) for c in tag.contents),
                    }
                )

    raw_imgs = [
        {
            "src": img.get("src", ""),
            "alt": img.get("alt", ""),
            "width": img.get("width"),
            "height": img.get("height"),
        }
        for img in article_tag.find_all("img")
    ]
    svg_count = len(article_tag.find_all("svg"))
    return page_title, headings, leaf_nodes, raw_imgs, svg_count


def _parse_with_stdlib(html: str) -> tuple[str, list[dict], list[dict], list[dict], int]:
    parser = _StdlibArticleParser()
    parser.feed(html)
    parser._flush_active()
    page_title = (
        parser.first_h1
        or "".join(parser.title_chunks).strip()
        or "Technical Article"
    )
    return (
        page_title,
        parser.headings,
        parser.leaf_nodes,
        parser.raw_imgs,
        parser.svg_count,
    )


def extract_article(
    source: str,
    output_json: str,
    force: bool = False,
    embed_images: bool = True,
    use_ledger: bool = True,
    ledger_path: Optional[str] = None,
) -> dict:
    # Step 0: Check ledger for duplicate translations
    if use_ledger and source.startswith(("http://", "https://")):
        check_res = check_article(source, force=force, ledger_path=ledger_path)
        if check_res.get("translated") and check_res.get("file_exists"):
            rec = check_res["record"]
            print("\n" + "=" * 80)
            print("⚡ [SỔ CÁI BẢN DỊCH] BÀI VIẾT NÀY ĐÃ ĐƯỢC DỊCH TRƯỚC ĐÓ!")
            print("=" * 80)
            print(f"Tiêu đề:   {rec.get('vi_title') or rec.get('title')}")
            print(f"Ngày dịch: {rec.get('translated_at', '')[:19].replace('T', ' ')}")
            print(f"File HTML: {rec.get('output_file')}")
            print(f"Lệnh xem:  open '{rec.get('output_file')}'")
            print("=" * 80)
            print("💡 Không cần dịch lại để tiết kiệm token và thời gian.")
            print("Nếu bạn vẫn muốn dịch lại bài viết này, hãy thêm cờ: --force\n")
            sys.exit(0)

    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    else:
        with open(source, "r", encoding="utf-8") as f:
            html = f.read()

    if HAS_BS4:
        page_title, headings, leaf_nodes, raw_imgs, svg_count = _parse_with_bs4(html)
    else:
        page_title, headings, leaf_nodes, raw_imgs, svg_count = _parse_with_stdlib(html)

    media_assets = []
    for idx, img in enumerate(raw_imgs, 1):
        raw_src = img.get("src", "")
        if not raw_src:
            continue

        abs_src = urljoin(source, raw_src) if source.startswith("http") else raw_src
        asset_info = {
            "type": "img",
            "src": abs_src,
            "alt": img.get("alt", ""),
            "width": img.get("width") or None,
            "height": img.get("height") or None,
        }

        if embed_images and abs_src.startswith(("http://", "https://")):
            print(
                f"  [Asset {idx}] Pre-encoding to Base64: {abs_src.split('/')[-1][:24]}..."
            )
            data_uri = download_as_data_uri(abs_src)
            if data_uri:
                asset_info["data_uri"] = data_uri

        media_assets.append(asset_info)

    total_words = count_words(" ".join(node["text"] for node in leaf_nodes))

    data = {
        "source_url": source if source.startswith("http") else "",
        "title": page_title,
        "word_count": total_words,
        "parser": "beautifulsoup4" if HAS_BS4 else "stdlib-html.parser",
        "headings": headings,
        "leaf_nodes": leaf_nodes,
        "total_nodes": len(leaf_nodes),
        "media_count": len(media_assets),
        "svg_count": svg_count,
        "media_assets": media_assets,
    }

    out_dir = os.path.dirname(os.path.abspath(output_json))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(
        f"✓ Extracted {len(leaf_nodes)} text nodes (~{total_words:,} words), "
        f"{len(headings)} TOC items, and {len(media_assets)} image(s) to: {output_json}"
    )
    return data


def main():
    parser = argparse.ArgumentParser(
        description="Extract article text and assets for translation with deduplication and auto-embedding"
    )
    parser.add_argument("source", help="URL or path to HTML file")
    parser.add_argument(
        "-o", "--output", default="article_extracted.json", help="Output JSON path"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force extraction even if already translated in ledger",
    )
    parser.add_argument(
        "--no-embed",
        action="store_true",
        help="Do not pre-encode images to Base64",
    )
    parser.add_argument(
        "--no-ledger",
        action="store_true",
        help="Skip deduplication ledger check",
    )
    parser.add_argument(
        "--ledger",
        default=None,
        help="Optional custom path to translations-ledger.json",
    )
    args = parser.parse_args()

    extract_article(
        args.source,
        args.output,
        force=args.force,
        embed_images=not args.no_embed,
        use_ledger=not args.no_ledger,
        ledger_path=args.ledger,
    )


if __name__ == "__main__":
    main()
