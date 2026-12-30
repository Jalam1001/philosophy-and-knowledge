#!/usr/bin/env python3
"""Builds the Z.01 app (zen/z01/) from z01-content.json, reusing the Z.07 design (style.css, decorations, fonts)."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z01-content.json').read_text(encoding='utf-8'))
M = D['milestones']
R = D['references']
N = len(M)
assert N == 12
e = html.escape
TITLE = "Origins and Evolution"
ZH = "禪宗源流"
SUB = "An illustrated timeline of how Zen grew from Indian Buddhism through China, Korea, Vietnam and Japan to the world."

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
FOOT = '''<footer>Z.01 · Origins and Evolution · <span lang="zh-Hant" class="zh">禪宗源流</span> · <a href="../../zen.html#z-01">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb, h1=TITLE, zh=ZH, sub=SUB):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=h1, zh=zh, sub=sub)

# ---------------- timeline entrance ----------------
items = []
for i, m in enumerate(M, 1):
    items.append(f'''<li class="tl-item" id="m{i:02d}"><span class="tl-dot" aria-hidden="true">{i}</span><a class="entry tl-card" href="milestone-{i:02d}.html">
      <img class="thumb" src="img/z01-{i:02d}-thumb.webp" alt="" width="96" height="72" loading="lazy">
      <span class="meta"><span class="tl-period">{e(m['period'])} · {e(m['place'].split(' (')[0].split(',')[0])}</span><span class="t-en">{e(m['en'])}</span><span class="t-zh" lang="zh-Hant">{e(m['zh'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')

toc_script = '''<script>
(function(){
  var KEY='z01.tocScroll';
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

toc = head("Z.01 Origins and Evolution — 禪宗源流", "An illustrated historical timeline of Zen Buddhism in 12 milestones, from Indian origins to the modern world.",
           '<a href="../../zen.html#z-01">Zen</a> · Z.01') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">The Timeline · touch a milestone to open it.<span class="zh" lang="zh-Hant">歷史年表 · 輕觸任一階段即可閱讀。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Each milestone separates traditional lineage accounts from historically documented developments, and lists its sources.</p>
<ol class="timeline">
{chr(10).join(items)}
</ol>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.01 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

page_script = '''<script>
(function(){
  var KEY='z01.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\\.html$/,'')===here.pathname.replace(/(milestone-\\d+|references)\\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
})();
</script>'''

for i, m in enumerate(M, 1):
    side = []
    for j, o in enumerate(M, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="milestone-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    paras = '\n'.join(f'<p class="en">{e(p)}</p>' for p in m['narrative'])
    figs = '\n'.join(f'<li><b>{e(a)}</b> — {e(b)}</li>' for a, b in m['figures'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(t)}</a><span class="why">{e(w)}</span></li>' for h, t, w in m['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k]["url"])}" rel="noopener">{e(R[k]["label"])}</a></li>' for k in m['refs'])
    cap = f'<figcaption>{e(m["caption"])}</figcaption>' if m.get('caption') else ''
    page = head(f"{i}. {e(m['en'])} — Z.01 Origins and Evolution", e(m['narrative'][0][:150]),
                f'<a href="../../zen.html#z-01">Zen</a> · <a class="to-toc" href="index.html">Z.01 Timeline</a> · Milestone {i}') + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="The Timeline">
<span class="side-title">The Timeline</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article>
<p class="ms-kicker">Milestone {i} of {N}</p>
<div class="story-title"><h2>{e(m['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(m['zh'])}</span></span></div>
<p class="ms-period"><span class="lbl">Period</span> {e(m['period'])} <span class="sep">·</span> <span class="lbl">Place</span> {e(m['place'])}</p>
<figure class="ms-figure">
<img src="img/z01-{i:02d}.webp" width="1600" height="1200" alt="{e(m['alt'])}">
{cap}
</figure>
<div class="text ms-text">
{paras}
</div>
<div class="lower lower-3">
<section class="box" aria-labelledby="fig">
<h3 id="fig">Principal figures and developments<span class="zh" lang="zh-Hant">主要人物與發展</span></h3>
<ul class="figs">
{figs}
</ul>
</section>
<section class="box teaching" aria-labelledby="sig">
<h3 id="sig">Significance<span class="zh" lang="zh-Hant">意義</span></h3>
<p>{e(m['significance'])}</p>
<img class="lotus" src="img/deco-lotus.webp" alt="" aria-hidden="true">
</section>
</div>
<section class="box tvh" aria-labelledby="tvh">
<h3 id="tvh">Tradition and history<span class="zh" lang="zh-Hant">傳統與歷史</span></h3>
<div class="tvh-grid">
<div class="tvh-col"><p class="tvh-lbl">Traditional account</p><p>{e(m['tradition'])}</p></div>
<div class="tvh-col"><p class="tvh-lbl">Historically documented</p><p>{e(m['documented'])}</p></div>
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
<p class="refs-all"><a href="references.html">All references for Z.01</a></p>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#m{i:02d}">← Return to Timeline <span class="zh" lang="zh-Hant">返回年表</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=page_script)
    (HERE / f'milestone-{i:02d}.html').write_text(page, encoding='utf-8')

# ---------------- consolidated references ----------------
used = {}
for i, m in enumerate(M, 1):
    for k in m['refs']:
        used.setdefault(k, []).append(i)
groups = [
  ("Encyclopedias and scholarly reference works", ["sep-buddha", "iep-buddha", "sep-nagarjuna", "sep-madhyamaka", "sep-chan", "sep-kb", "sep-jpzen"]),
  ("Primary texts in translation", ["ati-mn26", "ati-sn56", "ati-mn118", "ati-dn2"]),
  ("Primary texts in Chinese", ["ws-platform", "ws-lamp"]),
  ("General reference (secondary)", ["wp-zen", "wp-five", "wp-seon", "wp-thien", "wp-jpzen", "wp-eisai", "wp-dogen", "wp-us", "wp-vn"]),
]
assert sorted(k for _, ks in groups for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups for k in ks))
gl = []
for g, ks in groups:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="milestone-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k]["url"])}" rel="noopener">{e(R[k]["label"])}</a><span class="why">Cited in milestone{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(g)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.01 Origins and Evolution", "Consolidated references for the 12 milestones of Z.01 Origins and Evolution.",
               '<a href="../../zen.html#z-01">Zen</a> · <a class="to-toc" href="index.html">Z.01 Timeline</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.01. The texts are original editorial summaries written for this monograph from these sources; quotations are avoided. Each milestone page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Timeline <span class="zh" lang="zh-Hant">返回年表</span></a></div>
</div></main>
''' + FOOT.format(script=page_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'milestones + index + references')
