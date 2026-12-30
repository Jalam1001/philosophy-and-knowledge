#!/usr/bin/env python3
"""Builds the Z.03 app (zen/z03/) from z03-content.json, reusing the Z.02 design (style.css, decorations, fonts)."""
import json, html, pathlib
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / 'z03-content.json').read_text(encoding='utf-8'))
L = D['labs']
GR = D['groups']
R = D['references']
N = len(L)
assert N == 6
e = html.escape
TITLE = "Mind and Consciousness"
ZH = "心與意識"
SUB = "An interactive laboratory of the mind: six short experiences, then a brief explanation that separates scientific findings from Zen interpretation."
GROUP_OF = {i: g for g in GR for i in g['items']}
assert sorted(GROUP_OF) == list(range(1, N + 1))
KINDS = {1: 'stroop', 2: 'illusion', 3: 'switch', 4: 'label', 5: 'thoughts', 6: 'self'}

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
FOOT = '''<footer>Z.03 · Mind and Consciousness · <span lang="zh-Hant" class="zh">心與意識</span> · <a href="../../zen.html#z-03">Zen</a> · <a href="references.html">References</a></footer>
</div>
{script}
</body></html>
'''

def head(title, desc, crumb):
    return HEAD.format(title=title, desc=desc, crumb=crumb, h1=TITLE, zh=ZH, sub=SUB)

toc_script = '''<script>
(function(){
  var KEY='z03.tocScroll';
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
  var KEY='z03.tocScroll';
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
<figure class="theme-fig"><img src="img/z03-{g['img']}.webp" width="1600" height="1200" alt="" loading="lazy"></figure>
<div class="theme-head"><h2 id="group-{g['id']}-h">{e(g['en'])}<span class="zh" lang="zh-Hant">{e(g['zh'])}</span></h2><p>{e(g['blurb'])}</p></div>
<ol class="tc-list">
{chr(10).join(cards)}
</ol>
</section>''')

toc = head("Z.03 Mind and Consciousness — 心與意識", "An interactive laboratory of the mind in six experiences: attention, perception, switching, labeling, thoughts and the sense of self.",
           '<a href="../../zen.html#z-03">Zen</a> · Z.03') + f'''
<main class="frame"><div class="panel">
<p class="toc-intro">The Laboratory · touch an experience to open it.<span class="zh" lang="zh-Hant">心的實驗室 · 輕觸任一體驗即可開始。</span></p>
<p class="mocknote">Editorial content, written for this monograph. Each experience comes first; the explanation afterwards separates scientific findings from Zen and philosophical interpretation. These browser demos are not psychological experiments or diagnoses.</p>
<div class="themes">
{chr(10).join(groups)}
</div>
<p class="refs-link"><a class="btn btn-small" href="references.html">References for Z.03 <span class="zh" lang="zh-Hant">參考文獻</span></a></p>
</div></main>
''' + FOOT.format(script=toc_script)
(HERE / 'index.html').write_text(toc, encoding='utf-8')

# ---------------- illusion drawings (inline SVG, drawn in code) ----------------
def ml_svg():
    # two horizontal lines of equal length (200 units), arrowheads outward (top) and inward (bottom)
    s = ['<svg class="ill-svg ml" viewBox="0 0 360 170" role="img" aria-label="Müller-Lyer figure: two horizontal lines with arrowheads, one with outward fins and one with inward fins.">']
    for y, outward in ((50, True), (120, False)):
        x1, x2 = 80, 280
        s.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="ml-line"/>')
        for x, side in ((x1, -1), (x2, 1)):
            d = side if outward else -side
            s.append(f'<line x1="{x}" y1="{y}" x2="{x + d*26}" y2="{y-22}" class="ml-line"/>')
            s.append(f'<line x1="{x}" y1="{y}" x2="{x + d*26}" y2="{y+22}" class="ml-line"/>')
        # measurement guides, hidden until revealed
        s.append(f'<line x1="{x1}" y1="{y-34}" x2="{x1}" y2="{y+34}" class="ml-guide"/>')
        s.append(f'<line x1="{x2}" y1="{y-34}" x2="{x2}" y2="{y+34}" class="ml-guide"/>')
    s.append('</svg>')
    return ''.join(s)

def necker_svg():
    # two squares offset; the shared edges are drawn twice with classes so the highlight can swap
    ax, ay, b = 40, 70, 120
    ox, oy = 60, -40
    def sq(x, y, cls):
        return f'<rect x="{x}" y="{y}" width="{b}" height="{b}" class="{cls}"/>'
    parts = ['<svg class="ill-svg necker" viewBox="0 0 280 230" role="img" aria-label="Necker cube: a wire cube that can be seen in two orientations.">']
    parts.append(sq(ax, ay, 'nk-base'))
    parts.append(sq(ax+ox, ay+oy, 'nk-base'))
    for (x, y) in ((ax, ay), (ax+b, ay), (ax, ay+b), (ax+b, ay+b)):
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x+ox}" y2="{y+oy}" class="nk-base"/>')
    # interpretation A: front square is the lower-left one; B: front square is the upper-right one
    parts.append(sq(ax, ay, 'nk-a'))
    parts.append(sq(ax+ox, ay+oy, 'nk-b'))
    parts.append('</svg>')
    return ''.join(parts)

def kanizsa_svg():
    # three discs at the corners of an upward triangle; a background-coloured wedge is cut from each, facing the centre
    import math
    cx, cy, Rr, r = 170, 158, 92, 40
    pts = [(cx, cy - Rr), (cx - Rr*math.sin(math.radians(60)), cy + Rr*0.5), (cx + Rr*math.sin(math.radians(60)), cy + Rr*0.5)]
    s = ['<svg class="ill-svg kanizsa" viewBox="0 0 340 300" role="img" aria-label="Kanizsa triangle: three discs with missing sectors, which produce the impression of a white triangle.">']
    for (x, y) in pts:
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="kz-disc"/>')
    for (x, y) in pts:
        ang = math.degrees(math.atan2(cy - y, cx - x))
        a1 = math.radians(ang - 32); a2 = math.radians(ang + 32)
        rr = r + 3
        p1 = (x + rr*math.cos(a1), y + rr*math.sin(a1)); p2 = (x + rr*math.cos(a2), y + rr*math.sin(a2))
        s.append(f'<path d="M{x:.1f},{y:.1f} L{p1[0]:.1f},{p1[1]:.1f} A{rr},{rr} 0 0 1 {p2[0]:.1f},{p2[1]:.1f} Z" class="kz-cut"/>')
    tri = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    s.append(f'<polygon points="{tri}" class="kz-outline"/>')
    s.append('</svg>')
    return ''.join(s)

LABS = {
'stroop': '''<section class="lab box" data-lab="stroop" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">A colour word will appear, printed in an ink colour. Touch the button that names the <b>ink colour</b>, not the word. There are 12 trials.</p>
<p class="lab-prog" aria-live="polite"></p>
<p class="stroop-stim" aria-live="polite" hidden></p>
<div class="stroop-answers lab-answers" hidden>
<button type="button" class="ix-btn" data-color="RED">Red</button>
<button type="button" class="ix-btn" data-color="BLUE">Blue</button>
<button type="button" class="ix-btn" data-color="GREEN">Green</button>
<button type="button" class="ix-btn" data-color="YELLOW">Yellow</button>
</div>
<p class="lab-fb" aria-live="polite"></p>
<div class="lab-actions"><button type="button" class="ix-btn lab-start">Start</button></div>
<div class="lab-result" aria-live="polite" hidden></div>
</section>''',
'illusion': '''<section class="lab" data-lab="illusion" aria-labelledby="lab-h">
<h3 id="lab-h" class="sec-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<div class="ill box">
<h4>1 · Müller-Lyer lines</h4>
<p class="ix-prompt">Which horizontal line looks longer? Then reveal the guides.</p>
''' + ml_svg() + '''
<div class="lab-actions"><button type="button" class="ix-btn ill-toggle" aria-pressed="false" data-on="Reveal the guides" data-off="Hide the guides">Reveal the guides</button></div>
<p class="ill-reveal">The guides mark the ends of the two horizontal lines. They are the same length.</p>
</div>
<div class="ill box">
<h4>2 · Necker cube</h4>
<p class="ix-prompt">Look at the cube. Which face seems to be in front? Keep looking, or touch the button, and see whether it flips.</p>
''' + necker_svg() + '''
<p class="necker-state" aria-live="polite">Seeing it as drawn.</p>
<div class="lab-actions"><button type="button" class="ix-btn necker-flip">Highlight the other face</button></div>
</div>
<div class="ill box">
<h4>3 · Kanizsa triangle</h4>
<p class="ix-prompt">Do you see a white triangle? Look at its edges: are they drawn?</p>
''' + kanizsa_svg() + '''
<div class="lab-actions"><button type="button" class="ix-btn kanizsa-toggle" aria-pressed="false">Show where the triangle is seen</button></div>
</div>
</section>''',
'switch': '''<section class="lab box" data-lab="switch" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">A number from 1 to 9 (never 5) will appear. The cue above it tells you which question to answer: is it odd or even, or is it lower or higher than 5? The question sometimes changes and sometimes repeats. There are 16 trials.</p>
<p class="lab-prog" aria-live="polite"></p>
<p class="sw-cue" hidden></p>
<p class="sw-num" aria-live="polite" hidden></p>
<div class="sw-answers lab-answers" hidden>
<button type="button" class="ix-btn">Odd</button>
<button type="button" class="ix-btn">Even</button>
</div>
<p class="lab-fb" aria-live="polite"></p>
<div class="lab-actions"><button type="button" class="ix-btn lab-start">Start</button></div>
<div class="lab-result" aria-live="polite" hidden></div>
</section>''',
'label': '''<section class="lab box" data-lab="label" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Read the word, then choose the label that comes to mind first.</p>
<div class="lbl-stage"><p class="lbl-word"></p><div class="lbl-choices lab-answers"></div></div>
<div class="lbl-after" aria-live="polite"></div>
</section>''',
'thoughts': '''<section class="lab box" data-lab="thoughts" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<p class="ix-prompt">Sit comfortably and rest your attention on your breathing or on the sounds around you for 60 seconds. Each time you notice that a thought has arisen — a plan, a memory, a comment — touch “A thought arose”, then return to your breathing. The countdown is the only motion.</p>
<p class="th-clock" aria-live="off" hidden></p>
<p class="th-count" aria-live="polite" hidden></p>
<div class="lab-actions"><button type="button" class="ix-btn th-tap" hidden>A thought arose</button></div>
<div class="lab-actions"><button type="button" class="ix-btn lab-start">Start 60 seconds</button></div>
<div class="lab-result" aria-live="polite" hidden></div>
</section>''',
'self': '''<section class="lab box" data-lab="self" aria-labelledby="lab-h">
<h3 id="lab-h">Try this first<span class="zh" lang="zh-Hant">先試一試</span> <span class="ed">(editorial exercise)</span></h3>
<div class="self-step"><p class="ix-prompt">Notice three sounds around you, near or far. Notice that they are heard.</p></div>
<div class="self-step" hidden><p class="ix-prompt">Notice the feeling of your feet or your hands, and your breathing, without changing it.</p></div>
<div class="self-step" hidden><p class="ix-prompt">Notice any thought that is present right now.</p></div>
<div class="self-step" hidden><p class="ix-prompt">Now look for the one who is aware of these sounds, feelings and thoughts. What do you find?</p></div>
<div class="lab-actions"><button type="button" class="ix-btn self-next">Next</button></div>
<div class="self-choices lab-answers" hidden>
<button type="button" class="ix-btn" aria-pressed="false" data-resp="A sense of a watcher behind the experiences is common. Look again: is the watcher itself something you can observe, or is it another thought or feeling?">I found a watcher</button>
<button type="button" class="ix-btn" aria-pressed="false" data-resp="Many people find only the experiences themselves: sounds, sensations, thoughts. Buddhist analysis of the self starts from observations like this.">I found only the experiences</button>
<button type="button" class="ix-btn" aria-pressed="false" data-resp="Not being sure is a fair result. The exercise is an invitation to look, not a test with a right answer.">I am not sure</button>
</div>
<p class="self-out" aria-live="polite" hidden></p>
</section>''',
}

for i, t in enumerate(L, 1):
    g = GROUP_OF[i]
    side = []
    for j, o in enumerate(L, 1):
        cur = ' aria-current="page"' if j == i else ''
        side.append(f'<li><a class="side-link" href="lab-{j:02d}.html"{cur}><span class="n">{j}.</span><span>{e(o["en"])}</span></a></li>')
    sci = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['science'])
    zen = '\n'.join(f'<p class="en">{e(p)}</p>' for p in t['zen'])
    conns = '\n'.join(f'<li><a href="{e(h)}">{e(a)}</a><span class="why">{e(w)}</span></li>' for h, a, w in t['connections'])
    refs = '\n'.join(f'<li><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a></li>' for k in t['refs'])
    page = head(f"{i}. {e(t['en'])} — Z.03 Mind and Consciousness", e(t['science'][0][:150]),
                f'<a href="../../zen.html#z-03">Zen</a> · <a class="to-toc" href="index.html">Z.03 Laboratory</a> · Experience {i}') + f'''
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
<img src="img/z03-{g['img']}.webp" width="1600" height="1200" alt="">
<figcaption>{e(g['en'])} <span class="zh" lang="zh-Hant">{e(g['zh'])}</span></figcaption>
</figure>
{LABS[KINDS[i]]}
<section class="explain" aria-labelledby="sci-h">
<h3 id="sci-h" class="sec-h">Scientific findings<span class="zh" lang="zh-Hant">科學發現</span></h3>
<div class="text ms-text">
{sci}
</div>
</section>
<section class="explain zen-view" aria-labelledby="zen-h">
<h3 id="zen-h" class="sec-h">Zen and philosophical interpretation<span class="zh" lang="zh-Hant">禪與哲學詮釋</span></h3>
<div class="text ms-text">
{zen}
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
<p class="refs-all"><a href="references.html">All references for Z.03</a></p>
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
  ("Scholarly reference works", ["sep-attention", "sep-perception", "sep-concepts", "sep-consciousness", "sep-neuro", "sep-selfcon", "iep-con", "iep-selfcon", "sep-chan", "sep-jpzen"]),
  ("Illusions and demonstrations", ["bach-ml", "bach-necker", "bach-kanizsa", "sps-stroop"]),
  ("Buddhist primary texts in translation", ["ati-sati", "sc-mn10", "sc-anatta"]),
  ("General reference (secondary)", ["wp-switch", "wp-wander"]),
]
assert sorted(k for _, ks in groups_r for k in ks) == sorted(R), (sorted(R), sorted(k for _, ks in groups_r for k in ks))
gl = []
for gname, ks in groups_r:
    lis = []
    for k in ks:
        ms = ', '.join(f'<a href="lab-{n:02d}.html">{n}</a>' for n in used.get(k, []))
        lis.append(f'<li id="ref-{k}"><a href="{e(R[k][1])}" rel="noopener">{e(R[k][0])}</a><span class="why">Cited in experience{"s" if len(used.get(k, []))>1 else ""} {ms}</span></li>')
    gl.append(f'<section class="box refgroup"><h3>{e(gname)}</h3><ul class="refs">\n{chr(10).join(lis)}\n</ul></section>')
refpage = head("References — Z.03 Mind and Consciousness", "Consolidated references for the six experiences of Z.03 Mind and Consciousness.",
               '<a href="../../zen.html#z-03">Zen</a> · <a class="to-toc" href="index.html">Z.03 Laboratory</a> · References') + f'''
<main class="frame"><div class="panel">
<div class="story-title"><h2>References</h2><span class="brush"><span class="ct" lang="zh-Hant">參考文獻</span></span></div>
<p class="mocknote">Editorial reference index for Z.03. The texts are original editorial summaries written for this monograph from these sources; quotations are avoided. Each experience page lists its own references.</p>
<div class="refgroups">
{chr(10).join(gl)}
</div>
<div class="actions"><a class="btn to-toc" href="index.html">← Return to Laboratory <span class="zh" lang="zh-Hant">返回實驗室</span></a></div>
</div></main>
''' + FOOT.format(script=ref_script)
(HERE / 'references.html').write_text(refpage, encoding='utf-8')
print('built', N, 'experiences + index + references')
