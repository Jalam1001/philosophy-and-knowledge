#!/usr/bin/env python3
"""Builds the Art of War Phase 1 pages in art-of-war/ from aw-content.json and the chapter texts."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
D = json.loads((HERE / 'aw-content.json').read_text(encoding='utf-8'))
CH = json.loads((ROOT.parent / 'chapters.json').read_text(encoding='utf-8')) if (ROOT.parent / 'chapters.json').exists() else json.loads(pathlib.Path('/workspace/aw/chapters.json').read_text(encoding='utf-8'))
if '4' not in CH:
    CH.update(json.loads(pathlib.Path('/workspace/aw/chapters46.json').read_text(encoding='utf-8')))
if '7' not in CH:
    CH.update(json.loads((HERE / 'chapters713.json').read_text(encoding='utf-8')))
LABS = {k: pathlib.Path(f'/workspace/aw/lab-{k}.html').read_text(encoding='utf-8') for k in ('planning', 'resources', 'negotiation', 'readiness', 'energy', 'weak')}
e = html.escape
ALL = D['all']
REFS = D['references']
DEV = {c['n']: c for c in D['chapters']}

HEAD = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="nav.css"></head>
<body>
<img class="deco deco-maple" src="img/deco-maple.webp" alt="" aria-hidden="true">
<img class="deco deco-mountains" src="img/deco-mountains.webp" alt="" aria-hidden="true">
<img class="deco deco-bamboo" src="img/deco-bamboo.webp" alt="" aria-hidden="true">
<div class="page">
<header class="mast">
  <p class="crumb">{crumb}</p>
  <div class="mast-row"><img class="enso" src="img/deco-enso.webp" alt="" aria-hidden="true"><h1>{h1}</h1></div>
  <div class="zh-line"><p class="zh-title" lang="zh-Hant">{zh}</p><span class="seal" lang="zh-Hant" aria-hidden="true">兵</span></div>
  <p class="subtitle">{sub}</p>
</header>
'''
FOOT = '''<footer>The Art of War · <span lang="zh-Hant" class="zh">孫子兵法</span> · <a href="../art-of-war.html">Read the full text (Chinese and English)</a> · <a href="../chinese-classics.html">Chinese classics</a> · <a href="../index.html">Home</a></footer>
{nav}
</div>
{script}
</body></html>
'''

def nav(prev, home_label, nxt):
    def item(x, cls):
        if not x:
            return f'<span class="{cls} zen-nav-off" aria-hidden="true"></span>'
        href, label, aria = x
        return f'<a class="{cls}" href="{href}" aria-label="{e(aria)}">{label}</a>'
    return f'''<!-- aw-nav:start -->
<nav class="zen-nav zen-nav-item" aria-label="Pages in this section">
{item(prev, "zen-nav-prev")}
<a class="zen-nav-home" href="index.html">{home_label}</a>
<a class="zen-nav-home" href="../index.html" aria-label="Home, the main page">Home</a>
{item(nxt, "zen-nav-next")}
</nav>
<!-- aw-nav:end -->'''

toc_script = '''<script>
(function(){
  var KEY='aw.tocScroll';
  if('scrollRestoration' in history){ history.scrollRestoration='manual'; }
  function restore(){
    try{
      var y=sessionStorage.getItem(KEY);
      if(y!==null){ window.scrollTo(0,parseInt(y,10)||0); }
    }catch(err){}
  }
  restore();
  window.addEventListener('pageshow',restore);
  if(document.fonts&&document.fonts.ready){ document.fonts.ready.then(restore); }
  window.addEventListener('load',restore);
  document.querySelectorAll('a.entry').forEach(function(a){
    a.addEventListener('click',function(){ try{ sessionStorage.setItem(KEY,String(window.scrollY)); }catch(err){} });
  });
})();
</script>'''

def head(title, desc, crumb, h1, zh, sub):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=h1, zh=zh, sub=sub)

def paras(items):
    return '\n'.join(f'<p class="en">{e(p)}</p>' for p in items)

# ---------------- landing ----------------
nodes = []
for n, en, zh in ALL:
    href = f'aw-{n:02d}.html'
    cls = 'entry tc-card'
    note = ''
    nodes.append(f'''<li id="aw-{n:02d}"><a class="{cls}" href="{href}"><span class="aw-code">AW.{n:02d}</span><span class="meta"><span class="t-en">{e(en)}</span>{note}</span><span class="t-zh" lang="zh-Hant">{e(zh)}</span><span class="chev" aria-hidden="true">›</span></a></li>''')

landing = head(
    "The Art of War · 孫子兵法 — Philosophy and Knowledge",
    "The Art of War by Sun Tzu: a landing page with thirteen chapter nodes, interactive laboratories for the first six chapters, and connections to the Tao Te Ching, the I Ching and Zen.",
    '<a href="../index.html">Home</a> · <a href="../chinese-classics.html">Chinese classics</a> · The Art of War',
    "The Art of War", "孫子兵法",
    "Strategy, decision-making and effective action."
) + f'''
<main class="frame"><div class="panel">
<figure class="hero-fig">
<img src="img/aw-hero.webp" width="1600" height="1200" alt="A strategist in a pavilion overlooking mountains, studying bamboo slips in natural light">
<figcaption>Calculation before action <span class="zh" lang="zh-Hant">廟算</span></figcaption>
</figure>
<section class="intro-block" aria-labelledby="intro-h">
<h2 id="intro-h" class="sec-h">Sun Tzu and The Art of War<span class="zh" lang="zh-Hant">孫子與孫子兵法</span></h2>
<div class="text ms-text">
<p class="en">The Art of War, 孫子兵法, is a short Chinese classic of strategy in thirteen chapters, traditionally ascribed to Sun Tzu (Sunzi). It was shaped during the Warring States period, when rival states fought for survival, and it has been read for centuries as a book about preparation, cost, timing and the intelligent use of force.</p>
<p class="en">This section treats it as the fourth Chinese wisdom node of this monograph, beside the Tao Te Ching, the I Ching and Zen. The original book is about war. The interactive laboratories here use its ideas for civilian questions: planning, resources, negotiation, preparedness, coordination and adaptation. Each chapter keeps the military context and the modern reading apart.</p>
</div>
<p class="mocknote">Editorial content. The Chinese text follows Wikisource, and the English is Lionel Giles’s translation of 1910. The laboratories are simplified illustrations, not predictions.</p>
<p class="aw-fulltext"><a class="btn" href="../art-of-war.html">Read the full text (Chinese and English) <span lang="zh-Hant" class="zh">閱讀全文</span></a></p>
<p class="toc-intro">Thirteen chapters · touch a node to open it.<span class="zh" lang="zh-Hant">十三篇 · 輕觸任一節點即可開始。</span></p>
</section>
<section class="theme aw-chapters" id="chapters" aria-labelledby="chapters-h">
<div class="theme-head"><h2 id="chapters-h">The thirteen chapters<span class="zh" lang="zh-Hant">十三篇</span></h2><p>Each chapter, AW.01 to AW.13, opens its own page.</p></div>
<ol class="tc-list aw-nodes">
{chr(10).join(nodes)}
</ol>
</section>
<section class="box" id="traditions" aria-labelledby="trad-h">
<h3 id="trad-h">Four Chinese wisdom traditions<span class="zh" lang="zh-Hant">四種中國智慧傳統</span> <span class="ed">(editorial)</span></h3>
<ul class="conns">
<li><a href="../tao-te-ching.html">Tao Te Ching · 道德經</a><span class="why">Nature, harmony and existence. Strategic restraint, yielding, and knowing when to stop.</span></li>
<li><a href="https://jalam1001.github.io/i-ching-living-oracle/" rel="noopener">I Ching · 易經</a><span class="why">Change, uncertainty and possibilities. A separate app, the I Ching Living Oracle. See also the <a href="../chinese-classics.html#i-ching-note">note on the I Ching</a> in this monograph.</span></li>
<li><a href="../zen.html">Zen · 禪</a><span class="why">Awareness, experience and practice. Attention and disciplined action.</span></li>
<li><a href="../art-of-war.html">Read the full text (Chinese and English)</a><span class="why">Introduction, seven ideas, comparisons with the Tao Te Ching, and all thirteen chapters in Chinese and in Giles’s English.</span></li>
<li><a href="../chinese-classics.html">Chinese classics: a map</a><span class="why">The map that gathers these traditions.</span></li>
</ul>
</section>
<section class="box" id="sources" aria-labelledby="src-h">
<h3 id="src-h">Sources and references<span class="zh" lang="zh-Hant">資料來源</span></h3>
<ul class="refs">
{chr(10).join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in REFS.values())}
</ul>
</section>
</div></main>
''' + FOOT.format(nav=nav(None, "Art of War", ("aw-01.html", 'AW.01 <span aria-hidden="true">→</span>', "Next: AW.01 Laying Plans")), script=toc_script)
(HERE / 'index.html').write_text(landing, encoding='utf-8')

SECOND = {1: ('calculation', 'Counting before acting', '計算'), 3: ('negotiation', 'Talking before confronting', '談判'), 5: ('rolling', 'Round stones on a mountainside', '圓石')}
HOOK = {
 7: "How do you reach the goal first without exhausting everyone on the way?",
 8: "When should a sound rule be set aside because the situation has changed?",
 9: "What do small signs tell you about what is really happening?",
 10: "How much does the ground decide, and how much does the leader?",
 11: "How does the situation people find themselves in change how they act?",
 12: "When is a powerful tool worth using, and what must be in place first?",
 13: "What is it worth to know the real situation before you act?",
 4: 'How ready are you, and is this the moment to act?',
 5: 'How can many people act as one, and when does momentum build?',
 6: 'Where does your effort make the most difference?',
 1: 'Before you commit, what would you want to know?',
 2: 'How long can a plan keep spending before the cost outweighs the gain?',
 3: 'Can you reach your aim without a fight that damages everyone?',
}
ALT = {7: 'An army column marching in good order along a mountain road at dawn, with a drummer, a standard bearer and a mounted commander', 8: 'A strategist in a pavilion studying a terrain map, with roads branching through hills and a river valley beyond', 9: 'An army halted beside a river, scouts reading tracks on the ground while birds rise over the trees on the far bank', 10: 'Officers standing on a ridge above a mountain pass, pointing out the winding paths through steep cliffs', 11: 'Soldiers seated around a small campfire at dusk in mountain country, listening to a commander', 12: 'A night camp lit by watch fires and signal beacons burning on the hilltops under a starry sky', 13: 'Two men in plain dress exchanging a bamboo message tube beside a stream, while a scout watches the road from a rock', 4: 'A prepared hilltop encampment at dawn, with soldiers checking stores and repairing the palisade while a commander surveys the valley', 5: 'Troops moving in formation while a drummer beats a large drum and a crossbowman takes aim', 6: 'A mountain stream flowing around boulders, with a scholar seated on the bank watching the water'}
LABNAME = {1: 'strategic-planning laboratory', 2: 'resource laboratory', 3: 'negotiation laboratory'}

for n in range(1, 14):
    c = DEV[n]
    zh_html = '\n'.join(CH[str(n)]['zh'])
    en_html = '\n'.join(CH[str(n)]['en'])
    conns = list(c['connections'])
    extra_conn = {
      4: [], 5: [], 6: [],
      1: [('../tao-te-ching.html#knowing-stop', 'Tao Te Ching: knowing when to stop', 'Restraint before commitment.'),
          ('https://jalam1001.github.io/i-ching-living-oracle/', 'I Ching Living Oracle', 'Change and uncertainty before a decision. External app.')],
      2: [('../tao-te-ching.html#knowing-stop', 'Tao Te Ching: knowing when to stop', 'When continuing costs more than it returns.'),
          ('../zen/z08/topic-08.html', 'Z.08: Simplicity and Nonattachment', 'Not holding on to what has already been spent.')],
      3: [('../reason-revelation-experience.html#wu-wei', 'Wu wei', 'Acting without forcing, set beside winning without fighting.'),
          ('../zen.html', 'Zen', 'Awareness of oneself and of others.')],
    }.get(n, [])
    # avoid duplicates
    have = {h for h, _, _ in conns}
    for item in extra_conn:
        if item[0] not in have:
            conns.append(item)
    conn_html = '\n'.join(f'<li><a href="{e(h)}"{ " rel=\"noopener\"" if h.startswith("http") else ""}>{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in conns)
    refs = list(c['refs'])
    if n == 3 and 'sep-gt' not in refs:
        refs.append('sep-gt')
    ref_html = '\n'.join(f'<li><a href="{e(REFS[k][1])}" rel="noopener">{e(REFS[k][0])}</a></li>' for k in refs)
    second = ''
    if n in SECOND:
        img, cap, czh = SECOND[n]
        second = f'''<figure class="ms-figure">
<img src="img/aw-{img}.webp" width="1600" height="1200" alt="{e(cap)}" loading="lazy">
<figcaption>{e(cap)} <span class="zh" lang="zh-Hant">{czh}</span></figcaption>
</figure>'''
    prev = ('index.html', '← <span aria-hidden="true"></span>Art of War', 'Previous: Art of War landing') if n == 1 else (f'aw-{n-1:02d}.html', f'<span aria-hidden="true">←</span> AW.{n-1:02d}', f'Previous: AW.{n-1:02d}')
    if n == 1:
        prev = ('index.html', '<span aria-hidden="true">←</span> Art of War', 'Previous: Art of War landing')
    if n < 3:
        nxt = (f'aw-{n+1:02d}.html', f'AW.{n+1:02d} <span aria-hidden="true">→</span>', f'Next: AW.{n+1:02d}')
    elif n < 6:
        nxt = (f'aw-{n+1:02d}.html', f'AW.{n+1:02d} <span aria-hidden="true">→</span>', f'Next: AW.{n+1:02d}')
    elif n < 13:
        nxt = (f'aw-{n+1:02d}.html', f'AW.{n+1:02d} <span aria-hidden="true">→</span>', f'Next: AW.{n+1:02d}')
    else:
        nxt = None
    page = head(
        f"AW.{n:02d} — {c['en']} · {c['zh']} — The Art of War",
        e(c['abstract']),
        f'<a href="../index.html">Home</a> · <a class="to-toc" href="index.html#aw-{n:02d}">The Art of War</a> · AW.{n:02d}',
        "The Art of War", "孫子兵法",
        "Strategy, decision-making and effective action."
    ) + f'''
<main class="frame"><div class="panel">
<article data-chapter="{n}">
<p class="ms-kicker">AW.{n:02d} · Chapter {n} of 13</p>
<div class="story-title"><h2>{e(c['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(c['zh'])}</span></span></div>
<p class="hook">{e(HOOK[n])}</p>
<figure class="ms-figure">
<img src="img/aw-{c['img']}.webp" width="1600" height="1200" alt="{e(ALT.get(n, c['en']))}">
<figcaption>AW.{n:02d} · {e(c['en'])} <span class="zh" lang="zh-Hant">{e(c['zh'])}</span></figcaption>
</figure>
<section aria-labelledby="abs-h">
<h3 id="abs-h" class="sec-h">Abstract<span class="zh" lang="zh-Hant">提要</span></h3>
<div class="text ms-text"><p class="en">{e(c['abstract'])}</p></div>
</section>
{LABS[c['lab']] if c.get('lab') else '<!-- laboratory: none yet; a lab for this chapter can be added here later -->'}
{second}
<section class="texts" aria-labelledby="txt-h">
<h3 id="txt-h" class="sec-h">The text<span class="zh" lang="zh-Hant">原文與譯文</span></h3>
<details class="aw-text">
<summary>Chinese text · <span lang="zh-Hant">中文原文</span></summary>
<div class="zh-block" lang="zh-Hant">
{zh_html}
</div>
</details>
<details class="aw-text"{" open" if n >= 7 else ""}>
<summary>English translation · Lionel Giles, 1910</summary>
<div class="text ms-text giles">
{en_html}
</div>
</details>
<p class="lab-note">The Chinese text is from Wikisource. The English is Lionel Giles’s translation of 1910, public domain. Both are the same texts used in the <a href="../art-of-war.html#ch-{n}">full text</a>.</p>
</section>
<section class="explain" aria-labelledby="int-h">
<h3 id="int-h" class="sec-h">Interpretation<span class="zh" lang="zh-Hant">解讀</span></h3>
<div class="two-reads">
<div class="read military">
<h4>Original military context</h4>
{paras(c['military'])}
</div>
<div class="read civilian">
<h4>Modern civilian reading <span class="ed">(editorial)</span></h4>
{paras(c['civilian'])}
</div>
</div>
</section>
<section class="box" aria-labelledby="app-h">
<h3 id="app-h">Modern applications<span class="zh" lang="zh-Hant">現代應用</span> <span class="ed">(editorial)</span></h3>
<ul class="apps">
{chr(10).join(f'<li>{e(a)}</li>' for a in c['applications'])}
</ul>
</section>
<div class="lower">
<section class="box" aria-labelledby="con">
<h3 id="con">Connections<span class="zh" lang="zh-Hant">相關連結</span> <span class="ed">(editorial)</span></h3>
<ul class="conns">
{conn_html}
</ul>
</section>
<section class="box" aria-labelledby="ref">
<h3 id="ref">References<span class="zh" lang="zh-Hant">參考文獻</span></h3>
<ul class="refs">
{ref_html}
</ul>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#aw-{n:02d}">← Return to The Art of War <span class="zh" lang="zh-Hant">返回孫子兵法</span></a></div>
</article>
</div></main>
''' + FOOT.format(nav=nav(prev, "Art of War", nxt), script=('' if not c.get('lab') else ('<script src="lab.js"></script>' if n <= 3 else '<script src="lab2.js"></script>')))
    (HERE / f'aw-{n:02d}.html').write_text(page, encoding='utf-8')

print('built landing + 13 chapters')
