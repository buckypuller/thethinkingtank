#!/usr/bin/env python3
"""Build the private, local Markdown reader. Never write to the public website."""

import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote

from publishing.render import HERE, LAYOUT, page_path, render

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / ".preview"
MARKER = ".generated-by-build-py"


def documents():
    """Include new working files as well as committed documents."""
    if (ROOT / ".git").exists():
        files = subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
        )
        sources = (Path(os.fsdecode(name)) for name in files.split(b"\0") if name)
    else:
        sources = (p.relative_to(ROOT) for p in ROOT.rglob("*.md"))
    return {
        p for p in sources
        if p.suffix.lower() == ".md" and p.parts[0] != "web"
        and all(not part.startswith(".") and part != "node_modules" for part in p.parts)
        and (ROOT / p).is_file() and (ROOT / p).resolve() == ROOT / p
    }


def catalog(titles):
    groups = defaultdict(list)
    for path, title in sorted(titles.items()):
        if len(path.parts) > 2 and path.parts[0] == "projects":
            group = Path(*path.parts[:2])
        elif path.parts[0] in ("prompts", "templates"):
            group = Path(path.parts[0])
        else:
            group = Path(".")
        name = path.relative_to(group)
        groups[group].append(
            f'<a href="{quote(page_path(path).as_posix())}">'
            f'<code>{escape(str(name))}</code><span>{escape(title)}</span></a>'
        )
    sections = ['<div class="intro"><h1>Research library</h1>'
                '<p>Local Markdown preview. These working files stay out of the public site.</p></div>']
    for group, rows in sorted(groups.items(), key=lambda item: (item[0] == Path("."), item[0])):
        heading = f"{group}/" if group != Path(".") else "Repository"
        sections.append(
            f'<section class="collection"><h2>{escape(heading)}</h2>'
            f'<nav class="directory" aria-label="{escape(heading)}">' + "\n".join(rows) + "</nav></section>"
        )
    return LAYOUT.substitute(root="..", title="Research library", main="\n".join(sections),
                             path='<a href="../index.html">Index</a> / Local preview')


def build():
    if not shutil.which("pandoc"):
        raise ValueError("Install Pandoc 3 (on a Mac, brew install pandoc) for Markdown previews.")
    if OUTPUT.is_symlink() or (OUTPUT.exists() and not (OUTPUT / MARKER).is_file()):
        raise ValueError(f"Refusing to replace an unrecognized directory at {OUTPUT}.")

    paths = documents()
    # Stage the entire tree so a failed build leaves the previous preview usable.
    with tempfile.TemporaryDirectory(prefix=".preview-build-", dir=ROOT) as tmp:
        site = Path(tmp) / "site"
        shutil.copytree(ROOT / "web", site, ignore=lambda folder, names: [
            n for n in names if n.startswith(".") or (Path(folder) / n).is_symlink()
        ])
        reader = site / "reader"
        reader.mkdir()
        for filename in ("reader.css", "reader.js"):
            shutil.copyfile(HERE / filename, reader / filename)
        titles = {}
        for path in sorted(paths):
            try:
                titles[path] = render(ROOT, reader, path, paths)
            except (ValueError, OSError) as exc:
                raise ValueError(f"{path}: {exc}") from exc
        (reader / "index.html").write_text(catalog(titles), encoding="utf-8")

        # Add one local route to the copy. Netlify continues to serve web/ directly.
        home = site / "index.html"
        source = home.read_text(encoding="utf-8")
        start = '<nav class="directory" aria-label="Site directory">'
        if source.count(start) != 1:
            raise ValueError("Expected one site directory in web/index.html.")
        row = '<a href="reader/index.html"><code>markdown/</code><span>Local research preview</span></a>'
        home.write_text(source.replace(start, start + "\n      " + row), encoding="utf-8")
        (site / MARKER).touch()
        previous = Path(tmp) / "previous"
        if OUTPUT.exists():
            OUTPUT.rename(previous)
        try:
            site.rename(OUTPUT)
        except OSError:
            if previous.exists():
                previous.rename(OUTPUT)
            raise
    print(f"Rendered {len(paths)} documents in {OUTPUT / 'reader/index.html'}")
    return OUTPUT


if __name__ == "__main__":
    try:
        build()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Preview build failed: {error}")
