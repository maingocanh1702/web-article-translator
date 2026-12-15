#!/usr/bin/env python3
"""
Unit test suite for web-article-translator (v1.5.0).
Run with:
    python3 -m unittest discover -s skills/web-article-translator/scripts -p "test_*.py" -v
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_ROOT = os.path.dirname(SCRIPTS_DIR)


def _load_module(module_name: str, filename: str):
    path = os.path.join(SCRIPTS_DIR, filename)
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ledger_mod = _load_module("ledger", "ledger.py")
extract_mod = _load_module("extract_article", "extract-article.py")
embed_mod = _load_module("embed_images", "embed-images.py")
verify_mod = _load_module("verify_completeness", "verify-completeness.py")

# Minimal 1x1 transparent PNG
TINY_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.ledger_file = os.path.join(self.tmpdir.name, "ledger.json")

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_normalize_url_strips_utm_fragments_www_trailing_slash(self):
        raw = "http://www.Claude.dev/blog/building-agents/?utm_source=twitter&fbclid=123#sec-2"
        self.assertEqual(
            ledger_mod.normalize_url(raw),
            "https://claude.dev/blog/building-agents",
        )

    def test_normalize_url_preserves_meaningful_query_sorted(self):
        raw = "https://example.com/docs?b=2&utm_medium=email&a=1"
        self.assertEqual(
            ledger_mod.normalize_url(raw),
            "https://example.com/docs?a=1&b=2",
        )

    def test_record_and_check_existing_file(self):
        out_html = os.path.join(self.tmpdir.name, "article-vi.html")
        with open(out_html, "w", encoding="utf-8") as f:
            f.write("<html><body>Xin chào</body></html>")

        rec = ledger_mod.record_translation(
            "https://engineering.atspotify.com/post/?utm_source=hn",
            out_html,
            title="Original Post",
            vi_title="Bài viết tiếng Việt",
            word_count=1500,
            ledger_path=self.ledger_file,
        )
        self.assertEqual(rec["word_count"], 1500)

        res = ledger_mod.check_article(
            "https://engineering.atspotify.com/post",
            ledger_path=self.ledger_file,
        )
        self.assertTrue(res["translated"])
        self.assertTrue(res["file_exists"])
        self.assertEqual(res["record"]["vi_title"], "Bài viết tiếng Việt")

    def test_check_missing_output_file_reports_not_file_exists(self):
        missing_html = os.path.join(self.tmpdir.name, "deleted.html")
        ledger_mod.record_translation(
            "https://example.com/post-1",
            missing_html,
            ledger_path=self.ledger_file,
        )
        res = ledger_mod.check_article(
            "https://example.com/post-1",
            ledger_path=self.ledger_file,
        )
        self.assertTrue(res["translated"])
        self.assertFalse(res["file_exists"])

    def test_check_force_bypasses_existing_record(self):
        out_html = os.path.join(self.tmpdir.name, "ok.html")
        with open(out_html, "w", encoding="utf-8") as f:
            f.write("ok")
        ledger_mod.record_translation(
            "https://example.com/p", out_html, ledger_path=self.ledger_file
        )
        res = ledger_mod.check_article(
            "https://example.com/p", force=True, ledger_path=self.ledger_file
        )
        self.assertFalse(res["translated"])
        self.assertTrue(res.get("forced"))

    def test_remove_entry_via_cli(self):
        out_html = os.path.join(self.tmpdir.name, "ok.html")
        with open(out_html, "w", encoding="utf-8") as f:
            f.write("ok")
        ledger_mod.record_translation(
            "https://example.com/to-remove", out_html, ledger_path=self.ledger_file
        )
        proc = subprocess.run(
            [
                sys.executable,
                os.path.join(SCRIPTS_DIR, "ledger.py"),
                "--ledger",
                self.ledger_file,
                "remove",
                "https://example.com/to-remove/",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Đã xóa", proc.stdout)
        res = ledger_mod.check_article(
            "https://example.com/to-remove", ledger_path=self.ledger_file
        )
        self.assertFalse(res["translated"])

    def test_env_var_ledger_resolution(self):
        env_ledger = os.path.join(self.tmpdir.name, "env-ledger.json")
        with mock.patch.dict(
            os.environ, {"WEB_ARTICLE_TRANSLATOR_LEDGER": env_ledger}
        ):
            self.assertEqual(ledger_mod.resolve_ledger_path(), env_ledger)

    def test_readonly_fallback_saves_to_temp_ledger(self):
        fallback_path = os.path.join(self.tmpdir.name, "fallback", "ledger.json")
        with mock.patch.object(
            ledger_mod, "DEFAULT_LEDGER_PATH", "/nonexistent-ro-root/data/ledger.json"
        ), mock.patch.object(ledger_mod, "FALLBACK_LEDGER_PATH", fallback_path):
            written = ledger_mod.save_ledger({"version": 1, "articles": {}})
            self.assertEqual(written, fallback_path)
            self.assertTrue(os.path.exists(fallback_path))


class ExtractArticleTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_extract_from_local_html_stdlib_parser(self):
        sample_html = """<!DOCTYPE html>
        <html><head><title>Fallback Title</title><script>var ignored = 1;</script></head>
        <body>
          <article>
            <h1>Zero Trust for AI Agents</h1>
            <p>Autonomous agents require strict least-privilege boundaries in production.</p>
            <h2 id="arch">System Architecture</h2>
            <p>Every tool call passes through a deterministic policy gateway.</p>
            <h3>Failure Modes</h3>
            <ul><li>Prompt injection escalation</li><li>Excessive token burn</li></ul>
            <img src="diagrams/arch.png" alt="Architecture diagram" width="1200" height="600"/>
            <svg width="20" height="20"><circle cx="10" cy="10" r="5"/></svg>
          </article>
        </body></html>"""

        title, headings, nodes, imgs, svg_count = extract_mod._parse_with_stdlib(
            sample_html
        )
        self.assertEqual(title, "Zero Trust for AI Agents")
        self.assertEqual(len(headings), 3)
        self.assertEqual(headings[1]["id"], "arch")
        self.assertEqual(headings[2]["level"], 3)
        self.assertGreaterEqual(len(nodes), 6)
        self.assertEqual(len(imgs), 1)
        self.assertEqual(imgs[0]["src"], "diagrams/arch.png")
        self.assertEqual(svg_count, 1)

    def test_extract_word_count_headings_and_svg_count(self):
        html_path = os.path.join(self.tmpdir.name, "input.html")
        out_json = os.path.join(self.tmpdir.name, "out.json")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(
                "<article><h1>Agent Loop</h1><h2>Overview</h2>"
                "<p>One two three four five six seven eight nine ten.</p></article>"
            )
        data = extract_mod.extract_article(
            html_path, out_json, embed_images=False, use_ledger=False
        )
        self.assertEqual(data["title"], "Agent Loop")
        self.assertEqual(data["word_count"], 13)
        self.assertTrue(os.path.exists(out_json))

    def test_detect_mime_magic_bytes(self):
        self.assertEqual(extract_mod.detect_mime("x", TINY_PNG), "image/png")
        self.assertEqual(
            extract_mod.detect_mime("x", b"\xff\xd8\xff\xe0jpeg"), "image/jpeg"
        )
        self.assertEqual(
            extract_mod.detect_mime("x", b"GIF89a..."), "image/gif"
        )
        self.assertEqual(
            extract_mod.detect_mime("x", b"RIFF1234WEBP..."), "image/webp"
        )
        self.assertEqual(
            extract_mod.detect_mime("x", b"<svg xmlns='...'>"), "image/svg+xml"
        )

    def test_dedup_early_exit_when_url_in_ledger(self):
        ledger_path = os.path.join(self.tmpdir.name, "ledger.json")
        existing_html = os.path.join(self.tmpdir.name, "done-vi.html")
        with open(existing_html, "w", encoding="utf-8") as f:
            f.write("<html>done</html>")
        ledger_mod.record_translation(
            "https://claude.dev/blog/test-post",
            existing_html,
            vi_title="Đã dịch",
            ledger_path=ledger_path,
        )
        with self.assertRaises(SystemExit) as ctx:
            extract_mod.extract_article(
                "https://claude.dev/blog/test-post/?utm_source=x",
                os.path.join(self.tmpdir.name, "out.json"),
                force=False,
                use_ledger=True,
                ledger_path=ledger_path,
            )
        self.assertEqual(ctx.exception.code, 0)


class EmbedImagesTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_download_and_encode_png_bytes(self):
        fake_resp = mock.MagicMock()
        fake_resp.read.return_value = TINY_PNG
        fake_resp.__enter__.return_value = fake_resp
        fake_resp.__exit__.return_value = False

        with mock.patch.object(
            embed_mod.urllib.request, "urlopen", return_value=fake_resp
        ):
            uri = embed_mod.download_and_encode("https://cdn.example.com/diagram.png")
        self.assertTrue(uri.startswith("data:image/png;base64,"))

    def test_embed_replaces_src_lightbox_and_strips_srcset(self):
        img_url = "https://cdn.example.com/assets/diagram.png"
        fake_data_uri = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg=="

        html_path = os.path.join(self.tmpdir.name, "doc.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(
                f'<div onclick="openLightbox(\'{img_url}\', \'Cap\')">'
                f'<img src="{img_url}" srcset="{img_url} 1x, {img_url} 2x" alt="d"/>'
                f"</div>"
            )

        with mock.patch.object(
            embed_mod, "download_and_encode", return_value=fake_data_uri
        ):
            count = embed_mod.embed_images_in_html(html_path)

        self.assertEqual(count, 1)
        with open(html_path, "r", encoding="utf-8") as f:
            updated = f.read()
        self.assertIn(fake_data_uri, updated)
        self.assertNotIn("https://cdn.example.com", updated)
        self.assertNotIn("srcset=", updated)

    def test_embed_noop_when_already_data_uri(self):
        html_path = os.path.join(self.tmpdir.name, "clean.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write('<img src="data:image/png;base64,AAAA" srcset="https://cdn.x/a.png 2x"/>')
        count = embed_mod.embed_images_in_html(html_path)
        self.assertEqual(count, 0)
        with open(html_path, "r", encoding="utf-8") as f:
            cleaned = f.read()
        self.assertNotIn("srcset=", cleaned)


class VerifyCompletenessTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmpdir.cleanup()

    def _write_html(self, body: str) -> str:
        p = os.path.join(self.tmpdir.name, "article-vi.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"<!DOCTYPE html><html><body><main class='main-canvas'>{body}</main></body></html>")
        return p

    def test_verify_passes_valid_unabridged_html(self):
        words = " ".join(["Kiến trúc hệ thống tác tử tự hành an toàn"] * 25)
        html_path = self._write_html(
            f"<h2>Chương 1</h2><h3>Mục 1.1</h3><p>{words}</p>"
            "<div class='challenge-card'>Lỗi</div><div class='solution-box'>Giải pháp</div>"
        )
        self.assertTrue(verify_mod.verify_file(html_path, original_words=200))

    def test_verify_fails_low_word_ratio(self):
        html_path = self._write_html("<h2>Chương 1</h2><p>Quá ngắn gọn.</p>")
        self.assertFalse(verify_mod.verify_file(html_path, original_words=500))

    def test_verify_fails_truncation_marker(self):
        words = " ".join(["Nội dung chi tiết"] * 50)
        html_path = self._write_html(f"<h2>Chương 1</h2><p>{words} ... còn tiếp</p>")
        self.assertFalse(verify_mod.verify_file(html_path, original_words=50))

    def test_verify_fails_unreplaced_template_placeholder(self):
        words = " ".join(["Nội dung đầy đủ"] * 40)
        html_path = self._write_html(f"<h2>Chương 1</h2><p>{words} {{{{MAIN_ARTICLE_BODY}}}}</p>")
        self.assertFalse(verify_mod.verify_file(html_path, original_words=40))

    def test_verify_json_output_counts_headings_and_cards(self):
        words = " ".join(["Phân tích kỹ thuật chuyên sâu"] * 30)
        html_path = self._write_html(
            f"<h2>H2 A</h2><h3>H3 A1</h3><h2>H2 B</h2><p>{words}</p>"
            "<div class='exercise-box'>Ex</div><div class='callout'>Note</div>"
            "<div class='vector-diagram'>Vec</div>"
        )
        proc = subprocess.run(
            [
                sys.executable,
                os.path.join(SCRIPTS_DIR, "verify-completeness.py"),
                html_path,
                "--original-words",
                "120",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        report = json.loads(proc.stdout)
        self.assertTrue(report["passed"])
        self.assertEqual(report["h2_count"], 2)
        self.assertEqual(report["h3_count"], 1)
        self.assertEqual(report["box_count"], 3)

    def test_verify_require_source_url_enforced(self):
        words = " ".join(["Kiến trúc hệ thống tác tử bền bỉ"] * 25)
        no_url_html = self._write_html(f"<h2>Chương 1</h2><p>{words}</p>")
        self.assertFalse(
            verify_mod.verify_file(no_url_html, original_words=100, require_source_url=True)
        )

        with_url_html = self._write_html(
            '<div id="source-url-bar" class="source-url-bar" '
            'data-original-url="https://www.langchain.com/blog/building-persistent-agents"></div>'
            f"<h2>Chương 1</h2><p>{words}</p>"
        )
        self.assertTrue(
            verify_mod.verify_file(with_url_html, original_words=100, require_source_url=True)
        )


class SkillPackageInvariantsTests(unittest.TestCase):
    def test_skill_frontmatter_claude_compatible(self):
        skill_md_path = os.path.join(SKILL_ROOT, "SKILL.md")
        with open(skill_md_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertTrue(content.startswith("---\n"))
        end_idx = content.find("\n---\n", 4)
        self.assertGreater(end_idx, 0)
        frontmatter = content[4:end_idx]

        # Must have name, description, metadata:, indented version & keywords
        self.assertRegex(frontmatter, r"(?m)^name:\s*web-article-translator\s*$")
        self.assertRegex(frontmatter, r"(?m)^description:\s*>-")
        self.assertRegex(frontmatter, r"(?m)^metadata:\s*$")
        self.assertRegex(frontmatter, r'(?m)^\s+version:\s*"1\.5\.0"\s*$')
        self.assertRegex(frontmatter, r"(?m)^\s+keywords:\s*\[")

        # Must NOT have top-level version or keywords (rejected by Claude skill validator)
        self.assertNotRegex(frontmatter, r"(?m)^version:")
        self.assertNotRegex(frontmatter, r"(?m)^keywords:")

        # Must not contain machine-specific /Users/ paths
        self.assertNotIn("/Users/", content)

    def test_reader_template_required_ids_and_css_tokens(self):
        tpl_path = os.path.join(SKILL_ROOT, "templates", "reader-template.html")
        with open(tpl_path, "r", encoding="utf-8") as f:
            tpl = f.read()

        for required_id in (
            'id="sidebar"',
            'id="sidebar-backdrop"',
            'id="menu-toggle"',
            'id="tree"',
            'id="prog"',
            'id="lightbox-modal"',
            'id="source-url-bar"',
            'id="articleHero"',
        ):
            self.assertIn(required_id, tpl)
        self.assertIn('data-original-url="{{ORIGINAL_URL}}"', tpl)
        self.assertIn('data-pg="article"', tpl)
        self.assertIn('function toggleTheme()', tpl)

        # Extract <style> block and ensure no hardcoded hex/rgba outside :root
        style_match = re.search(r"<style>(.*?)</style>", tpl, re.S)
        self.assertIsNotNone(style_match)
        style_css = style_match.group(1)
        without_root = re.sub(r":root\s*\{[^}]*\}", "", style_css, count=1)

        hex_outside_root = re.findall(r"#[0-9a-fA-F]{3,8}\b", without_root)
        rgba_outside_root = re.findall(r"\brgba?\s*\(", without_root)
        self.assertEqual(
            hex_outside_root,
            [],
            f"Hardcoded hex colors found outside :root: {hex_outside_root}",
        )
        self.assertEqual(
            rgba_outside_root,
            [],
            f"Hardcoded rgb/rgba colors found outside :root: {rgba_outside_root}",
        )


if __name__ == "__main__":
    unittest.main()
