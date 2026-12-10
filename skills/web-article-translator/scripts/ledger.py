#!/usr/bin/env python3
"""
Translations Ledger & Deduplication Manager for web-article-translator.
Keeps track of all translated technical articles to prevent duplicate translations,
save tokens, and instantly retrieve existing deliverables.

Ledger resolution priority:
1. Explicit ledger_path argument / --ledger CLI flag
2. WEB_ARTICLE_TRANSLATOR_LEDGER environment variable
3. <SKILL_DIR>/data/translations-ledger.json (adjacent to scripts/)
4. Automatic fallback to <TMPDIR>/web-article-translator/translations-ledger.json
   when <SKILL_DIR> is mounted read-only (e.g. Claude.ai / Cowork sandboxes)
"""

import argparse
import datetime
import json
import os
import sys
import tempfile
from typing import Optional
from urllib.parse import urlparse, parse_qs, urlunparse

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LEDGER_PATH = os.path.join(SKILL_DIR, "data", "translations-ledger.json")
FALLBACK_LEDGER_PATH = os.path.join(
    tempfile.gettempdir(), "web-article-translator", "translations-ledger.json"
)


def resolve_ledger_path(explicit_path: Optional[str] = None) -> str:
    """Resolve the active ledger path across Antigravity, Claude, Codex, and sandboxes."""
    if explicit_path:
        return os.path.abspath(os.path.expanduser(explicit_path))
    env_path = os.environ.get("WEB_ARTICLE_TRANSLATOR_LEDGER", "").strip()
    if env_path:
        return os.path.abspath(os.path.expanduser(env_path))
    if os.path.exists(DEFAULT_LEDGER_PATH):
        return DEFAULT_LEDGER_PATH
    if os.path.exists(FALLBACK_LEDGER_PATH) and not os.access(SKILL_DIR, os.W_OK):
        return FALLBACK_LEDGER_PATH
    return DEFAULT_LEDGER_PATH


def normalize_url(url: str) -> str:
    """Normalize URL by stripping fragments, tracking queries, and trailing slashes."""
    if not url:
        return ""
    url = url.strip()
    parsed = urlparse(url)

    scheme = "https" if parsed.scheme in ["http", "https"] else parsed.scheme
    netloc = parsed.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]

    path = parsed.path.rstrip("/")
    if not path:
        path = "/"

    ignore_params = {
        "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
        "fbclid", "gclid", "ref", "source", "dl"
    }
    query_params = parse_qs(parsed.query)
    filtered_params = {
        k: v for k, v in query_params.items() if k.lower() not in ignore_params
    }

    query_str = "&".join(f"{k}={v[0]}" for k, v in sorted(filtered_params.items()))
    normalized = urlunparse((scheme, netloc, path, "", query_str, ""))
    return normalized.rstrip("/")


def load_ledger(ledger_path: Optional[str] = None) -> dict:
    path = resolve_ledger_path(ledger_path)
    if not os.path.exists(path):
        return {"version": 1, "articles": {}}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Warning: Failed to load ledger ({path}): {e}", file=sys.stderr)
        return {"version": 1, "articles": {}}


def save_ledger(data: dict, ledger_path: Optional[str] = None) -> str:
    """Save ledger JSON and return the actual path written (with read-only fallback)."""
    target = resolve_ledger_path(ledger_path)
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return target
    except OSError:
        if ledger_path:
            raise
        os.makedirs(os.path.dirname(FALLBACK_LEDGER_PATH), exist_ok=True)
        with open(FALLBACK_LEDGER_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return FALLBACK_LEDGER_PATH


def check_article(
    url: str, force: bool = False, ledger_path: Optional[str] = None
) -> dict:
    """
    Check if URL has already been translated.
    Returns:
        dict: {"translated": bool, "record": dict, "file_exists": bool}
    """
    if force:
        return {"translated": False, "forced": True}

    norm_url = normalize_url(url)
    ledger = load_ledger(ledger_path)
    articles = ledger.get("articles", {})

    if norm_url in articles:
        record = articles[norm_url]
        output_file = record.get("output_file", "")
        file_exists = os.path.exists(output_file) if output_file else False
        return {
            "translated": True,
            "record": record,
            "file_exists": file_exists,
            "normalized_url": norm_url,
        }

    for key_url, rec in articles.items():
        if key_url == url or key_url.rstrip("/") == url.rstrip("/"):
            output_file = rec.get("output_file", "")
            return {
                "translated": True,
                "record": rec,
                "file_exists": os.path.exists(output_file) if output_file else False,
                "normalized_url": key_url,
            }

    return {"translated": False, "normalized_url": norm_url}


def record_translation(
    url: str,
    output_file: str,
    title: str = "",
    vi_title: str = "",
    word_count: int = 0,
    ledger_path: Optional[str] = None,
) -> dict:
    norm_url = normalize_url(url)
    ledger = load_ledger(ledger_path)
    if "articles" not in ledger:
        ledger["articles"] = {}

    abs_output = os.path.abspath(output_file)
    record = {
        "original_url": url,
        "normalized_url": norm_url,
        "title": title or "Untitled Article",
        "vi_title": vi_title or title or "Bản dịch tài liệu kỹ thuật",
        "output_file": abs_output,
        "translated_at": datetime.datetime.now().astimezone().isoformat(),
        "file_size": os.path.getsize(abs_output) if os.path.exists(abs_output) else 0,
        "word_count": word_count,
    }

    ledger["articles"][norm_url] = record
    written_path = save_ledger(ledger, ledger_path)
    record["_ledger_path"] = written_path
    return record


def list_articles(ledger_path: Optional[str] = None):
    ledger = load_ledger(ledger_path)
    articles = ledger.get("articles", {})
    if not articles:
        print("Sổ cái bản dịch trống. Chưa có bài viết nào được lưu.")
        return

    print(f"\n📚 DANH SÁCH BÀI VIẾT ĐÃ DỊCH TRONG SỔ CÁI ({len(articles)} bài):")
    print("=" * 95)
    for idx, (_norm_url, rec) in enumerate(articles.items(), 1):
        fpath = rec.get("output_file", "")
        exists = "✅" if os.path.exists(fpath) else "❌ (file bị xóa)"
        date = rec.get("translated_at", "")[:10]
        title = rec.get("vi_title") or rec.get("title")
        print(f"#{idx} [{date}] {exists} {title}")
        print(f"   URL Gốc:  {rec.get('original_url')}")
        print(f"   File:     {fpath}")
        print("-" * 95)


def main():
    parser = argparse.ArgumentParser(
        description="Translation Ledger Manager for web-article-translator"
    )
    parser.add_argument(
        "--ledger",
        default=None,
        help="Optional custom path to translations-ledger.json",
    )
    subparsers = parser.add_subparsers(dest="command")

    check_parser = subparsers.add_parser(
        "check", help="Check if an article has already been translated"
    )
    check_parser.add_argument("url", help="Article URL to check")
    check_parser.add_argument(
        "--force", action="store_true", help="Force ignore existing record"
    )
    check_parser.add_argument("--json", action="store_true", help="Output pure JSON")

    rec_parser = subparsers.add_parser(
        "record", help="Record a completed translation in the ledger"
    )
    rec_parser.add_argument("url", help="Original article URL")
    rec_parser.add_argument(
        "--file", required=True, help="Path to generated output HTML file"
    )
    rec_parser.add_argument("--title", default="", help="Original article title")
    rec_parser.add_argument(
        "--vi-title", default="", help="Vietnamese translated title"
    )
    rec_parser.add_argument("--words", type=int, default=0, help="Word count")

    subparsers.add_parser("list", help="List all translated articles in the ledger")

    rem_parser = subparsers.add_parser("remove", help="Remove an article from ledger")
    rem_parser.add_argument("url", help="Article URL to remove")

    args = parser.parse_args()

    if args.command == "check":
        res = check_article(args.url, force=args.force, ledger_path=args.ledger)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            if res.get("translated") and res.get("file_exists"):
                rec = res["record"]
                print("[FOUND] Bài viết này ĐÃ ĐƯỢC DỊCH trước đó!")
                print(f"   Tiêu đề:  {rec.get('vi_title') or rec.get('title')}")
                print(
                    f"   Ngày dịch: {rec.get('translated_at', '')[:19].replace('T', ' ')}"
                )
                print(f"   File HTML: {rec.get('output_file')}")
                print(f"   Lệnh xem: open '{rec.get('output_file')}'")
                sys.exit(0)
            elif res.get("translated") and not res.get("file_exists"):
                print(
                    "[WARN] Bài viết từng được dịch nhưng file HTML trên đĩa đã bị xóa. Cho phép dịch lại."
                )
                sys.exit(1)
            else:
                print("[NEW] Bài viết chưa từng được dịch. Tiến hành dịch mới.")
                sys.exit(1)

    elif args.command == "record":
        rec = record_translation(
            args.url,
            args.file,
            title=args.title,
            vi_title=args.vi_title,
            word_count=args.words,
            ledger_path=args.ledger,
        )
        written_path = rec.pop("_ledger_path", resolve_ledger_path(args.ledger))
        print(f"✓ Đã ghi nhận bài viết vào Sổ cái ({written_path}):")
        print(f"   URL:  {rec['normalized_url']}")
        print(f"   File: {rec['output_file']}")

    elif args.command == "list":
        list_articles(ledger_path=args.ledger)

    elif args.command == "remove":
        norm_url = normalize_url(args.url)
        ledger = load_ledger(ledger_path=args.ledger)
        if norm_url in ledger.get("articles", {}):
            del ledger["articles"][norm_url]
            save_ledger(ledger, ledger_path=args.ledger)
            print(f"✓ Đã xóa bản ghi cho: {norm_url}")
        else:
            print(f"Không tìm thấy bản ghi cho: {norm_url}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
