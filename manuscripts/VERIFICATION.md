# Z.07 — Zen Masters and Their Stories: content verification

Date: December 30, 2026. Input: the supplied `z07-stories.json` (30 stories), saved unchanged as `manuscripts/z07-stories.json`. Output: `z07-stories.verified.json`.

## What was kept and what was changed

- **Narratives preserved.** For all 30 stories the English title, master, Chinese title, English narrative, Chinese narrative and illustration brief are identical to the supplied JSON (checked by script).
- **Metadata corrected or completed.** The supplied source fields were bibliographic leads, several with wrong or missing entry numbers, and most pointed to the general home page of a publisher (bdkamerica.org) or to a table of contents. Each story now cites the entry or passage that was actually checked, with a direct link. The supplied source object is kept under `source_original`, and the supplied status under `historical_status_original`.
- **Legend and history.** Each story carries a `status_kind` and a short `historical_status` that says whether it is a traditional anecdote, a traditional narrative or legend from a Chan collection, a parable, a teaching, or a biographical portrait. None is presented as documented history. Story 15 (Tanzan) is described as a documented episode as told in tradition, because the source dates the cards to the day of his death, July 27, 1892.
- **Chinese text.** All 30 Chinese narratives are labelled "modern Traditional Chinese rendering" of the English retelling, not a classical source text.
- **Z.06 overlap.** Story 5 (The Wind and the Flag) is case 29 of The Gateless Gate, and story 26 (The Flower Sermon) is case 6. Both stories are kept and carry a cross-reference to the Z.06 koan experience (`zen/z06-koan-experience.html`), shown on the story page as a link.
- **Links.** Every reference URL was requested on December 30, 2026 and returned HTTP 200.

## Source corrections

| Story | Supplied source | Verified source |
|---|---|---|
| 1 The Empty Cup | 101 Zen Stories no. 1 | Confirmed: no. 1, "A Cup of Tea". |
| 2 The Moon Cannot Be Stolen | no. 9 | Confirmed: no. 9. The source says Ryōkan sat naked; the retelling says he sat beneath the moon. Kept as supplied. |
| 3 Is That So? | no. 3 | Confirmed: no. 3. The parents who apologize are the young woman's mother and father. |
| 4 The Two Monks | no. 14, narrative not checked | Confirmed: no. 14, "Muddy Road". |
| 5 The Wind and the Flag | Platform Sutra, lead only | Platform Sutra, 行由品: 因二僧論風幡義……仁者心動. Also Gateless Gate case 29 (Z.06). |
| 6 The Emperor and the Monk | Blue Cliff Record case 1, lead only | Confirmed: 碧巖錄 case 1, including the commentary exchange on merit (無功德). |
| 7 The Stone in the Mind | hint: "Open Your Own Treasure House" (no. 28) | No. 28 is a different anecdote (Daju and Mazu). The matching entry is no. 76, "The Stone Mind" (Fayan, 法眼). |
| 8 The Sound of One Hand | no. 21 | Confirmed: no. 21. |
| 9 The Last Poem | hint only, unconfirmed | Not in 101 Zen Stories. Cited to a modern retelling, "The Death of Shisui" (John Diamond). |
| 10 The First Principle | no. 19 | Confirmed: no. 19. |
| 11 The True Path | no. 16, title hint "The True Path" | No. 16 is correct for this story, but it is titled "Not Far From Buddhahood". "The True Path" is no. 56, a different story (Ikkyū and Ninakawa). The retelling's closing phrase "encouraged the student to continue learning" is a loose paraphrase of Gasan's praise; kept as supplied. |
| 12 The Taste of Banzo's Sword | title hint only | Identified: no. 91. |
| 13 The Tunnel | no. 86 | No. 86 is "The Living Buddha and the Tubmaker". The Tunnel is no. 60. |
| 14 A Single Flute Note | hint "The First Zen Teacher in Japan" | Identified: no. 68, "One Note of Zen" (Kakua). |
| 15 The Present Moment | hint "A Letter to a Dying Man" (no. 95) | No. 95 is a letter by Bassui. The matching entry is no. 7, "Announcement" (Tanzan). |
| 16 The Thief and the Master | title hint | Identified: no. 44, "The Thief Who Became a Disciple". |
| 17 The Blind Man's Lantern | title hint | Identified: no. 97, "Teaching the Ultimate". |
| 18 The Strawberry | no. 18 | Confirmed: no. 18, "A Parable". |
| 19 The Gates of Paradise | no. 57 | Confirmed: no. 57. |
| 20 The Giver Should Be Thankful | title hint | Identified: no. 53. |
| 21 The Silent Temple | title hint "Learning to Be Silent" | Identified: no. 71, "Learning to Be Silent". No. 100, "The Silent Temple", is a different story. |
| 22 The Black-Nosed Buddha | title hint | Identified: no. 49. |
| 23 The Stingy Artist | title hint | Identified: no. 47. |
| 24 Living Among the Poor | hint "Zen in a Beggar's Life" | Identified: no. 43. |
| 25 The Tea Master and the Warrior | hint: D. T. Suzuki, Zen and Japanese Culture | The narrative matches a modern anonymous retelling, "Tea Master", cited instead. 101 Zen Stories no. 55, "The Tea Master and the Assassin", is a different story. The older source was not located. |
| 26 The Flower Sermon | Gateless Gate case 6 (Z.06 overlap) | Confirmed as a Chan transmission legend; cross-reference to Z.06 case 6. |
| 27 The Rice Mill | Platform Sutra, lead only | Platform Sutra, 行由品: 差惠能破柴踏碓，經八月餘. |
| 28 The Wall | Bodhidharma tradition, lead only | Traditional legend; overview reference. |
| 29 Studying the Self | Dōgen, Genjōkōan | Confirmed as a teaching, not a story. |
| 30 The Begging Bowl | Ryōkan biographical tradition | Confirmed as a biographical portrait, not a single anecdote. |

Stories 29 and 30 are kept, as the instruction was not to drop stories; their status labels say that they are a teaching and a portrait rather than discrete anecdotes.

## Illustrations

- Stories 1, 2 and 4: the illustrations approved with the mockup.
- Story 3: redrawn so that the parents are clearly a mother and a father.
- Stories 5–27: new illustrations in the same ink-sketch style, each inspected for the story's scene and for the absence of text.
- Story 17: redrawn so that the lantern is extinguished, with a thin wisp of smoke, and the passerby bumps into the blind traveler, as the story requires. The earlier illustration showed the lantern lit.
- Stories 28–30: new illustrations in the same ink-sketch style (Bodhidharma facing the cave wall, Dōgen writing at a low desk, Ryōkan playing with village children beside his begging bowl), inspected for the story's scene and for the absence of text. Their paper tone was gently warmed to match the rest of the set.
- All 30 illustrations are included, as 1600×1200 WebP files (each under 250 KB) with 400×300 thumbnails.
