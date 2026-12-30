#!/usr/bin/env python3
"""Builds the Z.04 app (zen/z04/) from z04-content.json, reusing the Z.02 design (style.css, decorations, fonts)."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z04-content.json').read_text(encoding='utf-8'))
L = D['labs']
GR = D['groups']
R = D['references']
N = len(L)
assert N == 6
e = html.escape
TITLE = "Direct Experience"
ZH = "直接經驗"
SUB = "An experiential laboratory: six short exercises. The philosophical significance of each is revealed after you have done it."
GROUP_OF = {i: g for g in GR for i in g['items']}
assert sorted(GROUP_OF) == list(range(1, N + 1))
KINDS = {1: 'listen', 2: 'look', 3: 'senses', 4: 'observe', 5: 'silence', 6: 'change'}

HEAD = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="style.css"></head>
<body>
<img class="deco deco-maple" src="img/deco-maple.webp" alt="" aria-hidden="true">
<img class="deco deco-mountains" src="img/deco-mountains.webp" alt="" aria-hidden="true">
<img class="deco deco-bamboo" src="img/deco-bamboo.webp" alt="" aria-hidden="true">
<div class="page">
<header class="mast">
  <p class="crumb">{crumb}</p>
  <div class="mast-row"><img class="enso" src="img/deco-enso.webp" alt="" aria-hidden="true"><h1>{h1}</h1></div>
  <div class="zh-line"><p class="zh-title" lang="zh-Hant">{zh}</p><span class="seal" lang="zh-Hant" aria-hidden="true">禪</span></div>
  <p class="subtitle">{sub}</p>
</header>
'''
FOOT = '''<footer>Z.04 · Direct Experience · <span lang="zh-Hant" class="zh">直接經驗</span> · <a href="../../zen.html#z-04">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=TITLE, zh=ZH, sub=SUB)

toc_script = '''<script>
(function(){
  var KEY='z04.tocScroll';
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
page_script = '<script src="lab.js"></script>'
ref_script = '''<script>
(function(){
  var KEY='z04.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null;
      try{ saved=sessionStorage.getItem(KEY); }catch(err){}
      if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
})();
</script>'''

# ---------------- entrance ----------------
groups = []
for g in GR:
    cards = []
    for i in g['items']:
        t = L[i-1]
        cards.append(f'''<li id="t{i:02d}"><a class="entry tc-card" href="lab-{i:02d}.html"><span class="tc-num" aria-hidden="true">{i}</span><span class="meta"><span class="t-en">{e(t['en'])}</span><span class="t-zh" lang="zh-Hant">{e(t['zh'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')
    groups.append(f'''<section class="theme" id="group-{g['id']}" aria-labelledby="group-{g['id']}-h">
<figure class="theme-fig"><img src="img/z04-{g['img']}.webp" width="1600" height="1200" alt="" loading="lazy"></figure>
<div class="theme-head"><h2 id="group-{g['id']}-h">{e(g['en'])}<span class="zh" lang="zh-Hant">{e(g['zh'])}</span></h2><p>{e(g['blurb'])}</p></div>
<ol class="tc-list">
{chr(10).join(cards)}
</ol>
</section>''')

toc = head("Z.04 Direct Experience — 直接經驗", "An experiential laboratory in six exercises: attentive listening, looking without labeling, sensory awareness, observation and interpretation, silence, and change.",
           '<a href="../../zen.html#z-04">Zen</a> · Z.04') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">The Laboratory · touch an exercise to open it.<span class="zh" lang="zh-Hant">體驗實驗室 · 輕觸任一練習即可開始。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Each exercise comes first. Its philosophical significance is revealed only after you have done it. These exercises are for reflection, not experiments or diagnoses.</p>
<div class="themes">
{chr(10).join(groups)}
</div>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.04 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

LABS_Z04 = {
'listen': '''<section class="lab box" data-lab="listen" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">For one minute, listen. You can listen to the sounds around you, or let the page play a few gentle sounds: a bell, a water drop, a breath of wind. Each time you notice a sound, touch “I heard a sound”. If sound is not available, just listen to the room.</p>
<div class="lab-actions">
<button type="button" class="ix-btn ls-choice" data-mode="room">Listen to the room</button>
<button type="button" class="ix-btn ls-choice" data-mode="sounds">Play gentle sounds</button>
</div>
<div class="ls-run" hidden>
<p class="ls-status" aria-live="polite"></p>
<p class="ls-clock th-clock"></p>
<p class="ls-count th-count" aria-live="polite"></p>
<div class="lab-actions"><button type="button" class="ix-btn ls-tap th-tap">I heard a sound</button></div>
</div>
<p class="ls-result lab-result-line" aria-live="polite" hidden></p>
<div class="lab-actions"><button type="button" class="ix-btn ls-again" hidden>Listen again</button></div>
</section>''',
'look': '''<section class="lab box" data-lab="look" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Choose one object near you, or look at the picture above. For 45 seconds, simply look at it. When a name or a thought about it appears, notice that, and return to looking: colours, edges, light, texture. Try not to name it.</p>
<p class="lk-clock th-clock" hidden></p>
<div class="lab-actions"><button type="button" class="ix-btn lk-start">Start 45 seconds</button><button type="button" class="ix-btn lk-skip">I have finished looking</button></div>
<p class="lk-done lab-result-line" aria-live="polite" hidden>You have looked. Notice what you saw that no name quite captures.</p>
</section>''',
'senses': '''<section class="lab box" data-lab="senses" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Touch each sense in turn, and pause for a few seconds to notice it directly.</p>
<div class="lab-answers">
<button type="button" class="ix-btn sn-btn" aria-pressed="false" data-k="1" data-resp="Seeing: notice colours and light, without looking for anything in particular.">Seeing</button>
<button type="button" class="ix-btn sn-btn" aria-pressed="false" data-k="2" data-resp="Hearing: notice near and distant sounds, and the quiet between them.">Hearing</button>
<button type="button" class="ix-btn sn-btn" aria-pressed="false" data-k="3" data-resp="Touch: notice the contact of your hands, feet or seat with what supports them.">Touch</button>
<button type="button" class="ix-btn sn-btn" aria-pressed="false" data-k="4" data-resp="Smell and taste: notice any scent in the air, or the taste that remains in the mouth.">Smell and taste</button>
<button type="button" class="ix-btn sn-btn" aria-pressed="false" data-k="5" data-resp="Body: notice temperature, posture, and the movement of breathing.">The body</button>
</div>
<div class="sn-out" aria-live="polite" hidden><ul class="ix-list"></ul><p class="sn-done" hidden>You have visited each sense. Notice which one was most vivid just now.</p></div>
</section>''',
'observe': '''<section class="lab box" data-lab="observe" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Read each sentence. Is it an observation, reporting what could be seen or heard, or an interpretation, adding a cause, motive or judgment?</p>
<div class="ob-card" data-k="1" data-answer="observation" data-explain="The sentence reports what could be seen: a wet street. It does not say why.">
<p class="ob-sentence">“The street is wet.”</p>
<div class="lab-answers"><button type="button" class="ix-btn" aria-pressed="false" data-kind="observation">Observation</button><button type="button" class="ix-btn" aria-pressed="false" data-kind="interpretation">Interpretation</button></div>
<p class="ob-fb" hidden></p></div>
<div class="ob-card" data-k="2" data-answer="interpretation" data-explain="It may have rained, but the street could be wet for other reasons. The cause is added.">
<p class="ob-sentence">“It rained last night.”</p>
<div class="lab-answers"><button type="button" class="ix-btn" aria-pressed="false" data-kind="observation">Observation</button><button type="button" class="ix-btn" aria-pressed="false" data-kind="interpretation">Interpretation</button></div>
<p class="ob-fb" hidden></p></div>
<div class="ob-card" data-k="3" data-answer="observation" data-explain="The sentence reports a sound. What made it is not stated.">
<p class="ob-sentence">“There is a tapping sound at the window.”</p>
<div class="lab-answers"><button type="button" class="ix-btn" aria-pressed="false" data-kind="observation">Observation</button><button type="button" class="ix-btn" aria-pressed="false" data-kind="interpretation">Interpretation</button></div>
<p class="ob-fb" hidden></p></div>
<div class="ob-card" data-k="4" data-answer="interpretation" data-explain="The person’s feelings are inferred. The face alone does not show them.">
<p class="ob-sentence">“She is annoyed with me.”</p>
<div class="lab-answers"><button type="button" class="ix-btn" aria-pressed="false" data-kind="observation">Observation</button><button type="button" class="ix-btn" aria-pressed="false" data-kind="interpretation">Interpretation</button></div>
<p class="ob-fb" hidden></p></div>
<p class="ob-done lab-result-line" aria-live="polite" hidden>You have considered all four sentences.</p>
</section>''',
'silence': '''<section class="lab box" data-lab="silence" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">If you can, put the device down or turn it face down, and sit quietly for one minute without speaking or reading. This page makes no sound. When you notice a sound, you may touch the button, or simply notice it. Then return.</p>
<div class="si-run" hidden>
<p class="si-clock th-clock"></p>
<p class="si-count th-count" aria-live="polite"></p>
<div class="lab-actions"><button type="button" class="ix-btn si-tap th-tap">I noticed a sound</button></div>
</div>
<div class="lab-actions"><button type="button" class="ix-btn si-start">Start one minute of silence</button></div>
<p class="si-result lab-result-line" aria-live="polite" hidden></p>
</section>''',
'change': '''<section class="lab box" data-lab="change" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Touch each invitation and take a few seconds to observe.</p>
<div class="lab-answers ch-list">
<button type="button" class="ix-btn ch-btn" aria-pressed="false" data-k="1" data-resp="Breath: notice one breath from its beginning to its end. It arises and passes.">One breath</button>
<button type="button" class="ix-btn ch-btn" aria-pressed="false" data-k="2" data-resp="Sound: listen to a sound fade away. Where does it go?">A fading sound</button>
<button type="button" class="ix-btn ch-btn" aria-pressed="false" data-k="3" data-resp="Light: notice how the light in the room or outside is slightly different from a moment ago.">Changing light</button>
<button type="button" class="ix-btn ch-btn" aria-pressed="false" data-k="4" data-resp="Body: notice sensations in the body shifting, even while sitting still.">Sensations in the body</button>
</div>
<div class="ch-out" aria-live="polite" hidden><ul class="ix-list"></ul><p class="ch-done" hidden>Each of these changed while you observed it.</p></div>
</section>''',
}
LABS = LABS_Z04

for i, t in enumerate(L, 1):
    g = GROUP_OF[i]
    side = []
    for j, o in enumerate(L, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="lab-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    sig = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['significance'])
    sci = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['science'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in t['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a></li>' for k in t['refs'])
    page = head(f"{i}. {e(t['en'])} — Z.04 Direct Experience", e(t['significance'][0][:150]),
                f'<a href="../../zen.html#z-04">Zen</a> · <a class="to-toc" href="index.html">Z.04 Laboratory</a> · Experience {i}') + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="The Laboratory">
<span class="side-title">The Laboratory</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article>
<p class="ms-kicker">Experience {i} of {N} · {e(g['en'])}</p>
<div class="story-title"><h2>{e(t['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(t['zh'])}</span></span></div>
<p class="terms">{e(t['terms'])}</p>
<figure class="ms-figure">
<img src="img/z04-{g['img']}.webp" width="1600" height="1200" alt="">
<figcaption>{e(g['en'])} <span class="zh" lang="zh-Hant">{e(g['zh'])}</span></figcaption>
</figure>
{LABS[KINDS[i]]}
<div class="significance" id="significance" hidden>
<section class="explain" aria-labelledby="sig-h">
<h3 id="sig-h" class="sec-h">Philosophical significance<span class="zh" lang="zh-Hant">哲學意義</span> <span class="ed">(editorial)</span></h3>
<div class="text ms-text">
{sig}
</div>
</section>
<section class="explain sci-view" aria-labelledby="sci-h">
<h3 id="sci-h" class="sec-h">Related scientific notes<span class="zh" lang="zh-Hant">相關科學說明</span></h3>
<div class="text ms-text">
{sci}
</div>
</section>
</div>
<p class="sig-hint">The philosophical significance appears here after the exercise.</p>
<div class="lower">
<section class="box teaching" aria-labelledby="eg">
<h3 id="eg">Everyday example<span class="zh" lang="zh-Hant">日常例子</span></h3>
<p>{e(t['example'])}</p>
<img class="lotus" src="img/deco-lotus.webp" alt="" aria-hidden="true">
</section>
<section class="box reflect" aria-labelledby="rf">
<h3 id="rf">Reflection<span class="zh" lang="zh-Hant">反思</span></h3>
<p>{e(t['reflect'])}</p>
</section>
</div>
<div class="lower">
<section class="box" aria-labelledby="con">
<h3 id="con">Connections<span class="zh" lang="zh-Hant">相關連結</span> <span class="ed">(editorial)</span></h3>
<ul class="conns">
{conns}
</ul>
</section>
<section class="box" aria-labelledby="ref">
<h3 id="ref">References<span class="zh" lang="zh-Hant">參考文獻</span></h3>
<ul class="refs">
{refs}
</ul>
<p class="refs-all"><a href="references.html">All references for Z.04</a></p>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#t{i:02d}">← Return to Laboratory <span class="zh" lang="zh-Hant">返回實驗室</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=page_script)
    (HERE / f'lab-{i:02d}.html').write_text(page, encoding='utf-8')

used = {}
for i, t in enumerate(L, 1):
    for k in t['refs']:
        used.setdefault(k, []).append(i)
groups_r = [
  ("Scholarly reference works", ["sep-perception", "sep-attention", "sep-concepts", "sep-consciousness", "sep-time", "iep-con", "sep-buddha", "sep-chan", "sep-jpzen"]),
  ("Buddhist primary texts in translation", ["ati-bahiya", "ati-sati", "ati-kalama", "sc-anatta", "ati-phena"]),
]
assert sorted(k for _, ks in groups_r for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups_r for k in ks))
gl = []
for gname, ks in groups_r:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="lab-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a><span class="why">Cited in experience{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(gname)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.04 Direct Experience", "Consolidated references for the six experiences of Z.04 Direct Experience.",
               '<a href="../../zen.html#z-04">Zen</a> · <a class="to-toc" href="index.html">Z.04 Laboratory</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.04. The texts are original editorial summaries written for this monograph from these sources; quotations are avoided. Each experience page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Laboratory <span class="zh" lang="zh-Hant">返回實驗室</span></a></div>
</div></main>
''' + FOOT.format(script=ref_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'experiences + index + references')
