#!/usr/bin/env python3
"""Builds the static site from src/*.html fragments. Run: python3 build.py"""
import re, pathlib
ROOT = pathlib.Path(__file__).parent
SITE = "Philosophy and Knowledge"
BY = "by Javed Alam"
ESSAYS = [
 ("selfhood-myth-meaning", "1. Selfhood, myth, and meaning", "Jung, Pirsig, Campbell, Shah, Nietzsche, Iqbal, and the examined life."),
 ("knowledge-language-reality", "2. Knowledge, language, and reality", "Maps and territories: Sapir and Whorf, Korzybski, Lakoff and Johnson, Merlin Donald."),
 ("reason-revelation-experience", "3. Reason, revelation, and direct experience", "What a translation imports: rūḥ, nafs, psyche, prāṇa, qi; Iqbal's khudi and the Light Verse."),
 ("mathematics-physical-reality", "4. Mathematics and physical reality", "Poincaré, Hilbert, Gödel, Schrödinger's equation, Shannon, chaos, and simple rules."),
 ("pattern-form-wholeness", "5. Pattern, form, and wholeness", "Alexander's carpets, naqsh and remembrance, and three ways of seeing one carpet."),
 ("mind-matter-life", "6. Mind, matter, and life", "Bucke's cosmic consciousness, Donald on evolution, Schrödinger, Spinoza, Chalmers."),
]
OTHER = [("index","Home"),("thinkers","Thinker index"),("readings","Suggested readings")]

def nav(current):
    items = [f'<a href="index.html"{" aria-current=page" if current=="index" else ""}>Home</a>', "<hr>"]
    for slug, title, _ in ESSAYS:
        items.append(f'<a href="{slug}.html"{" aria-current=page" if current==slug else ""}>{title}</a>')
    items.append("<hr>")
    items.append(f'<a href="index.html#by-question">Enter by a question</a>')
    items.append(f'<a href="thinkers.html"{" aria-current=page" if current=="thinkers" else ""}>Thinker index</a>')
    items.append(f'<a href="readings.html"{" aria-current=page" if current=="readings" else ""}>Suggested readings</a>')
    return "\n".join(items)

def page(slug, title, desc, body):
    full = SITE + " " + BY if slug=="index" else f"{title} · {SITE}"
    pager = ""
    slugs = [e[0] for e in ESSAYS]
    if slug in slugs:
        i = slugs.index(slug)
        prev = f'<a href="{ESSAYS[i-1][0]}.html">← {ESSAYS[i-1][1]}</a>' if i>0 else '<a href="index.html">← Home</a>'
        nxt = f'<a href="{ESSAYS[i+1][0]}.html">{ESSAYS[i+1][1]} →</a>' if i<len(ESSAYS)-1 else '<a href="thinkers.html">Thinker index →</a>'
        pager = f'<nav class="pager" aria-label="Essay navigation">{prev}{nxt}</nav>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
<meta name="author" content="Javed Alam">
<meta name="theme-color" content="#fff8ee">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site"><div class="bar">
<a class="brand" href="index.html">{SITE}<span>{BY}</span></a>
<details class="menu"><summary aria-label="Open contents menu">Contents ▾</summary><nav aria-label="Site">
{nav(slug)}
</nav></details>
</div></header>
<main id="top">
{body}
{pager}
</main>
<footer class="site"><div>
<p>{SITE} {BY} · First edition, December 2026 · <a href="https://jalam1001.github.io/bio/">About the author</a> · <a href="thinkers.html">Thinker index</a> · <a href="readings.html">Readings</a> · <a href="#top">Back to top</a></p>
</div></footer>
</body>
</html>
'''

def strip_ids(html):
    html = re.sub(r'<h2[^>]*>Suggested readings</h2>', '', html)
    return re.sub(r'\sid="[^"]*"', '', html)

def main():
    descs = {s: d for s, _, d in ESSAYS}
    titles = {s: t for s, t, _ in ESSAYS}
    readings_parts = []
    for slug, title, desc in ESSAYS:
        body = (ROOT/"src"/f"{slug}.html").read_text()
        (ROOT/f"{slug}.html").write_text(page(slug, title, desc, body))
        m = re.search(r'<!--READINGS-->(.*?)<!--/READINGS-->', body, re.S)
        if m:
            readings_parts.append(f'<h2 id="r-{slug}"><a href="{slug}.html">{title}</a></h2>\n' + strip_ids(m.group(1)))
    for slug, title in OTHER:
        if slug == "readings":
            intro = (ROOT/"src"/"readings.html").read_text()
            body = intro + "\n".join(readings_parts)
        else:
            body = (ROOT/"src"/f"{slug}.html").read_text()
        d = {"index":"A personal philosophy repository: six connected essays on selfhood, language, revelation, mathematics, pattern, and consciousness, with a thinker index.",
             "thinkers":"Index of thinkers, linked to the passages where each appears.",
             "readings":"Suggested readings for each essay, with the question each helps answer."}[slug]
        (ROOT/f"{slug}.html").write_text(page(slug, title, d, body))
    p404 = page("404","Page not found","Page not found",'<h1>Page not found</h1><p>That page does not exist. Try the <a href="index.html">home page</a> or the <a href="thinkers.html">thinker index</a>.</p>')
    (ROOT/"404.html").write_text(p404.replace('<meta charset="utf-8">','<meta charset="utf-8">\n<base href="/philosophy-and-knowledge/">'))
    print("built")
if __name__ == "__main__":
    main()
