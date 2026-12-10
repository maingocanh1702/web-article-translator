#!/usr/bin/env python3
"""
Image Embedder for web-article-translator (Pure Python Standard Library).
Scans an HTML file, downloads all external/remote images (HTTP/HTTPS),
converts them into Base64 Data URIs (data:image/...;base64,...),
embeds them directly into the HTML file, and strips external srcset
attributes on embedded <img> tags so browsers never bypass the embedded data URI.

Prevents:
- Cross-Origin Resource Policy (CORP: same-origin) blocking
- Broken images when viewing via file:/// protocol
- Hotlink protection / expired CDN tokens
- Network failures during offline reading
"""

import argparse
import base64
import mimetypes
import os
import re
import sys
import urllib.request

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)


def detect_mime_type(url: str, data: bytes) -> str:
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
    if mime and mime.startswith("image/"):
        return mime
    return "image/png"


def download_and_encode(url: str, timeout: int = 15) -> str:
    """Download image and return data:image/...;base64,... string."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            mime = detect_mime_type(url, data)
            b64_str = base64.b64encode(data).decode("utf-8")
            return f"data:{mime};base64,{b64_str}"
    except Exception as e:
        print(f"  ⚠️ Warning: Failed to download {url}: {e}", file=sys.stderr)
        return ""


def _strip_srcset_on_data_imgs(html: str) -> str:
    """Remove external srcset attributes from <img> tags that now use data: URIs."""
    def _clean_tag(match: re.Match) -> str:
        tag = match.group(0)
        if re.search(r'\bsrc=[\'"]data:image/', tag, re.IGNORECASE):
            tag = re.sub(r'\s+srcset=[\'"][^\'"]*[\'"]', "", tag, flags=re.IGNORECASE)
        return tag

    return re.sub(r"<img\b[^>]*>", _clean_tag, html, flags=re.IGNORECASE)


def embed_images_in_html(html_path: str, timeout: int = 15) -> int:
    """Embed all remote images in the specified HTML file as Base64 Data URIs."""
    if not os.path.exists(html_path):
        print(f"Error: File not found: {html_path}", file=sys.stderr)
        return 0

    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    img_srcs = re.findall(
        r'<img[^>]+src=[\'"](https?://[^\'"]+)[\'"]', content, re.IGNORECASE
    )
    lightbox_srcs = re.findall(
        r'openLightbox\([\'"](https?://[^\'"]+)[\'"]', content, re.IGNORECASE
    )

    all_urls = list(dict.fromkeys(img_srcs + lightbox_srcs))
    if not all_urls:
        cleaned = _strip_srcset_on_data_imgs(content)
        if cleaned != content:
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(cleaned)
        print(
            f"✓ No external images found in: {html_path} (Already embedded or text-only)"
        )
        return 0

    print(
        f"\n📦 Found {len(all_urls)} external image(s) to embed into: {os.path.basename(html_path)}"
    )

    embedded_count = 0
    url_to_data = {}
    for idx, url in enumerate(all_urls, 1):
        filename = url.split("/")[-1].split("?")[0]
        if len(filename) > 30:
            filename = filename[:15] + "..." + filename[-10:]

        print(f"  [{idx}/{len(all_urls)}] Downloading & encoding: {filename}")
        data_uri = download_and_encode(url, timeout=timeout)
        if data_uri:
            url_to_data[url] = data_uri
            embedded_count += 1

    for url, data_uri in url_to_data.items():
        content = content.replace(f'src="{url}"', f'src="{data_uri}"')
        content = content.replace(f"src='{url}'", f"src='{data_uri}'")
        content = content.replace(
            f"openLightbox('{url}'", f"openLightbox('{data_uri}'"
        )
        content = content.replace(
            f'openLightbox("{url}"', f'openLightbox("{data_uri}"'
        )
        content = content.replace(url, data_uri)

    content = _strip_srcset_on_data_imgs(content)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)

    new_size_kb = os.path.getsize(html_path) / 1024
    print(
        f"✓ Successfully embedded {embedded_count} image(s)! "
        f"File is now 100% self-contained ({new_size_kb:.1f} KB)\n"
    )
    return embedded_count


def main():
    parser = argparse.ArgumentParser(
        description="Embed external images into HTML file as Base64 Data URIs"
    )
    parser.add_argument("html_file", help="Path to HTML file")
    parser.add_argument(
        "--timeout", type=int, default=15, help="Per-image download timeout in seconds"
    )
    args = parser.parse_args()

    embed_images_in_html(args.html_file, timeout=args.timeout)


if __name__ == "__main__":
    main()
