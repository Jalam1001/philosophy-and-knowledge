#!/usr/bin/env python3
"""Build the PDF edition of Philosophy and Knowledge from the built site pages.

Run from the repository root after `python3 build.py`:
    python3 pdf/build_pdf.py
Requires: weasyprint, pypdf and Pillow (pip install weasyprint pypdf pillow).
Writes philosophy-and-knowledge.pdf in the repository root.
"""
import re, sys, html, datetime, tempfile, pathlib
from PIL import Image
from weasyprint import HTML, CSS

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # reuse ESSAYS, PROFILES and ARTICLES so the PDF follows the site's order

SITE_URL = "https://jalam1001.github.io/philosophy-and-knowledge/"
OUT = ROOT / "philosophy-and-knowledge.pdf"

CHAPTERS = [("index", "Introduction")]
CHAPTERS += [(s, t) for s, _, t, _ in build.ESSAYS]
for s, _, t, _ in build.PROFILES:
    CHAPTERS.append((s, t))
    CHAPTERS += [(a[0], a[2].replace("Essay: ", "Essay on " + t.split(": ", 1)[-1].split()[-1] + ": ")) for a in build.ARTICLES if a[4] == s]
CHAPTERS += [("thinkers", "Thinker index")]
SLUGS = {s for s, _ in CHAPTERS}

def main_of(slug):
    page = (ROOT / f"{slug}.html").read_text(encoding="utf-8")
    m = re.search(r'<main id="top">(.*)</main>', page, re.S)
    return m.group(1)

def drop(html_, pattern):
    return re.sub(pattern, "", html_, flags=re.S)

def clean(body):
    body = drop(body, r'<nav class="essay-nav".*?</nav>\s*')
    body = drop(body, r'<nav class="pager".*?</nav>')
    body = drop(body, r'<aside class="cast".*?</aside>')
    body = drop(body, r'<svg class="watermark".*?</svg>')
    body = drop(body, r'<svg class="hero-bg".*?</svg>')
    body = drop(body, r'<p class="pdf-link">.*?</p>')
    body = drop(body, r'<p class="graph-link">.*?</p>')
    body = body.replace(' loading="lazy"', "")
    return body

def rewrite(body, slug):
    body = re.sub(r'\sid="([^"]+)"', lambda m: f' id="{slug}--{m.group(1)}"', body)
    def fix(m):
        href = html.unescape(m.group(1))
        if re.match(r'^(https?:|mailto:)', href):
            return m.group(0)
        path, _, frag = href.partition("#")
        target = path[:-5] if path.endswith(".html") else (slug if path == "" else None)
        if target in SLUGS:
            return f'href="#{target}--{frag or "chapter"}"'
        if target == "readings":
            return f'href="{SITE_URL}readings.html{"#" + frag if frag else ""}"'
        return f'href="{SITE_URL}{href}"'
    return re.sub(r'href="([^"]*)"', fix, body)

def poster_jpegs(tmp):
    """Full-resolution JPEG copies of the posters for the PDF (smaller than the PNGs, same pixels)."""
    out = {}
    for name in ("iqbal-poster", "pirsig-poster", "nasr-poster", "suhrawardi-poster"):
        src = ROOT / f"{name}.png"
        if src.exists():
            dst = pathlib.Path(tmp) / f"{name}.jpg"
            Image.open(src).convert("RGB").save(dst, quality=90, optimize=True)
            out[f"img/{name}.webp"] = dst.as_uri()
    return out

def main():
    with tempfile.TemporaryDirectory() as tmp:
        posters = poster_jpegs(tmp)
        toc, parts = [], []
        for slug, title in CHAPTERS:
            body = clean(main_of(slug))
            for webp, jpg in posters.items():
                body = body.replace(f'src="{webp}"', f'src="{jpg}"')
            secs = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', body, re.S)
            body = rewrite(body, slug)
            toc.append(f'<li class="ch"><a href="#{slug}--chapter">{html.escape(title)}</a></li>')
            if slug not in ("index", "thinkers"):
                for sid, stxt in secs:
                    text = re.sub(r"<[^>]+>", "", stxt).strip()
                    toc.append(f'<li class="sec"><a href="#{slug}--{sid}">{text}</a></li>')
            parts.append(f'<section class="chapter" id="{slug}--chapter" style="string-set:chapter \'{html.escape(title)}\'">{body}</section>')
        today = datetime.date.today().strftime("%B %-d, %Y")
        doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Philosophy and Knowledge, by Javed Alam</title>
<meta name="author" content="Javed Alam"></head><body>
<section class="titlepage"><h1>Philosophy and Knowledge</h1>
<p class="by">by Javed Alam</p>
<p class="epi">How does an account of the world relate to what it is like to live in it?</p>
<p class="ed">First edition, December 2026 · PDF edition generated {today}</p>
<p class="ed">{SITE_URL}</p></section>
<section class="contents"><h1>Contents</h1><ol class="pdf-toc">{"".join(toc)}</ol></section>
{"".join(parts)}
</body></html>'''
        HTML(string=doc, base_url=str(ROOT) + "/").write_pdf(
            OUT, stylesheets=[CSS(filename=str(ROOT / "pdf" / "print.css"))])
    from pypdf import PdfReader
    n = len(PdfReader(str(OUT)).pages)
    print(f"wrote {OUT.name}: {n} pages, {OUT.stat().st_size/1e6:.1f} MB")
    # Record the page count beside the home-page download link, then rebuild the site pages.
    idx = ROOT / "src" / "index.html"
    txt = idx.read_text(encoding="utf-8")
    new = re.sub(r"\((?:\d+|PDFPAGES) pages\)", f"({n} pages)", txt, count=1)
    if new != txt:
        idx.write_text(new, encoding="utf-8")
        build.main()

if __name__ == "__main__":
    main()
