# Changelog

Philosophy and Knowledge by Javed Alam. Live site: https://jalam1001.github.io/philosophy-and-knowledge/

## v0.3 (December 14, 2026)

**Seyyed Hossein Nasr**
- New thinker page, `seyyed-hossein-nasr.html`: the illustrated poster, an editorial "At a glance" with sources, the summary *Seyyed Hossein Nasr: Sacred Knowledge, Universal Wisdom, and the Crisis of Modern Civilization* (verbatim), related thinkers and concepts, and references and readings.
- Two essays, each on its own page and verbatim: `nasr-essay.html` (*Seyyed Hossein Nasr: Sacred Knowledge, Traditional Wisdom, and the Crisis of Modern Civilization*) and `nasr-tao-te-ching.html` (*Nasr, Lao Tzu, and the Tao Te Ching*). Editor's notes record what was checked. `tools/check_verbatim.py` confirms that the three texts match the manuscripts.
- Editor's notes: the poster's quotation could not be found in Nasr's writings and is treated as a paraphrase of *Knowledge and the Sacred*. The title and credits of *A Sufi Commentary on the Tao Te Ching: The Way and Its Virtue* (Fons Vitae, 2025) were checked against the publisher and Nasr's official site.
- Links added from the thinker index, the home page, the Contents menu, the readings page, and the Nasr, Laozi, Ibn ʿArabi and Rumi sections of essay 3. New index entries: Guénon, Schuon, Coomaraswamy, Burckhardt, Suhrawardi, Mulla Sadra, and Faghfoory.

**Knowledge graph**
- The data now lives in `data/graph_curated.json` (hand-curated) and `data/graph.json` (generated), apart from the code; the schema is in the README.
- New typed connections, each with a one-line reason and a source passage: documented influence (kept separate from comparison), wrote, translated, commentary on, wrote about, discusses, part of, distinguished from, worked with.
- Nasr is a major node, with his three pages, seven works, and fifteen new concepts (among them sacred knowledge, intellectual intuition, perennial philosophy, Sufism, Taoism, the Unity of Being, the ecological crisis, and unity and multiplicity). Existing concepts are reused where they fit, with aliases for Tao, wu wei and consciousness.
- The details panel shows every connection from both ends with inverse labels, the reason for each hand-made connection, and prominent links to read the passage. Search also matches aliases.
- Graph size: 226 nodes and 742 connections (was 194 and 563).

**PDF edition**
- The three Nasr pages have been added; the PDF has grown from 150 to 175 pages.

## Unreleased between v0.2 and v0.3 (December 12–14, 2026)

These changes went to the live site before v0.3 was tagged; v0.3 includes them.
- **Muhammad Iqbal**: the thinker essay *Muhammad Iqbal: From Indian Patriotism to Muslim Nationalism*, with its poster (December 12).
- **Robert M. Pirsig**: the thinker essay *Robert M. Pirsig: A Life in Pursuit of Quality*, with its poster and connections across the essays (December 14).
- **PDF edition**: the first complete PDF of the book, 150 pages (December 14).
- **Knowledge graph**: an interactive map of the whole book (essays, questions, thinkers, works, concepts) with search, filters, touch support, deep links and a plain-text index. It was tested on the experimental branch and merged on December 14.

## v0.2 (December 7, 2026)

- A Listen button at the top of every page reads the page aloud with the browser's built-in voice (Web Speech API). No external libraries or services are used.

## v0.1 (December 7, 2026)

- First fixed version: home page, six connected essays, four organizing questions, thinker index, and suggested readings.
