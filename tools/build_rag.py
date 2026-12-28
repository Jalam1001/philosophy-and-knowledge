#!/usr/bin/env python3
"""Builds the passage-level RAG index for the offline AI prototype (chat.html).

Run from anywhere after build.py:  python3 tools/build_rag.py

Reads the built pages and writes data/rag_chunks.json: short, self-contained passages
(about 450-750 characters, split at paragraph boundaries where possible), each with
  id  running number
  p   page slug            a   exact HTML anchor id on that page
  pt  page title           h   section heading
  t   clean English passage text
For the bilingual chapters (Tao Te Ching, The Art of War) only the English column is
indexed, prefixed with the chapter number and title, so English questions retrieve
cleanly. rag.js loads this file and ranks passages with BM25 in the browser.
The script checks that every p + ".html#" + a resolves to an id on the built page.
"""
import json, pathlib, re, sys
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build

PAGES = (["index"] + [e[0] for e in build.ESSAYS] + [p[0] for p in build.PROFILES]
         + [a[0] for a in build.ARTICLES] + ["thinkers", "readings", "questions"])

MIN_LEN, TARGET, MAX_LEN = 450, 620, 780
SKIP_TAGS = {"svg", "script", "style", "nav", "noscript", "button", "form", "input", "select", "textarea", "template"}
SKIP_CLASSES = {"toc", "cast", "essay-nav", "ttc-zh", "ch-nav", "ink-vig", "ink-hero", "ink-divider",
                "zh-orn", "col-label", "pager", "alpha", "pdf-link", "graph-link", "questions-link", "see-also"}
BLOCK_TAGS = {"p", "li", "blockquote", "dd", "dt", "figcaption", "pre", "td", "th"}
HEAD_TAGS = {"h1", "h2", "h3", "h4", "h5"}

def clean(s):
    s = s.replace("\u00a0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s

def classes(el):
    return set(el.get("class") or [])

def skip(el):
    if el.name in SKIP_TAGS:
        return True
    if classes(el) & SKIP_CLASSES:
        return True
    if el.name == "header" and "essay-band" in classes(el):
        return False
    return False

def text_of(el):
    """Visible text, leaving out decorative or skipped descendants and Chinese-only spans."""
    parts = []
    def rec(n):
        for c in n.children:
            if isinstance(c, NavigableString):
                parts.append(str(c))
            elif isinstance(c, Tag):
                if skip(c) or c.get("lang", "").startswith("zh") or "no-listen" in classes(c) and c.name != "aside":
                    parts.append(" ")
                    continue
                if c.name in ("br",):
                    parts.append(" ")
                rec(c)
                if c.name in BLOCK_TAGS or c.name in HEAD_TAGS:
                    parts.append(" ")
    rec(el)
    return clean("".join(parts))

def anchor_for(el, current):
    """Nearest id that a reader can jump to: the element's own id, or an ancestor's."""
    if el.get("id"):
        return el["id"]
    return current

def collect(slug):
    raw = (ROOT / f"{slug}.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "html.parser")
    main = soup.find("main") or soup.body
    h1 = soup.find("h1")
    title = text_of(h1) if h1 else slug
    ids = set(re.findall(r'\sid="([^"]+)"', raw))
    blocks = []  # [anchor, heading, text, kind]
    state = {"anchor": "top", "h2": "", "h3": ""}

    def label():
        return state["h3"] or state["h2"] or title

    def is_leaf_block(c):
        return c.name in BLOCK_TAGS and not any(d.name in BLOCK_TAGS for d in c.find_all(BLOCK_TAGS))

    def visit(el, inherited):
        for c in el.children:
            if not isinstance(c, Tag) or skip(c):
                continue
            own = c.get("id") if c.get("id") in ids else None
            # a chapter heading id such as ch-8-h sits inside <section id="ch-8">: link to the section
            if own and own.endswith("-h") and inherited == own[:-2]:
                own = inherited
            anchor = own or inherited
            if c.name in HEAD_TAGS:
                text = text_of(c)
                if c.name in ("h1", "h2"):
                    state["h2"], state["h3"] = text, ""
                else:
                    state["h3"] = text
                if own:
                    state["anchor"] = own
                elif anchor != "top" and (anchor != inherited or c.parent is not main):
                    state["anchor"] = anchor
                elif c.name in ("h1", "h2"):
                    state["anchor"] = anchor
                continue
            if slug == "thinkers" and c.name == "dt":
                if "letter" in classes(c):
                    state["h3"] = ""
                    continue
                state["anchor"] = own or state["anchor"]
                state["h3"] = text_of(c)
                blocks.append([state["anchor"], "Thinker index", text_of(c), "dt"])
                continue
            if is_leaf_block(c):
                t = text_of(c)
                if len(t) >= 2:
                    a = own or (anchor if anchor != inherited else None) or state["anchor"]
                    if slug == "thinkers":
                        a = state["anchor"]
                    blocks.append([a, label(), t, c.name])
                continue
            if own and c.name in ("section", "aside", "div", "article", "figure"):
                state["anchor"] = own
            visit(c, anchor)

    visit(main, "top")
    return title, blocks, ids

def split_long(text, limit=MAX_LEN):
    if len(text) <= limit:
        return [text]
    sents = re.split(r"(?<=[.!?][\"”’)])\s+|(?<=[.!?])\s+", text)
    out, cur = [], ""
    for s in sents:
        if cur and len(cur) + 1 + len(s) > TARGET + 80:
            out.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    # hard split anything still too long
    final = []
    for o in out:
        while len(o) > MAX_LEN + 120:
            cut = o.rfind(" ", 0, TARGET)
            final.append(o[:cut])
            o = o[cut:].strip()
        final.append(o)
    return final

def chunk_page(slug):
    title, blocks, ids = collect(slug)
    chunks = []
    cur = None  # dict

    def flush():
        nonlocal cur
        if cur and cur["parts"]:
            chunks.append(cur)
        cur = None

    # verse line breaks inside one sentence (Giles, Legge) appear as separate <p>;
    # join a block that starts in lower case to the block before it in the same section
    joined = []
    for b in blocks:
        if joined and b[3] == "p" and joined[-1][0] == b[0] and joined[-1][1] == b[1] and b[2][:1].islower():
            joined[-1][2] = joined[-1][2] + " " + b[2]
        else:
            joined.append(list(b))
    blocks = joined
    for a, h, t, kind in blocks:
        pieces = split_long(t)
        for piece in pieces:
            if cur is not None and cur["a"] == a and cur["h"] == h:
                joined = len(cur["text"]) + 1 + len(piece)
                if joined <= MAX_LEN or (len(cur["text"]) < 260 and joined <= MAX_LEN + 160):
                    cur["parts"].append(piece)
                    cur["text"] = (cur["text"] + " " + piece).strip()
                    if len(cur["text"]) >= TARGET:
                        flush()
                    continue
                # keep a short tail with the previous chunk if it fits loosely
                if len(piece) < 160 and joined <= MAX_LEN + 160:
                    cur["parts"].append(piece)
                    cur["text"] = (cur["text"] + " " + piece).strip()
                    flush()
                    continue
            flush()
            cur = {"a": a, "h": h, "parts": [piece], "text": piece}
    flush()

    # merge a short trailing chunk into the previous one of the same anchor
    merged = []
    for c in chunks:
        if merged and len(c["text"]) < 220 and merged[-1]["a"] == c["a"] and len(merged[-1]["text"]) + len(c["text"]) + 1 <= MAX_LEN + 200:
            merged[-1]["text"] += " " + c["text"]
        else:
            merged.append(c)
    out = []
    for c in merged:
        t = clean(c["text"])
        if len(t) < 40:
            continue
        a = c["a"] if c["a"] in ids else "top"
        out.append({"p": slug, "a": a, "pt": title, "h": c["h"], "t": t})
    return out, ids

def chapter_prefix(slug, chunks):
    """Bilingual chapters: start each chapter passage with 'Chapter N: title'."""
    if slug not in ("tao-te-ching", "art-of-war"):
        return chunks
    soup = BeautifulSoup((ROOT / f"{slug}.html").read_text(encoding="utf-8"), "html.parser")
    labels = {}
    for sec in soup.select("section.ttc-ch"):
        h = sec.find(["h3", "h2"])
        num = clean(" ".join(x for x in [h.find(string=True, recursive=False)] if x)) if h else ""
        zh = h.find(class_="zh-num") if h else None
        part = h.find(class_="part-label") if h else None
        label = num or (clean(h.get_text(" ")) if h else "")
        if part:
            label += " (" + clean(part.get_text(" ")) + ")"
        labels[sec["id"]] = label
    for c in chunks:
        if c["a"] in labels:
            lab = labels[c["a"]]
            book = "Tao Te Ching" if slug == "tao-te-ching" else "The Art of War"
            c["h"] = f"{book}, {lab}"
            if not c["t"].startswith(lab.split(" (")[0]):
                c["t"] = f"{book}, {lab}. " + c["t"]
    return chunks

def main():
    all_chunks = []
    problems = []
    per_page = {}
    for slug in PAGES:
        if not (ROOT / f"{slug}.html").exists():
            problems.append(f"missing page {slug}")
            continue
        chunks, ids = chunk_page(slug)
        chunks = chapter_prefix(slug, chunks)
        per_page[slug] = len(chunks)
        all_chunks += chunks
    for i, c in enumerate(all_chunks, 1):
        c["id"] = i
    all_chunks = [{"id": c["id"], "p": c["p"], "a": c["a"], "pt": c["pt"], "h": c["h"], "t": c["t"]} for c in all_chunks]
    # anchor check
    idcache = {}
    for c in all_chunks:
        f = ROOT / f"{c['p']}.html"
        if c["p"] not in idcache:
            idcache[c["p"]] = set(re.findall(r'\sid="([^"]+)"', f.read_text(encoding="utf-8"))) if f.exists() else set()
        if c["a"] not in idcache[c["p"]]:
            problems.append(f"bad anchor {c['p']}.html#{c['a']} (chunk {c['id']})")
    out = ROOT / "data" / "rag_chunks.json"
    out.write_text(json.dumps(all_chunks, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    lens = sorted(len(c["t"]) for c in all_chunks)
    print(f"rag chunks: {len(all_chunks)} from {len(per_page)} pages; file {out.stat().st_size/1024:.0f} KB")
    print("per page:", ", ".join(f"{k} {v}" for k, v in per_page.items()))
    if lens:
        print(f"length chars: min {lens[0]}, p10 {lens[len(lens)//10]}, median {lens[len(lens)//2]}, p90 {lens[9*len(lens)//10]}, max {lens[-1]}")
    if problems:
        print("PROBLEMS:", *problems, sep="\n  ")
        sys.exit(1)
    print("anchors: all resolve")

if __name__ == "__main__":
    main()
