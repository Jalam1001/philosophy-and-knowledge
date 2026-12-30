#!/usr/bin/env python3
"""Builds the Z.02 app (zen/z02/) from z02-content.json, reusing the Z.01/Z.07 design (style.css, decorations, fonts)."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z02-content.json').read_text(encoding='utf-8'))
T = D['teachings']
TH = D['themes']
R = D['references']
N = len(T)
assert N == 14
e = html.escape
TITLE = "Foundational Teachings"
ZH = "禪宗基礎教義"
SUB = "Fourteen teachings of Zen, in five themes. Each begins with a short exercise or observation, then a brief explanation."
THEME_OF = {i: th for th in TH for i in th['items']}
assert sorted(THEME_OF) == list(range(1, N + 1))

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
FOOT = '''<footer>Z.02 · Foundational Teachings · <span lang="zh-Hant" class="zh">禪宗基礎教義</span> · <a href="../../zen.html#z-02">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=TITLE, zh=ZH, sub=SUB)

toc_script = '''<script>
(function(){
  var KEY='z02.tocScroll';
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

page_script = '''<script>
(function(){
  var KEY='z02.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\\.html$/,'')===here.pathname.replace(/(teaching-\\d+|references)\\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
  var ix=document.querySelector('.ix');
  if(!ix) return;
  var out=ix.querySelector('.ix-out');
  if(ix.dataset.type==='choice'){
    ix.querySelectorAll('button.ix-btn').forEach(function(b){
      b.addEventListener('click',function(){
        ix.querySelectorAll('button.ix-btn').forEach(function(o){ o.setAttribute('aria-pressed', o===b ? 'true' : 'false'); });
        out.hidden=false;
        out.innerHTML='<p class="ix-resp"></p><p class="ix-note"></p>';
        out.querySelector('.ix-resp').textContent=b.dataset.resp;
        out.querySelector('.ix-note').textContent=ix.dataset.note||'';
      });
    });
  } else {
    var seen={};
    var list=out.querySelector('ul');
    ix.querySelectorAll('button.ix-btn').forEach(function(b){
      b.addEventListener('click',function(){
        b.setAttribute('aria-pressed','true');
        out.hidden=false;
        if(!seen[b.dataset.k]){
          seen[b.dataset.k]=1;
          var li=document.createElement('li');
          var s=document.createElement('b'); s.textContent=b.textContent.trim()+' — ';
          li.appendChild(s); li.appendChild(document.createTextNode(b.dataset.resp));
          list.appendChild(li);
        }
        if(Object.keys(seen).length===ix.querySelectorAll('button.ix-btn').length){ out.querySelector('.ix-done').hidden=false; }
      });
    });
  }
})();
</script>'''

# ---------------- entrance ----------------
groups = []
for th in TH:
    cards = []
    for i in th['items']:
        t = T[i-1]
        cards.append(f'''<li id="t{i:02d}"><a class="entry tc-card" href="teaching-{i:02d}.html"><span class="tc-num" aria-hidden="true">{i}</span><span class="meta"><span class="t-en">{e(t['en'])}</span><span class="t-zh" lang="zh-Hant">{e(t['zh'])}</span><span class="tc-kind">{e(t['kindLabel'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')
    groups.append(f'''<section class="theme" id="theme-{th['id']}" aria-labelledby="theme-{th['id']}-h">
<figure class="theme-fig"><img src="img/z02-{th['img']}.webp" width="1600" height="1200" alt="{e(th['alt'])}" loading="lazy"></figure>
<div class="theme-head"><h2 id="theme-{th['id']}-h">{e(th['en'])}<span class="zh" lang="zh-Hant">{e(th['zh'])}</span></h2><p>{e(th['blurb'])}</p></div>
<ol class="tc-list">
{chr(10).join(cards)}
</ol>
</section>''')

toc = head("Z.02 Foundational Teachings — 禪宗基礎教義", "Fourteen foundational teachings of Zen in five illustrated themes, each beginning with a short exercise.",
           '<a href="../../zen.html#z-02">Zen</a> · Z.02') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">The Teachings · touch a card to open it.<span class="zh" lang="zh-Hant">基礎教義 · 輕觸任一卡片即可閱讀。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Each teaching is labelled as a foundational Buddhist teaching or as a concept or interpretation especially associated with Chan and Zen, and lists its sources.</p>
<div class="themes">
{chr(10).join(groups)}
</div>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.02 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

def ix_html(ix):
    if ix['type'] == 'choice':
        btns = '\n'.join(f'<button type="button" class="ix-btn" aria-pressed="false" data-resp="{e(r)}">{e(l)}</button>' for l, r in ix['options'])
        body = f'<div class="ix-out" aria-live="polite" hidden></div>'
        note = f' data-note="{e(ix.get("note",""))}"'
    else:
        btns = '\n'.join(f'<button type="button" class="ix-btn" aria-pressed="false" data-k="{k}" data-resp="{e(r)}">{e(l)}</button>' for k, (l, r) in enumerate(ix['steps']))
        body = f'<div class="ix-out" aria-live="polite" hidden><ul class="ix-list"></ul><p class="ix-done" hidden>{e(ix["done"])}</p></div>'
        note = ''
    return f'''<section class="ix box" data-type="{ix['type']}"{note} aria-labelledby="ix-h">
<h3 id="ix-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">{e(ix['prompt'])}</p>
<div class="ix-btns">
{btns}
</div>
{body}
</section>'''

for i, t in enumerate(T, 1):
    th = THEME_OF[i]
    side = []
    for j, o in enumerate(T, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="teaching-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    paras = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['explain'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in t['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a></li>' for k in t['refs'])
    page = head(f"{i}. {e(t['en'])} — Z.02 Foundational Teachings", e(t['explain'][0][:150]),
                f'<a href="../../zen.html#z-02">Zen</a> · <a class="to-toc" href="index.html">Z.02 Teachings</a> · Teaching {i}') + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="The Teachings">
<span class="side-title">The Teachings</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article>
<p class="ms-kicker">Teaching {i} of {N} · {e(th['en'])}</p>
<div class="story-title"><h2>{e(t['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(t['zh'])}</span></span></div>
<p class="terms">{e(t['terms'])}</p>
<p class="kind kind-{t['kind']}">{e(t['kindLabel'])}</p>
<figure class="ms-figure">
<img src="img/z02-{th['img']}.webp" width="1600" height="1200" alt="{e(th['alt'])}">
<figcaption>Theme: {e(th['en'])} <span class="zh" lang="zh-Hant">{e(th['zh'])}</span></figcaption>
</figure>
{ix_html(t['ix'])}
<section class="explain" aria-labelledby="ex-h">
<h3 id="ex-h" class="sec-h">The teaching<span class="zh" lang="zh-Hant">教義</span></h3>
<div class="text ms-text">
{paras}
</div>
</section>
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
<p class="refs-all"><a href="references.html">All references for Z.02</a></p>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#t{i:02d}">← Return to Teachings <span class="zh" lang="zh-Hant">返回教義</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=page_script)
    (HERE / f'teaching-{i:02d}.html').write_text(page, encoding='utf-8')

# ---------------- consolidated references ----------------
used = {}
for i, t in enumerate(T, 1):
    for k in t['refs']:
        used.setdefault(k, []).append(i)
groups_r = [
  ("Primary texts in translation", ["ati-bahiya", "ati-kalama", "ati-wheel", "ati-anatta", "ati-phena", "ati-paticca", "ati-kaccayana", "ati-snake", "sc-anatta", "sc-paticca", "ati-metta"]),
  ("Primary texts in Chinese", ["ws-platform", "ws-lamp"]),
  ("Encyclopedias and scholarly reference works", ["sep-buddha", "iep-buddha", "sep-nagarjuna", "sep-madhyamaka", "sep-chan", "sep-jpzen", "sep-ethics"]),
  ("General reference (secondary)", ["wp-suzuki"]),
]
assert sorted(k for _, ks in groups_r for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups_r for k in ks))
gl = []
for g, ks in groups_r:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="teaching-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a><span class="why">Cited in teaching{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(g)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.02 Foundational Teachings", "Consolidated references for the 14 teachings of Z.02 Foundational Teachings.",
               '<a href="../../zen.html#z-02">Zen</a> · <a class="to-toc" href="index.html">Z.02 Teachings</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.02. The texts are original editorial summaries written for this monograph from these sources; quotations are avoided. Each teaching page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Teachings <span class="zh" lang="zh-Hant">返回教義</span></a></div>
</div></main>
''' + FOOT.format(script=page_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'teachings + index + references')
