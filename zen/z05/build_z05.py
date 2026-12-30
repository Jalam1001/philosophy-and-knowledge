#!/usr/bin/env python3
"""Builds the Z.05 app (zen/z05/) from z05-content.json, reusing the Z.02/Z.04 design."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z05-content.json').read_text(encoding='utf-8'))
L = D['pages']
GR = D['groups']
R = D['references']
N = len(L)
assert N == 6
e = html.escape
TITLE = "Meditation and Zazen"
ZH = "禪修與坐禪"
SUB = "A place for daily practice: sitting postures, guided zazen, natural breathing, shikantaza, walking meditation, and a timer."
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
FOOT = '''<footer>Z.05 · Meditation and Zazen · <span lang="zh-Hant" class="zh">禪修與坐禪</span> · <a href="../../zen.html#z-05">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=TITLE, zh=ZH, sub=SUB)

toc_script = '''<script>
(function(){
  var KEY='z05.tocScroll';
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
page_script = '<script src="practice.js"></script>'
ref_script = '''<script>
(function(){
  var KEY='z05.tocScroll';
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
        cards.append(f'''<li id="t{i:02d}"><a class="entry tc-card" href="page-{i:02d}.html"><span class="tc-num" aria-hidden="true">{i}</span><span class="meta"><span class="t-en">{e(t['en'])}</span><span class="t-zh" lang="zh-Hant">{e(t['zh'])}</span></span><span class="chev" aria-hidden="true">›</span></a></li>''')
    groups.append(f'''<section class="theme" id="group-{g['id']}" aria-labelledby="group-{g['id']}-h">
<figure class="theme-fig"><img src="img/z05-{g['img']}.webp" width="1600" height="1200" alt="" loading="lazy"></figure>
<div class="theme-head"><h2 id="group-{g['id']}-h">{e(g['en'])}<span class="zh" lang="zh-Hant">{e(g['zh'])}</span></h2><p>{e(g['blurb'])}</p></div>
<ol class="tc-list">
{chr(10).join(cards)}
</ol>
</section>''')

toc = head("Z.05 Meditation and Zazen — 禪修與坐禪", "A daily meditation environment: sitting postures, guided zazen, natural breathing awareness, shikantaza, walking meditation and a timer.",
           '<a href="../../zen.html#z-05">Zen</a> · Z.05') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">Daily Practice · touch a practice to open it.<span class="zh" lang="zh-Hant">日常修行 · 輕觸任一項即可開始。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Instructions are concise. Each page separates traditional practice from scientifically established findings. This is not medical advice; sit in a way that is comfortable and safe for you.</p>
<div class="themes">
{chr(10).join(groups)}
</div>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.05 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

def fig(img, cap_en, cap_zh, alt):
    return f'''<figure class="posture-fig"><img src="img/z05-{img}.webp" width="1600" height="1200" alt="{e(alt)}"><figcaption>{e(cap_en)} <span class="zh" lang="zh-Hant">{e(cap_zh)}</span></figcaption></figure>'''

POSTURES = [
 ("lotus", "Full lotus", "全跏趺坐", "A monk seated in full lotus on a round cushion, back upright, hands in the lap.",
  ["Sit on a cushion so that the hips are higher than the knees.", "Place each foot on the opposite thigh, if this is comfortable.", "Let the knees rest toward the floor, and keep the back upright."]),
 ("half", "Half lotus", "半跏趺坐", "A monk seated in half lotus on a round cushion, hands resting in the lap.",
  ["Place one foot on the opposite thigh, and the other foot on the floor or the cushion.", "Keep the spine upright and the shoulders relaxed.", "Rest the hands in the lap, left hand on the right, thumbs lightly touching."]),
 ("chair", "Chair", "椅上坐禪", "An older practitioner seated upright on a wooden chair, feet flat on the floor, hands in the lap.",
  ["Sit toward the front of a stable chair, so the back does not lean on the backrest.", "Place both feet flat on the floor, about hip-width apart.", "Keep the back upright, and rest the hands on the thighs or in the lap."]),
]
posture_cards = []
for img, en, zh, alt, pts in POSTURES:
    lis = ''.join(f'<li>{e(p)}</li>' for p in pts)
    posture_cards.append(f'''<div class="posture box"><h4>{e(en)} <span class="zh" lang="zh-Hant">{e(zh)}</span></h4>{fig(img, en, zh, alt)}<ul class="ix-list">{lis}</ul></div>''')

PAGES = {
'postures': '''<section class="lab" data-page="postures" aria-labelledby="lab-h">
<h3 id="lab-h" class="sec-h">Choose a posture<span class="zh" lang="zh-Hant">選擇坐姿</span> <span class="ed">(editorial)</span></h3>
<p class="ix-prompt">Touch a posture to read how to sit. Any stable, upright and comfortable posture is suitable.</p>
<div class="posture-tabs lab-answers" role="group" aria-label="Postures">
<button type="button" class="ix-btn" aria-pressed="true" data-p="0">Full lotus</button>
<button type="button" class="ix-btn" aria-pressed="false" data-p="1">Half lotus</button>
<button type="button" class="ix-btn" aria-pressed="false" data-p="2">Chair</button>
</div>
''' + '\n'.join(posture_cards) + '''
<div class="box posture-common"><h4>In every posture</h4><ul class="ix-list">
<li>Keep the head balanced, the chin slightly drawn in, and the gaze lowered.</li>
<li>Rest the tongue lightly against the palate, and breathe naturally through the nose.</li>
<li>Sway gently from side to side a few times, then settle.</li>
<li>If there is pain, numbness or strain, change posture. A chair is a good choice.</li>
</ul></div>
</section>''',
'guided': '''<section class="lab box" data-page="guided" aria-labelledby="lab-h">
<h3 id="lab-h">Guided Zazen<span class="zh" lang="zh-Hant">引導坐禪</span> <span class="ed">(editorial guidance)</span></h3>
<p class="ix-prompt">Move through the steps at your own pace. There is no voice; read each step, then practise it.</p>
<ol class="guide-steps">
<li class="guide-step"><b>Settle.</b> Take your seat, on a cushion or a chair. Sway gently, then become still.</li>
<li class="guide-step" hidden><b>Posture.</b> Sit upright. Relax the shoulders. Lower the gaze. Let the hands rest in the lap.</li>
<li class="guide-step" hidden><b>Breath.</b> Breathe naturally through the nose. Notice the breath as it is, without changing it.</li>
<li class="guide-step" hidden><b>Thoughts.</b> When a thought arises, notice it, and return to sitting and breathing. Do not chase it or fight it.</li>
<li class="guide-step" hidden><b>Just sit.</b> For the rest of the period, simply sit, awake and present. Use the <a href="page-06.html">timer</a> if you wish.</li>
<li class="guide-step" hidden><b>End.</b> Move slowly. Rub the hands, move the legs gently, and stand when ready.</li>
</ol>
<p class="guide-prog lab-prog" aria-live="polite">Step 1 of 6</p>
<div class="lab-actions"><button type="button" class="ix-btn guide-prev" disabled>Previous step</button><button type="button" class="ix-btn guide-next">Next step</button></div>
</section>''',
'breath': '''<section class="lab box" data-page="breath" aria-labelledby="lab-h">
<h3 id="lab-h">Natural Breathing<span class="zh" lang="zh-Hant">自然呼吸</span> <span class="ed">(editorial guidance)</span></h3>
<ul class="ix-list">
<li>Let the breath come and go by itself. Do not make it deeper, slower or longer.</li>
<li>Notice where you feel it most clearly: the nostrils, the chest, or the abdomen.</li>
<li>If you like, count breaths from one to ten, then begin again. If you lose count, begin again at one.</li>
<li>When attention wanders, return gently to the breath.</li>
</ul>
<p class="br-count" aria-live="polite">Breaths counted: 0</p>
<div class="lab-actions"><button type="button" class="ix-btn br-tap th-tap">Count a breath</button><button type="button" class="ix-btn br-reset">Reset</button></div>
<p class="lab-note">Counting is optional. The button is only a tally; it does not set a pace.</p>
</section>''',
'shikantaza': '''<section class="lab box" data-page="shikantaza" aria-labelledby="lab-h">
<h3 id="lab-h">Just Sitting<span class="zh" lang="zh-Hant">只管打坐</span> <span class="ed">(editorial guidance)</span></h3>
<ul class="ix-list">
<li>Sit upright and still.</li>
<li>Do not focus on a particular object, and do not try to reach a special state.</li>
<li>Let thoughts, sounds and sensations come and go.</li>
<li>Stay awake and present. When you notice that you have drifted, simply sit again.</li>
</ul>
<p class="ix-prompt">You can sit in silence, or use the timer for a set period.</p>
<div class="lab-actions"><a class="ix-btn" href="page-06.html">Open the timer</a></div>
</section>''',
'walking': '''<section class="lab box" data-page="walking" aria-labelledby="lab-h">
<h3 id="lab-h">Walking Meditation<span class="zh" lang="zh-Hant">經行</span> <span class="ed">(editorial guidance)</span></h3>
''' + fig("kinhin", "Kinhin", "經行", "Two monks walking slowly in kinhin along a wooden temple corridor, hands held in front of the chest.") + '''
<ul class="ix-list">
<li>Stand still for a moment and feel the feet on the floor.</li>
<li>Hold the hands in front of the chest: one hand in a fist, the other covering it, forearms level.</li>
<li>Walk slowly. In the slow form, take a small step with each breath, or walk at a natural pace.</li>
<li>Notice lifting, moving and placing the foot. Keep the gaze lowered.</li>
<li>Walk in a circle or back and forth. Turn slowly.</li>
</ul>
<p class="ix-prompt">Walk where there is space and the floor is clear.</p>
<div class="lab-actions"><a class="ix-btn" href="page-06.html">Time a walking period</a></div>
</section>''',
'timer': '''<section class="lab box" data-page="timer" aria-labelledby="lab-h">
<h3 id="lab-h">Meditation Timer<span class="zh" lang="zh-Hant">禪修計時器</span> <span class="ed">(editorial)</span></h3>
<div class="tm-setup">
<fieldset class="tm-field"><legend>Length</legend>
<div class="lab-answers tm-presets">
<button type="button" class="ix-btn tm-preset" data-min="5" aria-pressed="false">5 min</button>
<button type="button" class="ix-btn tm-preset" data-min="10" aria-pressed="false">10 min</button>
<button type="button" class="ix-btn tm-preset" data-min="20" aria-pressed="true">20 min</button>
<button type="button" class="ix-btn tm-preset" data-min="30" aria-pressed="false">30 min</button>
<button type="button" class="ix-btn tm-preset" data-min="40" aria-pressed="false">40 min</button>
</div>
<label class="tm-custom">Or minutes <input type="number" class="tm-minutes" min="1" max="180" step="1" value="20" inputmode="numeric"></label>
</fieldset>
<fieldset class="tm-field"><legend>Bells</legend>
<label class="tm-check"><input type="checkbox" class="tm-open" checked> Opening bell</label>
<label class="tm-check"><input type="checkbox" class="tm-close" checked> Closing bell</label>
<label class="tm-check"><input type="checkbox" class="tm-silent"> Silent practice mode (no bells)</label>
</fieldset>
<p class="tm-prep"><label class="tm-check"><input type="checkbox" class="tm-prepbell"> Short pause before the opening bell</label></p>
<div class="lab-actions"><button type="button" class="ix-btn tm-start">Start</button><button type="button" class="ix-btn tm-test">Test the bell</button></div>
<p class="tm-saved lab-note">Your settings are remembered on this device.</p>
</div>
<div class="tm-run" hidden>
<p class="tm-phase" aria-live="polite">Sitting</p>
<p class="tm-clock th-clock" role="timer">20:00</p>
<div class="lab-actions"><button type="button" class="ix-btn tm-pause">Pause</button><button type="button" class="ix-btn tm-stop">End</button></div>
<p class="tm-wake lab-note" aria-live="polite"></p>
</div>
<p class="tm-done lab-result-line" aria-live="polite" hidden></p>
<noscript><p>The timer needs JavaScript.</p></noscript>
</section>''',
}

for i, t in enumerate(L, 1):
    g = GROUP_OF[i]
    side = []
    for j, o in enumerate(L, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="page-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    trad = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['traditional'])
    sci = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['science'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in t['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a></li>' for k in t['refs'])
    figure = '' if t['kind'] in ('postures', 'walking') else f'''<figure class="ms-figure">
<img src="img/z05-{g['img']}.webp" width="1600" height="1200" alt="">
<figcaption>{e(g['en'])} <span class="zh" lang="zh-Hant">{e(g['zh'])}</span></figcaption>
</figure>'''
    page = head(f"{i}. {e(t['en'])} — Z.05 Meditation and Zazen", e(t['traditional'][0][:150]),
                f'<a href="../../zen.html#z-05">Zen</a> · <a class="to-toc" href="index.html">Z.05 Daily Practice</a> · {i}') + f'''
<main class="frame"><div class="panel layout">
<nav class="side" aria-label="Daily Practice">
<span class="side-title">Daily Practice</span>
<ol class="side-list">
{chr(10).join(side)}
</ol>
</nav>
<article>
<p class="ms-kicker">{i} of {N} · {e(g['en'])}</p>
<div class="story-title"><h2>{e(t['en'])}</h2><span class="brush"><span class="ct" lang="zh-Hant">{e(t['zh'])}</span></span></div>
<p class="terms">{e(t['terms'])}</p>
{figure}
{PAGES[t['kind']]}
<section class="explain" aria-labelledby="trad-h">
<h3 id="trad-h" class="sec-h">Traditional practice<span class="zh" lang="zh-Hant">傳統修行</span></h3>
<div class="text ms-text">
{trad}
</div>
</section>
<section class="explain sci-view" aria-labelledby="sci-h">
<h3 id="sci-h" class="sec-h">Scientifically established findings<span class="zh" lang="zh-Hant">科學研究的發現</span></h3>
<div class="text ms-text">
{sci}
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
<p class="refs-all"><a href="references.html">All references for Z.05</a></p>
</section>
</div>
<div class="actions"><a class="btn to-toc" href="index.html#t{i:02d}">← Return to Daily Practice <span class="zh" lang="zh-Hant">返回日常修行</span></a></div>
</article>
</div></main>
''' + FOOT.format(script=page_script)
    (HERE / f'page-{i:02d}.html').write_text(page, encoding='utf-8')

used = {}
for i, t in enumerate(L, 1):
    for k in t['refs']:
        used.setdefault(k, []).append(i)
groups_r = [
  ("Scholarly reference works", ["sep-jpzen", "sep-attention"]),
  ("Health information", ["nccih"]),
  ("Traditional sources and Buddhist texts in translation", ["szc-fukanzazengi", "ati-anapanasati", "ati-sati", "sc-mn10"]),
]
assert sorted(k for _, ks in groups_r for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups_r for k in ks))
assert all(k in used for k in R), [k for k in R if k not in used]
gl = []
for gname, ks in groups_r:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="page-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a><span class="why">Cited on page{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(gname)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.05 Meditation and Zazen", "Consolidated references for Z.05 Meditation and Zazen.",
               '<a href="../../zen.html#z-05">Zen</a> · <a class="to-toc" href="index.html">Z.05 Daily Practice</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.05. The texts are original editorial summaries written for this monograph from these sources; quotations are avoided. Each page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Daily Practice <span class="zh" lang="zh-Hant">返回日常修行</span></a></div>
</div></main>
''' + FOOT.format(script=ref_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'pages + index + references')
