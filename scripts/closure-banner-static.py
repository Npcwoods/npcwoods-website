#!/usr/bin/env python3
"""Christmas 2026 closure banner for FILE-SERVED static pages (kitchen tool).

Pages that nginx serves straight from public_html/<path>/index.html never run PHP,
so the PHP output buffer in php/npcwoods-static-pages.php cannot add the banner.
This script puts the SAME markup, CSS and head date-window script into those files.

Single source of truth: the HEAD/BODY blocks inside php/npcwoods-static-pages.php
(between the NPCWOODS_CLOSURE_*_START/END comments). Nothing is duplicated by hand.

Double-injection guard: the PHP buffer skips any page whose HTML already contains
"npcwoods-closure-banner", and this script skips any page that already has the
markers. Either side can run first.

Usage (dry-run by default; touches nothing):
  python3 scripts/closure-banner-static.py apply            # show what would change
  python3 scripts/closure-banner-static.py apply --write    # add banner to every page in the manifest
  python3 scripts/closure-banner-static.py remove --write   # strip it again (after Dec 26)
  python3 scripts/closure-banner-static.py check            # report state; exit 1 on mixed/unknown

Manifest: scripts/closure-banner-static-pages.txt (deploy.py --manifest format).
Shipping stays with deploy.py (--manifest ... --live); this script never uploads.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHP = ROOT / "php" / "npcwoods-static-pages.php"
MANIFEST = ROOT / "scripts" / "closure-banner-static-pages.txt"

HEAD_RE = re.compile(r"<!-- NPCWOODS_CLOSURE_HEAD_START -->.*?<!-- NPCWOODS_CLOSURE_HEAD_END -->", re.S)
BODY_RE = re.compile(r"<!-- NPCWOODS_CLOSURE_BODY_START -->.*?<!-- NPCWOODS_CLOSURE_BODY_END -->", re.S)
GUARD = "npcwoods-closure-banner"


def blocks() -> tuple[str, str]:
    text = PHP.read_text(encoding="utf-8")
    h, b = HEAD_RE.search(text), BODY_RE.search(text)
    if not h or not b:
        raise SystemExit("[fatal] closure markers missing in php/npcwoods-static-pages.php")
    return h.group(0), b.group(0)


def page_file(page: str) -> Path:
    for base in ("landing-pages", "html"):
        p = ROOT / base / page / "index.html"
        if p.exists():
            return p
    raise SystemExit(f"[fatal] no index.html for manifest page {page!r}")


def manifest_pages() -> list[str]:
    out = []
    for raw in MANIFEST.read_text().splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            out.append(line)
    return out


def inject(html: str, head: str, body: str) -> str | None:
    """Return new HTML, or None if it can't be placed safely."""
    body_open = re.search(r"<body(\s[^>]*)?>", html, re.I)
    if not body_open:
        return None
    # head assets: last </head> before <body>, else right before <body>
    close_head = [m for m in re.finditer(r"</head>", html[: body_open.start()], re.I)]
    if close_head:
        at = close_head[-1].start()
        html = html[:at] + head + html[at:]
    else:
        at = body_open.start()
        html = html[:at] + head + html[at:]
    body_open = re.search(r"<body(\s[^>]*)?>", html, re.I)
    skip = re.search(
        r"""<a\b[^>]*\bclass=("[^"]*\bskip-link\b[^"]*"|'[^']*\bskip-link\b[^']*')[^>]*>.*?</a>""",
        html[body_open.end(): body_open.end() + 600],
        re.I | re.S,
    )
    at = body_open.end() + (skip.end() if skip else 0)
    return html[:at] + body + html[at:]


def strip(html: str) -> str:
    html = HEAD_RE.sub("", html)
    html = BODY_RE.sub("", html)
    return html


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["apply", "remove", "check"])
    ap.add_argument("--write", action="store_true", help="actually edit files (default: dry-run)")
    args = ap.parse_args()
    head, body = blocks()
    changed = bad = 0
    states = {"banner": 0, "clean": 0, "partial": 0}
    for page in manifest_pages():
        f = page_file(page)
        raw = f.read_bytes()
        try:
            html = raw.decode("utf-8")
        except UnicodeDecodeError:
            print(f"[skip] {page}: not utf-8")
            bad += 1
            continue
        has_h, has_b = bool(HEAD_RE.search(html)), bool(BODY_RE.search(html))
        state = "banner" if has_h and has_b else "clean" if not (has_h or has_b) and GUARD not in html else "partial"
        states[state] += 1
        if args.mode == "check":
            if state == "partial":
                print(f"[partial] {page}")
                bad += 1
            continue
        if args.mode == "apply":
            if state == "banner":
                continue
            if state == "partial":
                print(f"[skip] {page}: partial/other banner markup; fix by hand")
                bad += 1
                continue
            new = inject(html, head, body)
            if new is None:
                print(f"[skip] {page}: no <body> tag")
                bad += 1
                continue
        else:  # remove
            if state == "clean":
                continue
            new = strip(html)
            if GUARD in new:
                print(f"[skip] {page}: banner text left after strip")
                bad += 1
                continue
        changed += 1
        if args.write:
            f.write_bytes(new.encode("utf-8"))
    total = sum(states.values())
    print(f"[{args.mode}] pages in manifest: {total}; states before: {states}; "
          f"{'edited' if args.write else 'would edit'}: {changed}; problems: {bad}")
    if args.mode != "check" and not args.write:
        print("[dry-run] nothing written. Add --write.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
