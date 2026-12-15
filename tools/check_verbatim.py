#!/usr/bin/env python3
"""Checks that the supplied manuscripts (Nasr, Suhrawardi) appear verbatim on the built pages.

Run after build.py:  python3 tools/check_verbatim.py
For each manuscript in manuscripts/ it lists the text blocks (headings, paragraphs, list items, quotations)
in order, with their inline markup (em, i, strong, links), and compares them with the blocks inside the
page's .manuscript container (plus the page title, which the build moves into the page header).
Figure captions and the closing footer (shown as .ms-foot) count as blocks; inline SVG figures are compared
element for element.
Ids added for navigation are ignored. Exits 1 on any difference.
"""
import re, sys, pathlib
from bs4 import BeautifulSoup
ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOCK = ["h1", "h2", "h3", "p", "li", "blockquote", "div", "figcaption", "footer"]
DIV_OK = {"subtitle", "sub", "ms-foot"}
PAIRS = [("manuscripts/nasr-summary.html", "seyyed-hossein-nasr.html"),
         ("manuscripts/nasr-essay.html", "nasr-essay.html"),
         ("manuscripts/nasr-tao-te-ching.html", "nasr-tao-te-ching.html"),
         ("manuscripts/suhrawardi_summary.html", "suhrawardi.html"),
         ("manuscripts/suhrawardi.html", "suhrawardi-essay.html")]

def norm(s):
    return re.sub(r"\s+", " ", s).strip()

def inner(el):
    h = el.decode_contents()
    h = re.sub(r'\s(id|class|rel)="[^"]*"', "", h)
    return norm(h)

def svgs(root):
    return [norm(str(x)) for x in root.find_all("svg")]

def leaves(root):
    out = []
    for el in root.find_all(BLOCK):
        if el.find(BLOCK):
            continue
        if el.name == "div" and not DIV_OK & set(el.get("class") or []):
            continue
        t = inner(el)
        if t:
            out.append(t)
    return out

bad = 0
for ms, page in PAIRS:
    src = BeautifulSoup((ROOT / ms).read_text(encoding="utf-8"), "lxml")
    for junk in src.find_all(["style", "title", "meta", "script"]):
        junk.decompose()
    a = leaves(src.body or src)
    sa = svgs(src.body or src)
    out = BeautifulSoup((ROOT / page).read_text(encoding="utf-8"), "lxml")
    band = out.select_one("header.essay-band")
    b = [inner(band.find("h1"))]
    q = band.select_one("p.question")
    if q is not None:
        b.append(inner(q))
    sb = []
    for m in out.select("main .manuscript"):
        b += leaves(m)
        sb += svgs(m)
    if sa != sb:
        bad += 1
        print(f"DIFF {page}: inline SVG figures differ ({len(sa)} in the manuscript, {len(sb)} on the page)")
    elif a == b:
        words = sum(len(re.sub(r"<[^>]+>", " ", x).split()) for x in a)
        print(f"OK  {page}: {len(a)} blocks, {words} words" + (f", {len(sa)} SVG figures" if sa else "") + f" identical to {ms}")
    else:
        bad += 1
        print(f"DIFF {page} vs {ms}: {len(a)} vs {len(b)} blocks")
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                print("  first difference at block", i); print("  manuscript:", x[:300]); print("  page:      ", y[:300]); break
        else:
            print("  extra blocks:", (a[len(b):] or b[len(a):])[:3])
sys.exit(1 if bad else 0)
