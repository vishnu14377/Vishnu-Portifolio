#!/usr/bin/env python3
"""Static sanity checks for the single-file portfolio page.

Uses only the Python standard library plus `node --check` for JavaScript syntax.

Checks:
  1. Document basics: <html lang>, <meta charset>, <meta name="viewport">, <title>.
  2. Every non-void element that is opened is explicitly closed, in order.
  3. Every in-page link (href="#id") in the static markup points at an existing id.
  4. Every inline <script> block parses as JavaScript (`node --check`).

Usage: python3 .github/scripts/check_html.py [path/to/index.html]
Exit code is non-zero if any check fails.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

VOID_ELEMENTS = frozenset(
    {"area", "base", "br", "col", "embed", "hr", "img", "input",
     "link", "meta", "source", "track", "wbr"}
)


class PageScanner(HTMLParser):
    """Collects structure, ids, in-page links and inline scripts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []
        self.errors: list[str] = []
        self.ids: set[str] = set()
        self.anchor_refs: list[tuple[str, int]] = []
        self.inline_scripts: list[tuple[str, int]] = []
        self.has_lang = False
        self.has_charset = False
        self.has_viewport = False
        self.has_title = False
        self._in_inline_script = False

    def _record_attrs(self, tag: str, attrs: dict[str, str | None]) -> None:
        line = self.getpos()[0]
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        href = attrs.get("href") or ""
        if href.startswith("#") and len(href) > 1:
            self.anchor_refs.append((href[1:], line))
        if tag == "html" and attrs.get("lang"):
            self.has_lang = True
        if tag == "meta" and "charset" in attrs:
            self.has_charset = True
        if tag == "meta" and attrs.get("name") == "viewport":
            self.has_viewport = True

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        self._record_attrs(tag, attr_map)
        if tag == "title":
            self.has_title = True
        if tag == "script" and "src" not in attr_map:
            self._in_inline_script = True
            self.inline_scripts.append(("", self.getpos()[0]))
        if tag not in VOID_ELEMENTS:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self._record_attrs(tag, dict(attrs))

    def handle_endtag(self, tag):
        line = self.getpos()[0]
        if tag == "script":
            self._in_inline_script = False
        if tag in VOID_ELEMENTS:
            return
        if not self.stack:
            self.errors.append(f"line {line}: unexpected </{tag}> with no open element")
            return
        open_tag, open_line = self.stack[-1]
        if open_tag != tag:
            self.errors.append(
                f"line {line}: </{tag}> closes <{open_tag}> opened on line {open_line}"
            )
            return
        self.stack.pop()

    def handle_data(self, data):
        if self._in_inline_script and self.inline_scripts:
            body, line = self.inline_scripts[-1]
            self.inline_scripts[-1] = (body + data, line)


def check_document(scanner: PageScanner) -> list[str]:
    required = {
        "<html lang>": scanner.has_lang,
        "<meta charset>": scanner.has_charset,
        '<meta name="viewport">': scanner.has_viewport,
        "<title>": scanner.has_title,
    }
    return [f"missing {name}" for name, present in required.items() if not present]


def check_unclosed(scanner: PageScanner) -> list[str]:
    return [f"line {line}: <{tag}> is never closed" for tag, line in scanner.stack]


def check_anchors(scanner: PageScanner) -> list[str]:
    return [
        f"line {line}: href=\"#{target}\" has no matching id"
        for target, line in scanner.anchor_refs
        if target not in scanner.ids
    ]


def _syntax_error_summary(stderr: str) -> str:
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    for line in lines:
        if "Error" in line and not line.startswith("at "):
            return line
    return lines[0] if lines else "unknown error"


def check_scripts(scanner: PageScanner) -> list[str]:
    node = shutil.which("node")
    if node is None:
        return ["node is not installed; cannot syntax-check inline scripts"]
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        for index, (body, line) in enumerate(scanner.inline_scripts):
            script_path = Path(tmp) / f"inline_{index}.js"
            script_path.write_text(body, encoding="utf-8")
            result = subprocess.run(
                [node, "--check", str(script_path)],
                capture_output=True, text=True, check=False,
            )
            if result.returncode != 0:
                errors.append(
                    f"inline <script> at line {line} failed node --check: "
                    f"{_syntax_error_summary(result.stderr)}"
                )
    return errors


def main(argv: list[str]) -> int:
    page = Path(argv[1] if len(argv) > 1 else "index.html")
    if not page.is_file():
        print(f"error: {page} not found", file=sys.stderr)
        return 2

    scanner = PageScanner()
    scanner.feed(page.read_text(encoding="utf-8"))
    scanner.close()

    errors = [
        *check_document(scanner),
        *scanner.errors,
        *check_unclosed(scanner),
        *check_anchors(scanner),
        *check_scripts(scanner),
    ]
    for error in errors:
        print(f"FAIL {page}: {error}")
    if errors:
        return 1

    print(
        f"OK {page}: structure balanced, {len(scanner.anchor_refs)} in-page links resolved, "
        f"{len(scanner.inline_scripts)} inline script(s) parsed"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
