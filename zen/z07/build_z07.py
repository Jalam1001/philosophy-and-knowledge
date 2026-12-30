#!/usr/bin/env python3
"""Builds the Z.07 app (zen/z07/) from z07-stories.verified.json and the approved mockup design."""
import json, html, pathlib, shutil
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z07-stories.verified.json').read_text(encoding='utf-8'))
S = D['stories']
assert len(S) == 30
e = html.escape
SUB = "Explore 30 classic Zen stories that reveal the spirit of direct insight, simplicity and freedom."

ALT = {
1: "Ink sketch: a professor in Western dress watches tea spill from his cup while the monk Nan-in keeps pouring at a low table.",
2: "Ink sketch: Ryōkan sits outside his bare mountain hut beneath a full moon while a thief walks away carrying a folded robe.",
3: "Ink sketch: Hakuin cradles an infant at the door of his thatched dwelling while the child's mother and father bow in apology.",
4: "Ink sketch: Tanzan carries a woman in a kimono across a muddy road while Ekido walks behind.",
5: "Ink sketch: Huineng stands calmly between two arguing monks beneath a fluttering temple banner.",
6: "Ink sketch: Bodhidharma in plain robes stands before Emperor Wu, seated on a throne in an ornate audience hall.",
7: "Ink sketch: Fayan gestures toward a large mossy roadside stone beside a traveling monk.",
8: "Ink sketch: the young novice Toyo meditates alone beside a lantern in a quiet temple at dusk.",
9: "Ink sketch: the elderly Shisui holds a brush above a freshly drawn ink circle while two attendants kneel nearby.",
10: "Ink sketch: Kosen brushes large calligraphy on paper at a low table, inkstone beside him, while a pupil looks in from the doorway.",
11: "Ink sketch: Gasan listens as a visitor reads to him from an open book in a temple room.",
12: "Ink sketch: Banzo raises a wooden practice sword behind his apprentice, who is chopping vegetables in the kitchen.",
13: "Ink sketch: two men swing hammers at a rough mountain tunnel entrance, baskets of rock in front.",
14: "Ink sketch: Kakua plays a flute standing before a seated Japanese emperor and courtiers in a hall.",
15: "Ink sketch: Tanzan writes at a low desk beside an inkstone.",
16: "Ink sketch: Shichiri calmly gestures toward a money chest while a ragged intruder with a sword stands nearby.",
17: "Ink sketch: on a village lane, a blind traveler holds an extinguished paper lantern with a thin wisp of smoke while a passerby bumps into him.",
18: "Ink sketch: a traveler clings to a vine on a cliff and reaches for a strawberry, with a tiger above and another below.",
19: "Ink sketch: a samurai lowers his sword and bows before the composed Hakuin.",
20: "Ink sketch: a wealthy merchant presents a cloth bag of coins to Seisetsu in a temple hall.",
21: "Ink sketch: four monks sit around an oil lamp in a dark hall, one gesturing as he speaks.",
22: "Ink sketch: a nun looks closely at the soot-darkened nose of a small golden Buddha beside burning incense.",
23: "Ink sketch: Gessen paints a landscape scroll at a desk while a wealthy patron offers payment.",
24: "Ink sketch: Tosui and a former disciple sit among poor travelers under a humble thatched shelter.",
25: "Ink sketch: a tea master in formal robes stands calmly opposite a swordsman holding a drawn sword in an open courtyard.",
26: "Ink sketch: the Buddha sits on a rock holding up a flower before an assembly of disciples.",
27: "Ink sketch: Huineng works a wooden rice-pounding apparatus in a monastery courtyard, sacks of rice around him.",
28: "Ink sketch: Bodhidharma in a hooded robe sits in meditation facing the bare rock wall of a cave.",
29: "Ink sketch: Dōgen writes with a brush at a low desk beside a round meditation cushion, a pine tree seen through the open window.",
30: "Ink sketch: the elderly Ryōkan laughs and reaches for a ball while village children play around him, a begging bowl on the ground.",
}

def has_img(i):
    return (HERE / 'img' / f'z07-{i:02d}.webp').exists()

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
  <div class="mast-row"><img class="enso" src="img/deco-enso.webp" alt="" aria-hidden="true"><h1>Zen Masters and Their Stories</h1></div>
  <div class="zh-line"><p class="zh-title" lang="zh-Hant">禪師故事</p><span class="seal" lang="zh-Hant" aria-hidden="true">禪</span></div>
  <p class="subtitle">{sub}</p>
</header>
'''
FOOT = '''<footer>Z.07 · Zen Masters and Their Stories · <span lang="zh-Hant" class="zh">禪師故事</span> · <a href="../../zen.html#z-07">Zen</a></footer>
</div>
{script}
</body></html>
'''

def master_label(m):
    ml = m.lower()
    if ml in ("anonymous", "traditional parable", "four monks", "a nun", "tea master") or " and " in ml or ml == "mahākāśyapa":
        return e(m)
    return "Zen master · <b>" + e(m) + "</b>" if not ml.startswith("zen") else e(m)

# ---------------- TOC ----------------
items = []
for i, s in enumerate(S, 1):
    th = f'img/z07-{i:02d}-thumb.webp' if has_img(i) else 'img/placeholder-thumb.webp'
    items.append(f'''<li><a class="entry" href="story-{i:02d}.html" id="s{i:02d}"><img class="thumb" src="{th}" alt="" width="96" height="72" loading="lazy">
      <span class="meta"><span class="t-en"><span class="num">{i}.</span>{e(s['title'])}</span><span class="t-zh" lang="zh-Hant">{e(s['ct'])}</span><span class="master">{e(s['master'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')

toc_script = '''<script>
(function(){
  var KEY='z07.tocScroll';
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

toc = HEAD.format(title="Z.07 Zen Masters and Their Stories — 禪師故事", desc="Thirty illustrated Zen stories in English and Chinese, with historical context and references.",
                  crumb='<a href="../../zen.html#z-07">Zen</a> · Z.07', sub=SUB) + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">The 30 Stories · touch a story to open it.<span class="zh" lang="zh-Hant">三十則故事 · 輕觸任一則即可閱讀。</span></p>
<ol class="toc">
{chr(10).join(items)}
</ol>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

# story -> TOC: remember that the reader came from the TOC, so Return can use browser Back (which restores scroll natively too)
story_script = '''<script>
(function(){
  var KEY='z07.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\.html$/,'')===here.pathname.replace(/story-\d+\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
})();
</script>'''

for i, s in enumerate(S, 1):
    side = []
    for j, st in enumerate(S, 1):
        label = f'<span class="n">{j}.</span><span>{e(st["title"])}</span>'
        if j == i:
            side.append(f'<li><a class="side-link" href="story-{j:02d}.html" aria-current="page">{label}</a></li>')
        else:
            side.append(f'<li><a class="side-link" href="story-{j:02d}.html">{label}</a></li>')
    if has_img(i):
        fig = f'<img src="img/z07-{i:02d}.webp" width="1600" height="1200" alt="{e(ALT[i])}">'
    else:
        fig = '<div class="img-missing" role="img" aria-label="Illustration not yet available"></div>'
    refs = []
    for r in s['references']:
        refs.append(f'<dd><a href="{e(r["url"])}" rel="noopener">{e(r["link_label"])}</a></dd>')
    z06 = ''
    if s.get('z06_cross_reference'):
        z = s['z06_cross_reference']
        z06 = f'<dt>See also</dt><dd>{e(z["note"])} <a href="../z06-koan-experience.html">Z.06 — The 48 koans of The Gateless Gate</a> (case {z["case"]}, “{e(z["title"])}”).</dd>'
    note = ''
    if s.get('editorial_note'):
        note = f'<dt>Note</dt><dd>{e(s["editorial_note"])}</dd>'
    ml = s['master']
    if ml in ("Anonymous", "Traditional parable", "Four monks", "A nun", "Tea master", "Tanzan and Ekido", "Mokurai and Toyo", "Banzo and Matajuro", "Mahākāśyapa"):
        mline = e(ml)
    else:
        mline = "Zen master · <b>" + e(ml) + "</b>"
    page = HEAD.format(title=f"{i}. {e(s['title'])} — Z.07 Zen Masters and Their Stories", desc=e(s['en'][:150]),
                       crumb=f'<a href="../../zen.html#z-07">Zen</a> · <a class="to-toc" href="index.html">Z.07 Stories</a> · Story {i}', sub=SUB) + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="The 30 Stories">
<span class="side-title">The 30 Stories</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article>
<div class="story-title"><h2><span class="num">{i}.</span> {e(s['title'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(s['ct'])}</span></span></div>
<p class="story-master">{mline}</p>
<div class="story-grid">
<figure>
{fig}
</figure>
<div class="text">
<p class="lang">English</p>
<p class="en">{e(s['en'])}</p>
<div class="zh-box">
<p class="zh-label" lang="zh-Hant">中文 <span class="zh-note">（現代中文譯寫）</span></p>
<p class="zh-block" lang="zh-Hant">{e(s['zh'])}</p>
</div>
</div>
</div>
<div class="lower">
<section class="box teaching" aria-labelledby="st">
<h3 id="st">Status</h3>
<p>{e(s['historical_status'])}</p>
<p>Chinese text: modern Traditional Chinese rendering of the English retelling, not a classical quotation.</p>
<img class="lotus" src="img/deco-lotus.webp" alt="" aria-hidden="true">
</section>
<section class="box" aria-labelledby="ctx">
<h3 id="ctx">Historical context and references<span class="zh" lang="zh-Hant">歷史背景與出處</span></h3>
<dl>
<dt>Source</dt>
{chr(10).join(refs)}
{z06}
{note}
</dl>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#s{i:02d}">← Return to Stories <span class="zh" lang="zh-Hant">返回故事</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=story_script)
    (HERE / f'story-{i:02d}.html').write_text(page, encoding='utf-8')
print('built', len(list(HERE.glob('story-*.html'))))
