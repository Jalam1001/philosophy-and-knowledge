#!/usr/bin/env python3
"""Builds the search index for questions.html ("Start with a question").

Run from anywhere after build.py:  python3 tools/build_questions.py

Reads the built pages and writes data/questions_index.json: one entry per section
(a heading, an idea section, a comparison box or a chapter of the Tao Te Ching or
The Art of War) with its page, anchor, heading and a short excerpt of its text.
build.py inlines this file, data/graph.json and data/questions_curated.json into
questions.html, so the "Ask a question" box searches them in the browser only.
It also checks that every node and section named in data/questions_curated.json exists.
"""
import json, pathlib, re, sys
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build

PAGES = ["index"] + [e[0] for e in build.ESSAYS] + [p[0] for p in build.PROFILES] + [a[0] for a in build.ARTICLES] + ["thinkers", "readings"]
SKIP_IDS = {"top", "manuscript"}

def clean(s):
    return re.sub(r"\s+", " ", s).strip()

def page_title(soup, slug):
    h1 = soup.find("h1")
    return clean(h1.get_text(" ")) if h1 else slug

def excerpt(el, limit=320):
    parts = []
    en = el.find(class_="ttc-en") if hasattr(el, "find") else None
    if en is not None:
        el = en  # bilingual chapters: quote the English column
    for p in el.find_all(["p", "li", "blockquote"]):
        if p.find_parent(["svg", "nav"]) or "toc" in (p.find_parent(class_="toc") or {}).get("class", []) if p.find_parent(class_="toc") else False:
            continue
        if p.find_parent("svg"):
            continue
        t = clean(p.get_text(" "))
        if t:
            parts.append(t)
        if sum(len(x) for x in parts) > limit:
            break
    return clean(" ".join(parts))[:limit]

def sections_of(slug):
    soup = BeautifulSoup((ROOT / f"{slug}.html").read_text(encoding="utf-8"), "html.parser")
    main = soup.find("main") or soup
    for bad in main.find_all(["svg", "script", "nav"]):
        bad.decompose()
    title = page_title(main, slug)
    out, seen = [], set()
    heads = main.find_all(["h2", "h3", "h4"])
    for h in heads:
        anchor_el = h if h.get("id") else h.find_parent(attrs={"id": True})
        if h.get("id") and h.get("id").endswith("-h"):
            par = h.find_parent(attrs={"id": True})
            if par is not None and par.get("id") == h.get("id")[:-2]:
                anchor_el = par
        if anchor_el is None or anchor_el is main:
            continue
        aid = anchor_el.get("id")
        if aid in SKIP_IDS or aid in seen or anchor_el.name in ("main", "article", "body"):
            continue
        # text belonging to this heading: following siblings until the next heading of same or higher level
        level = int(h.name[1])
        chunk = BeautifulSoup("<div></div>", "html.parser").div
        if anchor_el is not h and anchor_el.name in ("section", "aside", "div", "article"):
            # the heading sits inside its own section: that section's text is the excerpt
            label = clean(h.get_text(" "))
            if label and aid not in seen:
                seen.add(aid)
                out.append({"p": slug, "a": aid, "h": label, "pt": title, "x": excerpt(anchor_el)})
            continue
        container = h
        for sib in container.next_siblings:
            if getattr(sib, "name", None) in ("h2", "h3", "h4") and int(sib.name[1]) <= level:
                break
            if getattr(sib, "name", None) in ("section", "aside") and sib.find(["h2", "h3", "h4"]) and anchor_el is h:
                break
            if getattr(sib, "name", None):
                chunk.append(BeautifulSoup(str(sib), "html.parser"))
        label = clean(h.get_text(" "))
        if not label:
            continue
        seen.add(aid)
        out.append({"p": slug, "a": aid, "h": label, "pt": title, "x": excerpt(chunk)})
    # comparison boxes and notes with their own id and aria-label
    for box in main.find_all(["aside", "section"], attrs={"id": True}):
        aid = box["id"]
        if aid in seen or aid in SKIP_IDS or box.find(["h2", "h3", "h4"]):
            continue
        label = box.get("aria-label")
        if not label:
            continue
        seen.add(aid)
        out.append({"p": slug, "a": aid, "h": clean(label), "pt": title, "x": excerpt(box)})
    return out

def main():
    index = []
    for slug in PAGES:
        if (ROOT / f"{slug}.html").exists():
            index += sections_of(slug)
    (ROOT / "data" / "questions_index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # checks
    graph = json.loads((ROOT / "data" / "graph.json").read_text(encoding="utf-8"))
    ids = {n["id"] for n in graph["nodes"]}
    cur = json.loads((ROOT / "data" / "questions_curated.json").read_text(encoding="utf-8"))
    problems, nq, used = [], 0, set()
    anchors = {}
    def has_anchor(href):
        path, _, frag = href.partition("#")
        if path not in anchors:
            anchors[path] = set(re.findall(r'\sid="([^"]+)"', (ROOT / path).read_text(encoding="utf-8"))) if (ROOT / path).exists() else None
        return anchors[path] is not None and (not frag or frag in anchors[path])
    for th in cur["themes"]:
        for q in th["questions"]:
            nq += 1
            if "node" in q:
                used.add(q["node"])
                if q["node"] not in ids:
                    problems.append(f"{q['id']}: missing node {q['node']}")
            for s in q.get("seeds", []):
                if s not in ids:
                    problems.append(f"{q['id']}: missing seed {s}")
            for _, href in q.get("sections", []):
                if not has_anchor(href):
                    problems.append(f"{q['id']}: bad link {href}")
    qnodes = {n["id"] for n in graph["nodes"] if n["t"] == "question"}
    missing = qnodes - used
    if missing:
        problems.append(f"question nodes not offered: {sorted(missing)}")
    print(f"questions index: {len(index)} sections from {len(PAGES)} pages; {nq} curated questions")
    if problems:
        print("PROBLEMS:", *problems, sep="\n  ")
        sys.exit(1)

if __name__ == "__main__":
    main()
