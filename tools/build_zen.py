#!/usr/bin/env python3
"""Builds src/zen.html from manuscripts/zen-landing-page.html (Javed Alam's supplied Zen landing page).

The supplied page is kept verbatim, with two mechanical changes:
  1. the Z.07 heading "Z.07 — Zen Masters and Texts" becomes "Z.07 — Zen Masters and Their Stories" (ordered by the PRD);
  2. the embedded base64 poster is written out to img/zen/zen-poster.png (same bytes) and referenced as a file.
Everything the editor adds (banner, node slots, links) carries the class "zen-ed" and is labelled as editorial.
tools/check_verbatim.py checks the result against the manuscript.
"""
import base64, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
MS = (ROOT / "manuscripts" / "zen-landing-page.html").read_text(encoding="utf-8")

OLD_Z07, NEW_Z07 = "Z.07 — Zen Masters and Texts", "Z.07 — Zen Masters and Their Stories"
assert MS.count(OLD_Z07) == 1
m = re.search(r'src="data:image/png;base64,([^"]+)"', MS)
png = base64.b64decode(m.group(1))
assert png == (ROOT / "img" / "zen" / "zen-poster.png").read_bytes()

style = re.search(r"<style>(.*?)</style>", MS, re.S).group(1)
body = re.search(r"<body>(.*)</body>", MS, re.S).group(1)
assert body.startswith("<main>") and body.endswith("</main>")
inner = body[len("<main>"):-len("</main>")]
inner = inner.replace(OLD_Z07, NEW_Z07)
inner = inner.replace(m.group(0), 'src="img/zen/zen-poster.png" width="1536" height="1024"')
inner = inner.replace("<header>", '<header id="zen">', 1)

# ---- scope the supplied CSS to the .zen-page container so it cannot restyle the site chrome ----
def scope(css):
    out = []
    for rule in css.split("}"):
        if not rule.strip():
            continue
        sel, _, decl = rule.partition("{")
        sels = []
        for s in sel.split(","):
            s = s.strip()
            if s == "*":
                sels += [".zen-page *"]
            elif s == "body":
                sels += [".zen-page"]
            elif s == "main":
                sels += [".zen-page"]          # the supplied <main> becomes the .zen-page container
            else:
                sels += [".zen-page " + s]
        out.append(",".join(sels) + "{" + decl.strip() + "}")
    return "\n".join(out)

NODES = [
 ("z-01", "Z.01", "Origins and Evolution",
  "Where did Zen come from, and how did it travel from India through China and Japan to the rest of the world?",
  [("Chan Buddhism and Daoist language (essay 3)", "reason-revelation-experience.html#chan-dao",
    "Essay 3 describes how early Chinese translators of Buddhist texts borrowed Daoist terms, and notes that Chan (Japanese: Zen) grew up later in a China whose language had been shaped partly by the Laozi and the Zhuangzi. It adds that shared vocabulary is not shared doctrine."),
   ("The Chinese classics map", "chinese-classics.html",
    "The map of the Tao Te Ching, Nasr's commentary on it, The Art of War and the I Ching, the Chinese classics beside which Chan developed."),
   ("Taoism, in the knowledge graph", "knowledge-graph.html#n=c%3Ataoism",
    "The graph node for Taoism, linked to this node as historical background, not as a claim that Chan is a form of Taoism.")]),
 ("z-02", "Z.02", "Foundational Teachings",
  "What do impermanence, emptiness, non-self, attachment, nonduality and awakening mean, and how are they related?",
  [("The usefulness of emptiness (Tao Te Ching chapter)", "tao-te-ching.html#emptiness",
    "Chapter 11 of the Tao Te Ching on the usefulness of empty space. An editorial comparison only: the Daoist and Buddhist ideas of emptiness are not the same."),
   ("The uncarved block (Tao Te Ching chapter)", "tao-te-ching.html#pu",
    "Pu, unworked wood, as unspoiled simplicity. An editorial comparison with the Zen interest in what comes before conceptual shaping."),
   ("Zen Buddhism and Taoism (Pirsig essay)", "robert-pirsig.html#zen-taoism",
    "The Pirsig essay says that Zen has long emphasized the distinction between intellectual descriptions of reality and the direct realization of reality.")]),
 ("z-03", "Z.03", "Mind and Consciousness",
  "What can be learned by examining awareness, attention, perception, conceptual thinking and the sense of self?",
  [("James H. Austin: what can a neurologist learn by sitting in Zen? (essay 6)", "mind-matter-life.html#austin",
    "Essay 6 on Austin, who began Zen practice in 1974 in Kyoto and wrote Zen and the Brain (1998)."),
   ("Absorption and the falling away of the \"I\" (essay 6)", "mind-matter-life.html#austin-absorption",
    "Austin's states in which attention turns inward and the physical sense of self drops away."),
   ("Consciousness (Suhrawardi article)", "suhrawardi-essay.html#sx-unifying",
    "The graph node for consciousness, where the Suhrawardi article treats self-awareness as the basic case of knowledge by presence. An editorial comparison across traditions.")]),
 ("z-04", "Z.04", "Direct Experience",
  "What is experiential understanding, and where do language and conceptual representation reach their limits?",
  [("What cannot be said, but can be hinted at (essay 3)", "reason-revelation-experience.html#hinting",
    "Essay 3 on experience that outruns language, with Bucke, al-Ghazali, Vivekananda, Gurdjieff and Ouspensky."),
   ("Dhawq, knowing by tasting (essay 3)", "reason-revelation-experience.html#ghazali-dhawq",
    "Al-Ghazali on knowing a state by being in it. An editorial comparison with direct experience in Zen."),
   ("Knowledge by presence (Suhrawardi article)", "suhrawardi-essay.html#sx-presence",
    "Suhrawardi's knowledge by presence, knowing by direct acquaintance rather than by representation. An editorial comparison."),
   ("Maps and territories (essay 2)", "knowledge-language-reality.html#korzybski",
    "Korzybski's point that the map is not the territory, set beside the Zen warning against mistaking words for what they point to. An editorial comparison.")]),
 ("z-05", "Z.05", "Meditation and Zazen",
  "What happens in posture, breathing, attention, observation and silent sitting?",
  [("James H. Austin and Zen practice (essay 6)", "mind-matter-life.html#austin",
    "Austin's Zen training and his study of meditation and the brain."),
   ("Between two breaths (essay 3)", "reason-revelation-experience.html#rajneesh-breath",
    "A breath-attention technique from the Vijñāna Bhairava Tantra, as discussed through Rajneesh. An editorial comparison of contemplative practices."),
   ("Samādhi (essay 3)", "reason-revelation-experience.html#vivekananda-ladder",
    "Vivekananda's steps of concentration ending in samādhi. An editorial comparison.")]),
 ("z-06", "Z.06", "Koans and Inquiry",
  "What happens when you encounter a traditional koan, a paradox, a dialogue or a Zen story?",
  [("Idries Shah and the teaching story (essay 1)", "selfhood-myth-meaning.html#shah",
    "Teaching stories that work on the listener in ways explanation does not. An editorial comparison with koans and Zen stories."),
   ("How can a story passed on by word of mouth carry knowledge? (home page)", "selfhood-myth-meaning.html#campbell",
    "Campbell, Shah's teaching stories, and how communities keep and change a tale.")]),
 ("z-07", "Z.07", "Zen Masters and Their Stories",
  "Who were the influential teachers, and what do their stories and writings show?",
  [("Idries Shah and the teaching story (essay 1)", "selfhood-myth-meaning.html#shah",
    "Stories used for teaching, set beside the stories told of Zen masters. An editorial comparison."),
   ("James H. Austin and his Zen teachers (essay 6)", "mind-matter-life.html#austin",
    "Essay 6 names Austin's teachers, the Rinzai teacher Nanrei Kobori in Kyoto and Myokyo-ni in London.")]),
 ("z-08", "Z.08", "Zen in Everyday Life",
  "How do ordinary activities, relationships, work, nature, art, poetry and creativity become places of practice?",
  [("Pirsig's Zen Buddhism and Taoism (Pirsig essay)", "robert-pirsig.html#zen-taoism",
    "The essay notes that Pirsig investigates the limits of conceptual thought through scientific reasoning and craftsmanship, without withdrawing from the material world."),
   ("Gumption (Pirsig essay)", "robert-pirsig.html#gumption",
    "The enthusiasm that sustains a person through a difficult task, in Pirsig's account of motorcycle maintenance. An editorial comparison with attention to ordinary work."),
   ("Wu wei: a practical example (essay 3)", "reason-revelation-experience.html#wu-wei",
    "Wu wei as restraint rather than avoidance, in an ordinary disagreement. An editorial comparison.")]),
]

def slots(nid, code, title, prompt, links):
    L = []
    L.append(f'<div class="zen-ed zen-node" data-node="{code}">')
    L.append(f'<p class="zen-ed-label">Editorial framework for node {code} · content to be supplied</p>')
    # action first: interactive experiences come first
    L.append(f'<div role="group" class="zen-slot zen-slot-interactive" id="{nid}-interactive" aria-labelledby="{nid}-interactive-h">')
    L.append(f'<h3 id="{nid}-interactive-h"><span class="zen-slot-n">1</span> Interactive experiences</h3>')
    L.append(f'<div class="zen-interactive-container" data-interactive-slot="{code}" id="{nid}-interactive-slot">')
    if nid == "z-04":
        L.append('<p class="zen-exp-link"><a href="zen/z04/index.html">Direct Experience: an experiential laboratory in six exercises →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the laboratory written for this monograph: attentive listening, looking without labeling, sensory awareness, observation and interpretation, silence, and change. The philosophical significance of each exercise is revealed after it is done. Use the browser’s Back button to return.</p>')
    elif nid == "z-08":
        L.append('<p class="zen-exp-link"><a href="zen/z08/index.html">Zen in Everyday Life: twelve everyday practices →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the collection written for this monograph: mindful eating, tea, walking, gardening, cooking, work, listening, simplicity, art, acceptance, silence and living in the present, each with a practical activity. Use the browser’s Back button to return.</p>')
    elif nid == "z-05":
        L.append('<p class="zen-exp-link"><a href="zen/z05/index.html">Meditation and Zazen: a daily practice environment →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the practice environment written for this monograph: sitting postures including a chair, guided zazen, natural breathing awareness, shikantaza, walking meditation, and a timer with optional bells and a silent mode. Use the browser’s Back button to return.</p>')
    elif nid == "z-03":
        L.append('<p class="zen-exp-link"><a href="zen/z03/index.html">Mind and Consciousness: an interactive laboratory in six experiences →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the laboratory written for this monograph: selective attention, optical illusions, attention switching, labeling, observing thoughts, and awareness and the sense of self. Each experience is followed by a short explanation that separates scientific findings from Zen interpretation. Use the browser’s Back button to return.</p>')
    elif nid == "z-02":
        L.append('<p class="zen-exp-link"><a href="zen/z02/index.html">Foundational Teachings: 14 teachings in five illustrated themes →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the illustrated collection of foundational teachings written for this monograph; each teaching begins with a short exercise, and distinguishes foundational Buddhist teachings from concepts especially associated with Chan and Zen. Use the browser’s Back button to return.</p>')
    elif nid == "z-01":
        L.append('<p class="zen-exp-link"><a href="zen/z01/index.html">Origins and Evolution: an illustrated timeline in 12 milestones →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the illustrated historical timeline of Zen, from Indian Buddhist origins to the modern world, written for this monograph; each milestone has its own page with sources. Use the browser’s Back button to return.</p>')
    elif nid == "z-07":
        L.append('<p class="zen-exp-link"><a href="zen/z07/index.html">Zen Masters and Their Stories: 30 illustrated stories →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the illustrated collection of 30 Zen stories, each in English and Chinese, with historical context and references. Use the browser’s Back button to return.</p>')
    elif nid == "z-06":
        L.append('<p class="zen-exp-link"><a href="zen/z06-koans.html">Koans and Inquiry: the 48 cases of <i>The Gateless Gate</i> →</a></p>')
        L.append('<p class="zen-why">Editorial link. Opens the introduction to the koan experience supplied for this node; from there, “Enter the 48 koans” opens the experience. Use the browser’s Back button to return.</p>')
    else:
        L.append('<p class="zen-ph">Placeholder. Interactive experiences for this node will be placed in this container when they are supplied.</p>')
    L.append('</div></div>')
    L.append(f'<div role="group" class="zen-slot" id="{nid}-abstract" aria-labelledby="{nid}-abstract-h">')
    L.append(f'<h3 id="{nid}-abstract-h"><span class="zen-slot-n">2</span> Brief abstract</h3>')
    L.append('<p class="zen-ph">Placeholder. A brief abstract for this node will be added when it is supplied. The sentence above, from the supplied landing page, describes the node\'s scope.</p>')
    L.append('</div>')
    L.append(f'<div role="group" class="zen-slot" id="{nid}-theory" aria-labelledby="{nid}-theory-h">')
    L.append(f'<h3 id="{nid}-theory-h"><span class="zen-slot-n">3</span> Theoretical knowledge</h3>')
    L.append('<p class="zen-ph">Placeholder. Theoretical knowledge for this node will be added when it is supplied.</p>')
    L.append('</div>')
    L.append(f'<div role="group" class="zen-slot" id="{nid}-references" aria-labelledby="{nid}-references-h">')
    L.append(f'<h3 id="{nid}-references-h"><span class="zen-slot-n">4</span> Open references</h3>')
    L.append('<p class="zen-ph">Placeholder. Open references for this node will be added when they are supplied.</p>')
    L.append('</div>')
    L.append(f'<div role="group" class="zen-slot" id="{nid}-assessment" aria-labelledby="{nid}-assessment-h">')
    L.append(f'<h3 id="{nid}-assessment-h"><span class="zen-slot-n">5</span> Assessment and reflection</h3>')
    L.append('<p class="zen-ph">Placeholder. Assessment for this node will be added when it is supplied. Until then, a reflection prompt:</p>')
    L.append(f'<p class="zen-prompt">{prompt}</p>')
    L.append(f'<div class="zen-feedback" data-feedback="{nid}" hidden><p class="zen-fb-q" id="{nid}-fb-q">Was this node useful to you?</p>'
             f'<div class="zen-fb-btns" role="group" aria-labelledby="{nid}-fb-q">'
             f'<button type="button" data-v="yes" aria-pressed="false">Yes</button>'
             f'<button type="button" data-v="partly" aria-pressed="false">Partly</button>'
             f'<button type="button" data-v="no" aria-pressed="false">Not yet</button></div>'
             f'<p class="zen-fb-status" role="status" aria-live="polite"></p>'
             f'<p class="zen-fb-note">Your answer stays in this browser only. Nothing is sent anywhere.</p></div>')
    L.append('</div>')
    L.append(f'<div role="group" class="zen-slot zen-related" id="{nid}-related" aria-labelledby="{nid}-related-h">')
    L.append(f'<h3 id="{nid}-related-h">Connections in this monograph <span class="zen-ed-small">(editorial)</span></h3>')
    L.append('<ul>')
    for label, href, why in links:
        L.append(f'<li><a href="{href}">{label}</a><span class="zen-why">{why}</span></li>')
    L.append('</ul>')
    L.append(f'<p class="zen-graph-link"><a href="knowledge-graph.html#n=c%3A{nid}">See {code} in the knowledge graph</a></p>')
    L.append('</div>')
    L.append('</div>')
    return "\n".join(L)

for nid, code, title, prompt, links in NODES:
    pat = re.compile(r'(<details id="' + nid + r'">.*?)(</details>)', re.S)
    assert len(pat.findall(inner)) == 1, nid
    inner = pat.sub(lambda mm: mm.group(1) + "\n" + slots(nid, code, title, prompt, links) + "\n" + mm.group(2), inner, count=1)

# editorial navigation: the eight nodes, in the order of their identifiers (not a learning sequence)
nav_items = "\n".join(f'<li><a href="#{nid}"><span class="zen-nav-code">{code}</span> {title}</a></li>' for nid, code, title, _, _ in NODES)
node_nav = f'''<nav class="zen-ed zen-node-nav no-listen" id="zen-nodes" aria-labelledby="zen-nodes-h">
<p class="zen-ed-label" id="zen-nodes-h">Editorial navigation · the eight knowledge nodes</p>
<ol>
{nav_items}
</ol>
<p class="zen-nav-note">The identifiers Z.01–Z.08 are permanent. Their numbering does not set a development or learning sequence.</p>
</nav>'''
inner = inner.replace('<div class="grid">', node_nav + '\n<div class="grid">', 1)

banner = '''<aside class="note editorial-banner zen-ed no-listen" id="editorial-banner" aria-label="Editorial note on the Zen landing page">
<p class="tag">Editorial note</p>
<p>The landing page below, from its heading to its closing line, is the Zen landing page supplied by Javed Alam, kept as supplied. One heading was changed as instructed: Z.07, which read “Z.07 — Zen Masters and Texts”, now reads “Z.07 — Zen Masters and Their Stories”. The poster is the supplied image, stored as a separate file instead of embedded in the page; the image itself is unchanged, so it still shows the earlier label “Z.07 Zen Masters &amp; Texts”.</p>
<p>Everything marked “Editorial” was added by the editor for this edition: this note, the node navigation, and inside each node the five parts (interactive experiences, brief abstract, theoretical knowledge, open references, and assessment and reflection), which are placeholders until their content is supplied, and the links to other parts of the monograph. Those links are connections and comparisons drawn by the editor, not claims that one tradition influenced another, and not statements by Javed Alam.</p>
</aside>'''

closing = '''<aside class="note zen-ed no-listen" id="zen-graph" aria-label="Editorial: Zen in the knowledge graph">
<p class="tag">Editorial addition</p>
<p>Zen and its eight nodes are part of the <a href="knowledge-graph.html#n=c%3Azen">knowledge graph of the whole book</a>, connected to related passages elsewhere in the monograph. <a href="questions.html#theme-zen">Start with a question</a> about Zen.</p>
</aside>
<p class="zen-back no-listen"><a href="#zen">Back to the top of the Zen page</a></p>'''

script = '''<script>
(function(){
  // Open the node a link points to (zen.html#z-06 or zen.html#z-06-interactive), including on hash changes.
  function openTarget(){
    var id = decodeURIComponent((location.hash || "").slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var d = el.closest("details");
    if (d && !d.open) d.open = true;
    if (d || el.id === "zen-nodes") el.scrollIntoView({block: "start"});
  }
  window.addEventListener("hashchange", openTarget);
  window.addEventListener("DOMContentLoaded", openTarget);
  // "Was this node useful?" — stored in this browser only (localStorage); nothing is sent anywhere.
  document.addEventListener("DOMContentLoaded", function(){
    var KEY = "pk-zen-feedback-v1";
    function load(){ try { return JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { return {}; } }
    function save(o){ try { localStorage.setItem(KEY, JSON.stringify(o)); return true; } catch (e) { return false; } }
    document.querySelectorAll(".zen-feedback").forEach(function(box){
      box.hidden = false;
      var nid = box.getAttribute("data-feedback");
      var status = box.querySelector(".zen-fb-status");
      var btns = box.querySelectorAll("button[data-v]");
      function show(v, saved){
        btns.forEach(function(b){ b.setAttribute("aria-pressed", b.getAttribute("data-v") === v ? "true" : "false"); });
        status.textContent = v ? (saved ? "Thank you. Your answer is saved in this browser." : "Thank you. Your answer could not be saved in this browser.") : "";
      }
      show(load()[nid], true);
      btns.forEach(function(b){
        b.addEventListener("click", function(){
          var o = load(); var v = b.getAttribute("data-v");
          if (o[nid] === v) { delete o[nid]; v = null; } else { o[nid] = v; }
          var ok = save(o);
          show(v, ok);
        });
      });
    });
  });
})();
</script>'''

out = f'''<div class="zen-wrap">
{banner}
<div class="zen-page manuscript" id="manuscript">
{inner}
</div>
{closing}
</div>
<style>
/* Supplied Zen landing page CSS, scoped to .zen-page (manuscripts/zen-landing-page.html) */
{scope(style)}
</style>
{script}
'''
(ROOT / "src" / "zen.html").write_text(out, encoding="utf-8")
print("wrote src/zen.html", len(out))
print(scope(style))
