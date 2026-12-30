#!/usr/bin/env python3
"""Adds the shared Zen navigation bar to the Zen section pages.

Run from the repository root after the section builders:  python3 tools/add_zen_nav.py
The bar is plain HTML and CSS (zen/nav.css), so it works without JavaScript and does not touch the
scroll-restore scripts. The tool is idempotent: an existing bar is replaced, never duplicated.

Section entrances (zen/z01..z05/index.html, zen/z06-koans.html, zen/z07/index.html):
  Previous section, Next section, Zen home (zen.html), Home (index.html).
  Order Z.01 ... Z.08; Z.08 has no next section, and Z.06 follows Z.05.
Individual pages and reference pages inside Z.01-Z.05, Z.07 and Z.08:
  Previous item, Next item (in reading order, references after the last item), the section entrance, Home.
The Z.06 koan experience (zen/z06-koan-experience.html) is left untouched.
"""
import pathlib, re, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- zen-nav:start -->", "<!-- zen-nav:end -->"
SECTIONS = [
    ("Z.01", "Origins and Evolution", "zen/z01/index.html"),
    ("Z.02", "Foundational Teachings", "zen/z02/index.html"),
    ("Z.03", "Mind and Consciousness", "zen/z03/index.html"),
    ("Z.04", "Direct Experience", "zen/z04/index.html"),
    ("Z.05", "Meditation and Zazen", "zen/z05/index.html"),
    ("Z.06", "Koans and Inquiry", "zen/z06-koans.html"),
    ("Z.07", "Zen Masters and Their Stories", "zen/z07/index.html"),
    ("Z.08", "Zen in Everyday Life", "zen/z08/index.html"),
]
ITEMS = {"z01": ("milestone", "Milestone"), "z02": ("teaching", "Teaching"), "z03": ("lab", "Experience"),
         "z04": ("lab", "Exercise"), "z05": ("page", "Practice"), "z07": ("story", "Story"),
         "z08": ("topic", "Topic")}

def rel(from_file, to):
    import os
    return os.path.relpath(ROOT / to, (ROOT / from_file).parent).replace("\\", "/")

def link(frm, to, text, cls, label=None):
    aria = f' aria-label="{html.escape(label)}"' if label else ""
    return f'<a class="{cls}" href="{rel(frm, to)}"{aria}>{text}</a>'

def bar(frm, parts, kind):
    return (f'{START}\n<nav class="zen-nav zen-nav-{kind}" aria-label="{"Zen sections" if kind == "section" else "Pages in this section"}">\n'
            + "\n".join(parts) + f'\n</nav>\n{END}')

def section_bar(frm, idx):
    parts = []
    if idx > 0:
        c, t, u = SECTIONS[idx - 1]
        parts.append(link(frm, u, f'<span aria-hidden="true">←</span> {c}', "zen-nav-prev", f"Previous section: {c} {t}"))
    else:
        parts.append('<span class="zen-nav-prev zen-nav-off" aria-hidden="true"></span>')
    parts.append(link(frm, "zen.html", "Zen home", "zen-nav-home", "Zen home"))
    parts.append(link(frm, "index.html", "Home", "zen-nav-home", "Home, the main page"))
    if idx < len(SECTIONS) - 1:
        c, t, u = SECTIONS[idx + 1]
        parts.append(link(frm, u, f'{c} <span aria-hidden="true">→</span>', "zen-nav-next", f"Next section: {c} {t}"))
    else:
        parts.append('<span class="zen-nav-next zen-nav-off" aria-hidden="true"></span>')
    return bar(frm, parts, "section")

def item_bar(frm, sec, pages, pos):
    parts = []
    if pos > 1:
        u, name = pages[pos - 1]
        parts.append(link(frm, u, f'<span aria-hidden="true">←</span> {html.escape(name)}', "zen-nav-prev", f"Previous: {name}"))
    else:
        parts.append('<span class="zen-nav-prev zen-nav-off" aria-hidden="true"></span>')
    parts.append(link(frm, f"zen/{sec}/index.html", sec.replace("z", "Z.") + " entrance", "zen-nav-home"))
    parts.append(link(frm, "index.html", "Home", "zen-nav-home", "Home, the main page"))
    if pos < len(pages) - 1:
        u, name = pages[pos + 1]
        parts.append(link(frm, u, f'{html.escape(name)} <span aria-hidden="true">→</span>', "zen-nav-next", f"Next: {name}"))
    else:
        parts.append('<span class="zen-nav-next zen-nav-off" aria-hidden="true"></span>')
    return bar(frm, parts, "item")

def title_of(path):
    s = path.read_text(encoding="utf-8")
    m = re.search(r'<div class="story-title"><h2>(.*?)</h2>', s, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else path.stem

def insert(path, nav, css_href):
    s = path.read_text(encoding="utf-8")
    s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", s, flags=re.S)
    css = f'<link rel="stylesheet" href="{css_href}" data-zen-nav>'
    if "data-zen-nav" not in s:
        if "</head>" in s:
            s = s.replace("</head>", css + "</head>", 1)
        else:
            s = s.replace("<main>", css + "<main>", 1)
    if "</footer>" in s:
        i = s.index("</footer>") + len("</footer>")
        s = s[:i] + "\n" + nav + s[i:]
    elif "</main>" in s:
        i = s.index("</main>")
        s = s[:i] + nav + "\n" + s[i:]
    else:
        raise SystemExit(f"no insertion point in {path}")
    path.write_text(s, encoding="utf-8")

count = 0
for idx, (code, title, u) in enumerate(SECTIONS):
    p = ROOT / u
    frm = u
    css = rel(frm, "zen/nav.css")
    insert(p, section_bar(frm, idx), css)
    count += 1

for sec, (prefix, label) in ITEMS.items():
    d = ROOT / "zen" / sec
    files = sorted(d.glob(f"{prefix}-*.html"))
    pages = [(f"zen/{sec}/{f.name}", f"{label} {int(f.stem.split('-')[1])}") for f in files]
    if (d / "references.html").exists():
        pages.append((f"zen/{sec}/references.html", "References"))
    seq = [(f"zen/{sec}/index.html", f"{sec.replace('z', 'Z.')} entrance")] + pages
    for pos in range(1, len(seq)):
        frm = seq[pos][0]
        insert(ROOT / frm, item_bar(frm, sec, seq, pos), rel(frm, "zen/nav.css"))
        count += 1
print("navigation added to", count, "pages")
