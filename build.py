#!/usr/bin/env python3
"""Builds the static site from src/*.html fragments. Run: python3 build.py"""
import re, pathlib, json
ROOT = pathlib.Path(__file__).parent
SITE = "Philosophy and Knowledge"
BY = "by Javed Alam"
ESSAYS = [
 ("selfhood-myth-meaning", "selfhood", "1. Selfhood, myth, and meaning", "Jung, Pirsig, Campbell, Shah, Nietzsche, Iqbal, Camus, Sartre, and the examined life."),
 ("knowledge-language-reality", "language", "2. Knowledge, language, and reality", "Maps and territories: Sapir and Whorf, Korzybski, Lakoff and Johnson, Merlin Donald."),
 ("reason-revelation-experience", "reason", "3. Reason, revelation, and direct experience", "What a translation imports: rūḥ, nafs, psyche, prāṇa, qi; Iqbal's khudi; Vivekananda and Rajneesh on attention and breath."),
 ("mathematics-physical-reality", "math", "4. Mathematics and physical reality", "Poincaré, Hilbert, Gödel, Schrödinger's equation, Shannon, chaos, and simple rules."),
 ("pattern-form-wholeness", "pattern", "5. Pattern, form, and wholeness", "Alexander's carpets, naqsh and remembrance, and three ways of seeing one carpet."),
 ("mind-matter-life", "mind", "6. Mind, matter, and life", "Bucke's cosmic consciousness, Donald on evolution, Schrödinger, Spinoza, Chalmers."),
]
# Single-thinker essays that sit beside the six numbered essays (not part of their sequence).
PROFILES = [
 ("muhammad-iqbal", "selfhood", "Thinker essay: Muhammad Iqbal", "Muhammad Iqbal: From Indian Patriotism to Muslim Nationalism. Nietzsche, the Superman, and the Sufi ideal of human perfection, with Rumi, Ibn Arabi, and Teilhard de Chardin."),
 ("robert-pirsig", "selfhood", "Thinker essay: Robert M. Pirsig", "Robert M. Pirsig: A Life in Pursuit of Quality. From motorcycle maintenance to the Metaphysics of Quality: classical and romantic understanding, Dynamic and Static Quality, and the four levels of value."),
 ("suhrawardi", "reason", "Thinker page: Suhrawardi", "Suhrawardi (1154–1191): The Philosophy of Illumination. Light, consciousness, knowledge and the energy of life: the poster, a summary, and the complete article on the Light Verse, the Light of Lights, knowledge by presence, the imaginal world, and light in physics and biology."),
 ("seyyed-hossein-nasr", "reason", "Thinker page: Seyyed Hossein Nasr", "Seyyed Hossein Nasr: Sacred Knowledge, Universal Wisdom, and the Crisis of Modern Civilization. A summary, a poster, and two essays on sacred knowledge, perennial philosophy, Sufism, science and nature, and his Sufi commentary on the Tao Te Ching."),
 ("tao-te-ching", "reason", "Chapter: The Tao Te Ching", "The Tao Te Ching (Daodejing), the Classic of the Way and Virtue, ascribed to Laozi: the legend and the manuscripts, nine main ideas, and all eighty-one chapters in Chinese with James Legge's English translation. An editorial addition."),
 ("art-of-war", "reason", "Chapter: The Art of War", "The Art of War (Sunzi bingfa), the classic of strategy ascribed to Sunzi, read as philosophy: its author and the Yinqueshan slips, seven main ideas, comparisons with the Tao Te Ching, and all thirteen chapters in Chinese with Lionel Giles's English translation. An editorial addition."),
 ("chinese-classics", "reason", "Map: Chinese classics", "A node map of the Chinese classics group: the Tao Te Ching, Nasr's Sufi commentary on it, The Art of War and the I Ching, with their authors and interpreters and the ideas that link them. An editorial addition."),
 ("zen", "mind", "Section: Zen", "Zen: Experience, Explore, Understand. The supplied Zen landing page with eight permanent knowledge nodes, Z.01 Origins and Evolution to Z.08 Zen in Everyday Life, each with places for interactive experiences, a brief abstract, theoretical knowledge, open references, and assessment and reflection."),
]
# Essays that belong to a thinker page (listed under it in the menu; pager goes back to the thinker page).
ARTICLES = [
 ("suhrawardi-essay", "reason", "Essay: The complete article", "Shihab al-Din Yahya Suhrawardi (1154–1191). The Philosophy of Illumination: Light, Consciousness, Knowledge and the Energy of Life. The Light Verse, al-Ghazali, the Light of Lights, knowledge by presence, the imaginal world, Corbin and Nasr, and light in physics, photosynthesis, mitochondria and biological rhythms.", "suhrawardi"),
 ("nasr-essay", "reason", "Essay: Sacred Knowledge and Modern Civilization", "Seyyed Hossein Nasr: Sacred Knowledge, Traditional Wisdom, and the Crisis of Modern Civilization. Perennial philosophy, Knowledge and the Sacred, the three Muslim sages, Mulla Sadra, Sufism, science and nature, sacred art, AI, and a critical evaluation.", "seyyed-hossein-nasr"),
 ("nasr-tao-te-ching", "reason", "Essay: Nasr, Lao Tzu, and the Tao Te Ching", "Nasr, Lao Tzu, and the Tao Te Ching: A Sufi Commentary on the Tao Te Ching: The Way and Its Virtue (2025). The Tao as ultimate reality, wu wei and surrender, unity and multiplicity.", "seyyed-hossein-nasr"),
]
OTHER = [("index","Home"),("questions","Start with a question"),("thinkers","Thinker index"),("knowledge-graph","Knowledge graph"),("readings","Suggested readings")]
ICONS = {
    "selfhood": "<path d=\"M12 3.4c-3.9 0-7 3.1-7 7.5 0 3.5 1.7 6.6 3.7 8.3.9.8 2.3 1.4 3.3 1.4s2.4-.6 3.3-1.4c2-1.7 3.7-4.8 3.7-8.3 0-4.4-3.1-7.5-7-7.5z\"/>\n<ellipse cx=\"9.1\" cy=\"10.6\" rx=\"1.55\" ry=\"1.15\"/>\n<ellipse cx=\"14.9\" cy=\"10.6\" rx=\"1.55\" ry=\"1.15\"/>\n<path d=\"M12 11.1v2.6\"/>\n<path d=\"M10.2 16.15h3.6\"/>",
    "language": "<path d=\"M4 6.4 9.2 4.2l5.6 2.2L20 4.2v13.4l-5.2 2.2-5.6-2.2L4 19.8z\"/>\n<path d=\"M9.2 4.3v13.3M14.8 6.4v13.4\"/>\n<circle cx=\"12\" cy=\"12.2\" r=\"1.25\" fill=\"currentColor\" stroke=\"none\"/>",
    "reason": "<path d=\"M5.2 21V11.2C5.2 7 8.1 3.3 12 3.3s6.8 3.7 6.8 7.9V21\"/>\n<path d=\"M12 8.1c-1.85 1.45-2.75 2.85-2.75 4.45 0 1.85 2.75 2.65 2.75 2.65s2.75-.8 2.75-2.65c0-1.6-.9-3-2.75-4.45z\"/>\n<path d=\"M12 15.2v3.2M10.3 18.4h3.4\"/>",
    "math": "<path d=\"M18.6 5H6.1l7.4 7.1L6.1 19.2h12.5\"/>",
    "pattern": "<path d=\"M8.2 8.2h7.6v7.6H8.2z\"/>\n<path d=\"M12 4.6 19.4 12 12 19.4 4.6 12z\"/>\n<circle cx=\"12\" cy=\"12\" r=\"2.1\"/>",
    "mind": "<path d=\"M12.4 12.15c.15-1.55 1.55-2.05 2.45-1.25 1.25 1.15.55 3.4-1.3 4.2-2.55 1.15-5.15-.85-5.1-3.4.05-3.4 3.15-5.65 6.4-5.15 4.15.65 6.9 4.25 6.35 8.35C20.5 19.4 16 22.6 11.1 21.95\"/>",
}


# Main thinkers in each essay, linked to an existing section anchor.
THINKERS = {
 "selfhood-myth-meaning": [
  ("Carl Jung", "jung"),
  ("Joseph Campbell", "campbell"),
  ("Idries Shah", "shah"),
  ("Friedrich Nietzsche", "nietzsche-iqbal"),
  ("Muhammad Iqbal", "nietzsche-iqbal"),
  ("Albert Camus", "camus"),
  ("Jean-Paul Sartre", "sartre"),
  ("Robert M. Pirsig", "pirsig"),
  ("Arthur Schopenhauer", "schopenhauer"),
  ("G. I. Gurdjieff", "gurdjieff"),
  ("P. D. Ouspensky", "ouspensky"),
 ],
 "knowledge-language-reality": [
  ("Ludwig Wittgenstein", "wittgenstein"),
  ("Immanuel Kant", "wittgenstein"),
  ("Edward Sapir and Benjamin Lee Whorf", "sapir-whorf"),
  ("Alfred Korzybski", "korzybski"),
  ("Carlos Castaneda", "castaneda"),
  ("George Lakoff and Mark Johnson", "lakoff-johnson"),
  ("Merlin Donald", "donald"),
 ],
 "reason-revelation-experience": [
  ("Ibn Sina", "ibn-sina"),
  ("Al-Ghazali", "ghazali"),
  ("Ibn ʿArabi", "ibn-arabi"),
  ("Rumi", "rumi"),
  ("Laozi", "laozi"),
  ("Seyyed Hossein Nasr", "nasr"),
  ("Muhammad Iqbal", "iqbal"),
  ("Swami Vivekananda", "vivekananda"),
  ("Acharya Rajneesh (Osho)", "rajneesh"),
 ],
 "mathematics-physical-reality": [
  ("Henri Poincaré", "poincare"),
  ("David Hilbert", "hilbert"),
  ("Kurt Gödel", "godel"),
  ("Erwin Schrödinger", "schrodinger"),
  ("Claude Shannon", "shannon"),
  ("Mitchell Feigenbaum", "feigenbaum"),
  ("Stephen Wolfram", "wolfram"),
 ],
 "pattern-form-wholeness": [
  ("Christopher Alexander", "alexander"),
  ("Robert M. Pirsig", "three-readings"),
  ("Carl Jung", "three-readings"),
  ("Michael Levin", "levin"),
 ],
 "robert-pirsig": [
  ("Robert M. Pirsig", "young-scientist"),
  ("Sarah Vinke", "classroom"),
  ("Chris Pirsig", "phaedrus-chris"),
  ("Plato and Aristotle", "greek-excellence"),
  ("William James", "james"),
  ("Rumi and Ibn ʿArabi", "mystical"),
 ],
 "muhammad-iqbal": [
  ("Muhammad Iqbal", "iqbal-early"),
  ("Friedrich Nietzsche", "iqbal-nietzsche"),
  ("Ibn ʿArabi and al-Jili", "insan-al-kamil"),
  ("Rumi", "iqbal-rumi"),
  ("Pierre Teilhard de Chardin", "iqbal-teilhard"),
 ],
 "suhrawardi": [
  ("Suhrawardi", "suhrawardi-bio"),
  ("al-Ghazali", "s-quran"),
  ("Ibn ʿArabi and Rumi", "s-knowledge"),
  ("Henry Corbin and Seyyed Hossein Nasr", "s-knowledge"),
 ],
 "suhrawardi-essay": [
  ("Suhrawardi", "sx-early-life"),
  ("al-Ghazali", "sx-ghazali"),
  ("Plato and Avicenna", "sx-illumination"),
  ("Ibn ʿArabi and Rumi", "sx-ibn-arabi-rumi"),
  ("Henry Corbin and Seyyed Hossein Nasr", "sx-corbin-nasr"),
  ("Maxwell, Planck, Einstein", "sx-physics"),
  ("Peter Mitchell and Nick Lane", "sx-mitochondria"),
  ("Hamblin, Jeffery, Fosbury", "sx-photobiomodulation"),
  ("Martin Moore-Ede", "sx-rhythms"),
  ("Mulla Sadra", "sx-legacy"),
 ],
 "seyyed-hossein-nasr": [
  ("Seyyed Hossein Nasr", "nasr-bio"),
  ("Guénon, Schuon, Coomaraswamy", "s-perennial"),
  ("Ibn Sina, Suhrawardi, Ibn ʿArabi", "s-perennial"),
  ("Lao Tzu and Toshihiko Izutsu", "s-tao"),
 ],
 "nasr-essay": [
  ("Seyyed Hossein Nasr", "ne-early-life"),
  ("Guénon, Schuon, Coomaraswamy, Burckhardt", "ne-influences"),
  ("Ibn Sina", "ne-ibn-sina"),
  ("Suhrawardi", "ne-suhrawardi"),
  ("Ibn ʿArabi", "ne-ibn-arabi"),
  ("Mulla Sadra", "ne-mulla-sadra"),
  ("Rumi, Vivekananda, Gurdjieff, Ouspensky, Jung, Pirsig, James", "ne-thinkers"),
 ],
 "tao-te-ching": [
  ("Laozi", "legend"),
  ("Sima Qian", "legend"),
  ("Wang Bi", "manuscripts"),
  ("James Legge", "whole-book"),
  ("Gia-fu Feng and Jane English", "sources"),
  ("Seyyed Hossein Nasr", "connections"),
  ("Alfred Korzybski", "cmp-korzybski-laozi"),
  ("Ludwig Wittgenstein", "cmp-wittgenstein-laozi"),
  ("Robert M. Pirsig", "connections"),
 ],
 "chinese-classics": [
  ("Laozi", "cc-list-laozi"),
  ("Sunzi", "cc-list-sunzi"),
  ("Seyyed Hossein Nasr", "cc-list-nasr"),
  ("Toshihiko Izutsu", "cc-list-izutsu"),
  ("Wang Bi", "cc-list-wangbi"),
  ("James Legge", "cc-list-legge"),
  ("Lionel Giles", "cc-list-giles"),
 ],
 "art-of-war": [
  ("Sunzi", "attribution"),
  ("Cao Cao", "structure"),
  ("Lionel Giles", "whole-book"),
  ("Laozi", "connections"),
 ],
 "nasr-tao-te-ching": [
  ("Seyyed Hossein Nasr", "nt-book"),
  ("Toshihiko Izutsu", "nt-book"),
  ("Mohammad H. Faghfoory", "nt-book"),
  ("Lao Tzu", "nt-ultimate"),
  ("Ibn ʿArabi", "nt-ultimate"),
 ],
 "mind-matter-life": [
  ("Richard Maurice Bucke", "bucke"),
  ("Merlin Donald", "bucke-donald"),
  ("James H. Austin", "austin"),
  ("Erwin Schrödinger", "schrodinger-life"),
  ("Baruch Spinoza", "spinoza"),
  ("Albert Einstein", "spinoza"),
  ("David Chalmers", "chalmers"),
 ],
}

def icon(key, cls="icon"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[key]}</svg>')


def nav(current):
    items = [f'<a href="index.html"{" aria-current=page" if current=="index" else ""}>Home</a>', "<hr>"]
    for slug, key, title, _ in ESSAYS:
        cur = " aria-current=page" if current==slug else ""
        href_ = "art-of-war/index.html" if slug == "art-of-war" else f"{slug}.html"
        nav_title = "The Art of War" if slug == "art-of-war" else title
        items.append(f'<a class="e-{key}" href="{href_}"{cur}>{icon(key)}{nav_title}</a>')
    for slug, key, title, _ in PROFILES:
        cur = " aria-current=page" if current==slug else ""
        href_ = "art-of-war/index.html" if slug == "art-of-war" else f"{slug}.html"
        nav_title = "The Art of War" if slug == "art-of-war" else title
        items.append(f'<a class="e-{key}" href="{href_}"{cur}>{icon(key)}{nav_title}</a>')
        for aslug, akey, atitle, _, parent in ARTICLES:
            if parent == slug:
                cur = " aria-current=page" if current==aslug else ""
                items.append(f'<a class="e-{akey} sub" href="{aslug}.html"{cur}>{atitle}</a>')
    items.append("<hr>")
    items.append(f'<a href="questions.html"{" aria-current=page" if current=="questions" else ""}>Start with a question</a>')
    items.append(f'<a href="index.html#by-question">Enter by a question</a>')
    items.append(f'<a href="thinkers.html"{" aria-current=page" if current=="thinkers" else ""}>Thinker index</a>')
    items.append(f'<a href="knowledge-graph.html"{" aria-current=page" if current=="knowledge-graph" else ""}>Knowledge graph</a>')
    items.append(f'<a href="readings.html"{" aria-current=page" if current=="readings" else ""}>Suggested readings</a>')
    return "\n".join(items)


def inject_sticky_toc(body):
    m = re.search(r'<div class="toc">(?:<p>(.*?)</p>)?.*?<ol>(.*?)</ol>', body, re.S)
    if not m:
        raise SystemExit("toc ol missing")
    label = m.group(1) or "In this essay"
    ol = m.group(2).strip()
    nav = (
        '<nav class="essay-nav" aria-label="Essay sections">'
        '<div class="essay-nav-inner"><details>'
        f'<summary>{label}</summary>'
        f'<ol>{ol}</ol>'
        '</details></div></nav>\n'
    )
    close = "</header>"
    i = body.find(close)
    if i < 0:
        raise SystemExit("essay-band header missing")
    return body[: i + len(close)] + "\n" + nav + body[i + len(close) :]

def inject_cast(body, slug):
    people = THINKERS[slug]
    items = "".join(f'<li><a href="#{a}">{name}</a></li>' for name, a in people)
    panel = (
        '<aside class="cast" aria-labelledby="cast-h">'
        f'<p class="tag" id="cast-h">Thinkers {"on this page" if "<p>On this page</p>" in body else "in this essay"}</p>'
        f'<ul>{items}</ul></aside>\n'
    )
    m = re.search(r'<div class="toc">.*?</div>', body, re.S)
    if not m:
        raise SystemExit(f"toc missing for {slug}")
    return body[: m.end()] + "\n" + panel + body[m.end() :]

def wrap_essay_band(body, key):
    m = re.search(r'(<p class="kicker">.*?</p>\s*<h1>.*?</h1>(?:\s*<p class="question">.*?</p>)?)', body, re.S)
    if not m:
        raise SystemExit(f"essay band wrap failed for {key}")
    wrapped = f'<header class="essay-band">{icon(key, "watermark")}<div class="essay-head">{m.group(1)}</div></header>'
    return body[:m.start()] + wrapped + body[m.end():]

def inject_card_icons(body):
    for slug, key, _, _ in ESSAYS:
        tag = f'<li class="e-{key}">'
        if tag in body:
            body = body.replace(tag, tag + icon(key), 1)
    return body

def page(slug, title, desc, body, bodyclass=""):
    full = SITE + " " + BY if slug=="index" else f"{title} · {SITE}"
    pager = ""
    slugs = [e[0] for e in ESSAYS]
    if slug in slugs:
        i = slugs.index(slug)
        prev = f'<a href="{ESSAYS[i-1][0]}.html">← {ESSAYS[i-1][2]}</a>' if i>0 else '<a href="index.html">← Home</a>'
        nxt = f'<a href="{ESSAYS[i+1][0]}.html">{ESSAYS[i+1][2]} →</a>' if i<len(ESSAYS)-1 else '<a href="thinkers.html">Thinker index →</a>'
        pager = f'<nav class="pager" aria-label="Essay navigation">{prev}{nxt}</nav>'
    profiles = [p[0] for p in PROFILES]
    if slug in profiles:
        pager = ('<nav class="pager" aria-label="Essay navigation">'
                 '<a href="thinkers.html">← Thinker index</a><a href="readings.html">Suggested readings →</a></nav>')
    articles = [a[0] for a in ARTICLES]
    if slug in articles:
        a = ARTICLES[articles.index(slug)]
        sib = [x for x in ARTICLES if x[4] == a[4] and x[0] != slug]
        ptitle = next(p[2] for p in PROFILES if p[0] == a[4]).split(": ", 1)[-1]
        nxt = f'<a href="{sib[0][0]}.html">{sib[0][2].split(": ", 1)[-1]} →</a>' if sib else '<a href="thinkers.html">Thinker index →</a>'
        pager = f'<nav class="pager" aria-label="Essay navigation"><a href="{a[4]}.html">← {ptitle}</a>{nxt}</nav>'
        profiles = profiles + articles
    cls = f' class="{bodyclass}"' if bodyclass else ""
    listen_btns = (
        '<div class="bar-actions">'
        '<button type="button" class="listen" id="listen" hidden aria-label="Listen to this page" aria-pressed="false">Listen</button>'
        '<button type="button" class="listen-stop" id="listen-stop" hidden aria-label="Stop reading">Stop</button>'
        )
    listen_script = '<script src="listen.js" defer></script>\n'
    chrome = ""
    tail = ""
    sw_script = SW_REGISTER
    extra_script = '<script src="knowledge-graph.js" defer></script>\n' if slug == "knowledge-graph" else ""
    if slug == "questions":
        extra_script = '<script src="questions.js" defer></script>\n'
    if slug == "chat":
        extra_script = '<script src="rag.js" defer></script>\n<script src="chat.js" defer></script>\n'
    if slug in slugs or slug in profiles or slug in ("thinkers", "readings", "knowledge-graph", "questions"):
        chrome += '<a class="to-top" href="#top">Top</a>\n'
    if slug in slugs or slug in profiles:
        chrome = '<div class="progress" aria-hidden="true"></div>\n' + chrome
        tail += ('<script>(()=>{const d=document.querySelector(".essay-nav details");'
                 'if(!d)return;d.addEventListener("click",e=>{if(e.target.closest("a"))d.removeAttribute("open")});})();</script>\n')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
<meta name="author" content="Javed Alam">
<meta name="theme-color" content="#fff8ee">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400;1,8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="img/icon-192.png">
</head>
<body{cls}>
{chrome}<header class="site"><div class="bar">
<a class="brand" href="index.html">{SITE}<span>{BY}</span></a>
{listen_btns}<details class="menu"><summary aria-label="Open contents menu">Contents ▾</summary><nav aria-label="Site">
{nav(slug)}
</nav></details></div>
</div></header>
<main id="top">
{body}
{pager}
</main>
<footer class="site"><div>
<p>{SITE} {BY} · First edition, December 2026 · <a href="https://jalam1001.github.io/bio/">About the author</a> · <a href="philosophy-and-knowledge.pdf">PDF edition</a> · <a href="thinkers.html">Thinker index</a> · <a href="knowledge-graph.html">Knowledge graph</a> · <a href="readings.html">Readings</a> · <a href="#top">Back to top</a></p>
</div></footer>
{listen_script}{extra_script}{tail}{sw_script}</body>
</html>
'''

# Progressive Web App shell (experimental prototype): registered softly, only on https or localhost,
# and never allowed to break a page if registration fails (for example on file:// or a preview host).
SW_REGISTER = ('<script>if("serviceWorker" in navigator&&(location.protocol==="https:"||'
               'location.hostname==="localhost"||location.hostname==="127.0.0.1")){'
               'addEventListener("load",function(){navigator.serviceWorker.register("sw.js").catch(function(){})})}'
               '</script>\n')

def strip_ids(html):
    html = re.sub(r'<h2[^>]*>(?:Suggested readings|References and readings)</h2>', '', html)
    return re.sub(r'\sid="[^"]*"', '', html)

def questions_body():
    """questions.html: the curated question list (works without JavaScript) and the inlined data."""
    import html as _h
    body = (ROOT/"src"/"questions.html").read_text(encoding="utf-8")
    graph = json.loads((ROOT/"data"/"graph.json").read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in graph["nodes"]}
    cur = json.loads((ROOT/"data"/"questions_curated.json").read_text(encoding="utf-8"))
    out = []
    for th in cur["themes"]:
        out.append(f'<section class="qd-theme" aria-labelledby="theme-{th["id"]}">')
        out.append(f'<h3 id="theme-{th["id"]}">{_h.escape(th["title"])}</h3>')
        out.append('<ul class="qd-qlist">')
        for q in th["questions"]:
            if "node" in q:
                n = nodes[q["node"]]
                label, desc, href = n["l"], n["d"], n["h"]
                tag = n.get("sub", "Question")
            else:
                label, desc, href, tag = q["q"], q["d"], (q["sections"][0][1] if q.get("sections") else "questions.html"), "Editorial question"
            links = "".join(f' <a href="{_h.escape(s[1])}">{_h.escape(s[0])}</a>;' for s in q.get("sections", [])[:3]).rstrip(";")
            fallback = f'<noscript><p class="small">Start at <a href="{_h.escape(href)}">{_h.escape(label if "node" in q else q["sections"][0][0])}</a>{("." if not links else "; also:" + links + ".")}</p></noscript>'
            out.append(f'<li><a class="qd-qbtn" href="#q={_h.escape(q["id"])}" data-q="{_h.escape(q["id"])}">{_h.escape(label)}</a>'
                       f'<span class="qd-qdesc">{_h.escape(desc)}</span><span class="qd-qtag">{_h.escape(tag)}</span>{fallback}</li>')
        out.append('</ul>')
        out.append('</section>')
    body = body.replace("<!--QUESTIONS-LIST-->", "\n".join(out))
    def block(id_, path):
        data = (ROOT/path).read_text(encoding="utf-8").replace("</", "<\\/")
        return f'<script type="application/json" id="{id_}">{data}</script>'
    data = "\n".join([block("qd-graph", "data/graph.json"), block("qd-curated", "data/questions_curated.json"), block("qd-sections", "data/questions_index.json")])
    body = body.replace("<!--QUESTIONS-DATA-->", data)
    return body

def main():
    readings_parts = []
    for slug, key, title, desc in ESSAYS:
        body = (ROOT/"src"/f"{slug}.html").read_text()
        body = wrap_essay_band(body, key)
        body = inject_sticky_toc(body)
        body = inject_cast(body, slug)
        (ROOT/f"{slug}.html").write_text(page(slug, title, desc, body, f"essay e-{key}"))
        m = re.search(r'<!--READINGS-->(.*?)<!--/READINGS-->', body, re.S)
        if m:
            r_href = "art-of-war/index.html" if slug == "art-of-war" else f"{slug}.html"
            r_title = "The Art of War" if slug == "art-of-war" else title
            readings_parts.append(f'<h2 id="r-{slug}"><a href="{r_href}">{r_title}</a></h2>\n' + strip_ids(m.group(1)))
    for slug, key, title, desc in PROFILES + [a[:4] for a in ARTICLES]:
        body = (ROOT/"src"/f"{slug}.html").read_text()
        if slug != "zen":  # the Zen landing page keeps its own supplied heading and layout
            body = wrap_essay_band(body, key)
            body = inject_sticky_toc(body)
            body = inject_cast(body, slug)
        (ROOT/f"{slug}.html").write_text(page(slug, title, desc, body, f"essay e-{key} profile" + (" zen-body" if slug == "zen" else "")))
        m = re.search(r'<!--READINGS-->(.*?)<!--/READINGS-->', body, re.S)
        if m:
            r_href = "art-of-war/index.html" if slug == "art-of-war" else f"{slug}.html"
            r_title = "The Art of War" if slug == "art-of-war" else title
            readings_parts.append(f'<h2 id="r-{slug}"><a href="{r_href}">{r_title}</a></h2>\n' + strip_ids(m.group(1)))
    for slug, title in OTHER:
        if slug == "readings":
            intro = (ROOT/"src"/"readings.html").read_text()
            body = intro + "\n".join(readings_parts)
        elif slug == "knowledge-graph":
            body = (ROOT/"src"/"knowledge-graph.html").read_text()
            data = (ROOT/"data"/"graph.json").read_text(encoding="utf-8").replace("</", "<\\/")
            body = body.replace("<!--GRAPH-JSON-->", f'<script type="application/json" id="graph-data">{data}</script>')
            body = body.replace("<!--GRAPH-INDEX-->", (ROOT/"src"/"knowledge-graph-index.html").read_text(encoding="utf-8"))
        elif slug == "questions":
            body = questions_body()
        else:
            body = (ROOT/"src"/f"{slug}.html").read_text()
        if slug == "index":
            body = inject_card_icons(body)
        d = {"index":"A personal philosophy repository: six connected essays on selfhood, language, revelation, mathematics, pattern, and consciousness, with a thinker index.",
             "thinkers":"Index of thinkers, linked to the passages where each appears.",
             "readings":"Suggested readings for each essay, with the question each helps answer.",
             "questions":"Start with a question: curated questions grouped by theme, and a browser-only question box that finds the thinkers, works, concepts and passages of the book that bear on a question.",
             "knowledge-graph":"An interactive knowledge graph of the whole book: essays, questions, thinkers, works, and concepts, joined by the connections the book itself draws."}[slug]
        bclass = {"index":"home","thinkers":"thinkers-page","readings":"readings-page","knowledge-graph":"graph-page","questions":"questions-page"}[slug]
        (ROOT/f"{slug}.html").write_text(page(slug, title, d, body, bclass))
    # chat.html: the offline AI prototype (web only; not part of the PDF edition)
    chat_body = (ROOT/"src"/"chat.html").read_text(encoding="utf-8")
    (ROOT/"chat.html").write_text(page("chat", "Ask the book (AI prototype)",
        "Experimental prototype: ask a question, see the passages of the book that bear on it, and optionally let a small language model running in your browser write an answer from those passages.",
        chat_body, "chat-page"))
    p404 = page("404","Page not found","Page not found",'<h1>Page not found</h1><p>That page does not exist. Try the <a href="index.html">home page</a> or the <a href="thinkers.html">thinker index</a>.</p>')
    (ROOT/"404.html").write_text(p404.replace('<meta charset="utf-8">','<meta charset="utf-8">\n<base href="/philosophy-and-knowledge/">'))
    print("built")
if __name__ == "__main__":
    main()
