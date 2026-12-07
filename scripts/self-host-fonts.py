#!/usr/bin/env python3
"""Swap the Google Fonts links on static landing pages for the self-hosted latin woff2 files in /assets/fonts/.

Kitchen only: edits files in this checkout and never touches the live site.
Same look as before: the faces and weight ranges match what the Google CSS served (latin subset);
only the extra round trip to fonts.googleapis.com / fonts.gstatic.com goes away.

  python3 scripts/self-host-fonts.py landing-pages/uti-treatment/index.html ...   # edits in place
  python3 scripts/self-host-fonts.py --check <files>                               # report only

Pages that ask for any family other than DM Serif Display, Inter or DM Sans are skipped (reported).
Never run on /start-* ad landers (the script refuses them). Idempotent: a page already carrying
the NPCWOODS_FONTS marker is left alone.
"""
import html, re, sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

MARK_S, MARK_E = "<!-- NPCWOODS_FONTS_START: self-hosted fonts, no Google Fonts round trip -->", "<!-- NPCWOODS_FONTS_END -->"
SUPPORTED = {"DM Serif Display", "Inter", "DM Sans"}
GF_LINK = re.compile(r'(?:<noscript>\s*)?<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>(?:\s*</noscript>)?[ \t]*\n?', re.I)

def specs_from(content):
    """-> {family: (min_weight, max_weight, has_italic)} from every css2 URL on the page."""
    fam = {}
    for url in set(re.findall(r'https://fonts\.googleapis\.com/css2\?[^"\'\s>]+', content)):
        q = urlparse(html.unescape(url)).query
        for item in q.split("&"):
            if not item.startswith("family="):
                continue
            name, _, axes = item[7:].partition(":")
            name = unquote(name.replace("+", " "))
            ws = [int(w) for w in re.findall(r'(?<![\d.])([1-9]00)(?!\d)', axes.split("@")[-1])] if axes else []
            ital = "ital" in axes and re.search(r'ital@[\d;,]*1', axes) is not None
            lo, hi = fam.get(name, (999, 0, False))[:2] if name in fam else (999, 0)
            fam[name] = (min([lo] + ws) if ws else min(lo, 400), max([hi] + ws) if ws else max(hi, 400),
                         fam.get(name, (0, 0, False))[2] or ital)
    return fam

def block(fam):
    faces, pre = [], []
    if "DM Serif Display" in fam:
        faces.append("@font-face{font-family:'DM Serif Display';font-style:normal;font-weight:400;font-display:swap;src:url(/assets/fonts/dm-serif-display-400.woff2) format('woff2')}")
        if fam["DM Serif Display"][2]:
            faces.append("@font-face{font-family:'DM Serif Display';font-style:italic;font-weight:400;font-display:swap;src:url(/assets/fonts/dm-serif-display-400-italic.woff2) format('woff2')}")
        pre.append("/assets/fonts/dm-serif-display-400.woff2")
    if "Inter" in fam:
        lo, hi, _ = fam["Inter"]
        faces.append(f"@font-face{{font-family:'Inter';font-style:normal;font-weight:{lo} {hi};font-display:swap;src:url(/assets/fonts/inter-latin-var.woff2) format('woff2')}}")
        pre.append("/assets/fonts/inter-latin-var.woff2")
    if "DM Sans" in fam:
        lo, hi, _ = fam["DM Sans"]
        faces.append(f"@font-face{{font-family:'DM Sans';font-style:normal;font-weight:{lo} {hi};font-display:swap;src:url(/assets/fonts/dm-sans-400-600.woff2) format('woff2')}}")
    out = [MARK_S]
    out += [f'<link rel="preload" as="font" type="font/woff2" href="{u}" crossorigin>' for u in pre]
    out.append("<style id=\"npcwoods-fonts\">" + "\n".join(faces) + "</style>")
    out.append(MARK_E)
    return "\n".join(out) + "\n"

def process(path, check=False):
    p = Path(path)
    if "/start-" in str(p).replace("\\", "/") or p.parent.name.startswith("start-"):
        return "refused (start- ad lander)"
    s = p.read_text(encoding="utf-8")
    if MARK_S in s:
        return "already done"
    if "fonts.googleapis.com" not in s and "fonts.gstatic.com" not in s:
        return "no Google Fonts links"
    if "opsz" in "".join(re.findall(r'https://fonts\.googleapis\.com/css2\?[^"\'\s>]+', s)):
        return "skipped (optical-size font axis, would change the look)"
    fam = specs_from(s)
    extra = set(fam) - SUPPORTED
    if extra or not fam:
        return f"skipped (needs {sorted(extra) or 'unknown spec'})"
    m = GF_LINK.search(s)
    first = m.start()
    new = GF_LINK.sub("", s)
    if "fonts.googleapis.com" in new.split("</head>")[0] and re.search(r'<link\b[^>]*fonts\.googleapis', new):
        return "skipped (leftover Google Fonts reference)"
    new = new[:first] + block(fam) + new[first:]
    if not check:
        p.write_text(new, encoding="utf-8")
    return f"ok {sorted(fam)} Inter={fam.get('Inter','-')}"

if __name__ == "__main__":
    args = sys.argv[1:]
    check = "--check" in args
    for a in [x for x in args if x != "--check"]:
        print(f"{a}: {process(a, check)}")
