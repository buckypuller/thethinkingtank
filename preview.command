#!/usr/bin/env python3
"""Preview the local Markdown library and website on this Mac."""

import argparse
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import run
from urllib.parse import quote

from build import ROOT, build, page_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path, help="Markdown file to open first")
    parser.add_argument("--public", action="store_true", help="serve the original web/ directory only")
    parser.add_argument("--no-open", action="store_true", help="print the URL without opening a browser")
    args = parser.parse_args()
    if args.document and args.public:
        parser.error("Markdown files are only available in local previews.")

    # Finder launches Terminal without all the shell paths on some Macs.
    os.environ["PATH"] = os.pathsep.join([os.environ.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin"])
    site = ROOT / "web" if args.public else build()
    target = Path("index.html")
    if args.document:
        source = args.document.resolve().relative_to(ROOT)
        target = Path("reader") / page_path(source)
        if source.suffix.lower() != ".md" or not (site / target).is_file():
            parser.error(f"No preview available for {source}.")

    handler = partial(SimpleHTTPRequestHandler, directory=str(site))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    except PermissionError as error:
        sys.exit(f"Local server unavailable ({error}). Open the HTML file directly at {site / target}")
    with server:
        url = f"http://127.0.0.1:{server.server_port}/{quote(target.as_posix())}"
        print(f"Preview The Thinking Tank at {url}\nPress Control-C to stop.", flush=True)
        if not args.no_open:
            run(["/usr/bin/open", url], check=False)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"Could not start preview: {error}")
