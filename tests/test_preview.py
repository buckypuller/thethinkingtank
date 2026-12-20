"""Exercise the preview builder on a private copy of the real CA study."""

import base64
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
STUDY = Path("projects/ca-vapor-intrusion")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.tags = []
        self.text = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)

    def values(self, name):
        return [attrs[name] for _, attrs in self.tags if name in attrs]

    def local_targets(self, name):
        for url in self.values(name):
            parts = urlsplit(url)
            if not parts.scheme and not parts.netloc and parts.path:
                yield (self.path.parent / unquote(parts.path)).resolve()


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


class PreviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve() / "repo"
        cls.root.mkdir()
        for folder in ("publishing", "web", STUDY, "prompts", "templates"):
            shutil.copytree(ROOT / folder, cls.root / folder, symlinks=True)
        for name in ("build.py", "README.md"):
            shutil.copyfile(ROOT / name, cls.root / name)
        cls.reader = cls.root / ".preview/reader"
        cls.study = cls.reader / STUDY
        cls.public = snapshot(cls.root / "web")
        cls.build()

    @classmethod
    def build(cls, expect_success=True):
        result = subprocess.run(
            [sys.executable, "build.py"], cwd=cls.root, capture_output=True, text=True
        )
        if (result.returncode == 0) != expect_success:
            raise AssertionError(f"build.py exited {result.returncode}\n{result.stderr}{result.stdout}")

    def test_local_navigation_and_prompt_fidelity(self):
        reader, study = self.reader, self.study
        self.assertIn(reader / "index.html", Page(reader.parent / "index.html").local_targets("href"))
        self.assertIn(study / "README.html", Page(reader / "index.html").local_targets("href"))
        overview = Page(study / "README.html")
        self.assertIn(reader / "templates/run.html", overview.local_targets("href"))
        self.assertIn(study / "brief.html", overview.local_targets("href"))
        for source in (self.root / STUDY / "prompts").glob("*.md"):
            rendered = study / "prompts" / f"{source.stem}.html"
            self.assertIn(rendered, overview.local_targets("href"))
            page = Page(rendered)
            self.assertEqual(sum(tag == "h1" for tag, _ in page.tags), 1)
            self.assertEqual(rendered.with_suffix(".md").read_bytes(), source.read_bytes())
            payload = re.search(r'<template id="original-markdown">(.*?)</template>',
                                rendered.read_text(encoding="utf-8"))
            self.assertIsNotNone(payload)
            self.assertEqual(base64.b64decode(payload[1], validate=True), source.read_bytes())

    def test_scientific_formatting(self):
        study = self.study
        demo = Page(study / "examples/formatting.html")
        text = "".join(demo.text)
        self.assertIn("Which building gets the most weight?", text)
        self.assertIn("draft", text.lower())
        self.assertIn("0.1", text)
        for expected in ("math", "table", "caption", "figure", "figcaption", "pre"):
            self.assertIn(expected, [tag for tag, _ in demo.tags])
        for fragment in ("F-001", "ref-ca2023", "fn1"):
            self.assertIn(fragment, demo.values("id"))
            self.assertIn("#" + fragment, demo.values("href"))
        self.assertIn(study / "brief.html", demo.local_targets("href"))
        figures = [p for p in demo.local_targets("src") if p.name == "weighting.svg"]
        self.assertTrue(figures and figures[0].is_file() and figures[0].is_relative_to(self.reader))

    def test_finding_links(self):
        note = self.root / STUDY / "note.md"
        note.write_text(
            "# Review\n\n[Example](examples/formatting.md#F-001)\n\n"
            "## Finding 12. Units\n\n[See above](#finding-12-units)\n",
            encoding="utf-8",
        )
        self.addCleanup(note.unlink)
        self.build()
        page = Page(self.study / "note.html")
        self.assertIn("examples/formatting.html#F-001", page.values("href"))
        self.assertIn("Link to Finding 12. Units", page.values("aria-label"))
        for key in ("F-012", "finding-12-units"):
            self.assertIn(key, page.values("id"))
            self.assertIn("#" + key, page.values("href"))

    def test_unsafe_inputs_and_rebuild(self):
        outside = self.root.parent / "forbidden.svg"
        outside.write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>private</title></svg>')
        draft = self.root / STUDY / "draft.md"
        (draft.parent / "shortcut.svg").symlink_to(outside)
        draft.write_text(
            '# Test\n\n<script>alert(1)</script>\n\n[bad](javascript:alert)\n\n'
            '![outside](../../../forbidden.svg) [outside](../../../forbidden.svg)\n\n'
            '![linked](shortcut.svg) [linked](shortcut.svg) [missing](missing.md)\n'
        )
        self.build()
        generated = self.study / "draft.html"
        self.assertNotIn("<script>alert(1)", generated.read_text())
        safety = Page(generated)
        targets = safety.values("href") + safety.values("src")
        for unsafe in ("javascript:", "shortcut.svg", "forbidden.svg", "missing.md"):
            self.assertFalse(any(unsafe in url for url in targets), targets)
        self.assertNotIn(outside.read_bytes(), snapshot(self.reader).values())

        draft.unlink()
        self.build()
        self.assertFalse(generated.exists())
        self.assertFalse(generated.with_suffix(".md").exists())
        self.assertEqual(snapshot(self.root / "web"), self.public)

        outside_bib = self.root.parent / "private.bib"
        outside_bib.write_text('@book{private,title={Private},year={2026}}')
        draft.write_text('---\nbibliography: ../../../private.bib\n---\n\n[@private]\n')
        before = snapshot(self.reader)
        self.build(expect_success=False)
        draft.unlink()
        self.assertEqual(snapshot(self.reader), before)
        self.assertEqual(snapshot(self.root / "web"), self.public)


if __name__ == "__main__":
    unittest.main()
