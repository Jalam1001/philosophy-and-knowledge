# Philosophy and Knowledge by Javed Alam

A personal philosophy repository: six connected essays, a thinker essay on Muhammad Iqbal (`src/muhammad-iqbal.html`, with poster `iqbal-poster.png`), a thinker index, and suggested readings.

Live site: https://jalam1001.github.io/philosophy-and-knowledge/

- Edit essay text in `src/*.html` (body fragments), then run `python3 build.py` to regenerate the pages in the repository root.
- `style.css` holds all styling. No JavaScript, no build dependencies beyond Python 3.
- Suggested readings at the end of each essay (between `<!--READINGS-->` markers) are collected automatically into `readings.html`.

- **Knowledge graph** (`knowledge-graph.html`). After changing essays or the Thinker index run `python3 build.py`, then `python3 tools/build_graph.py` (needs `beautifulsoup4`, `lxml`, `numpy`; Playwright is optional, for the PNG). It re-reads the built pages, rewrites `src/knowledge-graph-data.json`, `src/knowledge-graph-index.html`, `img/knowledge-graph.svg` and `.png`, and rebuilds the site. Concepts are tagged by hand in `tools/graph_concepts.json`; the script stops if a concept's anchor or key term is missing from the text. The page script is `knowledge-graph.js` (plain JS and SVG, no libraries).
- The PDF edition is built with `python3 pdf/build_pdf.py` (see that file's header).

First edition, December 2026.
