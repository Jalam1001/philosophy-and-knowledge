#!/usr/bin/env python3
"""Builds the knowledge graph of the book from the *built* HTML pages and the curated data file.

Run from anywhere:  python3 tools/build_graph.py      (add --no-site to skip the final site rebuild)

Inputs
  data/graph_curated.json         hand-curated: concepts, works, typed edges (each with a "why"), relations, display names
  the built pages                 index.html, thinkers.html and every essay page (so run build.py first)
  build.py                        the page lists ESSAYS, PROFILES (thinker essays / thinker pages) and ARTICLES
Outputs
  data/graph.json                 the whole graph (nodes, edges, precomputed layouts), inlined into knowledge-graph.html
  src/knowledge-graph-index.html  plain-text index of every node and its connections (no-JS fallback, Listen)
  img/knowledge-graph.svg / .png  static picture of the whole graph
and finally re-runs build.py so the page picks the new files up.

Where each part comes from
  essays            build.ESSAYS (guiding question from the home-page cards), build.PROFILES and build.ARTICLES
  thinkers          every entry of thinkers.html ("see ..." entries become aliases of their target)
  questions         the guiding questions (curated) and every "Enter through a question" card on the home page
  concepts, works   data/graph_curated.json; each is checked against the text at its anchor and at each "also" anchor
  appears in        links in a thinker's Thinker-index entry (sections of an essay)
  compared          every "New comparison" box (thinkers named in it, plus index entries that link to it), and
                    curated comparisons drawn in the essays (typed edges)
  thinker essay     profile_subjects: a thinker to the pages about them
  cross-linked      internal links between essay pages (counted from the body text)
  develops/treated  the curated concept file (people, anchor, also), and concept-to-concept relations
  typed edges       influenced (documented only), wrote, translated, commentary on, wrote about, discusses,
                    part of, distinguished from, worked with, related: data/graph_curated.json "typed_edges"
  opens into/names  the home-page question cards: their link target, and thinkers named in their one-line text
Every edge gets a one-line "why" (curated, or generated from its source). Every node link and edge reference is
checked against the ids present in the built pages; the script stops if one is missing.
"""
import re, json, html, pathlib, math, sys, itertools, collections
from bs4 import BeautifulSoup
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
SRC = ROOT / "src"
DATA = ROOT / "data"
CONC = json.loads((DATA / "graph_curated.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT)); import build as SITE
SKIP_PAGES = {"index.html", "thinkers.html", "readings.html", "404.html", "knowledge-graph.html"}
W, H = 1300, 1000          # landscape layout space
PW, PH = 1000, 1450         # portrait layout space (phones held upright)

def soup(page):
    return BeautifulSoup((ROOT / page).read_text(encoding="utf-8"), "lxml")

def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()

def text_of(el):
    return norm(el.get_text(" "))

_pages = {}
def page_soup(p):
    if p not in _pages:
        _pages[p] = soup(p)
    return _pages[p]

def ids_of(p):
    return {e["id"] for e in page_soup(p).find_all(id=True)}

def section_text(page, anchor):
    """Text of the section that starts at #anchor (heading: up to the next heading of the same or higher level)."""
    s = page_soup(page)
    if anchor == "":
        # a whole standalone page (e.g. zen/z06-koans.html), linked without a fragment
        return text_of(s.body or s)
    el = s.find(id=anchor)
    if el is None:
        return None
    if re.fullmatch(r"h[1-6]", el.name):
        lvl = int(el.name[1]); parts = [text_of(el)]
        for sib in el.find_next_siblings():
            if re.fullmatch(r"h[1-6]", sib.name) and int(sib.name[1]) <= lvl:
                break
            parts.append(text_of(sib))
        return " ".join(parts)
    return text_of(el)

# ---------------------------------------------------------------- essays
idx = page_soup("index.html")
nodes, edges = {}, []

def add_node(id, type, label, desc, href, **kw):
    assert id not in nodes, id
    nodes[id] = dict(id=id, t=type, l=label, d=desc, h=href, **kw)

card_q = {}
for li in idx.select("ol.cards.essays li"):
    a = li.find("a", class_="t"); card_q[a["href"]] = text_of(li.find("p"))
essay_order = []
for slug, key, title, desc in SITE.ESSAYS:
    m = re.match(r"(\d)\. (.*)", title)
    add_node("essay:" + slug, "essay", f"Essay {m.group(1)}: {m.group(2)}", card_q.get(slug + ".html", ""), slug + ".html", key=key,
             page=slug + ".html", profile=False, short=m.group(2), num=int(m.group(1)))
    essay_order.append("essay:" + slug)
for slug, key, title, desc in SITE.PROFILES:
    sub = page_soup(slug + ".html").select_one("p.question")
    kind, name = title.split(": ", 1)          # "Thinker essay" / "Thinker page"
    add_node("essay:" + slug, "essay", title, text_of(sub) if sub else "", slug + ".html", key=key, page=slug + ".html", profile=True,
             short=name, num=None, sub=kind, kind=kind.lower(), sl=name.split()[-1] + (" page" if kind == "Thinker page" else " essay"))
    essay_order.append("essay:" + slug)
for slug, key, title, desc, parent in SITE.ARTICLES:
    h1 = page_soup(slug + ".html").select_one("header.essay-band h1")
    pname = next(p[2] for p in SITE.PROFILES if p[0] == parent).split(": ", 1)[1].split()[-1]
    name = title.split(": ", 1)[1]
    add_node("essay:" + slug, "essay", f"Essay on {pname}: {name}", text_of(h1), slug + ".html", key=key, page=slug + ".html", profile=True,
             short=name, num=None, sub=f"Essay on {pname}", kind=f"essay on {pname}", parent="essay:" + parent,
             sl=pname + ": " + ("Tao Te Ching" if "Tao" in name else "full article" if "complete article" in name else name.split(" and ")[0].split(",")[0]))
    essay_order.append("essay:" + slug)
page_to_essay = {nodes[i]["page"]: i for i in essay_order}

# ---------------------------------------------------------------- thinkers
disp = CONC["display"]
def default_display(name):
    name = re.sub(r"\s*\(.*?\)\s*", " ", name).strip()
    m = re.match(r"^([^,]+), (.+)$", name)
    if m and " and " not in name.split(",")[0]:
        return f"{m.group(2)} {m.group(1)}".strip()
    return name

kinds = CONC["index_kinds"]
def kind_of(tid):
    for k in ("work", "term", "school", "figure", "scientist"):
        if tid in kinds[k]: return k
    return "person"

tsoup = page_soup("thinkers.html")
entries = {}
aliases = {}
for dt in tsoup.select("dl.thinkers dt[id^=t-]"):
    tid = dt["id"][2:]; dd = dt.find_next_sibling("dd")
    small = dd.find("span", class_="small")
    see = small.find("a", href=re.compile(r"^#t-")) if small and small.get_text().strip().lower().startswith("see") else None
    links = [(text_of(a), a["href"]) for a in dd.find_all("a") if re.match(r"^[a-z\-]+\.html#?", a["href"]) and a.parent.name != "span"]
    links = [(t, h) for t, h in links]
    entries[tid] = dict(id=tid, name=text_of(dt), small=text_of(small) if small else "", links=links, see=see["href"][3:] if see else None)
for tid, e in entries.items():
    if e["see"]:
        aliases[tid] = e["see"]
# fold alias links and names into the target
for al, target in aliases.items():
    t = entries[target]
    t["links"] = t["links"] + [l for l in entries[al]["links"] if l not in t["links"]]
    t.setdefault("also", []).append(entries[al]["name"])

merge = CONC.get("merge_index", {})
tk_type = {"person": "thinker", "figure": "thinker", "school": "thinker", "work": "work", "term": "concept", "scientist": "thinker"}
sub_label = {"person": "Thinker", "figure": "Figure", "school": "School or order", "work": "Work", "term": "Term", "scientist": "Scientist"}
thinker_ids = []
for tid, e in entries.items():
    if tid in aliases or tid in merge:
        continue
    k = kind_of(tid)
    label = disp.get(tid) or default_display(e["name"])
    d = e["small"]
    if e.get("also"): d = (d + " Also indexed as " + ", ".join(e["also"]) + ".").strip()
    add_node("t:" + tid, tk_type[k], label, d, f"thinkers.html#t-{tid}", sub=sub_label[k], idx=tid)
    thinker_ids.append(tid)

# The Art of War has one entry: the illustrated landing page. Node IDs are unchanged.
if "t:art-of-war" in nodes:
    nodes["t:art-of-war"]["h"] = "art-of-war/index.html"
if "essay:art-of-war" in nodes:
    nodes["essay:art-of-war"]["l"] = "The Art of War: full text (Chinese and English)"
    nodes["essay:art-of-war"]["short"] = "The Art of War: full text"

# ---------------------------------------------------------------- concepts (curated, verified)
problems = []
COMPANION = "https://jalam1001.github.io/the-energy-of-life/"   # the only external site nodes may link to (checked by the crawler)
SUB_OF_TYPE = {"concept": "Concept", "text": "Religious text", "mechanism": "Scientific mechanism", "discipline": "Research discipline"}
for c in CONC["concepts"]:
    page, _, anchor = c["anchor"].partition("#")
    txt = section_text(page, anchor)
    if txt is None:
        problems.append(f"concept {c['id']}: anchor {c['anchor']} missing")
    elif c["term"].lower() not in txt.lower():
        problems.append(f"concept {c['id']}: term '{c['term']}' not found at {c['anchor']}")
    for an_, term_ in c.get("also", []):
        t2 = section_text(*an_.partition("#")[::2])
        if t2 is None:
            problems.append(f"concept {c['id']}: also-anchor {an_} missing")
        elif term_.lower() not in t2.lower():
            problems.append(f"concept {c['id']}: term '{term_}' not found at {an_}")
    ctype = c.get("type", "concept")
    extra = {}
    if c.get("aliases"): extra["a"] = c["aliases"]
    if c.get("also"): extra["also"] = [x[0] for x in c["also"]]
    if c.get("hub"): extra["hub"] = 1
    if c.get("caution"): extra["cau"] = c["caution"]
    if c.get("ext"): extra["ext"] = c["ext"]
    if c.get("noext"):
        if c.get("ext"): problems.append(f"concept {c['id']}: noext together with ext")
        extra["nox"] = c["noext"]
    for _, url in c.get("ext", []):
        if not url.startswith(COMPANION):
            problems.append(f"concept {c['id']}: external link {url} is not in the companion book")
    add_node("c:" + c["id"], ctype, c["label"], c["text"], c["anchor"], sub=c.get("sub") or SUB_OF_TYPE[ctype], page=page, **extra)
# curated works (books named in the essays that have no Thinker-index entry of their own)
for w in CONC.get("works", []):
    page, _, anchor = w["anchor"].partition("#")
    for an_, term_ in [(w["anchor"], w["term"])] + [tuple(x) for x in w.get("also", [])]:
        t2 = section_text(*an_.partition("#")[::2])
        if t2 is None:
            problems.append(f"work {w['id']}: anchor {an_} missing")
        elif term_.lower() not in t2.lower():
            problems.append(f"work {w['id']}: term '{term_}' not found at {an_}")
    add_node("w:" + w["id"], "work", w["label"], w["text"], w["anchor"], sub="Work", page=page,
             **({"a": w["aliases"]} if w.get("aliases") else {}), **({"also": [x[0] for x in w["also"]]} if w.get("also") else {}))
# merged index entries (e.g. Dhawq) take over the curated concept's identity
idx_to_node = {t: "t:" + t for t in thinker_ids}
for al, target in aliases.items():
    idx_to_node[al] = idx_to_node.get(target)
for src_id, cid in merge.items():
    idx_to_node[src_id] = "c:" + cid
    nodes["c:" + cid]["idx"] = src_id
    nodes["c:" + cid]["d"] += " " + entries[src_id]["small"]
    entries[src_id]["merged"] = True
for src_id, cid in merge.items():
    entries[cid_ := src_id]  # noqa

def nid(tid):
    n = idx_to_node.get(tid)
    return n

# ---------------------------------------------------------------- edges
KIND_LABEL = {"influenced": "influenced", "authored": "wrote", "translated": "translated", "commentary": "wrote a commentary on",
              "studied": "wrote about", "discusses": "discusses", "part": "part of", "compared": "compared", "distinguished": "distinguished from",
              "collaborated": "worked with", "precursor": "preceded", "interpreted": "interpreted", "parallel": "philosophical parallel",
              "foundation": "theological foundation for", "mechanism": "scientific mechanism", "crossdisc": "cross-disciplinary connection",
              "field": "studied in", "researched": "investigated", "theme": "takes up the theme of"}
def section_title(href):
    pg, _, an = href.partition("#")
    el = page_soup(pg).find(id=an) if an else None
    if el is None:
        return pg
    if not re.fullmatch(r"h[1-6]", el.name):
        h = el.find(re.compile(r"^h[1-6]$")) or el.find_previous(re.compile(r"^h[1-6]$"))
        el = h or el
    return text_of(el)
E = {}   # key -> edge
DIRECTED = {"relates", "influenced", "authored", "translated", "commentary", "studied", "discusses", "part",
            "precursor", "interpreted", "foundation", "mechanism", "crossdisc", "field", "researched", "theme"}
def add_edge(a, b, kind, label, ref=None, directed=False, why=None, cur=False):
    if a == b or a not in nodes or b not in nodes:
        if cur:
            problems.append(f"curated edge {a} -> {b} ({kind}): unknown node")
        return
    key = (a, b, kind) if directed else (*sorted((a, b)), kind)
    e = E.setdefault(key, dict(s=a, t=b, k=kind, l=label, refs=[]))
    if why:
        e["w"] = why
    if cur:
        e["cur"] = 1
    if ref and ref not in e["refs"]:
        e["refs"].append(ref)
    if label and label != e["l"] and label not in e["l"].split(" · "):
        e["l"] += " · " + label

def essay_short(pid):
    n = nodes[pid]
    return f"Essay {n['num']}" if n["num"] else n["short"] + " (" + n.get("kind", "thinker essay") + ")"

page_of_href = lambda h: h.split("#")[0]

# thinker -> essay: "appears in"; links to comparison boxes are noted separately
box_links = collections.defaultdict(set)     # cmp id -> index ids
for tid, e in entries.items():
    node = nid(tid)
    if not node:
        continue
    for text, href in e["links"]:
        pg, _, an = href.partition("#")
        ess = page_to_essay.get(pg)
        if not ess:
            continue
        if an.startswith("cmp-") or an == "freedom-comparison":
            box_links[an].add(node)
        add_edge(node, ess, "appears", f"appears in {essay_short(ess)}", (text, href))

# thinker essays about their subject
for page, subj in CONC["profile_subjects"].items():
    n_ = nodes["essay:" + page]
    add_edge(nid(subj), "essay:" + page, "subject", "has a " + n_.get("kind", "thinker essay"), None,
             why=f'{n_["l"]} is about {nodes[nid(subj)]["l"]}.')

# comparison boxes
box_nodes = {}
person_nodes = [n for n in nodes.values() if n["t"] == "thinker" and n.get("sub") in ("Thinker", "Figure", "School or order")]
name_keys = CONC["name_keys"]
def keys_for(tid):
    if tid in name_keys:
        return name_keys[tid]
    e = entries[tid]
    nm = e["name"]
    m = re.match(r"^([^,(]+),", nm)
    return [m.group(1).strip()] if m else [re.sub(r"\s*\(.*", "", nm).strip()]
patterns = {}
for n in person_nodes:
    ks = [k for k in keys_for(n["idx"]) if k]
    if ks:
        patterns[n["id"]] = re.compile(r"(?<![\w])(?:%s)(?![\w])" % "|".join(re.escape(k) for k in ks))
for slug in [nodes[i]["page"] for i in essay_order]:
    s = page_soup(slug)
    for box in s.select("aside.cmp[id]"):
        bid = box["id"]
        tag = box.find("p", class_="tag")
        title = norm(re.sub(r"^New comparison:?\s*", "", text_of(tag))) if tag else ""
        if not title:
            h = box.find_previous(re.compile(r"^h[23]$"))
            title = text_of(h) if h else "Comparison"
        body = text_of(box)
        names = {n for n, p in patterns.items() if p.search(body)}
        names |= {n for n in box_links.get(bid, set()) if n in patterns}
        ov = CONC.get("box_overrides", {}).get(bid, {})
        names -= {nid(x) for x in ov.get("remove", [])}
        names |= {nid(x) for x in ov.get("add", [])}
        box_nodes[bid] = dict(page=slug, title=title, titled=bool(tag and norm(re.sub(r"^New comparison:?\s*", "", text_of(tag)))), people=sorted(names))
        ess = page_to_essay[slug]
        for a, b in itertools.combinations(sorted(names), 2):
            add_edge(a, b, "compared", f"compared in {essay_short(ess)}", ((title if box_nodes[bid]["titled"] else "Comparison box in the section on " + title), f"{slug}#{bid}"))

# essay <-> essay cross-links (body text only)
cross = collections.Counter()
for slug, pid in page_to_essay.items():
    s = soup(slug)
    main = s.find("main")
    for junk in main.select("nav, .toc, aside.cast, .pager, header.essay-band, footer"):
        junk.decompose()
    for a in main.find_all("a", href=True):
        pg = a["href"].split("#")[0]
        if pg in page_to_essay and pg != slug:
            cross[(pid, page_to_essay[pg])] += 1
for (a, b), n in cross.items():
    if a < b or (b, a) not in cross:
        back = cross.get((b, a), 0)
        lab = f"cross-linked ({n} link{'s' if n != 1 else ''} from {essay_short(a)}" + (f", {back} back)" if back else ")")
        add_edge(a, b, "crosslink", lab)

# concepts: treated in, developed by, relations
for c in CONC["concepts"]:
    cn = "c:" + c["id"]
    page = c["anchor"].split("#")[0]
    if page in page_to_essay:
        add_edge(cn, page_to_essay[page], "treated", f"treated in {essay_short(page_to_essay[page])}", (nodes[cn]["l"], c["anchor"]))
    for p in c["people"]:
        n = nid(p)
        if n is None:
            problems.append(f"concept {c['id']}: unknown index entry {p}")
        else:
            add_edge(n, cn, "develops", "develops concept", (nodes[cn]["l"], c["anchor"]))
for a, b, lab in CONC["relations"]:
    add_edge("c:" + a, "c:" + b, "relates", lab, directed=True)
# concepts and works with further anchors are also "treated in" those pages
for c in CONC["concepts"] + CONC.get("works", []):
    cn = ("c:" if c in CONC["concepts"] else "w:") + c["id"]
    anchors = ([] if cn.startswith("c:") else [c["anchor"]]) + [x[0] for x in c.get("also", [])]
    for an_ in anchors:
        pg = an_.split("#")[0]
        if pg in page_to_essay:
            add_edge(cn, page_to_essay[pg], "treated", f"treated in {essay_short(page_to_essay[pg])}", (nodes[cn]["l"], an_))
# hand-curated typed edges, each with a one-line reason and a reference
for te in CONC.get("typed_edges", []):
    k = te["k"]
    lab = te.get("l") or KIND_LABEL[k]
    if k == "compared" and not te.get("l"):
        lab = "compared in " + essay_short(page_to_essay[te["ref"].split("#")[0]])
    tgt = nodes.get(te["t"], {}).get("l", te["t"])
    add_edge(te["s"], te["t"], k, lab, (te.get("ref_text") or section_title(te["ref"]), te["ref"]), directed=k in DIRECTED, why=te["why"], cur=True)
# index terms: link the term node to its essays through its index links (already via appears)

# ---------------------------------------------------------------- questions
def link_targets_between(page, start_id, end_ids):
    s = page_soup(page); el = s.find(id=start_id); out = []
    for sib in el.find_next_siblings():
        if sib.name in ("h2", "h3") and sib.get("id") != start_id:
            break
        out += [a["href"] for a in sib.find_all("a", href=True)]
    return out
qn = 0
for g in CONC["guiding_questions"]:
    page, anchor = g["anchor"].split("#")
    qid = "q:" + anchor
    add_node(qid, "question", g["label"], g["text"], g["anchor"], sub="Guiding question", guide=True)
    hrefs = link_targets_between(page, anchor, ())
    for h in hrefs:
        pg = h.split("#")[0]
        if pg in page_to_essay:
            add_edge(qid, page_to_essay[pg], "opens", f"raised in {essay_short(page_to_essay[pg])}", (text_of(page_soup(page).find(id=anchor)), h))
    # "That idea runs through the second and fourth essays." in the home-page text
    ords = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}
    sect = section_text(page, anchor) or ""
    for m in re.finditer(r"(?:the|and) (first|second|third|fourth|fifth|sixth)(?: and (first|second|third|fourth|fifth|sixth))? essays?", sect):
        for w in m.groups():
            if w:
                tgt = next(i for i in essay_order if nodes[i]["num"] == ords[w])
                add_edge(qid, tgt, "opens", f"raised in {essay_short(tgt)}", (nodes[qid]["l"], g["anchor"]))
    for pg in g.get("essays", []):
        add_edge(qid, page_to_essay[pg], "opens", f"raised in {essay_short(page_to_essay[pg])}", (nodes[qid]["l"], g["anchor"]))
    for cid in g["concepts"]:
        add_edge(qid, "c:" + cid, "guides", "leads to")
cards = idx.select("#by-question ~ ul.cards")[0].find_all("li", recursive=False)
for i, li in enumerate(cards, 1):
    a = li.find("a", class_="t"); p = li.find("p")
    qid = f"q:entry-{i}"
    add_node(qid, "question", text_of(a), text_of(p), a["href"], sub="Entry question")
    pg, _, an = a["href"].partition("#")
    if pg in page_to_essay:
        add_edge(qid, page_to_essay[pg], "opens", f"opens into {essay_short(page_to_essay[pg])}", (text_of(a), a["href"]))
    for n, pat in patterns.items():
        if pat.search(text_of(p)):
            add_edge(qid, n, "names", "names")
    for c in CONC["concepts"]:
        if c["anchor"] == a["href"]:
            add_edge(qid, "c:" + c["id"], "guides", "leads to")

# ---------------------------------------------------------------- a one-line "why" for every edge
def default_why(e):
    a, b, k = nodes[e["s"]], nodes[e["t"]], e["k"]
    refs = e["refs"]
    where = "; ".join(r[0] for r in refs[:3]) + ("; …" if len(refs) > 3 else "")
    if k == "appears":
        return f'The Thinker index links {a["l"]} to {len(refs)} passage{"s" if len(refs) != 1 else ""} in {b["l"]}: {where}.'
    if k == "compared":
        return f'Both are named in a comparison the book draws: {where}.'
    if k == "crosslink":
        return f'{a["l"]} and {b["l"]} link to each other in their text ({e["l"].replace("cross-linked (", "").rstrip(")")}).'
    if k == "treated":
        return f'{a["l"]} is discussed at: {where}.'
    if k == "develops":
        return f'{a["l"]} is named where the book discusses {b["l"]}.'
    if k == "relates":
        return f'Curated relation: {a["l"]} {e["l"]} {b["l"]}.'
    if k == "opens":
        return f'The question is raised in {b["l"]}' + (f' ({where}).' if where else ".")
    if k == "guides":
        return f'The question leads to the concept {b["l"]}.'
    if k == "names":
        return f'The home-page question card names {b["l"] if b["t"] != "question" else a["l"]}.'
    if k == "subject":
        return f'{b["l"]} is about {a["l"]}.'
    return e["l"]
for e in E.values():
    if not e.get("w"):
        e["w"] = default_why(e)

# ---------------------------------------------------------------- validation of node links
for n in nodes.values():
    pg, _, an = n["h"].partition("#")
    if not (ROOT / pg).exists():
        problems.append(f"{n['id']}: page {pg} missing")
    elif an and an not in ids_of(pg):
        problems.append(f"{n['id']}: anchor {n['h']} missing")
for e in E.values():
    for t, h in e["refs"]:
        pg, _, an = h.partition("#")
        if an and an not in ids_of(pg):
            problems.append(f"edge ref {h} missing")
if problems:
    print("PROBLEMS:"); [print(" -", p) for p in problems]; sys.exit(1)
edges = list(E.values())
deg = collections.Counter()
for e in edges:
    deg[e["s"]] += 1; deg[e["t"]] += 1
for n in nodes.values():
    n["deg"] = deg[n["id"]]

# drop nodes with no connections (should be none, reported)
isolated = [n["id"] for n in nodes.values() if n["deg"] == 0]

# ---------------------------------------------------------------- layout (spring-electrical, seeded, deterministic)
def layout(W=W, H=H):
    ids = list(nodes); ix = {k: i for i, k in enumerate(ids)}; N = len(ids)
    rng = np.random.default_rng(11)
    pos = np.zeros((N, 2))
    ess = list(essay_order)
    main_essays = [i for i in ess if not nodes[i]["profile"]]
    ang = {i: 2 * math.pi * k / len(main_essays) - math.pi / 2 for k, i in enumerate(main_essays)}
    key_essay = {nodes[i]["key"]: i for i in main_essays}
    offs = {"essay:muhammad-iqbal": (0.6, 0.40), "essay:robert-pirsig": (-0.6, 0.40),
            "essay:seyyed-hossein-nasr": (0.42, 0.42), "essay:nasr-essay": (0.2, 0.47), "essay:nasr-tao-te-ching": (0.68, 0.46),
            "essay:suhrawardi": (-0.30, 0.40), "essay:suhrawardi-essay": (-0.55, 0.46)}
    rad = {}
    for i in ess:
        if nodes[i]["profile"]:
            o_, rad[i] = offs.get(i, (0.4, 0.42))
            ang[i] = ang[key_essay[nodes[i]["key"]]] + o_
    for i in ess:
        r = 0.30 if not nodes[i]["profile"] else rad[i]
        pos[ix[i]] = [W / 2 + math.cos(ang[i]) * W * r, H / 2 + math.sin(ang[i]) * H * r]
    adj = collections.defaultdict(list)
    for e in edges:
        adj[e["s"]].append(e["t"]); adj[e["t"]].append(e["s"])
    for k in ids:
        if nodes[k]["t"] == "essay": continue
        nb = [ix[x] for x in adj[k] if nodes[x]["t"] == "essay"]
        base = pos[nb].mean(axis=0) if nb else np.array([W / 2, H / 2])
        pos[ix[k]] = base + rng.normal(0, 60, 2)
    wk = {"appears": 0.8, "compared": 1.2, "develops": 1.1, "relates": 1.0, "treated": 1.3, "crosslink": 0.3,
          "subject": 1.5, "opens": 1.0, "guides": 1.0, "names": 0.4, "influenced": 1.2, "authored": 1.4, "translated": 1.0,
          "commentary": 1.0, "studied": 1.0, "discusses": 1.0, "part": 1.5, "distinguished": 1.0, "collaborated": 1.0,
          "precursor": 1.2, "interpreted": 1.2, "parallel": 1.0, "foundation": 1.3, "mechanism": 1.6, "crossdisc": 1.2, "field": 1.4,
          "researched": 1.5, "theme": 1.0}
    ei = np.array([[ix[e["s"]], ix[e["t"]]] for e in edges]); ew = np.array([wk[e["k"]] for e in edges])
    radius = np.array([(16 if nodes[k].get("hub") else {"essay": 22, "question": 9, "thinker": 6 + min(math.sqrt(nodes[k]["deg"]), 4), "concept": 9, "work": 8,
                        "text": 10, "mechanism": 9, "discipline": 9}[nodes[k]["t"]]) for k in ids])
    fixed = np.array([nodes[k]["t"] == "essay" for k in ids])
    home = pos.copy()
    ideal = 56.0
    a_, b_ = W * 0.485, H * 0.485
    for it in range(900):
        t = 1 - it / 900
        d = pos[:, None, :] - pos[None, :, :]
        dist = np.sqrt((d ** 2).sum(-1)) + 0.01
        mag_rep = np.where(dist < ideal * 4, ideal * ideal * 1.6 / dist ** 2, 0.0)
        np.fill_diagonal(mag_rep, 0)
        force = (mag_rep[..., None] * d).sum(1)
        v = pos[ei[:, 1]] - pos[ei[:, 0]]
        l = np.sqrt((v ** 2).sum(-1)) + 0.01
        f = (v / l[:, None]) * (l[:, None] ** 2 / ideal) * ew[:, None] * 0.045
        np.add.at(force, ei[:, 0], f); np.add.at(force, ei[:, 1], -f)
        force += (home - pos) * 0.12
        step = 6.0 * t + 0.3
        mag = np.sqrt((force ** 2).sum(-1))[:, None] + 1e-9
        disp = force / mag * np.minimum(mag, step * 4)
        disp[fixed] = 0
        pos += disp * 0.9
        if it % 4 == 0 or it > 800:
            d = pos[:, None, :] - pos[None, :, :]
            dist = np.sqrt((d ** 2).sum(-1)) + 0.01
            need = radius[:, None] + radius[None, :] + 6
            ov = np.clip(need - dist, 0, None); np.fill_diagonal(ov, 0)
            push = (d / dist[..., None] * ov[..., None]).sum(1) * 0.5
            push[fixed] = 0
            pos += push
        # keep everything inside the ellipse
        c = pos - np.array([W / 2, H / 2])
        q = np.sqrt((c[:, 0] / a_) ** 2 + (c[:, 1] / b_) ** 2)
        out = q > 1
        pos[out] = np.array([W / 2, H / 2]) + c[out] / q[out, None]
    return {k: (round(float(pos[ix[k]][0]), 1), round(float(pos[ix[k]][1]), 1)) for k in ids}, {k: int(radius[ix[k]]) for k in ids}
P, R = layout()
PP, _ = layout(PW, PH)
for k, n in nodes.items():
    n["x"], n["y"] = P[k]
    n["px"], n["py"] = PP[k]
    n["r"] = R[k]
    if n["t"] == "essay":
        n["r"] = 20 if not n["profile"] else (12 if n.get("parent") else 14)

DATA.mkdir(exist_ok=True)
(DATA / "graph.json").write_text(json.dumps(dict(
    w=W, h=H, pw=PW, ph=PH, nodes=list(nodes.values()), edges=edges, boxes=box_nodes), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

# ---------------------------------------------------------------- stats
cnt = collections.Counter(n["t"] for n in nodes.values())
ecnt = collections.Counter(e["k"] for e in edges)
print("nodes:", dict(cnt), "total", len(nodes))
print("edges:", dict(ecnt), "total", len(edges))
print("isolated:", isolated)
print("comparison boxes:", {b: len(v["people"]) for b, v in box_nodes.items()})

# ---------------------------------------------------------------- relation phrases (shared by text index and page script)
KINDS = {
 "appears":   dict(name="appears in",          s="Appears in",              t="Thinkers who appear"),
 "subject":   dict(name="thinker essay",       s="Has a thinker essay or page", t="About"),
 "compared":  dict(name="compared with",       s="Compared with",           t="Compared with"),
 "crosslink": dict(name="cross-linked",        s="Cross-linked with",       t="Cross-linked with"),
 "treated":   dict(name="treated in",          s="Treated in",              t="Concepts treated"),
 "develops":  dict(name="develops concept",    s="Develops",                t="Developed by"),
 "relates":   dict(name="related concepts",    s="Related",                 t="Related"),
 "opens":     dict(name="question raised in",  s="Raised in",               t="Questions raised"),
 "guides":    dict(name="question leads to",   s="Leads to",                t="Raised by questions"),
 "names":     dict(name="question names",      s="Names",                   t="Named in questions"),
 "influenced":   dict(name="influenced (documented)", s="Influenced",          t="Influenced by"),
 "authored":     dict(name="wrote",               s="Wrote",                   t="Written by"),
 "translated":   dict(name="translated",          s="Translated",              t="Translated by"),
 "commentary":   dict(name="commentary on",       s="Commentary on",           t="Commentary by"),
 "studied":      dict(name="wrote about",         s="Wrote about",             t="Written about by"),
 "discusses":    dict(name="discusses",           s="Discusses",               t="Discussed in"),
 "part":         dict(name="part of",             s="Part of",                 t="Includes"),
 "distinguished": dict(name="distinguished from", s="Distinguished from",      t="Distinguished from"),
 "collaborated": dict(name="worked with",         s="Worked with",             t="Worked with"),
 "precursor":    dict(name="preceded (precursor, not a documented influence)", s="Preceded", t="Preceded by"),
 "interpreted":  dict(name="interpreted",         s="Interpreted",             t="Interpreted by"),
 "parallel":     dict(name="philosophical parallel", s="Philosophical parallel with", t="Philosophical parallel with"),
 "foundation":   dict(name="theological foundation", s="Theological foundation for", t="Theological foundation"),
 "mechanism":    dict(name="scientific mechanism", s="Scientific mechanism: leads to", t="Scientific mechanism: comes from"),
 "crossdisc":    dict(name="cross-disciplinary connection", s="Cross-disciplinary connection to", t="Cross-disciplinary connection from"),
 "field":        dict(name="studied in (field)",   s="Studied in",              t="Studies"),
 "researched":   dict(name="investigated",        s="Investigated",            t="Investigated by"),
 "theme":        dict(name="takes up the theme of", s="Takes up the theme of", t="A theme for"),
}
TYPE_NAMES = {"essay": "Essay", "question": "Question", "thinker": "Thinker", "concept": "Concept", "work": "Work",
              "text": "Religious text", "mechanism": "Scientific mechanism", "discipline": "Research discipline"}

def neighbours(nid_):
    out = []
    for e in edges:
        if e["s"] == nid_:
            out.append((e["t"], e, "s"))
        elif e["t"] == nid_:
            out.append((e["s"], e, "t"))
    return out

def slug_id(i):
    return "gi-" + re.sub(r"[^a-z0-9]+", "-", i.lower()).strip("-")

def render_index():
    out = ['<section id="graph-text-index" aria-labelledby="gi-h">',
           '<h2 id="gi-h">The graph as a text index</h2>',
           '<p>Every node in the graph is listed here with its connections, so the whole map can be read, searched, or listened to without the picture. '
           'Each name links to its place in the book; the connected names jump to their entries in this list. The Listen button reads the name and description of each entry, and leaves the connection lists to be read on the page.</p>']
    order = [("essay", "Essays", "The six essays, the thinker essays on Iqbal and Pirsig, and the thinker pages on Suhrawardi and Nasr with their essays."),
             ("question", "Questions", "The guiding questions from the introduction, then the questions on the home page that open into the essays."),
             ("thinker", "Thinkers", "Everyone in the Thinker index, with the schools and figures it lists."),
             ("work", "Works", "Books and classics that have their own entries in the Thinker index."),
             ("text", "Religious texts", "Scriptural passages the book reads closely."),
             ("concept", "Concepts", "Ideas followed through the book, and terms the Thinker index lists. Light, the hub joining theology, philosophy and science, is one of them."),
             ("mechanism", "Scientific mechanisms", "Physical and biological processes, from electromagnetic radiation to ATP production, as the Suhrawardi article describes them."),
             ("discipline", "Research disciplines", "Fields of research the Suhrawardi article names; contested or emerging ones are marked as such.")]
    for t, title, intro in order:
        group = [n for n in nodes.values() if n["t"] == t]
        if t == "essay":
            group.sort(key=lambda n: essay_order.index(n["id"]))
        elif t == "question":
            group.sort(key=lambda n: (not n.get("guide"), n["id"]))
        else:
            group.sort(key=lambda n: n["l"].lower())
        out.append(f'<h3 id="gi-{t}">{title} ({len(group)})</h3><p>{intro}</p><ul class="gi">')
        for n in group:
            sub = n.get("sub") or TYPE_NAMES[t]
            li = [f'<li id="{slug_id(n["id"])}"><strong><a href="{n["h"]}">{html.escape(n["l"])}</a></strong> <span class="gi-type">({html.escape(sub.lower())})</span>']
            if n["d"]:
                li.append(" " + html.escape(n["d"]))
            if n.get("cau"):
                li.append(' <span class="gi-cau"><em>Caution:</em> ' + html.escape(n["cau"]) + "</span>")
            if n.get("ext"):
                li.append(' <span class="gi-rel"><em>In the companion book, The Energy of Life:</em> ' + "; ".join(
                    f'<a class="ext" href="{html.escape(u)}">{html.escape(t)}</a>' for t, u in n["ext"]) + ".</span>")
            if n.get("nox"):
                li.append(' <span class="gi-rel"><em>In the companion book, The Energy of Life:</em> ' + html.escape(n["nox"]) + "</span>")
            groups = collections.OrderedDict()
            for other, e, side in sorted(neighbours(n["id"]), key=lambda x: (x[1]["k"], nodes[x[0]]["l"].lower())):
                k = e["k"]
                if k == "relates" and not e.get("cur"):
                    sentence = (f'{nodes[n["id"]]["l"]} {e["l"]} {nodes[other]["l"]}' if side == "s" else f'{nodes[other]["l"]} {e["l"]} {nodes[n["id"]]["l"]}')
                    groups.setdefault("Related concepts", []).append((other, sentence, None))
                    continue
                phrase = KINDS[k]["s" if side == "s" else "t"]
                note = ""
                if e.get("cur"):
                    note = e["w"]
                elif k == "compared":
                    note = e["l"].replace("compared in ", "")
                groups.setdefault(phrase, []).append((other, nodes[other]["l"], note))
            for phrase, items in groups.items():
                if phrase == "Related concepts":
                    parts = "; ".join(f'<a href="#{slug_id(o)}">{html.escape(txt)}</a>' for o, txt, _ in items)
                else:
                    parts = "; ".join(f'<a href="#{slug_id(o)}">{html.escape(txt)}</a>' + (f" ({html.escape(note)})" if note else "") for o, txt, note in items)
                li.append(f' <span class="gi-rel"><em>{phrase}:</em> {parts}.</span>')
            li.append("</li>")
            out.append("".join(li))
        out.append("</ul>")
    out.append("</section>")
    return "\n".join(out)

(SRC / "knowledge-graph-index.html").write_text(render_index(), encoding="utf-8")

# ---------------------------------------------------------------- static picture
LIGHT = dict(bg="#fbf8f2", ink="#222", muted="#5a5854", edge="#a89d8a",
             thinker="#b0651a", concept="#3f6f62", question="#5b4a9b", work="#6b6760", text="#8a6a10", mechanism="#1f6a8f", discipline="#9b3d6b", hub="#c08a12",
             key=dict(selfhood="#7C2D30", language="#1A4F72", reason="#7A3B12", math="#1A4F40", pattern="#1B5C52", mind="#4A2E6B"))
EDGE_STYLE = {"appears": (0.8, 0.28, ""), "subject": (1.6, 0.8, ""), "compared": (1.6, 0.75, ""), "crosslink": (1.6, 0.45, "5 3"),
              "treated": (0.8, 0.3, ""), "develops": (0.9, 0.4, ""), "relates": (1.1, 0.55, "3 2"), "opens": (0.9, 0.35, ""),
              "guides": (0.9, 0.4, ""), "names": (0.7, 0.2, ""), "influenced": (1.8, 0.85, ""), "authored": (1.2, 0.6, ""),
              "translated": (1.0, 0.5, ""), "commentary": (1.2, 0.6, ""), "studied": (1.0, 0.5, ""), "discusses": (0.9, 0.45, ""),
              "part": (1.6, 0.8, ""), "distinguished": (1.2, 0.6, "1 3"), "collaborated": (1.2, 0.6, ""),
              "precursor": (1.4, 0.7, "8 3"), "interpreted": (1.5, 0.75, ""), "parallel": (1.3, 0.65, "6 3"), "foundation": (1.8, 0.85, ""),
              "mechanism": (1.7, 0.85, ""), "crossdisc": (1.3, 0.65, "6 2 1 2"), "field": (1.0, 0.5, ""), "researched": (1.0, 0.5, ""),
              "theme": (1.0, 0.5, "2 2")}

def shape(n, c, extra=""):
    x, y, r = n["x"], n["y"], n["r"]
    t = n["t"]
    if t == "essay":
        return f'<rect x="{x-r:.1f}" y="{y-r:.1f}" width="{2*r}" height="{2*r}" rx="{r*0.35:.1f}" fill="{c}"{extra}/>'
    if t == "question":
        return f'<path d="M{x:.1f} {y-r*1.25:.1f} L{x+r*1.25:.1f} {y:.1f} L{x:.1f} {y+r*1.25:.1f} L{x-r*1.25:.1f} {y:.1f}Z" fill="{c}"{extra}/>'
    if t == "concept":
        pts = " ".join(f"{x+r*1.15*math.cos(math.pi/3*i):.1f},{y+r*1.15*math.sin(math.pi/3*i):.1f}" for i in range(6))
        return f'<polygon points="{pts}" fill="{c}"{extra}/>'
    if t == "work":
        return f'<path d="M{x:.1f} {y-r*1.2:.1f} L{x+r*1.1:.1f} {y+r*0.85:.1f} L{x-r*1.1:.1f} {y+r*0.85:.1f}Z" fill="{c}"{extra}/>'
    if t == "text":
        pts = " ".join(f"{x+r*1.12*math.cos(math.pi/8+math.pi/4*i):.1f},{y+r*1.12*math.sin(math.pi/8+math.pi/4*i):.1f}" for i in range(8))
        return f'<polygon points="{pts}" fill="{c}"{extra}/>'
    if t == "mechanism":
        return f'<rect x="{x-r*1.35:.1f}" y="{y-r*0.8:.1f}" width="{r*2.7:.1f}" height="{r*1.6:.1f}" rx="{r*0.8:.1f}" fill="{c}"{extra}/>'
    if t == "discipline":
        pts = " ".join(f"{x+r*1.2*math.cos(-math.pi/2+2*math.pi/5*i):.1f},{y+r*1.2*math.sin(-math.pi/2+2*math.pi/5*i):.1f}" for i in range(5))
        return f'<polygon points="{pts}" fill="{c}"{extra}/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"{extra}/>'

def static_svg():
    S = 1.0
    PADX, PADY, TOP = 70, 40, 90
    wd, ht = W + 2 * PADX, H + TOP + 120 + PADY
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wd} {ht}" width="{wd}" height="{ht}" role="img" aria-labelledby="kg-t kg-d" font-family="Inter, Helvetica, Arial, sans-serif">',
         '<title id="kg-t">Knowledge graph of Philosophy and Knowledge</title>',
         f'<desc id="kg-d">{len([n for n in nodes.values()])} nodes (essays, questions, thinkers, works, concepts, religious texts, scientific mechanisms, research disciplines) joined by {len(edges)} connections derived from the book.</desc>',
         f'<rect width="{wd}" height="{ht}" fill="{LIGHT["bg"]}"/>',
         f'<text x="{PADX}" y="46" font-family="Source Serif 4, Georgia, serif" font-size="30" font-weight="600" fill="{LIGHT["ink"]}">Philosophy and Knowledge: a knowledge graph of the book</text>',
         f'<text x="{PADX}" y="72" font-size="14" fill="{LIGHT["muted"]}">{len(nodes)} nodes and {len(edges)} connections, all derived from the text and the Thinker index. Jalam1001.github.io/philosophy-and-knowledge</text>',
         f'<g transform="translate({PADX},{TOP})">']
    for e in edges:
        a, b = nodes[e["s"]], nodes[e["t"]]
        w, op, dash = EDGE_STYLE[e["k"]]
        o.append(f'<line x1="{a["x"]}" y1="{a["y"]}" x2="{b["x"]}" y2="{b["y"]}" stroke="{LIGHT["edge"]}" stroke-width="{w}" stroke-opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    for n in nodes.values():
        c = LIGHT["key"][n["key"]] if n["t"] == "essay" else LIGHT["hub"] if n.get("hub") else LIGHT[n["t"]]
        o.append(shape(n, c, f' stroke="{LIGHT["bg"]}" stroke-width="1.2"'))
    lab = []
    for n in nodes.values():
        t = n["t"]
        if t == "essay":
            txt = f'{n["num"]}. {n["short"]}' if n["num"] else (n["short"] + " (" + n.get("kind", "thinker essay") + ")" if not n.get("parent") else "")
            if not txt: continue
            lab.append((n, txt, 12.5, "600", n["r"] + 14, True))
        elif n.get("hub"):
            lab.append((n, n["l"], 13, "700", n["r"] + 16, True))
        elif t == "concept" and n["deg"] >= 5:
            lab.append((n, n["l"], 7.6, "500", n["r"] + 8, False))
        elif t == "thinker" and n["deg"] >= 9:
            lab.append((n, n["l"], 8.4, "600", n["r"] + 8, False))
        elif t == "question" and n.get("guide"):
            lab.append((n, "?", 10, "700", 3, False))
    for n, txt, fs, fw, dy, big in lab:
        col = LIGHT["ink"]
        if txt == "?":
            o.append(f'<text x="{n["x"]}" y="{n["y"]+3.6}" font-size="11" font-weight="700" text-anchor="middle" fill="#fff">?</text>'); continue
        o.append(f'<text x="{n["x"]}" y="{n["y"]+dy}" font-size="{fs}" font-weight="{fw}" text-anchor="middle" fill="{col}" stroke="{LIGHT["bg"]}" stroke-width="3" paint-order="stroke" stroke-linejoin="round">{html.escape(txt)}</text>')
    o.append("</g>")
    # legend
    ly = TOP + H + 40
    o.append(f'<g transform="translate({PADX},{ly})" font-size="13" fill="{LIGHT["ink"]}">')
    items = [("essay", "Essay", LIGHT["key"]["selfhood"]), ("question", "Question", LIGHT["question"]), ("thinker", "Thinker", LIGHT["thinker"]),
             ("concept", "Concept", LIGHT["concept"]), ("work", "Work", LIGHT["work"]), ("text", "Religious text", LIGHT["text"]),
             ("mechanism", "Mechanism", LIGHT["mechanism"]), ("discipline", "Discipline", LIGHT["discipline"])]
    x = 0
    for t, name, col in items:
        n = dict(x=x + 12, y=12, r=8, t=t)
        o.append(shape(n, col)); o.append(f'<text x="{x+30}" y="17">{name} ({sum(1 for q in nodes.values() if q["t"]==t)})</text>'); x += 142 if len(items) > 6 else 150
    x = 0
    for k in ["appears", "compared", "influenced", "mechanism", "crossdisc"]:
        w, op, dash = EDGE_STYLE[k]
        o.append(f'<line x1="{x}" y1="52" x2="{x+34}" y2="52" stroke="{LIGHT["edge"]}" stroke-width="{max(w,1.4)}" stroke-opacity="{max(op,0.6)}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        o.append(f'<text x="{x+42}" y="57">{KINDS[k]["name"]}</text>'); x += 225 if k != "crossdisc" else 280
    o.append(f'<text x="0" y="84" fill="{LIGHT["muted"]}" font-size="12">Essay colours follow the six essays. Larger thinker and concept nodes have more connections. Generated by tools/build_graph.py.</text>')
    o.append("</g></svg>")
    return "\n".join(o)

(ROOT / "img").mkdir(exist_ok=True)
(ROOT / "img" / "knowledge-graph.svg").write_text(static_svg(), encoding="utf-8")
print("wrote data, text index, img/knowledge-graph.svg")

# PNG via a headless browser if available (optional)
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]) if pathlib.Path("/usr/bin/google-chrome").exists() else p.chromium.launch()
        pg = b.new_page(viewport={"width": W + 140, "height": H + 250}, device_scale_factor=2)
        svg_text = (ROOT / "img" / "knowledge-graph.svg").read_text(encoding="utf-8")
        pg.set_content('<html><body style="margin:0;background:#fbf8f2">' + svg_text + "</body></html>")
        pg.screenshot(path=str(ROOT / "img" / "knowledge-graph.png"), full_page=True, timeout=120000)
        b.close()
    print("wrote img/knowledge-graph.png")
except Exception as ex:
    print("PNG skipped:", ex)

# data now final: rebuild the site pages so knowledge-graph.html picks it up
if "--no-site" not in sys.argv:
    sys.path.insert(0, str(ROOT)); import build
    build.main()
