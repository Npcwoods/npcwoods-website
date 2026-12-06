#!/usr/bin/env python3
"""Build a sanitized static site for Vercel preview review.

This does not deploy anything. It copies only reviewable public website files
into an ignored output directory so agents do not upload the full repo,
private drafts, scripts, backups, or credentials to Vercel.

Usage:
    python3 scripts/build-vercel-preview-site.py
    python3 scripts/build-vercel-preview-site.py --page pricing --page uti-care
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / "content-output" / "previews" / "vercel-review-site"

PUBLIC_HTML_ROOTS = ("landing-pages", "html")
SKIP_HTML_DIRS = {"shared", "wp-content", "review"}
SUPPORT_FILES = ("smart-content.js", "llms.txt", "llms-full.txt")


@dataclass(frozen=True)
class PageCopy:
    source: Path
    destination: Path
    route: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a sanitized Vercel preview directory from NPCWoods website source."
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help="Output directory. Must live inside npcwoods-website/content-output/previews/.",
    )
    parser.add_argument(
        "--page",
        action="append",
        default=[],
        help=(
            "Limit output to one route slug, e.g. pricing, uti-treatment/mesa-az, "
            "learn/strep-throat. Can be passed multiple times."
        ),
    )
    parser.add_argument(
        "--include-live-tracking",
        action="store_true",
        help="Copy production tracking.js instead of the preview no-op stub. Not the default.",
    )
    return parser.parse_args()


def ensure_safe_output(path: Path) -> Path:
    output = path.resolve()
    allowed_root = (ROOT / "content-output" / "previews").resolve()
    if allowed_root not in output.parents and output != allowed_root:
        raise SystemExit(f"[blocked] output must be inside {allowed_root}")
    return output


def clean_output(output: Path) -> None:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)


def strip_php_template_header(html: str) -> str:
    return re.sub(r"^\s*<\?php.*?\?>\s*", "", html, flags=re.DOTALL)


def strip_remaining_php(html: str) -> str:
    """Remove leftover PHP from a stripped template so the static preview does not print it."""
    return re.sub(r"<\?(?:php|=).*?\?>", "", html, flags=re.DOTALL)


def extract_closure_banner_parts() -> tuple[str, str]:
    """Pull the banner head/body snippets from the mu-plugin (single source of truth)."""
    php = ROOT / "php" / "npcwoods-static-pages.php"
    text = php.read_text(encoding="utf-8")
    head_m = re.search(
        r"<!-- NPCWOODS_CLOSURE_HEAD_START -->(.*)<!-- NPCWOODS_CLOSURE_HEAD_END -->",
        text,
        flags=re.S,
    )
    body_m = re.search(
        r"<!-- NPCWOODS_CLOSURE_BODY_START -->(.*)<!-- NPCWOODS_CLOSURE_BODY_END -->",
        text,
        flags=re.S,
    )
    if not head_m or not body_m:
        raise SystemExit("[fatal] closure banner markers missing in php/npcwoods-static-pages.php")
    head = "<!-- NPCWOODS_CLOSURE_HEAD_START -->" + head_m.group(1) + "<!-- NPCWOODS_CLOSURE_HEAD_END -->"
    body = "<!-- NPCWOODS_CLOSURE_BODY_START -->" + body_m.group(1) + "<!-- NPCWOODS_CLOSURE_BODY_END -->"
    return head, body


def inject_closure_banner(html: str, head: str, body: str) -> str:
    """Insert the same sitewide banner the mu-plugin injects at request time.

    Vercel serves static HTML, so PHP output buffering never runs here.
    Visibility is still decided by the head script (ET window or
    ?npcwoods_closure_preview=1).
    """
    if "npcwoods-closure-banner" in html:
        return html
    if not re.search(r"<html[\s>]", html, flags=re.I) or not re.search(r"<head[\s>]", html, flags=re.I):
        return html
    if re.search(r"</head>", html, flags=re.I):
        html = re.sub(r"</head>", head + "</head>", html, count=1, flags=re.I)
    elif re.search(r"<body(\s[^>]*)?>", html, flags=re.I):
        # Homepage template historically has no </head>; place assets before <body>.
        html = re.sub(r"<body(\s[^>]*)?>", lambda m: head + m.group(0), html, count=1, flags=re.I)
    skip = re.search(
        r"""<a\b[^>]*\bclass=("[^"]*\bskip-link\b[^"]*"|'[^']*\bskip-link\b[^']*')[^>]*>.*?</a>""",
        html,
        flags=re.I | re.S,
    )
    if skip:
        at = skip.end()
        html = html[:at] + body + html[at:]
    elif re.search(r"<body(\s[^>]*)?>", html, flags=re.I):
        html = re.sub(r"<body(\s[^>]*)?>", lambda m: m.group(0) + body, html, count=1, flags=re.I)
    return html


def route_for_index(root_name: str, source: Path) -> str | None:
    rel = source.relative_to(ROOT / root_name)
    if rel.name != "index.html":
        return None
    if any(part in SKIP_HTML_DIRS for part in rel.parts[:-1]):
        return None
    route_parts = rel.parts[:-1]
    return "/".join(route_parts)


def collect_pages(page_filters: set[str]) -> list[PageCopy]:
    pages: list[PageCopy] = []
    seen_routes: set[str] = set()

    homepage = ROOT / "homepage" / "page-npcwoods-home.php"
    if homepage.exists() and (not page_filters or "" in page_filters or "home" in page_filters):
        pages.append(PageCopy(source=homepage, destination=Path("index.html"), route="/"))
        seen_routes.add("")

    for root_name in PUBLIC_HTML_ROOTS:
        root = ROOT / root_name
        if not root.exists():
            continue
        for source in sorted(root.rglob("index.html")):
            route = route_for_index(root_name, source)
            if route is None:
                continue
            if page_filters and route not in page_filters:
                continue
            if route in seen_routes:
                print(f"[skip] duplicate route {route}: {source.relative_to(ROOT)}")
                continue
            seen_routes.add(route)
            pages.append(PageCopy(source=source, destination=Path(route) / "index.html", route=f"/{route}/"))

    return pages


def copy_text_page(item: PageCopy, output: Path, banner_parts: tuple[str, str] | None = None) -> None:
    text = item.source.read_text(encoding="utf-8", errors="replace")
    if item.source.suffix == ".php":
        text = strip_remaining_php(strip_php_template_header(text))
    if banner_parts:
        text = inject_closure_banner(text, banner_parts[0], banner_parts[1])
    destination = output / item.destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")


def copy_tree(source: Path, destination: Path) -> None:
    if not source.exists():
        return
    shutil.copytree(
        source,
        destination,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            ".git",
            ".vercel",
            ".DS_Store",
            "__pycache__",
            "*.bak",
            "*.bak-*",
            "*.bak.*",
            "*.pyc",
            "*.log",
        ),
    )


def write_tracking_stub(output: Path) -> None:
    (output / "tracking.js").write_text(
        """/* NPCWoods Vercel preview: production tracking disabled. */
(function () {
  window.NPCWoodsAttribution = window.NPCWoodsAttribution || {};
  window.gtag = window.gtag || function () {
    if (window.console && console.debug) {
      console.debug("[npcwoods-preview] gtag suppressed", arguments);
    }
  };
  if (window.console && console.info) {
    console.info("[npcwoods-preview] tracking.js is a no-op in review previews");
  }
})();
""",
        encoding="utf-8",
    )


def write_vercel_config(output: Path) -> None:
    config = {
        "cleanUrls": True,
        "trailingSlash": True,
        "headers": [
            {
                "source": "/(.*)",
                "headers": [
                    {"key": "X-Robots-Tag", "value": "noindex, nofollow, noarchive"},
                    {"key": "Cache-Control", "value": "public, max-age=0, must-revalidate"},
                ],
            }
        ],
        "rewrites": [
            {"source": "/:path((?!.*\\.).*)", "destination": "/:path/index.html"}
        ],
    }
    (output / "vercel.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    (output / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")


def write_readme(output: Path, pages: list[PageCopy], live_tracking: bool) -> None:
    page_lines = "\n".join(f"- {page.route} <- {page.source.relative_to(ROOT)}" for page in pages)
    tracking = "production tracking copied" if live_tracking else "production tracking disabled with no-op stub"
    (output / "README.md").write_text(
        f"""# NPCWoods Vercel Review Preview

Generated by `scripts/build-vercel-preview-site.py`.

- Purpose: phone-reviewable Vercel preview only
- Review URL: use the latest Vercel deployment URL; create a temporary share link if Vercel Authentication protects it
- Indexing: blocked by `robots.txt` and `X-Robots-Tag`
- Tracking: {tracking}
- Live deploy: no GoDaddy, WordPress, SFTP, DNS, or production route changed

## Pages

{page_lines}

## Deploy Command

```bash
vercel deploy content-output/previews/vercel-review-site -y --no-wait
```
""",
        encoding="utf-8",
    )


def main() -> int:
    args = parse_args()
    output = ensure_safe_output(Path(args.output))
    page_filters = {page.strip("/").strip() for page in args.page if page.strip("/").strip()}

    pages = collect_pages(page_filters)
    if not pages:
        raise SystemExit("[fatal] no pages matched the requested filters")

    clean_output(output)

    banner_parts = extract_closure_banner_parts()
    for page in pages:
        copy_text_page(page, output, banner_parts)

    copy_tree(ROOT / "assets", output / "assets")
    copy_tree(ROOT / "landing-pages" / "trust-video" / "assets", output / "trust-video" / "assets")
    copy_tree(ROOT / "html" / "wp-content" / "uploads" / "npc-data", output / "wp-content" / "uploads" / "npc-data")

    for filename in SUPPORT_FILES:
        source = ROOT / filename
        if source.exists():
            shutil.copy2(source, output / filename)

    ads_click = ROOT / "html" / "shared" / "ads-click.js"
    if ads_click.exists():
        shutil.copy2(ads_click, output / "ads-click.js")

    if args.include_live_tracking:
        source = ROOT / "html" / "tracking.js"
        if source.exists():
            shutil.copy2(source, output / "tracking.js")
        else:
            write_tracking_stub(output)
    else:
        write_tracking_stub(output)

    write_vercel_config(output)
    write_readme(output, pages, args.include_live_tracking)

    print(f"[ok] built Vercel review preview: {output}")
    print(f"[ok] pages: {len(pages)}")
    print("[next] vercel deploy content-output/previews/vercel-review-site -y --no-wait")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
