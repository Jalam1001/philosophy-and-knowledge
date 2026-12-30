#!/usr/bin/env python3
"""Builds the Z.08 app (zen/z08/) from z08-content.json, reusing the Z.02/Z.05 design."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z08-content.json').read_text(encoding='utf-8'))
L = D['topics']
GR = D['groups']
R = D['references']
N = len(L)
assert N == 12
e = html.escape
TITLE = "Zen in Everyday Life"
ZH = "日常生活中的禪"
SUB = "Twelve everyday practices: food and tea, walking and nature, work and people, art, and quiet presence."
GROUP_OF = {i: g for g in GR for i in g['items']}
assert sorted(GROUP_OF) == list(range(1, N + 1))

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
FOOT = '''<footer>Z.08 · Zen in Everyday Life · <span lang="zh-Hant" class="zh">日常生活中的禪</span> · <a href="../../zen.html#z-08">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=TITLE, zh=ZH, sub=SUB)

toc_script = '''<script>
(function(){
  var KEY='z08.tocScroll';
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
page_script = '<script src="life.js"></script>'
ref_script = '''<script>
(function(){
  var KEY='z08.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null;
      try{ saved=sessionStorage.getItem(KEY); }catch(err){}
      if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
})();
</script>'''

groups = []
for g in GR:
    cards = []
    for i in g['items']:
        t = L[i-1]
        cards.append(f'''<li id="t{i:02d}"><a class="entry tc-card" href="topic-{i:02d}.html"><span class="tc-num" aria-hidden="true">{i}</span><span class="meta"><span class="t-en">{e(t['en'])}</span><span class="t-zh" lang="zh-Hant">{e(t['zh'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')
    groups.append(f'''<section class="theme" id="group-{g['id']}" aria-labelledby="group-{g['id']}-h">
<figure class="theme-fig"><img src="img/z08-{g['img']}.webp" width="1600" height="1200" alt="" loading="lazy"></figure>
<div class="theme-head"><h2 id="group-{g['id']}-h">{e(g['en'])}<span class="zh" lang="zh-Hant">{e(g['zh'])}</span></h2><p>{e(g['blurb'])}</p></div>
<ol class="tc-list">
{chr(10).join(cards)}
</ol>
</section>''')

toc = head("Z.08 Zen in Everyday Life — 日常生活中的禪", "Twelve everyday practices of Zen in daily life: eating, tea, walking, gardening, cooking, work, listening, simplicity, art, acceptance, silence and the present.",
           '<a href="../../zen.html#z-08">Zen</a> · Z.08') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">Everyday Practice · touch a topic to open it.<span class="zh" lang="zh-Hant">日常修行 · 輕觸任一主題即可開始。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Each topic offers a practical activity for daily life. Where a modern idea, such as “mindfulness”, is used, the text says so rather than attributing it to classical Zen.</p>
<div class="themes">
{chr(10).join(groups)}
</div>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.08 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

def checklist(t, boxes=True):
    lis = []
    for k, s in enumerate(t['steps'], 1):
        if boxes:
            lis.append(f'<li><label class="ck"><input type="checkbox" class="ck-box"><span>{e(s)}</span></label></li>')
        else:
            lis.append(f'<li>{e(s)}</li>')
    return '\n'.join(lis)

EXTRA = {
'listen': '''<div class="mini-timer" data-seconds="180">
<p class="mt-clock th-clock" aria-live="off">3:00</p>
<div class="lab-actions"><button type="button" class="ix-btn mt-start">Start 3 minutes</button><button type="button" class="ix-btn mt-reset">Reset</button></div>
<p class="mt-done lab-result-line" aria-live="polite" hidden>Three minutes have passed. Now pause for one breath before you answer.</p>
</div>''',
'silence': '''<div class="mini-timer" data-seconds="300">
<p class="mt-clock th-clock" aria-live="off">5:00</p>
<div class="lab-actions"><button type="button" class="ix-btn mt-start">Start 5 quiet minutes</button><button type="button" class="ix-btn mt-reset">Reset</button></div>
<p class="mt-done lab-result-line" aria-live="polite" hidden>The five minutes are over. Notice how you feel before picking anything up.</p>
</div>''',
'art': '''<div class="ink">
<canvas class="ink-canvas" width="900" height="560" aria-label="Drawing canvas for a single ink stroke"></canvas>
<div class="lab-actions"><button type="button" class="ix-btn ink-clear">Clear the canvas</button></div>
<p class="lab-note">Draw with a finger, a stylus or the mouse.</p>
</div>
<div class="poem">
<p class="ix-prompt">A small poem about something you noticed today:</p>
<label class="poem-label">Line 1 <input type="text" class="poem-line" maxlength="60"></label>
<label class="poem-label">Line 2 <input type="text" class="poem-line" maxlength="60"></label>
<label class="poem-label">Line 3 <input type="text" class="poem-line" maxlength="60"></label>
<div class="lab-actions"><button type="button" class="ix-btn poem-show">Show the poem</button></div>
<blockquote class="poem-out" aria-live="polite" hidden></blockquote>
</div>''',
'day': '''<div class="day-moments">
<p class="ix-prompt">Write your three moments, if you like. They stay only on this device.</p>
<label class="poem-label">Moment 1 <input type="text" class="day-line" maxlength="60" placeholder="for example, waking up"></label>
<label class="poem-label">Moment 2 <input type="text" class="day-line" maxlength="60" placeholder="for example, opening a door"></label>
<label class="poem-label">Moment 3 <input type="text" class="day-line" maxlength="60" placeholder="for example, washing hands"></label>
<p class="day-saved lab-note" aria-live="polite"></p>
</div>''',
}

for i, t in enumerate(L, 1):
    g = GROUP_OF[i]
    side = []
    for j, o in enumerate(L, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="topic-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    ctx = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['context'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in t['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a></li>' for k in t['refs'])
    extra = EXTRA.get(t['kind'], '')
    page = head(f"{i}. {e(t['en'])} — Z.08 Zen in Everyday Life", e(t['hook']),
                f'<a href="../../zen.html#z-08">Zen</a> · <a class="to-toc" href="index.html">Z.08 Everyday Practice</a> · {i}') + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="Everyday Practice">
<span class="side-title">Everyday Practice</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article data-topic="{i}" data-kind="{t['kind']}">
<p class="ms-kicker">Topic {i} of {N} · {e(g['en'])}</p>
<div class="story-title"><h2>{e(t['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(t['zh'])}</span></span></div>
<p class="terms">{e(t['terms'])}</p>
<p class="hook">{e(t['hook'])}</p>
<figure class="ms-figure">
<img src="img/z08-{g['img']}.webp" width="1600" height="1200" alt="">
<figcaption>{e(g['en'])} <span class="zh" lang="zh-Hant">{e(g['zh'])}</span></figcaption>
</figure>
<div class="text ms-text intro"><p class="en">{e(t['intro'])}</p></div>
<section class="lab box activity" aria-labelledby="act-h">
<h3 id="act-h">Try this<span class="zh" lang="zh-Hant">試一試</span> <span class="ed">(editorial activity)</span></h3>
<p class="activity-title">{e(t['activityTitle'])}</p>
<ol class="steps">
{checklist(t)}
</ol>
<p class="ck-prog lab-prog" aria-live="polite"></p>
{extra}
</section>
<div class="lower">
<section class="box reflect" aria-labelledby="rf">
<h3 id="rf">Reflection<span class="zh" lang="zh-Hant">反思</span> <span class="ed">(optional)</span></h3>
<p>{e(t['reflect'])}</p>
</section>
</div>
<section class="explain" aria-labelledby="ctx-h">
<h3 id="ctx-h" class="sec-h">Philosophical context<span class="zh" lang="zh-Hant">哲學背景</span></h3>
<div class="text ms-text">
{ctx}
</div>
</section>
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
<p class="refs-all"><a href="references.html">All references for Z.08</a></p>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#t{i:02d}">← Return to Everyday Practice <span class="zh" lang="zh-Hant">返回日常修行</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=page_script)
    (HERE / f'topic-{i:02d}.html').write_text(page, encoding='utf-8')

used = {}
for i, t in enumerate(L, 1):
    for k in t['refs']:
        used.setdefault(k, []).append(i)
groups_r = [
  ("Scholarly reference works", ["sep-jpzen", "sep-chan", "sep-aesth", "sep-dao"]),
  ("Buddhist texts in translation and traditional sources", ["ati-sati", "sc-mn10", "ati-phena", "szc-fukan"]),
  ("General reference (secondary)", ["wp-tenzo", "wp-baizhang", "wp-samu", "wp-tea", "wp-haiku", "zs-cup"]),
]
assert sorted(k for _, ks in groups_r for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups_r for k in ks))
assert all(k in used for k in R), [k for k in R if k not in used]
gl = []
for gname, ks in groups_r:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="topic-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a><span class="why">Cited in topic{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(gname)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.08 Zen in Everyday Life", "Consolidated references for Z.08 Zen in Everyday Life.",
               '<a href="../../zen.html#z-08">Zen</a> · <a class="to-toc" href="index.html">Z.08 Everyday Practice</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.08. The texts are original editorial writing for this monograph; quotations are avoided. Each topic page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Everyday Practice <span class="zh" lang="zh-Hant">返回日常修行</span></a></div>
</div></main>
''' + FOOT.format(script=ref_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'topics + index + references')
