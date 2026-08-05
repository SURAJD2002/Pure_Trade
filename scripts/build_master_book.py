#!/usr/bin/env python3
"""Assemble PURE_TRADE_MASTER_BOOK_v1.0.md and render PDF via Chrome headless."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS_DIR = ROOT / "docs" / "master_book"
OUT_MD = ROOT / "PURE_TRADE_MASTER_BOOK_v1.0.md"
OUT_HTML = ROOT / "docs" / "master_book" / "_render.html"
OUT_PDF = ROOT / "PURE_TRADE_MASTER_BOOK_v1.0.pdf"

PART_ORDER = [
    "00_front_matter.md",
    "01_toc.md",
    "02_section_01_02.md",
    "03_section_03.md",
    "04_section_04_05.md",
    "05_section_06_07.md",
    "06_section_08_09.md",
    "07_section_10_12.md",
    "08_section_13_15.md",
    "09_section_16_17.md",
]

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
:root {
  --ink: #0f172a;
  --muted: #475569;
  --line: #cbd5e1;
  --accent: #0b3d5c;
  --bg: #ffffff;
  --code-bg: #f1f5f9;
}
html { font-size: 10.5pt; }
body {
  font-family: "IBM Plex Sans", "Segoe UI", Helvetica, Arial, sans-serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.55;
  max-width: 780px;
  margin: 0 auto;
  padding: 24px 12px 64px;
}
h1, h2, h3, h4 {
  font-family: "IBM Plex Sans", Helvetica, Arial, sans-serif;
  color: var(--accent);
  page-break-after: avoid;
  line-height: 1.25;
}
h1 { font-size: 1.85rem; border-bottom: 2px solid var(--accent); padding-bottom: 0.35em; margin-top: 1.6em; }
h2 { font-size: 1.45rem; margin-top: 1.8em; border-bottom: 1px solid var(--line); padding-bottom: 0.25em; }
h3 { font-size: 1.15rem; margin-top: 1.35em; color: #123a52; }
h4 { font-size: 1.02rem; margin-top: 1.1em; color: #1e4a63; }
p { margin: 0.65em 0; }
ul, ol { margin: 0.5em 0 0.8em 1.3em; }
li { margin: 0.25em 0; }
table {
  border-collapse: collapse;
  width: 100%;
  margin: 1em 0 1.3em;
  font-size: 0.92rem;
  page-break-inside: avoid;
}
th, td {
  border: 1px solid var(--line);
  padding: 6px 8px;
  text-align: left;
  vertical-align: top;
}
th { background: #e8eef3; color: var(--accent); font-weight: 600; }
tr:nth-child(even) td { background: #f8fafc; }
code {
  font-family: "IBM Plex Mono", Menlo, Consolas, monospace;
  font-size: 0.88em;
  background: var(--code-bg);
  padding: 0.1em 0.35em;
  border-radius: 3px;
}
pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 12px 14px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 0.82rem;
  line-height: 1.4;
  page-break-inside: avoid;
}
pre code { background: transparent; color: inherit; padding: 0; }
blockquote {
  border-left: 3px solid var(--accent);
  margin: 1em 0;
  padding: 0.2em 0 0.2em 1em;
  color: var(--muted);
}
img {
  max-width: 100%;
  height: auto;
  border: 1px solid var(--line);
  margin: 1em 0;
  page-break-inside: avoid;
}
hr { border: none; border-top: 1px solid var(--line); margin: 2em 0; }
.cover {
  text-align: left;
  padding: 48px 0 24px;
  border-bottom: 3px solid var(--accent);
  margin-bottom: 32px;
}
.cover .eyebrow { color: var(--muted); letter-spacing: 0.08em; text-transform: uppercase; font-size: 0.8rem; }
.cover h1 { border: none; font-size: 2.4rem; margin: 0.3em 0 0.2em; }
.cover .meta { color: var(--muted); font-size: 0.95rem; }
.status-impl { color: #166534; font-weight: 600; }
.status-road { color: #9a3412; font-weight: 600; }
"""


def assemble_md() -> str:
    missing = [p for p in PART_ORDER if not (PARTS_DIR / p).exists()]
    if missing:
        raise SystemExit(f"Missing part files: {missing}")
    chunks: list[str] = []
    for name in PART_ORDER:
        text = (PARTS_DIR / name).read_text(encoding="utf-8").strip()
        chunks.append(text)
    body = "\n\n---\n\n".join(chunks) + "\n"
    header = (
        "<!-- PURE TRADE MASTER BOOK v1.0 — assembled by scripts/build_master_book.py -->\n\n"
    )
    return header + body


def md_to_html(md: str) -> str:
    import markdown as mdlib

    # Fix image paths for HTML sitting in docs/master_book/
    html_body = mdlib.markdown(
        md,
        extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
        extension_configs={"toc": {"permalink": False}},
    )
    # Rewrite relative image paths that point at ../live/ to absolute file URLs
    html_body = html_body.replace('src="../live/', f'src="{(ROOT / "docs" / "live").as_uri()}/')
    html_body = html_body.replace('src="docs/live/', f'src="{(ROOT / "docs" / "live").as_uri()}/')

    cover = """
<div class="cover">
  <div class="eyebrow">Official Documentation</div>
  <h1>Pure Trade<br/>Master Project Book</h1>
  <p class="meta"><strong>Version</strong> 1.0 &nbsp;·&nbsp; <strong>Date</strong> 2026-08-05<br/>
  AI-Powered Financial Intelligence Platform &nbsp;·&nbsp; Classification: Internal Engineering &amp; Product Handbook</p>
</div>
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Pure Trade — Master Project Book v1.0</title>
<style>{CSS}</style>
</head>
<body>
{cover}
{html_body}
</body>
</html>
"""


def chrome_pdf(html_path: Path, pdf_path: Path) -> None:
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if not chrome.exists():
        raise SystemExit("Google Chrome not found for PDF rendering")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not pdf_path.exists():
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(f"Chrome PDF failed (code {proc.returncode})")


def main() -> None:
    md = assemble_md()
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"Wrote {OUT_MD} ({len(md.splitlines())} lines, {OUT_MD.stat().st_size} bytes)")

    html = md_to_html(md)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML}")

    chrome_pdf(OUT_HTML, OUT_PDF)
    print(f"Wrote {OUT_PDF} ({OUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
