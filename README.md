# Philosophy and Knowledge by Javed Alam

A personal philosophy repository: six connected essays; thinker essays on Muhammad Iqbal (`src/muhammad-iqbal.html`, poster `iqbal-poster.png`) and Robert M. Pirsig (`src/robert-pirsig.html`, poster `pirsig-poster.png`); a thinker page on Seyyed Hossein Nasr (`src/seyyed-hossein-nasr.html`, poster `nasr-poster.png`) with two essays (`src/nasr-essay.html`, `src/nasr-tao-te-ching.html`); a thinker page on Suhrawardi (`src/suhrawardi.html`, poster `suhrawardi-poster.png`) with the complete article (`src/suhrawardi-essay.html`); a thinker index; suggested readings; an interactive knowledge graph; and a PDF edition.

Live site: https://jalam1001.github.io/philosophy-and-knowledge/ · Changes: [CHANGELOG.md](CHANGELOG.md)

## Building

- Edit page text in `src/*.html` (body fragments), then run `python3 build.py` to regenerate the pages in the repository root. Page lists are at the top of `build.py`: `ESSAYS` (the six numbered essays), `PROFILES` (thinker essays and thinker pages), and `ARTICLES` (essays that belong to a thinker page; they appear under it in the Contents menu and their pager leads back to it).
- `style.css` holds all styling. The pages need no JavaScript except the optional Listen button (`listen.js`) and the graph (`knowledge-graph.js`); there are no build dependencies beyond Python 3 for the site itself.
- Suggested readings at the end of each essay or thinker page (between `<!--READINGS-->` markers) are collected automatically into `readings.html`.
- **Manuscripts.** `manuscripts/` holds the Nasr and Suhrawardi summaries and essays exactly as written. The pages reproduce them verbatim; editorial additions (captions, "At a glance", editor's notes, related links) sit outside the `.manuscript` containers. After a build, `python3 tools/check_verbatim.py` compares every heading, paragraph, list item, quotation, caption, footer and inline SVG figure (with its inline markup) against the manuscripts and fails on any difference. Heading levels may differ (the Suhrawardi article's subtitle moves into the page band, so its section headings are shown one level up); the words may not.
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
| `concepts` | `{id, label, term, anchor, text, people[], aliases[]?, also[[anchor, term]]?, type?, sub?, hub?, caution?, ext?}`. `anchor` is `page.html#id`; the build stops unless `term` occurs in the section at `anchor` (and each `also` term at its anchor). `people` are Thinker-index ids (`develops` edges). `aliases` are other names, used by search, so one idea is not added twice under two names (for example Tao / qayd, Consciousness, Wahdat al-Wujud). Optional fields (v0.4): `type` is `concept` (default), `text` (religious text, such as Qur'an 24:35), `mechanism` (scientific mechanism, such as photosynthesis) or `discipline` (research discipline, such as circadian biology); `sub` overrides the label shown under the type; `hub: 1` marks a hub node (Light); `caution` is a sentence shown for contested or speculative science; `ext` is `[[label, url]]`, links to the companion book *The Energy of Life*, which the build requires to point at `https://jalam1001.github.io/the-energy-of-life/`. `noext` (v0.4.1) is a short note, shown in the details panel and the text index in place of companion-book links, for a node whose topic *The Energy of Life* does not cover (photosynthesis, consciousness); the build rejects a concept that has both `ext` and `noext`. |
| `works` | `{id, label, term, anchor, text, aliases[]?, also[]?}`: books discussed in the essays that have no Thinker-index entry of their own. Checked like concepts. |
| `typed_edges` | `{s, t, k, why, ref, l?}`: a hand-made connection from node `s` to node `t`, with a one-line reason `why` and a reference `ref` (`page.html#id`) to the passage that supports it. `k` is one of `influenced` (documented historical influence only), `precursor` (came earlier on the same theme, no documented influence), `interpreted` (a later scholar's interpretation), `parallel` (philosophical parallel, no contact claimed), `foundation` (theological foundation: a scripture a thinker or idea builds on), `mechanism` (scientific mechanism, physical or biological processes only, never metaphysics), `crossdisc` (cross-disciplinary connection, with a label `l` saying in what sense, for example "philosophical symbolism of awareness"), `field` (a mechanism studied in a discipline), `researched` (a scientist's contribution to a field), `theme` (a thinker who takes up a theme), `authored`, `translated`, `commentary`, `studied` (wrote about), `discusses`, `part` (essay belongs to a thinker page, or a phrase belongs to a text), `compared`, `distinguished`, `collaborated`, or `relates` (with a short label `l`). |
| `relations` | `[from, to, label]` concept-to-concept relations (older form, kept). |
| `guiding_questions`, `index_kinds`, `name_keys`, `merge_index`, `display`, `profile_subjects`, `box_overrides` | question nodes, how Thinker-index entries are typed (including `scientist`), names used to find thinkers in comparison boxes, index entries merged into a concept, display names, which thinker each thinker page or essay is about, and corrections to comparison boxes. |

Node ids: `essay:<page>`, `q:<anchor>`, `t:<thinker-index id>`, `c:<concept id>`, `w:<work id>`.

### `data/graph.json` (generated)

`{w, h, pw, ph, nodes[], edges[], boxes{}}`. Each node has `id`, `t` (essay, question, thinker, concept, work, text, mechanism, discipline), `l` (label), `d` (description), `h` (link into the book), layout positions `x, y` (landscape) and `px, py` (portrait), radius `r`, degree `deg`, and where relevant `a` (aliases), `also` (further passages), `hub`, `cau` (caution) and `ext` (companion-book links). Each edge has `s`, `t`, `k` (kind), `l` (label), `w` (a one-line reason, curated or generated from its source), `refs` (`[[text, href]]`, the passages behind it), and `cur: 1` if it is hand-curated. Directed kinds read from `s` to `t` (for example René Guénon `influenced` Nasr); the details panel shows each edge from both ends with its inverse label ("Influenced" / "Influenced by"). A comparison or parallel is never recorded as an influence, and a metaphysical idea is never recorded as a scientific mechanism.

In the browser, the map dims everything outside the selected node's neighbourhood, can switch off kinds of node and families of connection (influence and interpretation; comparisons and parallels; theological foundation; scientific mechanism and research; cross-disciplinary and conceptual; writings and pages; where it sits in the book), and has a "Focus on this neighbourhood" mode that hides the rest of the map and zooms to fit.

A node can be opened directly with `knowledge-graph.html#n=<node id>`, for example `#n=t%3Anasr--seyyed-hossein`, `#n=t%3Asuhrawardi` or `#n=c%3Alight`.

First edition, December 2026.

## Tao Te Ching chapter (v0.5, December 28, 2026)

`tao-te-ching.html` is an editorial addition, published in v0.5. Sources and licences:

- **Chinese text**: the received text as printed with Wang Bi's commentary, Chinese Wikisource, [道德經 (王弼本)](https://zh.wikisource.org/wiki/道德經_(王弼本)), revision 14096719. Public domain (ancient text). Wang Bi's commentary is omitted; traditional characters and the edition's punctuation are kept.
- **English translation**: James Legge, *The Tâo Teh King, or the Tao and its Characteristics*, Sacred Books of the East vol. 39 (Oxford, 1891), [Project Gutenberg #216](https://www.gutenberg.org/ebooks/216), checked against [English Wikisource](https://en.wikisource.org/wiki/Tâo_Teh_King). Public domain. Legge's paragraph numbers are omitted; his verse line breaks are kept.
- **Short quotations**: Gia-fu Feng and Jane English (trans.), *Tao Te Ching* (1972). Copyrighted; quoted only in short, credited passages in the sections on the main ideas.
- **History**: ["Laozi", Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/laozi/) (revised 2025).
- **Chinese font**: Noto Serif CJK TC, subset to the characters used (`fonts/noto-serif-tc-subset.woff2`, `pdf/fonts/NotoSerifTC-subset.otf`). SIL Open Font License 1.1; licence text beside each file.
- **Artwork**: the ink-wash landscape, red seal, vignettes and brushstroke dividers are original SVG drawings made for this edition. No third-party images or calligraphy are used. The painting of Laozi on an ox by Zhang Lu (Ming dynasty) is public domain, from Wikimedia Commons.

## The Art of War and the Chinese classics map (v0.6, December 28, 2026)

`art-of-war.html` and `chinese-classics.html` are editorial additions, published in v0.6. Sources and licences:

- **Chinese text of The Art of War**: the received text, Chinese Wikisource, [孫子兵法](https://zh.wikisource.org/wiki/孫子兵法), revision 12193261. Public domain (ancient text). The appended dialogue is omitted.
- **English translation**: Lionel Giles, *Sun Tzŭ on the Art of War* (1910), [Project Gutenberg #132](https://www.gutenberg.org/ebooks/132), checked against [English Wikisource](https://en.wikisource.org/wiki/The_Art_of_War_(Giles)). Public domain. Giles's commentary notes are omitted; his section numbers are kept.
- **History of The Art of War**: Ulrich Theobald, "Sunzi bingfa 孫子兵法", ChinaKnowledge.de (2019).
- **I Ching note**: Tze-Ki Hon, "Chinese Philosophy of Change (Yijing)", Stanford Encyclopedia of Philosophy (revised 2023), and essay 2's section on the I Ching.
- **Artwork**: original SVG drawings made for this edition.

## Start with a question (v0.6, December 28, 2026)

`questions.html` is an editorial addition, published in v0.6. It offers 30 curated questions grouped by theme, including the 19 question nodes of the knowledge graph, and an "Ask a question" box that runs entirely in the browser over the knowledge graph and a section index of the book (`data/questions_index.json`, built by `tools/build_questions.py`). No server or external service is used. To rebuild: `python3 build.py`, `python3 tools/build_questions.py`, `python3 build.py`.

## Zen landing page (v0.7, December 29, 2026)

`zen.html` is the Zen landing page supplied by Javed Alam, integrated as Deliverable 01 of the Zen section. The supplied file is saved unchanged as `manuscripts/zen-landing-page.html`. `src/zen.html` is generated from it by `python3 tools/build_zen.py`, which applies the one instructed text change (Z.07, "Zen Masters and Texts", becomes "Zen Masters and Their Stories"), stores the embedded poster as `img/zen/zen-poster.png` (same bytes), scopes the supplied CSS to the page, and adds the editorial node framework inside each of the eight nodes. `tools/check_verbatim.py` compares the result with the manuscript, allowing only those two differences. To rebuild everything: `python3 tools/build_zen.py`, `python3 build.py`, `python3 tools/build_graph.py`, `python3 tools/build_questions.py`, `python3 build.py`, `python3 pdf/build_pdf.py`.

## Z.06 Koans and Inquiry (v0.7.1, December 29, 2026)

`zen/z06-koans.html` (introduction) and `zen/z06-koan-experience.html` (the 48 koans of *The Gateless Gate*) were supplied by Javed Alam and are published unchanged. They are kept together in `zen/` so the introduction's relative link `z06-koan-experience.html` works. The originals are saved as `manuscripts/z06-koans.html` and `manuscripts/z06-koan-experience.html`; `tools/check_verbatim.py` checks that the published files are byte-for-byte identical. The build does not rewrite them. The Interactive experiences part of the Z.06 card on `zen.html` links to the introduction (added by `tools/build_zen.py`).
