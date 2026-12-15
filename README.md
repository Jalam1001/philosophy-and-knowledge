# Philosophy and Knowledge by Javed Alam

A personal philosophy repository: six connected essays; thinker essays on Muhammad Iqbal (`src/muhammad-iqbal.html`, poster `iqbal-poster.png`) and Robert M. Pirsig (`src/robert-pirsig.html`, poster `pirsig-poster.png`); a thinker page on Seyyed Hossein Nasr (`src/seyyed-hossein-nasr.html`, poster `nasr-poster.png`) with two essays (`src/nasr-essay.html`, `src/nasr-tao-te-ching.html`); a thinker index; suggested readings; an interactive knowledge graph; and a PDF edition.

Live site: https://jalam1001.github.io/philosophy-and-knowledge/ · Changes: [CHANGELOG.md](CHANGELOG.md)

## Building

- Edit page text in `src/*.html` (body fragments), then run `python3 build.py` to regenerate the pages in the repository root. Page lists are at the top of `build.py`: `ESSAYS` (the six numbered essays), `PROFILES` (thinker essays and thinker pages), and `ARTICLES` (essays that belong to a thinker page; they appear under it in the Contents menu and their pager leads back to it).
- `style.css` holds all styling. The pages need no JavaScript except the optional Listen button (`listen.js`) and the graph (`knowledge-graph.js`); there are no build dependencies beyond Python 3 for the site itself.
- Suggested readings at the end of each essay or thinker page (between `<!--READINGS-->` markers) are collected automatically into `readings.html`.
- **Manuscripts.** `manuscripts/` holds the Nasr summary and essays exactly as written. The pages reproduce them verbatim; editorial additions (captions, "At a glance", editor's notes, related links) sit outside the `.manuscript` containers. After a build, `python3 tools/check_verbatim.py` compares every heading, paragraph, list item and quotation (with its inline markup) against the manuscripts and fails on any difference.
- **PDF edition**: `python3 pdf/build_pdf.py` (needs `weasyprint`, `pypdf`, `pillow`). It follows the page order in `build.py`, writes `philosophy-and-knowledge.pdf`, records the page count on the home page, and rebuilds the site.

## Knowledge graph

`knowledge-graph.html` is built in two steps: run `python3 build.py`, then `python3 tools/build_graph.py` (needs `beautifulsoup4`, `lxml`, `numpy`; Playwright is optional, for the PNG). The script reads the built pages and the curated data, checks everything, and writes:

- `data/graph.json`: the finished graph, inlined into the page at build time;
- `src/knowledge-graph-index.html`: the same graph as a plain-text index (works without JavaScript, and with Listen);
- `img/knowledge-graph.svg` and `.png`: a static picture.

The data is kept apart from the code. `data/graph_curated.json` is edited by hand; `data/graph.json` is generated and should not be edited.

### `data/graph_curated.json` (hand-curated)

| key | contents |
| --- | --- |
| `concepts` | `{id, label, term, anchor, text, people[], aliases[]?, also[[anchor, term]]?}`. `anchor` is `page.html#id`; the build stops unless `term` occurs in the section at `anchor` (and each `also` term at its anchor). `people` are Thinker-index ids (`develops` edges). `aliases` are other names, used by search, so one idea is not added twice under two names (for example Tao / qayd, Consciousness, Wahdat al-Wujud). |
| `works` | `{id, label, term, anchor, text, aliases[]?, also[]?}`: books discussed in the essays that have no Thinker-index entry of their own. Checked like concepts. |
| `typed_edges` | `{s, t, k, why, ref, l?}`: a hand-made connection from node `s` to node `t`, with a one-line reason `why` and a reference `ref` (`page.html#id`) to the passage that supports it. `k` is one of `influenced` (documented influence only), `authored`, `translated`, `commentary`, `studied` (wrote about), `discusses`, `part` (essay belongs to a thinker page), `compared`, `distinguished`, `collaborated`, or `relates` (with a short label `l`). |
| `relations` | `[from, to, label]` concept-to-concept relations (older form, kept). |
| `guiding_questions`, `index_kinds`, `name_keys`, `merge_index`, `display`, `profile_subjects`, `box_overrides` | question nodes, how Thinker-index entries are typed, names used to find thinkers in comparison boxes, index entries merged into a concept, display names, which thinker each thinker page or essay is about, and corrections to comparison boxes. |

Node ids: `essay:<page>`, `q:<anchor>`, `t:<thinker-index id>`, `c:<concept id>`, `w:<work id>`.

### `data/graph.json` (generated)

`{w, h, pw, ph, nodes[], edges[], boxes{}}`. Each node has `id`, `t` (essay, question, thinker, concept, work), `l` (label), `d` (description), `h` (link into the book), layout positions `x, y` (landscape) and `px, py` (portrait), radius `r`, degree `deg`, and where relevant `a` (aliases) and `also` (further passages). Each edge has `s`, `t`, `k` (kind), `l` (label), `w` (a one-line reason, curated or generated from its source), `refs` (`[[text, href]]`, the passages behind it), and `cur: 1` if it is hand-curated. Directed kinds read from `s` to `t` (for example René Guénon `influenced` Nasr); the details panel shows each edge from both ends with its inverse label ("Influenced" / "Influenced by"). A comparison is never recorded as an influence.

A node can be opened directly with `knowledge-graph.html#n=<node id>`, for example `#n=t%3Anasr--seyyed-hossein`.

First edition, December 2026.
