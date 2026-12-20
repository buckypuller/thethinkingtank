"""Render a research document through Pandoc's structured Markdown representation."""

import base64
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote, urlsplit, unquote, urlunsplit

HERE = Path(__file__).parent
LAYOUT = Template((HERE / "layout.html").read_text(encoding="utf-8"))
DOCUMENT = Template((HERE / "document.html").read_text(encoding="utf-8"))
MARKDOWN = "markdown-raw_html-raw_tex-raw_attribute-smart-pandoc_title_block+gfm_auto_identifiers"
IMAGES = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"}


def pandoc(source, *options):
    result = subprocess.run(
        ["pandoc", "--sandbox", "--wrap=none", *options],
        input=source, capture_output=True, encoding="utf-8",
    )
    if result.returncode:
        raise ValueError(result.stderr.strip())
    if result.stderr:
        print(result.stderr.strip(), file=sys.stderr)
    return result.stdout


def nodes(tree):
    """Iterate through blocks, inlines, captions, table cells and notes."""
    if isinstance(tree, list):
        for item in tree:
            yield from nodes(item)
    elif isinstance(tree, dict):
        if "t" in tree:
            yield tree
        for value in tree.values():
            yield from nodes(value)


def plain(value):
    """Plain text for HTML titles, navigation labels and front matter."""
    if isinstance(value, list):
        return "".join(map(plain, value))
    if not isinstance(value, dict):
        return str(value)
    kind, data = value.get("t"), value.get("c", "")
    if kind in ("Space", "LineBreak", "SoftBreak"):
        return " "
    if kind in ("Link", "Image", "Span"):
        return plain(data[1])
    if kind in ("Code", "Math", "Cite"):
        return plain(data[-1])
    if kind == "Note":
        return ""
    if kind == "MetaList":
        return ", ".join(map(plain, data))
    return plain(data)


def page_path(source):
    # Keep the reader's own landing page separate from an optional root index.md.
    return Path("index.md.html") if source == Path("index.md") else source.with_suffix(".html")


def relative(dest, parent):
    return quote(Path(os.path.relpath(dest, parent)).as_posix())


def local_file(root, source, url):
    """Resolve relative links only within this checkout, excluding hidden files and symlinks."""
    parsed = urlsplit(url)
    raw = unquote(parsed.path)
    if (parsed.scheme or parsed.netloc or not raw or raw.startswith("/") or
            "\\" in raw or any(ord(c) < 32 for c in raw)):
        return None
    current = source.parent
    for part in Path(raw).parts:
        if part == "..":
            if current == Path("."):
                return None
            current = current.parent
        else:
            current = current / part
            if part.startswith(".") or (root / current).is_symlink():
                return None
    return current


def destination(root, reader, source, documents, url, image):
    parts = urlsplit(url)
    if not image and (url.startswith("#") or parts.scheme in {"https", "http", "mailto"}):
        return url
    target = local_file(root, source, url)
    if target is None:
        return None
    if target.suffix.lower() in IMAGES and (root / target).is_file():
        # Never import an entire attachment directory or execute a figure as HTML.
        if not image and target.suffix.lower() == ".svg":
            return None
        output = reader / target
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / target, output)
    elif not image and target in documents:
        output = reader / page_path(target)
    elif not image and target.parts[:1] == ("web",):
        output = reader.parent.joinpath(*target.parts[1:])
        if output.is_dir():
            output = output / "index.html"
        if not output.is_file():
            return None
    else:
        return None
    path = relative(output, reader / source.parent)
    return urlunsplit(("", "", path, parts.query, parts.fragment))


def citations(doc, root, path, bibliography):
    # Pass only explicitly resolved local bibliography files to citeproc, never
    # an author-supplied CSL path, filter, template or network resource.
    args = ["-f", "json", "-t", "json", "--citeproc", "--fail-if-warnings",
            "-M", "link-citations=true", "-M", "reference-section-title=References"]
    entries = bibliography["c"] if bibliography["t"] == "MetaList" else [bibliography]
    for entry in entries:
        target = local_file(root, path, plain(entry))
        if (not target or target.suffix.lower() not in {".bib", ".bibtex", ".json"}
                or not (root / target).is_file()):
            raise ValueError(f"Missing or invalid local bibliography: {plain(entry)}")
        args.append(f"--bibliography={root / target}")
    return json.loads(pandoc(json.dumps(doc), *args))["blocks"]


def label(path):
    if "prompts" in path.parts:
        return "Research prompt"
    if "instructions" in path.parts:
        return "Instructions"
    if "templates" in path.parts:
        return "Template"
    if path.name == "brief.md":
        return "Study brief"
    if "reviews" in path.parts:
        return "Review"
    return "Research notes"


def title_and_levels(blocks, path, title):
    """Keep one page title, including when the prompt joins several H1s."""
    heads = [b["c"] for b in blocks if b["t"] == "Header"]
    first = heads[0] if heads and blocks[0]["t"] == "Header" else None
    multiple = sum(h[0] == 1 for h in heads) > 1
    title_id = ""
    if first and (plain(first[2]) == title or
                  (not title and (not multiple or path.name == "README.md"))):
        title = plain(first[2])
        title_id = first[1][0]
        blocks.pop(0)
        heads.pop(0)
    if not title and multiple and "prompts" in path.parts:
        title = plain(heads[1][2])
        if path.stem.startswith("review-"):
            title = f"Review {path.stem[-1].upper()} | {title}"
    if not title:
        title = path.stem.replace("-", " ").capitalize()
    shift = 2 - min((h[0] for h in heads), default=2)
    for h in heads:
        h[0] = min(6, h[0] + shift)
    return title, title_id


def format_blocks(blocks, resolve, path, title_id):
    contents = []
    counts = Counter()
    keys = {title_id}
    # Snapshot before inserting our own accessible links and caption labels.
    for node in list(nodes(blocks)):
        kind, data = node["t"], node.get("c")
        if kind in {"Link", "Image", "Header", "Code", "CodeBlock", "Div", "Span", "Table", "Figure"}:
            attr = data[1 if kind == "Header" else 0]
            attr[2] = []  # Discard user-supplied HTML attributes, including event handlers.
        if kind in {"Link", "Image"}:
            url = data[2][0]
            adjusted = resolve(url, kind == "Image")
            if adjusted is None:
                if kind == "Image" or urlsplit(url).path.lower().endswith(".md"):
                    print(f"{path}: skipped unavailable {kind.lower()} {url!r}", file=sys.stderr)
                node.update(t="Span", c=[["", [], []], data[1]])
            else:
                data[2][0] = adjusted
        elif kind == "Header":
            level, attrs, text = data
            name = plain(text)
            finding = re.match(r"Finding\s+(?:F-)?(\d+)\b", name, re.I)
            if finding and attrs[0].startswith("finding-"):
                # Keep links to the ordinary Markdown slug working too.
                text.insert(0, {"t": "Span", "c": [[attrs[0], [], []], []]})
                keys.add(attrs[0])
                attrs[0] = f"F-{int(finding.group(1)):03d}"
            slug = attrs[0]
            if not slug or slug in keys:
                raise ValueError(f"Each heading needs a unique ID: {slug!r}")
            keys.add(slug)
            if finding or re.fullmatch(r"F-\d+", slug):
                attrs[1].append("finding")
            if level == 2:
                contents.append(f'<li><a href="#{quote(slug)}">{escape(name)}</a></li>')
            text.append({"t": "Link", "c": [
                ["", ["permalink"], [["aria-label", "Link to " + name]]],
                [{"t": "Str", "c": "#"}], ["#" + quote(slug), ""]]})
        elif kind in {"Table", "Figure"}:
            counts[kind] += 1
            caption = data[1][1]
            if caption and caption[0]["t"] in {"Para", "Plain"}:
                caption[0]["c"][:0] = [
                    {"t": "Str", "c": f"{kind} {counts[kind]}."}, {"t": "Space"}]
    if contents:
        return ('<nav class="contents" aria-label="On this page"><h2>On this page</h2>'
                f'<ul>{"".join(contents)}</ul></nav>')
    return ""


def render(root, reader, path, documents):
    raw = (root / path).read_bytes()
    doc = json.loads(pandoc(raw.decode("utf-8-sig"), "-f", MARKDOWN, "-t", "json"))
    metadata, doc["meta"] = doc["meta"], {}
    fields = {key: plain(value) for key, value in metadata.items()}
    title, title_id = title_and_levels(doc["blocks"], path, fields.get("title"))
    if metadata.get("bibliography"):
        doc["blocks"] = citations(doc, root, path, metadata["bibliography"])
        for block in doc["blocks"]:
            if block["t"] == "Header" and block["c"][1][0] == "bibliography":
                block["c"][0] = 2
    elif any(node["t"] == "Cite" for node in nodes(doc["blocks"])):
        print(f"{path}: citation keys left as written (no bibliography specified).", file=sys.stderr)

    def resolve(url, image):
        return destination(root, reader, path, documents, url, image)

    contents = format_blocks(doc["blocks"], resolve, path, title_id)
    body = pandoc(json.dumps(doc), "-f", "json", "-t", "html5", "--mathml")
    body = body.replace("<table", '<div class="table-scroll" role="region" tabindex="0" aria-label="Data table"><table')
    body = body.replace("</table>", "</table></div>")
    kind = fields.get("type") or label(path)
    status = fields.get("status", "")
    version = fields.get("version", "")
    study = fields.get("study", "")
    subtitle = fields.get("subtitle", "")
    byline = [fields.get("author"), fields.get("date"), "v" + version.lstrip("v") if version else "", study]
    details = "".join(f"<span>{escape(item)}</span>" for item in byline if item)
    main = DOCUMENT.substitute(
        kind=escape(" / ".join(filter(None, [kind, status]))),
        title=escape(title), title_attr=f' id="{escape(title_id)}"' if title_id else "",
        subtitle=f'<p class="subtitle">{escape(subtitle)}</p>' if subtitle else "",
        byline=f'<div class="byline">{details}</div>' if details else "",
        contents=contents, body=body, raw=quote(path.name),
        source64=base64.b64encode(raw).decode("ascii"),
    )
    base = relative(reader.parent, reader / path.parent)
    crumbs = [f'<a href="{base}/reader/index.html">Local preview</a>']
    if path.parts[0] == "projects" and len(path.parts) >= 3:
        overview = Path(*path.parts[:2]) / "README.md"
        if overview in documents and overview != path:
            overview_url = relative(page_path(overview), path.parent)
            crumbs.append(f'<a href="{overview_url}">{escape(path.parts[1])}</a>')
            crumbs.append(escape(Path(*path.parts[2:]).as_posix()))
    if len(crumbs) == 1:
        crumbs.append(escape(path.as_posix()))
    page = LAYOUT.substitute(root=base, title=escape(title), main=main, path=" / ".join(crumbs))
    (reader / path).parent.mkdir(parents=True, exist_ok=True)
    (reader / path).write_bytes(raw)
    (reader / page_path(path)).write_text(page, encoding="utf-8")
    return title
