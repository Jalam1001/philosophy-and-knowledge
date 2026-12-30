# Changelog

Philosophy and Knowledge by Javed Alam. Live site: https://jalam1001.github.io/philosophy-and-knowledge/

## v1.3 (December 30, 2026)

### Zen: completed integration of Z.01 to Z.08

- **Zen landing page** (`zen.html`): the editorial note at the top, the “Editorial framework · content to be supplied” labels, the “planned” notices on the eight node cards and all placeholder texts are removed. A new illustrated entrance, “Begin with experience”, uses existing Zen illustrations and gives eight cards that open each node’s experience, a prominent “Enter the Koan Library: 48 koans” button, and buttons for the koan introduction, meditation and the node map. Each node card now has its interactive experience with a thumbnail, a brief abstract, a short explanation, open references, reflection questions and the existing feedback buttons (saved in the browser only, not audience statistics), plus connections to other Zen nodes and to the rest of the book. A touch-friendly map, “How the eight nodes connect”, and a “Literature and references” section are added. The eight-node structure and all anchors are kept. The supplied text is otherwise unchanged, apart from two sentences that said content would be added later, which now describe the finished nodes. A machine-readable (JSON-LD) list of the eight nodes is included.
- **Z.06 Koans and Inquiry**: new section page `zen/z06/index.html` in the same style and with the same Previous / Zen home / Home / Next navigation as the other sections, with an illustration reused from the Z.07 set, a short introduction, connections and references. At the bottom, one line of explanation and the link “Enter the 48 koans”. The landing page, Z.05, Z.07, the Z.01 milestone links, the knowledge graph and the questions page now point to this page. The old address `zen/z06-koans.html` forwards to it.
- **Koan experience** (`zen/z06-koan-experience.html`): unchanged, except that on short, wide screens such as 800×600 the scene is lifted slightly so the text panel no longer covers the monk and the dog in the Mu scene. The browser’s Back button returns from the experience to the Z.06 page.
- **Knowledge graph**: the node `c:z06-koans` now opens `zen/z06/index.html`. All node IDs are kept.
- The manuscript files in `manuscripts/` are unchanged.

## v1.2.2 (December 30, 2026)

### The Art of War, AW.07 to AW.13

- **New chapter pages**: `art-of-war/aw-07.html` to `aw-13.html` use the same layout as AW.01 to AW.06: masthead, breadcrumb, chapter title, one new illustration for each chapter, an abstract, the Chinese text and Lionel Giles’s 1910 translation, interpretation, modern applications, connections and references. The English translation is shown open on these pages. There are no laboratories on these pages yet; each page has a place where one can be added later.
- **Landing page**: all thirteen chapter cards look the same and each opens its own page. The "Full text" tags and the sentence that distinguished AW.01 to AW.06 from AW.07 to AW.13 are removed.
- **Navigation**: Previous and Next now run continuously from AW.01 to AW.13.
- **Knowledge graph**: the nodes AW.07 to AW.13 open their new pages. All node IDs are kept.
- **Font**: the Chinese font subset now includes the characters used in Chapters 7 to 13.
- The full text, `art-of-war.html`, and its anchors are unchanged.

## v1.2.1 (December 30, 2026)

### The Art of War: one entry page

- **One entry**: the illustrated page `art-of-war/index.html` is the entry page for The Art of War. The site menu on every page, the home page, the readings page, the Chinese classics map and its list, the thinker index, the Tao Te Ching pages and Zen now link there, under the name "The Art of War". The home page, which listed it twice, now has one entry.
- **Full text**: `art-of-war.html` stays at its address with all its anchors, and is presented as the full text of the same work. The illustrated page has a "Read the full text (Chinese and English)" button, and the full text page has a prominent link at the top back to `art-of-war/index.html`. Wording that suggested two versions ("earlier chapter", "interactive section") is removed.
- **Knowledge graph**: all node IDs are kept. The work node for The Art of War now opens `art-of-war/index.html`. The node for `art-of-war.html` is labelled "The Art of War: full text (Chinese and English)".
- Deep links to particular sections of the full text are unchanged.

## v1.2 (December 30, 2026)

### The Art of War, AW.04 to AW.06

- **Landing page**: the chapter list now uses the full width, with no empty column beside it. The chapter cards are compact and touch-friendly, the repeated circle numbers are removed, and the development-stage notes are removed from the public page.
- **AW.04 Tactical Dispositions**: a preparedness and resilience laboratory with a readiness assessment, a Monte Carlo comparison of 2,000 simulated outcomes for acting now and preparing first, and a stress test of a project under repeated shocks.
- **AW.05 Energy**: a coordination and momentum laboratory with a boids-style simulation of collective behavior, coordinated versus independent allocation of effort among teams, and feedback loops and momentum.
- **AW.06 Weak Points and Strong**: a laboratory with a bottleneck pipeline animation, a comparative advantage calculator, and an interactive water-flow simulation in which water flows around ridges and into hollows.
- Each new chapter gives an abstract, the laboratory first, the Chinese text and Lionel Giles’s 1910 translation, an interpretation that separates the original military context from a modern civilian reading, modern applications, optional explanations, connections and references. Four new illustrations.
- **Navigation**: Previous and Next now run from AW.01 to AW.06; AW.03 continues to AW.04, and AW.06 continues to Chapter 7 in the earlier `art-of-war.html`.
- **Links**: the earlier Art of War chapter links to the laboratories for Chapters 4 to 6, and the Tao Te Ching connections mention the AW.06 water simulation.
- **Knowledge graph**: 322 nodes and 1,199 connections (was 315 and 1,181). AW.04 to AW.06 point to their new pages. New concept nodes: decision science, reliability and resilience, complex systems and emergence, organizational coordination, comparative advantage, bottlenecks and constraints, and game theory.

## v1.1 (December 30, 2026)

### The Art of War, Phase 1

- **New section**, `art-of-war/`: a landing page with a historical illustration, a short introduction, and thirteen chapter nodes, AW.01 to AW.13, using the chapter titles of the project plan. AW.01 to AW.03 are developed. AW.04 to AW.13 are registered and open the matching chapter in the earlier `art-of-war.html`.
- **AW.01 Laying Plans**: a strategic-planning laboratory with the five factors, the seven considerations compared with an alternative, four civilian scenarios, and a weighted comparison of up to three options.
- **AW.02 Waging War**: a resource laboratory with sliders for budget, monthly cost, months and growth of cost, a chart of cumulative cost, diminishing returns, and opportunity cost and sunk cost.
- **AW.03 Attack by Stratagem**: a negotiation laboratory with repeated cooperation and competition, interests and positions, and four ways of dealing with a disagreement.
- Each developed chapter gives an abstract, the laboratory first, the Chinese text and Lionel Giles’s 1910 translation in collapsible sections, an interpretation that separates the original military context from a modern civilian reading, modern applications, connections and references.
- Six illustrations. The earlier `art-of-war.html` and `chinese-classics.html` keep their addresses, and editorial links connect them, the home page, the Tao Te Ching and Zen with the new section.
- **Knowledge graph**: 315 nodes and 1,181 connections (was 301 and 1,152). New hub and nodes AW.01 to AW.13.

## v1.0 (December 30, 2026)

### Z.08 Zen in Everyday Life

- **New collection**, `zen/z08/`: an entrance page with twelve topics in five groups, with six ink-and-watercolor illustrations in light natural colours: Food and Tea (mindful eating, the art of tea, cooking as practice), Walking and Nature (mindful walking, gardening and nature), Work and People (work as meditation, listening and relationships, simplicity and nonattachment), Art and Creativity (Zen art and creativity), and Change, Quiet and the Present (acceptance and impermanence, silence and solitude, living in the present).
- **Topic pages** (`topic-01.html` to `topic-12.html`): English and traditional Chinese titles, an opening question, a brief introduction, a practical activity with steps that can be marked as done (remembered on the device), an optional reflection, concise philosophical context, connections to Z.01–Z.07 and other parts of the book, and references.
  - Listening and relationships has a three-minute timer; silence and solitude has a five-minute timer.
  - Zen art and creativity has a simple ink-brush canvas and a three-line poem.
  - Living in the present lets the reader note three moments of the day, remembered on the device.
  - Where modern ideas such as “mindful eating” or “active listening” are mentioned, the text says so rather than attributing them to classical Zen.
  - “Return to Everyday Practice” and the browser’s Back button return to the same place on the entrance page.
- **References**: a consolidated index, `zen/z08/references.html`, with 14 sources.
- **Z.08 card**: in the Interactive experiences part of Z.08 on `zen.html`, the placeholder is replaced by an editorial link, added through `tools/build_zen.py`.
- **Knowledge graph**: 301 nodes and 1,152 connections (was 300 and 1,145). New node “Z.08 — Zen in Everyday Life: twelve everyday practices” (`c:z08-life`), part of Z.08, linked to gumption, wu wei, the Z.02 teachings, the Z.04 laboratory, the Z.05 practice environment and the Z.07 stories.

### Navigation and integration

- The shared navigation now includes Z.08: Z.07 links next to Z.08, and Z.08 has previous and next topic links on its pages.
- On phones the navigation bar stays on one row.
- On narrow screens the breadcrumb on the Zen section pages is moved below the maple-leaf decoration, so the two no longer overlap.

## v0.10 (December 30, 2026)

### Z.05 Meditation and Zazen

- **New daily practice environment**, `zen/z05/`: an entrance page with six pages in four groups, with four ink-sketch illustrations in light natural colours: Posture (sitting postures), Sitting Practice (guided zazen, natural breathing awareness, shikantaza), Walking (walking meditation, kinhin), and Timer.
- **Pages** (`page-01.html` to `page-06.html`): English and traditional Chinese titles, concise instructions first, then “Traditional practice” and “Scientifically established findings” as separate sections, then connections and references.
  - Sitting postures: full lotus, half lotus and a chair alternative, each illustrated, with notes that apply to every posture.
  - Guided zazen: six short steps, moved through by the visitor.
  - Natural breathing awareness: letting the breath be natural, with an optional breath counter that does not set a pace.
  - Shikantaza, just sitting: short instructions and a link to the timer.
  - Walking meditation, kinhin: illustrated instructions.
  - Meditation timer: presets or any length from 1 to 180 minutes, pause and end, optional opening and closing bells generated in the browser after the visitor taps Start, a silent practice mode, and a screen wake lock where the browser supports it. The remaining time is calculated from the clock, so it stays accurate if the page is slowed or suspended. Settings are remembered on the device.
  - “Return to Daily Practice” and the browser’s Back button return to the same place on the entrance page.
- **References**: a consolidated index, `zen/z05/references.html`, with 7 sources.
- **Z.05 card**: in the Interactive experiences part of Z.05 on `zen.html`, the placeholder is replaced by an editorial link, added through `tools/build_zen.py`.
- **Knowledge graph**: 300 nodes and 1,145 connections (was 299 and 1,139). New node “Z.05 — Meditation and Zazen: daily practice environment” (`c:z05-practice`), part of Z.05, linked to the Z.04 laboratory, the Z.03 laboratory, attention between two breaths, the Z.02 teachings and the Z.07 stories.

### Shared navigation

- **Section entrances** Z.01 to Z.07, including the Z.06 introduction `zen/z06-koans.html`: a small bar under the footer with the previous section, the next section, “Zen home” (`zen.html`) and “Home” (the main page). Z.05 is followed by Z.06; Z.08 is not built, so Z.07 has no next section.
- **Individual pages and reference pages** inside Z.01 to Z.05 and Z.07: previous item, next item, the section entrance and Home.
- The bar is plain HTML and CSS (`zen/nav.css`), added by `tools/add_zen_nav.py`, which is run after the section builders. The full-screen Z.06 koan experience is unchanged. `tools/check_verbatim.py` allows exactly this addition on the Z.06 introduction and nothing else.

## v0.9.2 (December 30, 2026)

### Z.04 Direct Experience

- **New experiential laboratory**, `zen/z04/`: an entrance page with six exercises in four groups, each group with one ink-sketch illustration in light natural colours: Listening (attentive listening), Seeing and Sensing (visual observation without labeling, sensory awareness), Observation and Silence (observation versus interpretation, experiencing silence), and Change (awareness of change and impermanence).
- **Exercises** (`lab-01.html` to `lab-06.html`): each page has English and traditional Chinese titles, the group illustration, and the exercise first. The “Philosophical significance” and “Related scientific notes” appear only after the visitor has done the exercise, followed by an everyday example, a reflection question, connections and references.
  - Attentive listening: one minute of listening, either to the room or to gentle sounds generated in the browser (a bell, a water drop, a breath of wind), with a tap for each sound noticed.
  - Visual observation without labeling: 45 seconds of looking at one object without naming it.
  - Sensory awareness: visiting seeing, hearing, touch, smell and taste, and the body.
  - Observation versus interpretation: sorting four sentences, with feedback on each.
  - Experiencing silence: one silent minute, with an optional tap for sounds noticed.
  - Awareness of change and impermanence: observing one breath, a fading sound, changing light and sensations in the body.
  - “Return to Laboratory” and the browser’s Back button return to the same place on the entrance page.
- **References**: a consolidated index, `zen/z04/references.html`, with 14 sources, mainly the Stanford Encyclopedia of Philosophy, the Internet Encyclopedia of Philosophy, and Buddhist primary texts in translation.
- **Z.04 card**: in the Interactive experiences part of Z.04 on `zen.html`, the placeholder is replaced by an editorial link, added through `tools/build_zen.py`.
- **Knowledge graph**: 299 nodes and 1,139 connections (was 298 and 1,131). New node “Z.04 — Direct Experience: experiential laboratory” (`c:z04-lab`), part of Z.04, linked to the Z.03 laboratory, the Z.02 teachings, direct experience, knowledge by presence, Z.05, the Z.07 stories and attention between two breaths.

## v0.9.1 (December 30, 2026)

### Z.03 Mind and Consciousness

- **New interactive laboratory**, `zen/z03/`: an entrance page with six experiences in four groups, each group with one ink-sketch illustration in light natural colours: Attention and Perception (selective attention, visual perception and optical illusions), Switching and Labeling (attention switching, conceptual thinking and mental labeling), Thoughts Arising (observation of spontaneous thoughts), and Awareness and the Self.
- **Experiences** (`lab-01.html` to `lab-06.html`): each page has English and traditional Chinese titles, the group illustration, and the experience first, followed by two separate sections, “Scientific findings” and “Zen and philosophical interpretation”, then an everyday example, a reflection question, connections and references.
  - Selective attention: a Stroop-style task of 12 trials; the visitor names the ink colour, and the result compares matching and mismatching trials.
  - Visual perception and optical illusions: Müller-Lyer lines with guides that can be revealed, a Necker cube whose two front faces can be highlighted, and a Kanizsa triangle with an optional outline; all drawn in code as SVG.
  - Attention switching: 16 trials alternating between odd/even and lower/higher than 5, with timing; the result compares trials after a switch with trials where the task repeated.
  - Conceptual thinking and mental labeling: choosing a label for “Cloud” and for “Old bowl”, then seeing how each label picks out one side.
  - Observation of spontaneous thoughts: a 60-second countdown with a tap for each thought noticed.
  - Awareness and the sense of self: a short guided observation ending with a choice about what is found when looking for the one who is aware.
  - The pages note that a browser demo is not a psychological experiment or a diagnosis. “Return to Laboratory” and the browser’s Back button return to the same place on the entrance page.
- **References**: a consolidated index, `zen/z03/references.html`, with 19 sources, mainly the Stanford Encyclopedia of Philosophy, the Internet Encyclopedia of Philosophy, Michael Bach’s optical illusions collection, Buddhist primary texts in translation, and two general references.
- **Z.03 card**: in the Interactive experiences part of Z.03 on `zen.html`, the placeholder is replaced by an editorial link, added through `tools/build_zen.py`.
- **Knowledge graph**: 298 nodes and 1,131 connections (was 297 and 1,121). New node “Z.03 — Mind and Consciousness: interactive laboratory” (`c:z03-lab`), part of Z.03, linked to the Z.02 teachings, consciousness, three forms of consciousness, attention between two breaths, habits of attention, Z.05, Z.04, the Z.06 koans and the Z.07 stories.
- The Chinese web font is a new subset, `zen/z03/fonts/noto-serif-tc-z03.woff2`, extending the Z.02 subset.
- The PDF is unchanged (305 pages) and does not include the new pages.

## v0.9 (December 30, 2026)

### Z.02 Foundational Teachings

- **New illustrated collection**, `zen/z02/`: an entrance page of 14 selectable teaching cards grouped into five themes, each theme with one ink-sketch illustration: Seeing Directly (direct experience, suchness, nonduality), Change and Conditions (impermanence, non-self, dependent origination, emptiness), Buddha-nature and Letting Go (Buddha-nature, nonattachment), Everyday Mind (beginner’s mind, ordinary mind), and Awakening, Practice and Compassion (sudden and gradual, practice and realization, compassion and wisdom). Five illustrations in all, in the style of Z.01 and Z.07; the cards themselves carry a number instead of a repeated thumbnail.
- **Teaching pages** (`teaching-01.html` to `teaching-14.html`): English and traditional Chinese titles, Sanskrit, Pali, Chinese or Japanese terms where apt, a label saying whether the teaching is foundational to early Buddhism, a Mahāyāna teaching, or a concept or interpretation especially associated with Chan and Zen, then a short touch exercise first (“Try this first”: a choice that reveals a perspective, or tapping the conditions or stages behind something), followed by a concise explanation (22 px), an everyday example, a reflection question, knowledge-graph connections and references. Each page shows its theme’s illustration. “Return to Teachings” and the browser’s Back button return to the same place on the entrance page. No Previous, Next or Random buttons and no animation.
- **References**: a consolidated reference index, `zen/z02/references.html`, with 21 sources: primary texts in translation (Access to Insight, SuttaCentral), Chinese primary texts (Wikisource), scholarly encyclopedias (Stanford Encyclopedia of Philosophy, Internet Encyclopedia of Philosophy), and one general reference for Shunryū Suzuki’s *Zen Mind, Beginner’s Mind* (1970), to which “beginner’s mind” is attributed.
- **Z.02 card**: in the Interactive experiences part of Z.02 on `zen.html`, the placeholder is replaced by an editorial link, “Foundational Teachings: 14 teachings in five illustrated themes →”, added through `tools/build_zen.py`. Other nodes, URLs and the supplied landing-page text are unchanged.
- **Knowledge graph**: 297 nodes and 1,121 connections (was 296 and 1,111). New node “Z.02 — Foundational Teachings: 14 illustrated teachings” (`c:z02-teachings`), part of Z.02, with connections to the Z.01 timeline, the Z.06 koans, the Z.07 stories, the usefulness of emptiness (editorial comparison with the Tao Te Ching), Taoism (historical background), consciousness, Z.05 Meditation and Zazen, direct experience, and Z.08 Zen in Everyday Life.
- The Chinese web font is a new subset, `zen/z02/fonts/noto-serif-tc-z02.woff2`, extending the Z.01 subset with the characters used in Z.02.
- The PDF is unchanged (305 pages) and does not include the new pages.

## v0.8.1 (December 30, 2026)

### Z.01 Origins and Evolution

- **New illustrated timeline**, `zen/z01/`: an entrance page with a touch-selectable vertical timeline of 12 milestones, from the Indian Buddhist origins and dhyāna through the coming of Buddhism to China, Bodhidharma, Huineng, the Tang and Song flourishing, the five houses of Chan, Korea and Vietnam, Japan, Eisai and Dōgen, the Rinzai, Sōtō and Ōbaku schools, and the global spread of Zen in the modern era. Each milestone opens its own page (`milestone-01.html` to `milestone-12.html`) with the period and place, English and traditional Chinese titles, its own ink-sketch illustration, an editorial narrative (22 px), principal figures and developments, significance, a “Tradition and history” box that separates the traditional lineage account from historically documented developments, knowledge-graph connections and references. “Return to Timeline” and the browser’s Back button return to the same place in the timeline. The design follows Z.07. There are no Previous, Next or Random buttons and no animation.
- **References**: a consolidated reference index, `zen/z01/references.html`, lists 22 sources grouped as scholarly encyclopedias (Stanford Encyclopedia of Philosophy, Internet Encyclopedia of Philosophy), primary texts in translation (Access to Insight), Chinese primary texts (Wikisource) and general reference, each with the milestones that cite it.
- **Z.01 card**: in the Interactive experiences part of Z.01 on `zen.html`, the placeholder is replaced by an editorial link, “Origins and Evolution: an illustrated timeline in 12 milestones →”, added through `tools/build_zen.py`. The other nodes, URLs and the supplied landing-page text are unchanged.
- **Knowledge graph**: 296 nodes and 1,111 connections (was 295 and 1,103). New node “Z.01 — Origins and Evolution: illustrated historical timeline” (`c:z01-timeline`), part of Z.01, with connections to the Z.07 stories, the Z.06 koans, Z.05 Meditation and Zazen, samadhi, Taoism (historical and linguistic background), Z.02 Foundational Teachings, and direct experience (editorial comparison).
- The PDF is unchanged (305 pages) and does not include the new pages.

## v0.8 (December 30, 2026)

### Z.07 Zen Masters and Their Stories

- **New illustrated collection**, `zen/z07/`: a table of contents and 30 story pages, in the design of the approved Z.07 mockup (parchment background, traditional serif type, dark red accents). Every entry in the table of contents, and every entry in the sidebar on wide screens, opens its own story page. Each story page shows the English and Chinese titles, the master, an ink-sketch illustration, the English narrative (22 px), the Chinese narrative (21 px, labelled as a modern Chinese rendering), the story's status, and historical context and references. “Return to Stories” and the browser's Back button return to the same place in the table of contents. Each story has its own address (`zen/z07/story-01.html` to `story-30.html`). There are no Previous, Next or Random buttons and no animation.
- **Z.07 card**: in the Interactive experiences part of Z.07 on `zen.html`, the placeholder is replaced by an editorial link, “Zen Masters and Their Stories: 30 illustrated stories →”. The other placeholders, the eight node numbers, URLs and navigation are unchanged, and the supplied landing-page text is unchanged.
- **Content verification**: the supplied JSON is saved unchanged as `manuscripts/z07-stories.json`; the checked edition is `manuscripts/z07-stories.verified.json`, with the record of changes in `manuscripts/VERIFICATION.md`. The narratives are unchanged. Source entries were identified or corrected (for example story 13 is 101 Zen Stories no. 60, not no. 86; story 7 is no. 76; story 15 is no. 7), dead or general links were replaced by direct links to the checked passages, each story is labelled as a traditional anecdote, legend, parable, teaching or portrait rather than documented history, and the Chinese texts are labelled as modern renderings. Stories 5 and 26, which are also cases 29 and 6 of The Gateless Gate, carry a cross-reference to the Z.06 experience.
- **Knowledge graph**: 295 nodes and 1,103 connections (was 294 and 1,096). New node “Z.07 — Zen Masters and Their Stories: 30 illustrated stories” (`c:z07-stories`), part of Z.07, with connections to the teaching story (editorial parallel), the Z.06 koan experience, Z.06, Z.08 and Z.01.
- **Start with a question**: “What is a koan, and how can a story or paradox be a form of inquiry?” now also leads to the Z.07 collection.
- **Illustrations**: all 30 stories have their own ink-sketch illustration. Story 3 was redrawn so that the parents are a mother and a father. Story 17 was redrawn so that the blind man’s lantern is extinguished, with a thin wisp of smoke, as the story requires. Stories 28–30 have new illustrations in the same style.

## v0.7.2 (December 29, 2026)

### Z.06 koan corrections

Editorial corrections to `zen/z06-koan-experience.html`, made at Javed Alam's request and checked against the Chinese text of *The Gateless Gate* (無門關, Wumen Huikai, 1228) on Wikisource (https://zh.wikisource.org/wiki/無門關):

- **Case 39 (雲門話墮)**: the retelling had a monk ask Yunmen what happens when not a single thought arises, and Yunmen reply "Mount Sumeru" (須彌山), which belongs to a different Yunmen koan. It now follows the source: a monk begins reciting "The radiance silently illumines the whole universe" (光明寂照遍河沙); before he finishes, Yunmen asks whether those are the words of Zhang Zhuo; the monk says yes, and Yunmen says "You have fallen into words" (話墮也). Later Sixin asks where the monk fell into words. The Chinese phrases shown for the case, including in the Source dialog, are updated to match.
- **Case 4 (胡子無鬚)**: "Why does the bearded foreigner have no beard?" becomes "Why does the Western barbarian have no beard?" (西天胡子因甚無鬚).
- **Case 20 (大力量人)**: "Why does the tongue not move when speaking?" becomes "Opening the mouth does not depend on the tongue." (開口不在舌頭上).
- **Accessibility**: a visually hidden main heading, "Zen · 48 Koans", is added so the page has an h1. The visible design is unchanged.

No other case, text or design is changed. The supplied original is kept untouched as `manuscripts/z06-koan-experience.html`, and `tools/check_verbatim.py` now checks that the published page is that original plus exactly these corrections. The introduction `zen/z06-koans.html` is still checked byte for byte.

## v0.7.1 (December 29, 2026)

### Z.06 Koans and Inquiry

- **Two new pages**, supplied by Javed Alam and published unchanged, byte for byte: `zen/z06-koans.html`, the introduction "Z.06 — Koans and Inquiry", and `zen/z06-koan-experience.html`, "Zen · 48 Koans", the interactive experience of all 48 cases of *The Gateless Gate* (無門關). They sit together in the `zen/` folder, so the introduction's relative link to the experience works as supplied. The originals are saved as `manuscripts/z06-koans.html` and `manuscripts/z06-koan-experience.html`, and `tools/check_verbatim.py` now checks that the published files are identical to them.
- **Z.06 card**: in the Interactive experiences part of Z.06 — Koans and Inquiry on `zen.html`, the placeholder is replaced by an editorial link, "Koans and Inquiry: the 48 cases of *The Gateless Gate* →", to the introduction. The other placeholders, the eight node numbers, URLs and navigation are unchanged, and the supplied landing-page text is unchanged.
- **Knowledge graph**: 294 nodes and 1,096 connections (was 293 and 1,087). New node "Z.06 — The 48 koans of The Gateless Gate" (`c:z06-koans`), which opens the introduction, is part of Z.06 and is connected to the teaching story, hinting, the Tao and what cannot be named, direct experience, Z.04 and Z.07, and the Chinese classics map. Comparisons are marked as editorial parallels.
- **Start with a question**: the Zen question "What is a koan, and how can a story or paradox be a form of inquiry?" now also leads to the introduction and the experience.
- **PDF**: 305 pages, rebuilt; the PDF already showed only the Z.01 and Z.02 node cards of the Zen page, so the new Z.06 link does not appear in it.

## v0.7 (December 29, 2026)

### Zen landing page (Deliverable 01)

- **New page: Zen** (`zen.html`), the Zen landing page supplied by Javed Alam ("Zen: Experience, Explore, Understand"), kept as supplied. The original is saved as `manuscripts/zen-landing-page.html`, and `tools/check_verbatim.py` now checks it.
- **Z.07 heading**: changed, as instructed, from "Z.07 — Zen Masters and Texts" to "Z.07 — Zen Masters and Their Stories". This is the only change to the supplied text. The poster image is unchanged, so it still shows the earlier label "Z.07 Zen Masters & Texts".
- **Poster**: the embedded image (PNG, 1536 × 1024) is stored as `img/zen/zen-poster.png` with the same bytes, so the page is about 50 KB instead of 3.7 MB.
- **Eight permanent knowledge nodes**, Z.01 Origins and Evolution, Z.02 Foundational Teachings, Z.03 Mind and Consciousness, Z.04 Direct Experience, Z.05 Meditation and Zazen, Z.06 Koans and Inquiry, Z.07 Zen Masters and Their Stories, Z.08 Zen in Everyday Life, with stable anchors `#z-01` to `#z-08` on the node cards of the landing page. A link to a node opens it. An editorial navigation list links to all eight; the numbering does not set a learning sequence.
- **Node structure**: inside each node, an editorial framework with five parts, in this order: interactive experiences (first, as a container for future interactives; Z.06 notes that its koan experiences are the next deliverable), brief abstract, theoretical knowledge, open references, and assessment and reflection. Each part is a labelled placeholder until its content is supplied. Assessment also has a reflection prompt and a "Was this node useful to you?" choice saved only in the reader's browser.
- **Connections**: each node lists related passages elsewhere in the monograph, marked as editorial connections or comparisons. Labelled editorial "See also" links were added to essay 3 (Chan Buddhism and Daoist language), essay 6 (Austin and Zen), the Pirsig essay (Zen Buddhism and Taoism) and the Chinese classics map.
- **Navigation**: Zen is in the Contents menu of every page, on the home page, and in the Thinker index ("Zen (Chan)").
- **Knowledge graph**: 293 nodes and 1,087 connections (was 282 and 1,019). New: the Zen page, a "Zen (Chan)" index entry, the Zen hub and the eight nodes, joined by 39 curated connections, each with a reason and a reference. Comparisons are marked as editorial parallels, not claims of influence.
- **Start with a question**: a new theme, "Zen: experience, mind, and inquiry", with four editorial questions.
- **PDF**: 305 pages (was 299), with the Zen page included.

## v0.6 (December 28, 2026)

### Start with a question

- **New page: Start with a question** (`questions.html`), an editorial addition and a question-driven front door for readers who follow their own curiosity.
  - 30 curated questions in seven themes (the self and freedom; quality, pattern and wholeness; language, stories and memory; reason, revelation and experience beyond words; mathematics and nature; mind, matter and life; the Chinese classics: the Tao, strategy and change). They include all 19 question nodes already in the knowledge graph (5 guiding questions and 14 entry questions), reused rather than duplicated, plus 11 new editorial questions on the Tao Te Ching, wu wei, water, yielding, emptiness, The Art of War, shi, the I Ching and Nasr's commentary.
  - Tapping a question opens a reading path on the page: a small map of the nodes it leads to and the connections between them, sections to read (with exact anchors), the essays, concepts, thinkers and works grouped by kind, each with a link into the book and to its node in the knowledge graph (`knowledge-graph.html#n=<id>`), and the connections with their one-line reasons and sources. Questions can be linked directly (`questions.html#q=<id>`).
  - **Ask a question**: a box where a reader types a question in their own words. Plain JavaScript in the browser, with no server, no external service and no running cost. It drops common words, reduces word endings, adds a few related words (for example dao/tao, strategy/war/Sunzi, I Ching/change), and scores every graph node (label, aliases, description, neighbours, and the headings and opening lines of its sections) and every one of the 477 indexed sections of the book. It then shows a "Here's where to start" panel: a mini-map, ranked sections with excerpts, matching nodes with graph links, connections between the results, and nearby curated questions. A note says the search runs locally.
  - Without JavaScript, each curated question shows its starting link.
  - Linked from the home page (under the knowledge graph link), the Contents menu of every page, the knowledge graph page and the Chinese classics map.
  - Built by `build.py` from `data/questions_curated.json`, `data/graph.json` and `data/questions_index.json`; the section index is made by `tools/build_questions.py`, which also checks that every node and link named by a curated question exists.
- **PDF**: the Chinese classics map now starts on its own page, with its heading, note and legend beside the figure, so the heading is no longer left above a blank half page. Still 299 pages.
- **Sources note**: Lionel Giles's death year (1958) in the Art of War sources note was checked against Wikipedia and the Journal of Asian Studies obituary (1875–1958) and is correct; no change.

### The Art of War and the Chinese classics map

- **New chapter: The Art of War** (`art-of-war.html`), an editorial addition in the format of the Tao Te Ching chapter. It treats Sunzi's classic of strategy as a philosophical classic.
  - Introduction: the traditional attribution to Sun Wu, doubts about the date and the Warring States dating, the Yinqueshan bamboo slips of 1972, the thirteen chapters and the commentaries, and the book's influence. Historical claims are sourced to Ulrich Theobald, "Sunzi bingfa", ChinaKnowledge.de (2019).
  - Seven ideas, each citing chapter numbers: the five factors and the general's character (ch. 1), deception (ch. 1), winning without fighting (ch. 3), knowing the enemy and knowing yourself (ch. 3), shi or strategic configuration (ch. 5), emptiness and fullness (ch. 6), and water having no constant form (ch. 6).
  - Four labelled comparison boxes with the Tao Te Ching: water, yielding, wu wei and winning without fighting (marked as a new comparison), and emptiness. They are comparisons, not claims of influence.
  - The whole book: all 13 chapters, each with its own anchor (`#ch-1` to `#ch-13`). The Chinese is the received text from Chinese Wikisource, 孫子兵法 (revision 12193261). The English is Lionel Giles's 1910 translation from Project Gutenberg #132, without his commentary notes. Both are public domain.
  - Original ink-wash SVG artwork: a hero landscape with a mountain pass and a banner beside 孫子兵法, a red 兵 seal, and small vignettes (a seated figure, a mountain pass, a drawn bow, terrain, flowing water), plus brushstroke dividers.
- **New map: Chinese classics** (`chinese-classics.html`), a node map rather than a sequence. 22 nodes: the four parts (the Tao Te Ching, Nasr's Sufi commentary, The Art of War, and the I Ching, marked as an external app linking to Javed Alam's separate app), nine authors and interpreters (Laozi, Sunzi, Nasr, Izutsu, King Wen, the Duke of Zhou, Wang Bi, Legge, Giles), and nine linking ideas (Dao, de, wu wei, water, yielding, emptiness, shi, change, yin–yang). 32 connections, each with a short reason and a source. Tapping a node opens a card with links. A plain list gives the same content without scripts. The page includes a short sourced note on the I Ching's philosophy (the Ten Wings, change, correlative thinking; SEP, Tze-Ki Hon). Plain JavaScript and SVG, no libraries.
  - Linked from the home page, the Contents menu, the Tao Te Ching chapter, the Art of War chapter, the essay on Nasr's commentary, the Thinker index, and a "Chinese classics" note on the knowledge graph page.
- **Knowledge graph**: 282 nodes and 1,019 connections (was 272 and 971). New: the Art of War and Chinese classics map pages, work nodes for The Art of War, Sunzi and Lionel Giles (Thinker index entries), and the concepts de, yielding, shi, change (易) and yin–yang. The existing I Ching work node is reused and marked as an external app. Existing nodes for wu wei, water and softness, emptiness and the Tao are reused.
- **Readings**: the Art of War chapter and the Chinese classics map added.
- **PDF**: 299 pages (was 245). The map appears as a static SVG figure followed by the text list. The CJK font subset is extended for the new characters.

## v0.5 (December 28, 2026)

- **New chapter: The Tao Te Ching** (`tao-te-ching.html`), an editorial addition (no manuscript was supplied). It is linked from the home page, the Contents menu and the Thinker index (under Laozi and under the Tao Te Ching).
  - Introduction: the legend of Laozi and the gatekeeper, scholarly views of authorship and dating, the Mawangdui (1973) and Guodian (1993) manuscripts, the two-part structure and the book's influence, sourced mainly to the Stanford Encyclopedia of Philosophy entry "Laozi".
  - Nine sections on main ideas, each citing chapter numbers and keeping apart what the text says, later readings, and comparisons: the unnameable Tao (ch. 1), complementary opposites (ch. 2), wu wei (ch. 3, 37, 48), water and softness (ch. 8, 78), the usefulness of emptiness (ch. 11), return and the root (ch. 16), the sage-ruler (ch. 17, 57), the uncarved block (ch. 28, 32), and knowing when to stop (ch. 9, 44). Short, credited quotations from the Feng and English translation (1972) appear only in these sections.
  - Connections: Nasr's commentary, the existing Pirsig–Laozi comparison, Korzybski's map and territory, and Wittgenstein on what cannot be said. Comparisons are labelled as comparisons, not influence.
  - The whole book: all 81 chapters, each with its own anchor (`#ch-1` to `#ch-81`) and a chapter jump grid. The Chinese text is the received Wang Bi text from Chinese Wikisource, 道德經 (王弼本), public domain, commentary omitted. The English is James Legge's 1891 translation, Sacred Books of the East vol. 39, from Project Gutenberg #216, public domain. Side by side on desktop, stacked on phones. The Chinese is marked `lang="zh-Hant"` and excluded from Listen.
  - Chinese characters are set in a subset of Noto Serif CJK TC (SIL Open Font License 1.1).
  - Ink-wash artwork, all original SVG drawn for this edition (about 15 KB in total): a hero landscape with mountains, mist and water beside 道德經; a red seal with 道 near the title and as the end mark; small brush-style vignettes (ox and rider, mist, bamboo, flowing water, wheel and clay vessel, an open circle, an uncarved block); and faint brushstroke dividers before chapters 10, 19, 28, 37, 46, 55, 64, 73 and 82 (the end). The artwork is decorative and sits on paper-tone panels in dark mode.
- **Knowledge graph**: the existing work node for the Tao Te Ching is reused. New: the chapter node and seven concept nodes (complementary opposites, water and softness, the usefulness of emptiness, return and the root, the sage-ruler, the uncarved block, knowing when to stop), with 19 curated typed connections. Graph: 272 nodes and 971 connections (was 264 and 920).
- **Readings**: Legge, Feng and English, and the SEP entry on Laozi added.
- **PDF**: 245 pages (was 198). The subsetted CJK font is bundled in `pdf/fonts/`; the PDF embeds Noto Serif CJK TC.

## v0.4.1 (December 14, 2026)

- **Photosynthesis and consciousness as separate graph nodes.** Photosynthesis keeps its own node (a scientific mechanism, as before). Consciousness, which until now appeared only as another name for "Two senses of ‘consciousness’", is now its own concept node, anchored in section 18 of the Suhrawardi article and also indexed in section 6 and in the summary's "Knowledge and consciousness".
- Consciousness is joined to Light by a cross-disciplinary connection labelled "philosophical symbolism of awareness", not a mechanism. It is also related to "Two senses of ‘consciousness’" and to knowledge by presence. Both nodes are treated in the Suhrawardi thinker page and the complete article, as before.
- Neither node links to the companion book. Their details panel and text-index entry now say: "The Energy of Life has no section on this topic." New optional field `noext` in `data/graph_curated.json`.
- Nothing else changed: the manuscripts, the "likeness" wording and the poster are as in v0.4.
- Graph size: 264 nodes and 920 connections (was 263 and 915). The PDF has 198 pages (was 196): the contents now runs onto a fourth page, and the Suhrawardi article takes one page more.

## v0.4 (December 14, 2026)

**Suhrawardi**
- New thinker page, `suhrawardi.html`: the illustrated poster (reproduced unchanged), the summary *Suhrawardi (1154–1191)* (verbatim), an editorial "At a glance" sourced to the Stanford Encyclopedia of Philosophy, related thinkers and concepts, links to the companion book, and references and readings.
- The complete article, *Shihab al-Din Yahya Suhrawardi (1154–1191): The Philosophy of Illumination: Light, Consciousness, Knowledge and the Energy of Life*, on its own page, `suhrawardi-essay.html`, verbatim with its three figures. `tools/check_verbatim.py` now also compares captions, footers and inline SVG figures.
- Editor's notes: the article's wording of Qur'an 24:35 differs by one word from Pickthall's ("likeness" for "similitude") and is left as written; al-Ghazali is shown as a precursor, not a documented influence, following the Stanford Encyclopedia; contested science (biophoton signalling, quantum biology, photobiomodulation) is marked as such; the poster's one misspelling ("wavelengnhs") is noted, not corrected.
- Links added from the thinker index, the home page, the Contents menu, the readings page, the Nasr pages, and the Light Verse and Ibn ʿArabi sections of essay 3. New index entries for the scientists the article names: Maxwell, Planck, Mitchell, Lane, Hamblin, Jeffery, Fosbury and Moore-Ede.
- The Nasr page now records his collaboration with Henry Corbin on *Histoire de la philosophie islamique* (1964).

**Knowledge graph**
- **Light** is a new hub joining theological, philosophical and scientific threads: Qur'an 24:35, al-Ghazali's *Niche of Lights*, Suhrawardi's Light of Lights and knowledge by presence, Ibn ʿArabi, Rumi, Corbin and Nasr; electromagnetic radiation, photons, photosynthesis, mitochondrial respiration, ATP, photobiomodulation, circadian biology and biophotons; and the researchers behind them.
- Three new node types, each with its own shape and colour: religious text, scientific mechanism, research discipline.
- New connection kinds: precursor, intellectual interpretation, philosophical parallel, theological foundation, scientific mechanism, cross-disciplinary connection, studied in, investigated, theme. Influence is shown only where sources document it (Plato, Avicenna and ancient Persian wisdom on Suhrawardi; Suhrawardi on Mulla Sadra); metaphysics is never shown as a scientific mechanism.
- Nasr now connects to Suhrawardi, Corbin, Islamic philosophy, traditional metaphysics, modern science and the critique of modernity, besides his earlier connections.
- Scientific nodes link to sections of the companion book *The Energy of Life*; contested science carries a caution.
- Usability: stronger dimming of unrelated nodes, a filter by family of connection, a "Focus on this neighbourhood" mode, and type filters for all eight node types.
- Graph size: 263 nodes and 915 connections (was 226 and 742).

**PDF edition**
- The two Suhrawardi pages have been added; the PDF has grown from 175 to 196 pages.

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
