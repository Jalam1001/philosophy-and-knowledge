(function(){
  var lab=document.querySelector('.lab');
  if(!lab) return;
  var kind=lab.dataset.lab;
  if(['readiness','energy','weak'].indexOf(kind)<0) return;
  var $=function(s,r){return (r||lab).querySelector(s);};
  var $$=function(s,r){return Array.prototype.slice.call((r||lab).querySelectorAll(s));};
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function rng(seed){ var s=seed>>>0; return function(){ s=(s+0x6D2B79F5)>>>0; var t=s; t=Math.imul(t^(t>>>15),t|1); t^=t+Math.imul(t^(t>>>7),t|61); return ((t^(t>>>14))>>>0)/4294967296; }; }
  function gauss(r){ var u=0,v=0; while(u===0) u=r(); while(v===0) v=r(); return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v); }
  function fmt(x,d){ return (Math.round(x*Math.pow(10,d||0))/Math.pow(10,d||0)).toLocaleString('en-US'); }
  function pct(x){ return Math.round(x*100)+'%'; }

  // ---------- shared SVG helpers ----------
  function svgOpen(W,H,label){ return '<svg viewBox="0 0 '+W+' '+H+'" class="aw-svg" role="img" aria-label="'+esc(label)+'">'; }
  function histogram(el, a, b, label){
    var W=360,H=210,pl=34,pb=30,pt=10,pr=8;
    var all=a.concat(b);
    var lo=Math.min.apply(null,all), hi=Math.max.apply(null,all);
    if(hi-lo<1) hi=lo+1;
    var bins=18, w=(hi-lo)/bins;
    function count(arr){ var c=new Array(bins).fill(0); arr.forEach(function(v){ var i=Math.min(bins-1,Math.floor((v-lo)/w)); c[i]++; }); return c; }
    var ca=count(a), cb=count(b);
    var maxC=Math.max.apply(null, ca.concat(cb).concat([1]));
    var X=function(v){ return pl+(v-lo)/(hi-lo)*(W-pl-pr); };
    var Y=function(c){ return H-pb-(c/maxC)*(H-pb-pt); };
    var s=svgOpen(W,H,label);
    var bw=(W-pl-pr)/bins;
    for(var i=0;i<bins;i++){
      s+='<rect x="'+(pl+i*bw).toFixed(1)+'" y="'+Y(ca[i]).toFixed(1)+'" width="'+(bw*0.9).toFixed(1)+'" height="'+(H-pb-Y(ca[i])).toFixed(1)+'" fill="#8d2b22" fill-opacity="0.55"/>';
      s+='<rect x="'+(pl+i*bw+bw*0.25).toFixed(1)+'" y="'+Y(cb[i]).toFixed(1)+'" width="'+(bw*0.5).toFixed(1)+'" height="'+(H-pb-Y(cb[i])).toFixed(1)+'" fill="#3d5a40" fill-opacity="0.75"/>';
    }
    s+='<line x1="'+pl+'" y1="'+(H-pb)+'" x2="'+(W-pr)+'" y2="'+(H-pb)+'" class="ax"/>';
    if(lo<0 && hi>0){ s+='<line x1="'+X(0).toFixed(1)+'" y1="'+pt+'" x2="'+X(0).toFixed(1)+'" y2="'+(H-pb)+'" class="hl"/><text x="'+X(0).toFixed(1)+'" y="'+(pt+8)+'" class="tk" text-anchor="middle">0</text>'; }
    s+='<text x="'+pl+'" y="'+(H-8)+'" class="tk">'+fmt(lo)+'</text><text x="'+(W-pr)+'" y="'+(H-8)+'" class="tk" text-anchor="end">'+fmt(hi)+'</text>';
    s+='<text x="'+((pl+W-pr)/2)+'" y="'+(H-8)+'" class="tk" text-anchor="middle">outcome</text>';
    s+='</svg>';
    el.innerHTML=s;
  }
  function lines(el, series, opts){
    opts=opts||{};
    var W=360,H=210,pl=36,pb=28,pt=10,pr=10;
    var xs=[], ys=[];
    series.forEach(function(se){ se.pts.forEach(function(p){ xs.push(p[0]); ys.push(p[1]); }); });
    (opts.bands||[]).forEach(function(b){ b.pts.forEach(function(p){ ys.push(p[1]); ys.push(p[2]); }); });
    var maxX=Math.max.apply(null,xs), minY=Math.min.apply(null,ys.concat([0])), maxY=opts.maxY||Math.max.apply(null,ys);
    if(maxY-minY<1e-9) maxY=minY+1;
    maxY = maxY + (maxY-minY)*0.05;
    var X=function(x){ return pl+(maxX? x/maxX:0)*(W-pl-pr); };
    var Y=function(y){ return H-pb-((y-minY)/(maxY-minY))*(H-pb-pt); };
    var s=svgOpen(W,H,opts.label||'Chart');
    (opts.bands||[]).forEach(function(b){
      var up=b.pts.map(function(p){ return X(p[0]).toFixed(1)+','+Y(p[2]).toFixed(1); });
      var dn=b.pts.slice().reverse().map(function(p){ return X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1); });
      s+='<polygon points="'+up.concat(dn).join(' ')+'" fill="'+b.fill+'" fill-opacity="0.35"/>';
    });
    s+='<line x1="'+pl+'" y1="'+(H-pb)+'" x2="'+(W-pr)+'" y2="'+(H-pb)+'" class="ax"/><line x1="'+pl+'" y1="'+pt+'" x2="'+pl+'" y2="'+(H-pb)+'" class="ax"/>';
    if(minY<0) s+='<line x1="'+pl+'" y1="'+Y(0).toFixed(1)+'" x2="'+(W-pr)+'" y2="'+Y(0).toFixed(1)+'" class="ax"/>';
    s+='<text x="'+(pl-4)+'" y="'+(pt+8)+'" class="tk" text-anchor="end">'+fmt(maxY)+'</text><text x="'+(pl-4)+'" y="'+(H-pb)+'" class="tk" text-anchor="end">'+fmt(minY)+'</text>';
    s+='<text x="'+(W-pr)+'" y="'+(H-6)+'" class="tk" text-anchor="end">'+esc(opts.xlab||'')+' '+fmt(maxX)+'</text>';
    (opts.hlines||[]).forEach(function(h){ s+='<line x1="'+pl+'" y1="'+Y(h.y).toFixed(1)+'" x2="'+(W-pr)+'" y2="'+Y(h.y).toFixed(1)+'" class="hl"/><text x="'+(W-pr-2)+'" y="'+(Y(h.y)-3).toFixed(1)+'" class="tk" text-anchor="end">'+esc(h.label)+'</text>'; });
    series.forEach(function(se){
      s+='<polyline class="ln '+se.cls+'" points="'+se.pts.map(function(p){ return X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1); }).join(' ')+'"/>';
    });
    s+='</svg>';
    el.innerHTML=s;
  }
  function bars(el, groups, opts){
    // groups: [{label, vals:[{v, cls}]}]
    opts=opts||{};
    var W=360, H=opts.h||200, pl=34, pb=44, pt=12, pr=8;
    var maxV=Math.max.apply(null, groups.reduce(function(a,g){ return a.concat(g.vals.map(function(v){return v.v;})); },[1]));
    var gw=(W-pl-pr)/groups.length;
    var s=svgOpen(W,H,opts.label||'Bar chart');
    s+='<line x1="'+pl+'" y1="'+(H-pb)+'" x2="'+(W-pr)+'" y2="'+(H-pb)+'" class="ax"/>';
    s+='<text x="'+(pl-4)+'" y="'+(pt+8)+'" class="tk" text-anchor="end">'+fmt(maxV)+'</text>';
    groups.forEach(function(g,i){
      var n=g.vals.length, bw=Math.min(34, (gw*0.7)/n);
      var x0=pl+i*gw+(gw-bw*n)/2;
      g.vals.forEach(function(v,j){
        var h=(v.v/maxV)*(H-pb-pt);
        s+='<rect x="'+(x0+j*bw).toFixed(1)+'" y="'+(H-pb-h).toFixed(1)+'" width="'+(bw*0.86).toFixed(1)+'" height="'+h.toFixed(1)+'" class="'+v.cls+'"/>';
        s+='<text x="'+(x0+j*bw+bw*0.43).toFixed(1)+'" y="'+(H-pb-h-3).toFixed(1)+'" class="tk" text-anchor="middle">'+fmt(v.v)+'</text>';
      });
      s+='<text x="'+(pl+i*gw+gw/2).toFixed(1)+'" y="'+(H-pb+16)+'" class="tk" text-anchor="middle">'+esc(g.label)+'</text>';
    });
    if(opts.legend){ opts.legend.forEach(function(l,i){ s+='<rect x="'+(pl+i*110)+'" y="'+(H-16)+'" width="12" height="10" class="'+l.cls+'"/><text x="'+(pl+i*110+16)+'" y="'+(H-7)+'" class="tk">'+esc(l.label)+'</text>'; }); }
    s+='</svg>';
    el.innerHTML=s;
  }
  function bindAll(sel, fn, ev){ $$(sel).forEach(function(el){ el.addEventListener(ev||'input', fn); }); }
  function showOutputs(sel){ $$(sel).forEach(function(el){ var o=el.parentNode.querySelector('output'); if(o) o.textContent=el.value; }); }

  // ================= AW.04 =================
  if(kind==='readiness'){
    var AREAS=[
      ['Purpose and people','Is the aim clear, and are the people involved committed?'],
      ['Resources','Are time, money and materials enough, with something spare?'],
      ['Skills and preparation','Have the people practised what the plan needs?'],
      ['Information','Do you know the conditions, and what you do not yet know?'],
      ['Fallback','Is there a plan if things go wrong?'],
      ['Timing','Are the conditions favourable now?']
    ];
    var PRESETS={launch:[4,3,3,2,2,3], move:[4,3,4,3,3,3], event:[4,2,3,3,2,4], custom:[3,3,3,3,3,3]};
    var list=$('.rd-list');
    AREAS.forEach(function(a,i){
      var row=document.createElement('div'); row.className='ff-row';
      var s='<select class="rd-score" data-i="'+i+'" aria-label="'+esc(a[0])+'">';
      for(var v=1;v<=5;v++) s+='<option value="'+v+'">'+v+'</option>';
      s+='</select>';
      row.innerHTML='<span class="ff-name">'+esc(a[0])+'<span class="pl-orig">'+esc(a[1])+'</span></span>'+s;
      list.appendChild(row);
    });
    function setPlan(){
      var p=PRESETS[$('.rd-plan').value];
      $$('.rd-score').forEach(function(s){ s.value=String(p[+s.dataset.i]); });
      readiness();
    }
    function readiness(){
      var vals=$$('.rd-score').map(function(s){ return +s.value; });
      var u=+$('.rd-urgency').value; $('.rd-urgency-o').textContent=u;
      var sum=vals.reduce(function(a,b){return a+b;},0);
      var weak=AREAS.filter(function(a,i){ return vals[i]<=2; }).map(function(a){ return a[0]; });
      var core=Math.min(vals[1],vals[4]); // resources and fallback
      var h='';
      AREAS.forEach(function(a,i){ h+='<div class="bar-row"><span>'+esc(a[0])+'</span><span class="bar"><span class="bar-fill'+(vals[i]<=2?' low':'')+'" style="width:'+(vals[i]*20)+'%"></span></span><span>'+vals[i]+'</span></div>'; });
      $('.rd-bars').innerHTML=h;
      var verdict, why;
      if(weak.length===0 && sum>=22){ verdict='Ready to act'; why='Every area is prepared. Look for the right moment rather than more preparation.'; }
      else if(core<=2 || weak.length>=3){ verdict='Prepare first'; why='Important parts are not yet secure. Acting now would depend on luck.'; }
      else if(u>=4 && weak.length<=1){ verdict='Act, and cover the weak area'; why='Delay is costly and most areas are ready. Act, but protect the weaker area.'; }
      else { verdict='Prepare, then wait for the moment'; why='Some areas need attention. Use the time to strengthen them before committing.'; }
      var t='<p><b>Readiness:</b> '+sum+' of 30. <b>Suggestion:</b> '+verdict+'.</p><p>'+why+'</p>';
      t+= weak.length? '<p>Weakest areas: '+esc(weak.join(', '))+'. The chapter says security against defeat lies in our own hands.</p>' : '<p>No area is rated weak.</p>';
      $('.rd-out').innerHTML=t;
    }
    $('.rd-plan').addEventListener('change', setPlan);
    bindAll('.rd-score', readiness, 'change');
    $('.rd-urgency').addEventListener('input', readiness);
    setPlan();

    // Monte Carlo
    var MCP={venture:[55,100,80,25,10,15,30], safe:[80,50,40,15,6,8,20], bold:[30,200,100,40,14,12,40]};
    var mcSeed=7;
    function setMC(){
      var p=MCP[$('.mc-preset').value];
      ['.mc-p','.mc-gain','.mc-loss','.mc-spread','.mc-cost','.mc-boost','.mc-protect'].forEach(function(s,i){ $(s).value=String(p[i]); });
      montecarlo();
    }
    function stats(arr){
      var s=arr.slice().sort(function(a,b){return a-b;});
      var mean=arr.reduce(function(a,b){return a+b;},0)/arr.length;
      var loss=arr.filter(function(v){return v<0;}).length/arr.length;
      return {mean:mean, p10:s[Math.floor(s.length*0.1)], p90:s[Math.floor(s.length*0.9)], loss:loss};
    }
    function montecarlo(){
      showOutputs('.mc-p,.mc-gain,.mc-loss,.mc-spread,.mc-cost,.mc-boost,.mc-protect');
      var p=+$('.mc-p').value/100, gain=+$('.mc-gain').value, loss=+$('.mc-loss').value, spread=+$('.mc-spread').value/100;
      var cost=+$('.mc-cost').value, boost=+$('.mc-boost').value/100, protect=+$('.mc-protect').value/100;
      var N=2000, r=rng(mcSeed), A=[], B=[];
      var p2=Math.min(0.98, p+boost);
      for(var i=0;i<N;i++){
        var okA=r()<p, fA=1+spread*gauss(r)*0.5;
        A.push(okA? gain*Math.max(0.1,fA) : -loss*Math.max(0.1,fA));
        var okB=r()<p2, fB=1+spread*gauss(r)*0.5;
        B.push(-cost + (okB? gain*Math.max(0.1,fB) : -loss*(1-protect)*Math.max(0.1,fB)));
      }
      histogram($('.mc-chart'), A, B, 'Distribution of 2,000 simulated outcomes for acting now and for preparing first');
      var sa=stats(A), sb=stats(B);
      var t='<table class="aw-mini"><thead><tr><th scope="col"></th><th scope="col">Act now</th><th scope="col">Prepare first</th></tr></thead><tbody>';
      t+='<tr><th scope="row">Average outcome</th><td>'+fmt(sa.mean,1)+'</td><td>'+fmt(sb.mean,1)+'</td></tr>';
      t+='<tr><th scope="row">Chance of a loss</th><td>'+pct(sa.loss)+'</td><td>'+pct(sb.loss)+'</td></tr>';
      t+='<tr><th scope="row">Bad case (10th percentile)</th><td>'+fmt(sa.p10,1)+'</td><td>'+fmt(sb.p10,1)+'</td></tr>';
      t+='<tr><th scope="row">Good case (90th percentile)</th><td>'+fmt(sa.p90,1)+'</td><td>'+fmt(sb.p90,1)+'</td></tr>';
      t+='</tbody></table>';
      var better = sb.mean>sa.mean, safer = sb.loss<sa.loss-0.005;
      if(better && safer) t+='<p>With these assumptions, preparing first raises the average outcome and lowers the chance of a loss.</p>';
      else if(!better && safer) t+='<p>With these assumptions, preparing first lowers the chance of a loss but also lowers the average outcome. Whether that is worth it depends on how much a loss would hurt.</p>';
      else if(better && !safer) t+='<p>With these assumptions, preparing first raises the average outcome without clearly lowering the chance of a loss.</p>';
      else t+='<p>With these assumptions, preparing first does not improve the result. Preparation is worthwhile only when it changes the odds or the damage enough to repay its cost.</p>';
      t+='<p>The dashed line marks zero: outcomes to its left are losses.</p>';
      $('.mc-out').innerHTML=t;
    }
    $('.mc-preset').addEventListener('change', setMC);
    bindAll('.mc-p,.mc-gain,.mc-loss,.mc-spread,.mc-cost,.mc-boost,.mc-protect', montecarlo);
    $('.mc-again').addEventListener('click', function(){ mcSeed+=1; montecarlo(); });
    setMC();

    // stress test
    var stSeed=11;
    function stress(){
      showOutputs('.st-shocks,.st-sev,.st-buffer,.st-redund,.st-recover');
      var shocks=+$('.st-shocks').value, sev=+$('.st-sev').value, buffer=+$('.st-buffer').value, red=+$('.st-redund').value/100, rec=+$('.st-recover').value;
      var M=400, r=rng(stSeed), runs=[];
      for(var m=0;m<M;m++){
        var h=100, path=[100], reserve=buffer;
        for(var s=1;s<=shocks;s++){
          var dmg=sev*(4+r()*8)*(1-red*0.8);
          var absorbed=Math.min(reserve, dmg*0.7); reserve-=absorbed;
          h=h-(dmg-absorbed);
          h=Math.min(100, h+rec*2.5);
          path.push(Math.max(0,h));
        }
        runs.push(path);
      }
      var band=[], p10s=[];
      for(var k=0;k<=shocks;k++){
        var col=runs.map(function(p){return p[k];}).sort(function(a,b){return a-b;});
        band.push([k, col[Math.floor(M*0.1)], col[Math.floor(M*0.9)]]);
      }
      lines($('.st-chart'), [{pts:runs[0].map(function(v,i){return [i,v];}), cls:'ln-a'}], {label:'Project health over a series of shocks', xlab:'shock', maxY:100, bands:[{pts:band, fill:'#3d5a40'}], hlines:[{y:30,label:'off track'}]});
      var survive=runs.filter(function(p){ return Math.min.apply(null,p)>=30; }).length/M;
      var ends=runs.map(function(p){return p[p.length-1];}).sort(function(a,b){return a-b;});
      var med=ends[Math.floor(M/2)];
      var t='<p><b>Projects that stayed on track:</b> '+pct(survive)+' of '+M+' simulated projects. <b>Median health at the end:</b> '+fmt(med)+'.</p>';
      if(survive>=0.85) t+='<p>The plan absorbs this series of shocks well. Its reserves, backups and recovery keep most projects on track.</p>';
      else if(survive>=0.5) t+='<p>About half or more of the projects stay on track, but a serious run of shocks can push some off track. More reserve or faster recovery would help.</p>';
      else t+='<p>Most projects fall off track under these shocks. The plan is fragile: it depends on things going roughly as expected.</p>';
      $('.st-out').innerHTML=t;
    }
    bindAll('.st-shocks,.st-sev,.st-buffer,.st-redund,.st-recover', stress);
    $('.st-again').addEventListener('click', function(){ stSeed+=1; stress(); });
    stress();
  }

  // ================= AW.05 =================
  if(kind==='energy'){
    var cv=$('.bd-canvas'), ctx=cv.getContext('2d');
    var W=cv.width, H=cv.height;
    var boids=[], target=null, running=!reduceMotion, raf=null;
    function reset(scatter){
      var n=+$('.bd-n').value, r=rng(scatter? Date.now()%100000 : 3);
      boids=[];
      for(var i=0;i<n;i++){ var a=r()*Math.PI*2; boids.push({x:r()*W, y:r()*H, vx:Math.cos(a)*1.5, vy:Math.sin(a)*1.5}); }
    }
    function step(){
      var sep=+$('.bd-sep').value, ali=+$('.bd-ali').value, coh=+$('.bd-coh').value;
      var R=48, RS=20, maxS=2.4;
      var n=boids.length;
      for(var i=0;i<n;i++){
        var b=boids[i], ax=0, ay=0, sx=0, sy=0, cx=0, cy=0, cnt=0, sc=0;
        for(var j=0;j<n;j++){
          if(i===j) continue;
          var o=boids[j], dx=o.x-b.x, dy=o.y-b.y;
          if(dx>W/2) dx-=W; if(dx<-W/2) dx+=W; if(dy>H/2) dy-=H; if(dy<-H/2) dy+=H;
          var d=Math.sqrt(dx*dx+dy*dy);
          if(d<R){ ax+=o.vx; ay+=o.vy; cx+=dx; cy+=dy; cnt++; }
          if(d<RS && d>0){ sx-=dx/d; sy-=dy/d; sc++; }
        }
        var fx=0, fy=0;
        if(cnt){ fx+=ali*(ax/cnt-b.vx)*0.08; fy+=ali*(ay/cnt-b.vy)*0.08; fx+=coh*(cx/cnt)*0.004; fy+=coh*(cy/cnt)*0.004; }
        if(sc){ fx+=sep*sx*0.25; fy+=sep*sy*0.25; }
        if(target){ var tx=target.x-b.x, ty=target.y-b.y, td=Math.sqrt(tx*tx+ty*ty)||1; fx+=tx/td*0.08; fy+=ty/td*0.08; }
        // gentle wandering so independent movers keep moving
        fx+=(Math.random()-0.5)*0.15; fy+=(Math.random()-0.5)*0.15;
        b.vx+=fx; b.vy+=fy;
        var sp=Math.sqrt(b.vx*b.vx+b.vy*b.vy)||1;
        if(sp>maxS){ b.vx*=maxS/sp; b.vy*=maxS/sp; }
        if(sp<0.8){ b.vx*=0.8/sp; b.vy*=0.8/sp; }
      }
      boids.forEach(function(b){ b.x=(b.x+b.vx+W)%W; b.y=(b.y+b.vy+H)%H; });
    }
    function draw(){
      ctx.fillStyle='#fbf6ea'; ctx.fillRect(0,0,W,H);
      ctx.strokeStyle='rgba(176,137,85,.25)'; ctx.lineWidth=1;
      for(var g=40; g<W; g+=40){ ctx.beginPath(); ctx.moveTo(g,0); ctx.lineTo(g,H); ctx.stroke(); }
      for(var g2=40; g2<H; g2+=40){ ctx.beginPath(); ctx.moveTo(0,g2); ctx.lineTo(W,g2); ctx.stroke(); }
      boids.forEach(function(b){
        var a=Math.atan2(b.vy,b.vx);
        ctx.save(); ctx.translate(b.x,b.y); ctx.rotate(a);
        ctx.fillStyle='#6e1612';
        ctx.beginPath(); ctx.moveTo(8,0); ctx.lineTo(-5,4.5); ctx.lineTo(-3,0); ctx.lineTo(-5,-4.5); ctx.closePath(); ctx.fill();
        ctx.restore();
      });
      if(target){ ctx.strokeStyle='#3d5a40'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(target.x,target.y,10,0,Math.PI*2); ctx.stroke(); }
    }
    function metrics(){
      var n=boids.length; if(!n) return;
      var mx=0,my=0; boids.forEach(function(b){ var s=Math.sqrt(b.vx*b.vx+b.vy*b.vy)||1; mx+=b.vx/s; my+=b.vy/s; });
      var align=Math.sqrt(mx*mx+my*my)/n;
      // grouping: average distance to nearest neighbour, relative to random expectation
      var sum=0;
      boids.forEach(function(b,i){ var best=1e9; boids.forEach(function(o,j){ if(i===j) return; var dx=Math.abs(o.x-b.x), dy=Math.abs(o.y-b.y); dx=Math.min(dx,W-dx); dy=Math.min(dy,H-dy); var d=Math.sqrt(dx*dx+dy*dy); if(d<best) best=d; }); sum+=best; });
      var nn=sum/n, expected=0.5*Math.sqrt(W*H/n);
      var grouping=Math.max(0, Math.min(1, 1-nn/expected));
      var desc;
      if(align>0.75 && grouping>0.15) desc='The movers are travelling together in a common direction: coordinated movement has emerged from local rules.';
      else if(grouping>0.3) desc='The movers gather in clusters, but they are not all heading the same way.';
      else if(align>0.75) desc='The movers happen to head in similar directions, but they stay spread out rather than moving as a group.';
      else desc='The movers act largely on their own: little shared direction or grouping.';
      $('.bd-out').innerHTML='<p><b>Alignment:</b> '+pct(align)+'. <b>Grouping:</b> '+pct(grouping)+'.</p><p>'+desc+'</p>';
    }
    var frames=0;
    function loop(){
      if(!running) return;
      step(); draw(); frames++;
      if(frames%15===0) metrics();
      raf=requestAnimationFrame(loop);
    }
    function start(){ if(raf) cancelAnimationFrame(raf); if(running) loop(); else { draw(); metrics(); } }
    function syncN(){ var n=+$('.bd-n').value; if(n!==boids.length) reset(false); }
    bindAll('.bd-sep,.bd-ali,.bd-coh,.bd-n', function(){ showOutputs('.bd-sep,.bd-ali,.bd-coh,.bd-n'); syncN(); if(!running){ for(var k=0;k<60;k++) step(); draw(); metrics(); } });
    $('.bd-toggle').addEventListener('click', function(){ running=!running; this.textContent=running?'Pause':'Play'; start(); });
    $('.bd-scatter').addEventListener('click', function(){ reset(true); target=null; if(!running){ draw(); metrics(); } });
    $$('.bd-preset').forEach(function(btn){ btn.addEventListener('click', function(){
      var p={flock:[1.5,1.6,1.0], swarm:[1.2,0.2,1.6], alone:[0.3,0,0]}[btn.dataset.p];
      $('.bd-sep').value=p[0]; $('.bd-ali').value=p[1]; $('.bd-coh').value=p[2];
      showOutputs('.bd-sep,.bd-ali,.bd-coh');
      if(!running){ for(var k=0;k<80;k++) step(); draw(); metrics(); }
    }); });
    function point(ev){
      var rect=cv.getBoundingClientRect();
      var cx=(ev.clientX-rect.left)*W/rect.width, cy=(ev.clientY-rect.top)*H/rect.height;
      target={x:cx,y:cy};
      if(!running){ for(var k=0;k<60;k++) step(); draw(); metrics(); }
    }
    cv.addEventListener('pointerdown', point);
    if(reduceMotion){ $('.bd-toggle').textContent='Play'; }
    showOutputs('.bd-sep,.bd-ali,.bd-coh,.bd-n');
    reset(false);
    if(reduceMotion){ for(var k0=0;k0<120;k0++) step(); }
    start();
    document.addEventListener('visibilitychange', function(){ if(document.hidden && raf){ cancelAnimationFrame(raf); raf=null; } else if(!document.hidden && running && !raf) loop(); });

    // coordinated vs independent allocation
    var AL={
      office:{tasks:['Sales','Support','Accounts','Delivery'], teams:['Team A','Team B','Team C','Team D'],
        skill:[[1.4,0.8,0.7,0.9],[0.8,1.5,0.8,0.7],[0.7,0.9,1.3,0.8],[0.9,0.7,0.8,1.4]], cap:[6,6,5,5], effort:[5,5,5,5], pop:[1.6,0.8,0.6,1.0]},
      clinic:{tasks:['Reception','Nursing','Laboratory','Records'], teams:['Morning','Midday','Afternoon','Evening'],
        skill:[[1.2,1.0,0.6,0.9],[0.9,1.4,0.8,0.7],[0.7,0.9,1.5,0.8],[1.0,0.8,0.7,1.2]], cap:[5,7,4,5], effort:[5,5,5,5], pop:[1.0,1.5,0.7,0.8]},
      farm:{tasks:['Ploughing','Irrigation','Harvest','Transport'], teams:['Family 1','Family 2','Family 3','Family 4'],
        skill:[[1.5,0.7,0.9,0.8],[0.8,1.3,0.8,0.9],[0.9,0.8,1.4,0.7],[0.7,0.9,0.8,1.3]], cap:[6,5,6,4], effort:[5,5,5,5], pop:[1.4,0.7,1.2,0.7]}
    };
    var alloc=null;
    function buildAlloc(){
      var p=AL[$('.al-preset').value];
      alloc=independent(p);
      var h='<div class="pl-table-wrap"><table class="pl-table al-table"><thead><tr><th scope="col">Effort</th>'+p.tasks.map(function(t){return '<th scope="col">'+esc(t)+'</th>';}).join('')+'</tr></thead><tbody>';
      p.teams.forEach(function(tm,i){
        h+='<tr><th scope="row">'+esc(tm)+'</th>'+p.tasks.map(function(t,j){ return '<td><input type="number" class="al-in" data-i="'+i+'" data-j="'+j+'" min="0" max="20" step="1" value="'+alloc[i][j]+'" aria-label="'+esc(tm)+', effort on '+esc(t)+'"></td>'; }).join('')+'</tr>';
      });
      h+='</tbody></table></div>';
      $('.al-grid').innerHTML=h;
      bindAll('.al-in', function(){ alloc[+this.dataset.i][+this.dataset.j]=Math.max(0, +this.value||0); allocOut(); }, 'input');
      allocOut();
    }
    function output(p, a){
      var tot=0, per=p.tasks.map(function(){return 0;});
      p.tasks.forEach(function(t,j){
        var eff=0; p.teams.forEach(function(tm,i){ eff+=a[i][j]*p.skill[i][j]; });
        var out=p.cap[j]*(1-Math.exp(-eff/p.cap[j]));
        per[j]=out; tot+=out;
      });
      return {tot:tot, per:per};
    }
    function independent(p){
      // each team puts its effort where its own skill times popularity is highest
      return p.teams.map(function(tm,i){
        var total=p.effort.reduce(function(a,b){return a+b;},0);
        var best=0, bv=-1;
        p.tasks.forEach(function(t,j){ var v=p.skill[i][j]*p.pop[j]; if(v>bv){ bv=v; best=j; } });
        return p.tasks.map(function(t,j){ return j===best? total : 0; });
      });
    }
    function coordinated(p){
      // greedy: give units of effort to the team-task pair with the largest marginal gain
      var a=p.teams.map(function(){ return p.tasks.map(function(){ return 0; }); });
      p.teams.forEach(function(tm,i){
        var total=p.effort.reduce(function(x,y){return x+y;},0);
        for(var u=0;u<total;u++){
          var base=output(p,a).tot, bj=0, bg=-1;
          p.tasks.forEach(function(t,j){ a[i][j]+=1; var g=output(p,a).tot-base; a[i][j]-=1; if(g>bg){ bg=g; bj=j; } });
          a[i][bj]+=1;
        }
      });
      return a;
    }
    function setAlloc(a){ alloc=a.map(function(r){return r.slice();}); $$('.al-in').forEach(function(el){ el.value=alloc[+el.dataset.i][+el.dataset.j]; }); allocOut(); }
    function allocOut(){
      var p=AL[$('.al-preset').value];
      var cur=output(p,alloc), ind=output(p,independent(p)), co=output(p,coordinated(p));
      bars($('.al-chart'), [
        {label:'Independent', vals:[{v:Math.round(ind.tot), cls:'bar-b'}]},
        {label:'Your split', vals:[{v:Math.round(cur.tot), cls:'bar-a'}]},
        {label:'Coordinated', vals:[{v:Math.round(co.tot), cls:'bar-c'}]}
      ], {label:'Total output: independent, your split, and coordinated'});
      var t='<p><b>Output with your split:</b> '+fmt(cur.tot,1)+'. <b>Independent:</b> '+fmt(ind.tot,1)+'. <b>Coordinated:</b> '+fmt(co.tot,1)+'.</p>';
      var gain=ind.tot>0? (co.tot-ind.tot)/ind.tot : 0;
      t+='<p>Coordination gives '+pct(gain)+' more output than letting each team choose alone, because crowded tasks reach their capacity while other tasks are left short.</p>';
      var weak=p.tasks.filter(function(x,j){ var e=0; alloc.forEach(function(r){ e+=r[j]; }); return e===0; });
      if(weak.length) t+='<p>No effort goes to: '+esc(weak.join(', '))+'. An unmet task is like a gap in a line.</p>';
      $('.al-out').innerHTML=t;
    }
    $('.al-preset').addEventListener('change', buildAlloc);
    $('.al-ind').addEventListener('click', function(){ setAlloc(independent(AL[$('.al-preset').value])); });
    $('.al-coord').addEventListener('click', function(){ setAlloc(coordinated(AL[$('.al-preset').value])); });
    buildAlloc();

    // feedback and momentum
    function feedback(){
      showOutputs('.fb-gain,.fb-start');
      var kindF=$('.fb-kind').value, g=+$('.fb-gain').value/100, x=+$('.fb-start').value;
      var pts=[[0,x]], T=40, limit=100;
      var hist=[x];
      for(var t=1;t<=T;t++){
        if(kindF==='reinforcing'){ x=x*(1+g*0.12); x=Math.min(x, 100000); }
        else if(kindF==='balancing'){ x=x+g*0.25*(limit-x)+ (limit-x)*0.02; }
        else { var delayed=hist[Math.max(0,hist.length-4)]; x=x + g*0.35*(limit-delayed) - 0.02*x; }
        x=Math.max(0,x);
        hist.push(x); pts.push([t,x]);
      }
      var opts={label:'Result over time with feedback', xlab:'time'};
      if(kindF!=='reinforcing') opts.hlines=[{y:limit, label:'limit'}];
      lines($('.fb-chart'), [{pts:pts, cls:'ln-a'}], opts);
      var end=pts[pts.length-1][1], msg;
      if(kindF==='reinforcing') msg = g>0.5 ? 'Strong reinforcing feedback: the result grows faster and faster. Momentum builds, but so does the dependence on keeping the conditions that feed it.' : 'Mild reinforcing feedback: the result grows steadily as each gain supports the next.';
      else if(kindF==='balancing') msg='Balancing feedback pulls the result toward a limit. Growth slows as the result approaches it.';
      else { var peak=Math.max.apply(null, pts.map(function(p){return p[1];})); msg = peak>limit*1.15 ? 'Because the feedback arrives late, the result overshoots the limit and swings before settling. Timing matters: a response that comes too late can overcorrect.' : 'With a short delay the result approaches the limit with only small swings.'; }
      $('.fb-out').innerHTML='<p><b>After '+T+' steps:</b> '+fmt(end,1)+'.</p><p>'+msg+'</p>';
    }
    $('.fb-kind').addEventListener('change', feedback);
    bindAll('.fb-gain,.fb-start', feedback);
    feedback();
  }

  // ================= AW.06 =================
  if(kind==='weak'){
    var BN={
      bakery:{steps:['Mix','Shape','Bake','Pack'], cap:[40,30,20,35]},
      support:{steps:['Receive','Diagnose','Fix','Confirm'], cap:[50,22,28,45]},
      clinic:{steps:['Check in','Examine','Treat','Check out'], cap:[45,25,30,40]}
    };
    var caps=[], bnRunning=!reduceMotion, bnRaf=null, items=[], served=0, arrived=0, tick=0, queues=[];
    function buildBN(){
      var p=BN[$('.bn-preset').value];
      caps=p.cap.slice();
      var h='';
      p.steps.forEach(function(s,i){
        h+='<label class="aw-slider">'+esc(s)+': capacity per hour <input type="range" class="bn-cap" data-i="'+i+'" min="5" max="60" step="1" value="'+caps[i]+'"> <output>'+caps[i]+'</output></label>';
      });
      $('.bn-list').innerHTML=h;
      bindAll('.bn-cap', function(){ caps[+this.dataset.i]=+this.value; this.parentNode.querySelector('output').textContent=this.value; bnOut(); });
      items=[]; queues=p.steps.map(function(){return 0;}); served=0; arrived=0;
      bnOut();
    }
    function bottleneck(){ var m=Math.min.apply(null,caps); return caps.indexOf(m); }
    function bnOut(){
      $('.bn-demand-o').textContent=$('.bn-demand').value;
      var p=BN[$('.bn-preset').value], d=+$('.bn-demand').value;
      var bi=bottleneck(), thru=Math.min(d, caps[bi]);
      var h='';
      p.steps.forEach(function(s,i){ h+='<div class="bar-row"><span>'+esc(s)+'</span><span class="bar"><span class="bar-fill'+(i===bi?' low':'')+'" style="width:'+(caps[i]/60*100)+'%"></span></span><span>'+caps[i]+'</span></div>'; });
      var t='<div aria-hidden="true">'+h+'</div><p><b>Bottleneck:</b> '+esc(p.steps[bi])+' ('+caps[bi]+' per hour). <b>Output of the whole process:</b> '+thru+' per hour.</p>';
      if(d>caps[bi]) t+='<p>Arrivals ('+d+' per hour) are more than the bottleneck can handle, so work waits in front of '+esc(p.steps[bi])+'.</p>';
      else t+='<p>The process can handle the arrivals, but it cannot go faster than '+esc(p.steps[bi])+'.</p>';
      $('.bn-out').innerHTML=t;
    }
    var bc=$('.bn-canvas'), bx=bc.getContext('2d');
    function bnDraw(){
      var p=BN[$('.bn-preset').value];
      var W=bc.width, H=bc.height;
      bx.fillStyle='#fbf6ea'; bx.fillRect(0,0,W,H);
      var bi=bottleneck();
      var n=p.steps.length, sw=W/(n+1);
      for(var i=0;i<n;i++){
        var x=sw*(i+0.75);
        bx.fillStyle= i===bi ? '#f1d6cf' : '#efe2c4';
        bx.fillRect(x, 70, sw*0.55, 170);
        bx.strokeStyle= i===bi ? '#8d2b22' : '#b08a55'; bx.lineWidth= i===bi? 3:1.5;
        bx.strokeRect(x, 70, sw*0.55, 170);
        bx.fillStyle='#2a221b'; bx.font='30px "Source Serif Pro", Georgia, serif'; bx.textAlign='center';
        bx.fillText(p.steps[i], x+sw*0.275, 50);
        bx.font='26px "Source Serif Pro", Georgia, serif';
        bx.fillText(caps[i]+'/h', x+sw*0.275, 265);
        if(i===bi){ bx.fillStyle='#8d2b22'; bx.fillText('bottleneck', x+sw*0.275, 292); }
      }
      items.forEach(function(it){
        bx.fillStyle= it.wait ? '#8d2b22' : '#3d5a40';
        bx.beginPath(); bx.arc(it.x, it.y, 8, 0, Math.PI*2); bx.fill();
      });
      bx.fillStyle='#2a221b'; bx.font='26px "Source Serif Pro", Georgia, serif'; bx.textAlign='left';
      bx.fillText('Completed: '+served, 12, 24);
    }
    function bnStep(){
      var p=BN[$('.bn-preset').value], n=p.steps.length, sw=bc.width/(n+1);
      var d=+$('.bn-demand').value;
      tick++;
      // arrivals: d per hour; one hour = 120 ticks
      if(Math.random() < d/45){ items.push({stage:-1, x:10, y:150, wait:false, prog:0}); arrived++; }
      var inStage=p.steps.map(function(){return 0;});
      items.forEach(function(it){ if(it.stage>=0 && it.stage<n && it.prog>0) inStage[it.stage]++; });
      var waiting=p.steps.map(function(){return 0;});
      items.forEach(function(it){
        var next=it.stage+1;
        if(it.prog>0){ it.prog-= caps[it.stage]/45*0.9 + 0.02; if(it.prog<=0){ it.prog=0; if(it.stage===n-1) it.stage=n; } return; }
        if(it.stage>=n){ return; }
        // can enter next stage if capacity allows: limit concurrent items by capacity
        var limit=Math.max(1, Math.round(caps[next]/10));
        if(inStage[next] < limit){ it.stage=next; it.prog=1; inStage[next]++; it.wait=false; }
        else { it.wait=true; waiting[next]++; }
      });
      // positions
      var qcount=p.steps.map(function(){return 0;}), scount=p.steps.map(function(){return 0;});
      items.forEach(function(it){
        if(it.stage>=n){ it.x=bc.width-20; it.y=150; return; }
        if(it.stage<0){ it.x=14; return; }
        var x=sw*(it.stage+0.75);
        if(it.prog>0){ var k=scount[it.stage]++; it.x=x+sw*0.12+(k%3)*sw*0.15; it.y=95+Math.floor(k/3)*20; }
      });
      items.forEach(function(it){
        var next=it.stage+1;
        if(it.prog===0 && it.stage<n && next<=n-1 && it.stage>=0){
          var k=qcount[next]++; var x=sw*(next+0.75);
          it.x=x-14-(k%4)*16; it.y=90+Math.floor(k/4)*18;
        } else if(it.prog===0 && it.stage===-1){ var k0=qcount[0]++; it.x=sw*0.75-14-(k0%4)*16; it.y=90+Math.floor(k0/4)*18; }
      });
      var done=items.filter(function(it){ return it.stage>=n; });
      served+=done.length;
      items=items.filter(function(it){ return it.stage<n; });
      if(items.length>220) items.splice(0, items.length-220);
    }
    function bnLoop(){ if(!bnRunning) return; bnStep(); bnDraw(); bnRaf=requestAnimationFrame(bnLoop); }
    function bnStart(){ if(bnRaf) cancelAnimationFrame(bnRaf); bnRaf=null; if(bnRunning) bnLoop(); else bnDraw(); }
    $('.bn-preset').addEventListener('change', function(){ buildBN(); bnDraw(); });
    $('.bn-demand').addEventListener('input', function(){ bnOut(); });
    $('.bn-toggle').addEventListener('click', function(){ bnRunning=!bnRunning; this.textContent=bnRunning?'Pause':'Play'; bnStart(); });
    $('.bn-improve').addEventListener('click', function(){
      var bi=bottleneck(); caps[bi]=Math.min(60, caps[bi]+10);
      var el=$('.bn-cap[data-i="'+bi+'"]'); el.value=caps[bi]; el.parentNode.querySelector('output').textContent=caps[bi]; bnOut();
    });
    $('.bn-other').addEventListener('click', function(){
      var bi=bottleneck(); var oi=caps.indexOf(Math.max.apply(null,caps)); if(oi===bi) oi=(bi+1)%caps.length;
      caps[oi]=Math.min(60, caps[oi]+10);
      var el=$('.bn-cap[data-i="'+oi+'"]'); el.value=caps[oi]; el.parentNode.querySelector('output').textContent=caps[oi]; bnOut();
    });
    if(reduceMotion) $('.bn-toggle').textContent='Play';
    buildBN();
    bnStart();

    // comparative advantage
    function ca2(){
      var v={};
      $$('.ca2-in').forEach(function(el){ v[el.dataset.k]=Math.max(1, Math.min(20, +el.value||1)); });
      var H=+$('.ca2-hours').value; $('.ca2-hours-o').textContent=H;
      var kindG=$('.ca2-kind').value;
      var X= kindG==='team'? 'reports' : 'loaves', Y= kindG==='team'? 'designs' : 'lengths of cloth';
      $('.ca2-x').textContent= kindG==='team'? 'Reports' : 'Bread';
      $('.ca2-y').textContent= kindG==='team'? 'Designs' : 'Cloth';
      // opportunity cost of one X in units of Y
      var ocA=v.ax/v.ay, ocB=v.bx/v.by;
      // baseline: each divides time equally between the two kinds of work
      var aloneA=[H/2/v.ax, H/2/v.ay], aloneB=[H/2/v.bx, H/2/v.by];
      var base=[aloneA[0]+aloneB[0], aloneA[1]+aloneB[1]];
      var who, specA, specB;
      if(Math.abs(ocA-ocB)<1e-9){ who='same'; specA=aloneA; specB=aloneB; }
      else {
        // the one with the lower opportunity cost of X specialises in X; the other makes the rest of the baseline X, then Y
        var aFirst = ocA<ocB;
        var xs=aFirst?'A':'B', xo=aFirst?'B':'A';
        var hx = aFirst? v.ax : v.bx, hy = aFirst? v.ay : v.by;
        var ox = aFirst? v.bx : v.ax, oy = aFirst? v.by : v.ay;
        var specX = H/hx;
        var restX = Math.max(0, base[0]-specX);
        var hoursRest = Math.min(H, restX*ox);
        var otherX = hoursRest/ox, otherY = (H-hoursRest)/oy;
        var S={}; S[xs]=[specX,0]; S[xo]=[otherX, otherY];
        specA=S.A; specB=S.B; who=xs;
      }
      var totSpec=[specA[0]+specB[0], specA[1]+specB[1]];
      bars($('.ca2-chart'), [
        {label:'Each does both', vals:[{v:Math.round(base[0]), cls:'bar-b'},{v:Math.round(base[1]), cls:'bar-d'}]},
        {label:'By advantage', vals:[{v:Math.round(totSpec[0]), cls:'bar-a'},{v:Math.round(totSpec[1]), cls:'bar-c'}]}
      ], {label:'Total production when each does both kinds of work and when work follows comparative advantage', legend:[{cls:'bar-b', label:X},{cls:'bar-d', label:Y}]});
      var t='<p><b>Opportunity cost:</b> for Ana, one unit of '+X+' costs '+fmt(ocA,2)+' units of '+Y+'; for Ben, '+fmt(ocB,2)+'.</p>';
      if(who==='same') t+='<p>The opportunity costs are equal, so dividing the work by advantage brings no gain here.</p>';
      else {
        var name= who==='A'?'Ana':'Ben', other= who==='A'?'Ben':'Ana';
        t+='<p><b>'+name+'</b> has the comparative advantage in '+X+', and <b>'+other+'</b> in '+Y+'.</p>';
        t+='<p>'+name+' gives all '+H+' hours to '+X+'. '+other+' makes the rest of the '+X+' that both made before, and spends the remaining time on '+Y+'.</p>';
        t+='<p>If each divides the time between both kinds of work, together they produce '+fmt(base[0],1)+' '+X+' and '+fmt(base[1],1)+' '+Y+'. If the work follows comparative advantage, they produce '+fmt(totSpec[0],1)+' '+X+' and '+fmt(totSpec[1],1)+' '+Y+'.</p>';
        if(v.ax<v.bx && v.ay<v.by) t+='<p>Ana needs fewer hours for both kinds of work, yet Ben still has a comparative advantage in '+X+'. Being better at everything is not the same as being the one who should do everything.</p>';
        if(v.bx<v.ax && v.by<v.ay) t+='<p>Ben needs fewer hours for both kinds of work, yet Ana still has a comparative advantage in '+X+'. Being better at everything is not the same as being the one who should do everything.</p>';
        t+='<p>By dividing the work this way and sharing the result, both can end up with more than by working alone. Using complementary strengths, rather than competing over the same work, is a civilian reading of this chapter.</p>';
      }
      $('.ca2-out').innerHTML=t;
    }
    bindAll('.ca2-in', ca2, 'input');
    $('.ca2-kind').addEventListener('change', ca2);
    $('.ca2-hours').addEventListener('input', ca2);
    ca2();

    // water flow
    var wc=$('.wt-canvas'), wx=wc.getContext('2d');
    var COLS=48, ROWS=56, terr=[], water=[], tool='ridge', wRunning=!reduceMotion, wRaf=null, wTick=0;
    var baseSlope=0.9;
    function terrainInit(){
      terr=[]; water=[];
      var r=rng(5);
      for(var y=0;y<ROWS;y++){ terr.push([]); water.push([]); for(var x=0;x<COLS;x++){ terr[y].push(baseSlope*(ROWS-y) + (r()-0.5)*0.08); water[y].push(0); } }
    }
    function ground(x,y){ return terr[y][x]; }
    function level(x,y){ return terr[y][x]+water[y][x]; }
    function wStep(){
      var flow=+$('.wt-flow').value;
      // source at top middle
      for(var sx=COLS/2-2; sx<COLS/2+2; sx++) water[0][sx]+=flow*0.5;
      var next=water.map(function(r){ return r.slice(); });
      for(var y=0;y<ROWS;y++){
        for(var x=0;x<COLS;x++){
          var w=water[y][x]; if(w<=0.0001) continue;
          var nb=[], tot=0;
          var cand=[[x,y+1],[x-1,y],[x+1,y],[x,y-1],[x-1,y+1],[x+1,y+1]];
          var here=level(x,y);
          cand.forEach(function(c){
            var cx=c[0], cy=c[1];
            if(cx<0||cx>=COLS||cy<0) return;
            if(cy>=ROWS){ nb.push({out:true, diff: w*0.5+0.3}); tot+=w*0.5+0.3; return; }
            var d=here-level(cx,cy);
            if(d>0.001){ nb.push({x:cx,y:cy,diff:d}); tot+=d; }
          });
          if(!nb.length || tot<=0) continue;
          var movable=Math.min(w, tot*0.5)*0.6;
          nb.forEach(function(n){
            var amt=movable*n.diff/tot;
            if(n.out){ next[y][x]-=amt; }
            else { next[y][x]-=amt; next[n.y][n.x]+=amt; }
          });
        }
      }
      for(var yy=0;yy<ROWS;yy++) for(var xx=0;xx<COLS;xx++){ water[yy][xx]=Math.max(0, next[yy][xx] - (yy===ROWS-1? next[yy][xx]*0.25 : 0)); }
      // evaporation keeps pools bounded
      for(var y2=0;y2<ROWS;y2++) for(var x2=0;x2<COLS;x2++) water[y2][x2]*=0.9995;
    }
    function wDraw(){
      var cw=wc.width/COLS, ch=wc.height/ROWS;
      for(var y=0;y<ROWS;y++){
        for(var x=0;x<COLS;x++){
          var base=baseSlope*(ROWS-y);
          var dh=terr[y][x]-base; // positive ridge, negative hollow
          var r,g,b;
          if(dh>0.05){ var k=Math.min(1,dh/2.2); r=206-96*k; g=186-96*k; b=150-80*k; }
          else if(dh<-0.05){ var k2=Math.min(1,-dh/1.5); r=226-60*k2; g=216-36*k2; b=184+6*k2; }
          else { r=232; g=222; b=190; }
          var w=Math.min(1, Math.sqrt(water[y][x]/0.6));
          r=r*(1-w)+40*w; g=g*(1-w)+105*w; b=b*(1-w)+160*w;
          wx.fillStyle='rgb('+Math.round(r)+','+Math.round(g)+','+Math.round(b)+')';
          wx.fillRect(x*cw, y*ch, cw+0.5, ch+0.5);
        }
      }
      wx.fillStyle='#3d5a40'; wx.font='16px "Source Serif Pro", Georgia, serif'; wx.textAlign='center';
      wx.fillText('source', wc.width/2, 16);
      wx.fillText('lower ground', wc.width/2, wc.height-6);
    }
    function wStats(){
      var left=0,right=0,total=0,pools=0;
      for(var y=Math.floor(ROWS*0.55); y<ROWS; y++){
        for(var x=0;x<COLS;x++){ var w=water[y][x]; total+=w; if(x<COLS/2) left+=w; else right+=w; }
      }
      var t='';
      if(total<0.5) t='<p>The water is still making its way down the slope.</p>';
      else {
        var share=left/total;
        if(share>0.62) t='<p>Most of the water in the lower part now runs down the left side ('+pct(share)+').</p>';
        else if(share<0.38) t='<p>Most of the water in the lower part now runs down the right side ('+pct(1-share)+').</p>';
        else t='<p>The water in the lower part is spread between the left and right sides.</p>';
      }
      $('.wt-out').innerHTML=t+'<p class="lab-note">Water flows toward lower ground and around higher ground; it does not push through a ridge.</p>';
    }
    function wLoop(){ if(!wRunning) return; for(var i=0;i<3;i++) wStep(); wDraw(); wTick++; if(wTick%20===0) wStats(); wRaf=requestAnimationFrame(wLoop); }
    function wStart(){ if(wRaf) cancelAnimationFrame(wRaf); wRaf=null; if(wRunning) wLoop(); else { wDraw(); wStats(); } }
    function paint(ev){
      var rect=wc.getBoundingClientRect();
      var x=Math.floor((ev.clientX-rect.left)/rect.width*COLS), y=Math.floor((ev.clientY-rect.top)/rect.height*ROWS);
      if(x<0||x>=COLS||y<1||y>=ROWS) return;
      for(var dy=-2; dy<=2; dy++) for(var dx=-2; dx<=2; dx++){
        var cx=x+dx, cy=y+dy; if(cx<0||cx>=COLS||cy<1||cy>=ROWS) continue;
        var dist=Math.sqrt(dx*dx+dy*dy); if(dist>2.2) continue;
        var f=(1-dist/2.6);
        var base=baseSlope*(ROWS-cy);
        if(tool==='ridge') terr[cy][cx]+=1.2*f;
        else if(tool==='hollow'){ terr[cy][cx]-=0.8*f; }
        else terr[cy][cx]=base;
      }
      if(!wRunning){ for(var i=0;i<30;i++) wStep(); wDraw(); wStats(); }
    }
    var painting=false;
    wc.addEventListener('pointerdown', function(ev){ painting=true; wc.setPointerCapture && wc.setPointerCapture(ev.pointerId); paint(ev); ev.preventDefault(); });
    wc.addEventListener('pointermove', function(ev){ if(painting){ paint(ev); ev.preventDefault(); } });
    wc.addEventListener('pointerup', function(){ painting=false; });
    wc.addEventListener('pointercancel', function(){ painting=false; });
    $$('.wt-tool').forEach(function(b){ b.addEventListener('click', function(){ tool=b.dataset.t; $$('.wt-tool').forEach(function(o){ o.setAttribute('aria-pressed', o===b?'true':'false'); }); }); });
    $('.wt-flow').addEventListener('input', function(){ $('.wt-flow-o').textContent=this.value; });
    $('.wt-wall').addEventListener('click', function(){
      var y=Math.floor(ROWS*0.45);
      for(var x=Math.floor(COLS*0.2); x<Math.floor(COLS*0.85); x++){ for(var dy=-1; dy<=1; dy++) terr[y+dy][x]+=2.2; }
      if(!wRunning){ for(var i=0;i<60;i++) wStep(); wDraw(); wStats(); }
    });
    $('.wt-channel').addEventListener('click', function(){
      for(var y=4; y<ROWS; y++){ var x=Math.floor(COLS*0.18 + y*0.05); for(var dx=-1; dx<=1; dx++) if(x+dx>=0) terr[y][x+dx]-=1.2; }
      if(!wRunning){ for(var i=0;i<60;i++) wStep(); wDraw(); wStats(); }
    });
    $('.wt-clear').addEventListener('click', function(){ terrainInit(); wDraw(); wStats(); });
    $('.wt-toggle').addEventListener('click', function(){ wRunning=!wRunning; this.textContent=wRunning?'Pause':'Play'; wStart(); });
    if(reduceMotion) $('.wt-toggle').textContent='Play';
    terrainInit();
    for(var wi=0; wi<(reduceMotion?400:60); wi++) wStep();
    wStart();
  }
})();
