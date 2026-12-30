(function(){
  var KEY='z04.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\.html$/,'')===here.pathname.replace(/(lab-\d+|references)\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
  function reveal(){
    var s=document.getElementById('significance');
    if(s && s.hidden){ s.hidden=false; var h=document.querySelector('.sig-hint'); if(h) h.hidden=true; }
  }
  var lab=document.querySelector('.lab');
  if(!lab) return;
  var kind=lab.dataset.lab;
  var $=function(s,r){return (r||lab).querySelector(s);};
  var $$=function(s,r){return Array.prototype.slice.call((r||lab).querySelectorAll(s));};

  if(kind==='listen'){
    var ctx=null, mode=null, count=0, timer=null, left=0;
    var status=$('.ls-status'), cnt=$('.ls-count');
    function audio(){ if(!ctx){ var AC=window.AudioContext||window.webkitAudioContext; if(AC) ctx=new AC(); } if(ctx && ctx.state==='suspended') ctx.resume(); return ctx; }
    function env(g, t, a, d, peak){ g.gain.setValueAtTime(0.0001,t); g.gain.exponentialRampToValueAtTime(peak,t+a); g.gain.exponentialRampToValueAtTime(0.0001,t+a+d); }
    function bell(){ var c=audio(); if(!c) return; var t=c.currentTime;
      [1,2.76,5.4].forEach(function(m,i){ var o=c.createOscillator(), g=c.createGain(); o.frequency.value=420*m; o.connect(g); g.connect(c.destination); env(g,t,0.01,3.2/(i+1),0.18/(i+1)); o.start(t); o.stop(t+3.5); }); }
    function drop(){ var c=audio(); if(!c) return; var t=c.currentTime; var o=c.createOscillator(), g=c.createGain(); o.frequency.setValueAtTime(900,t); o.frequency.exponentialRampToValueAtTime(1500,t+0.08); o.connect(g); g.connect(c.destination); env(g,t,0.005,0.18,0.25); o.start(t); o.stop(t+0.25); }
    function wind(){ var c=audio(); if(!c) return; var t=c.currentTime; var len=c.sampleRate*3, buf=c.createBuffer(1,len,c.sampleRate), d=buf.getChannelData(0); for(var i=0;i<len;i++) d[i]=Math.random()*2-1;
      var src=c.createBufferSource(); src.buffer=buf; var f=c.createBiquadFilter(); f.type='bandpass'; f.frequency.value=500; f.Q.value=0.6; var g=c.createGain(); src.connect(f); f.connect(g); g.connect(c.destination);
      g.gain.setValueAtTime(0.0001,t); g.gain.linearRampToValueAtTime(0.12,t+1.2); g.gain.linearRampToValueAtTime(0.0001,t+3); src.start(t); src.stop(t+3.1); }
    function schedule(){
      if(mode!=='sounds') return;
      var wait=2500+Math.random()*3500;
      timer=setTimeout(function(){ var r=Math.random(); if(r<0.34) bell(); else if(r<0.67) drop(); else wind(); schedule(); }, wait);
    }
    function begin(m){
      mode=m; count=0; left=60;
      audio();
      $$('.ls-choice').forEach(function(b){ b.hidden=true; });
      $('.ls-run').hidden=false;
      cnt.textContent='Sounds noticed: 0';
      status.textContent = m==='sounds' ? 'Listen. Sounds will come at irregular moments.' : 'Listen to the sounds around you, near and far.';
      if(m==='sounds'){ bell(); schedule(); }
      var tick=setInterval(function(){ left--; $('.ls-clock').textContent=left+' s'; if(left<=0){ clearInterval(tick); finish(); } },1000);
      lab._tick=tick;
      $('.ls-clock').textContent='60 s';
    }
    function finish(){
      if(timer) clearTimeout(timer);
      mode='done';
      $('.ls-run').hidden=true;
      var r=$('.ls-result'); r.hidden=false;
      r.textContent='You noticed '+count+' sound'+(count===1?'':'s')+' in one minute.';
      $('.ls-again').hidden=false;
      reveal();
    }
    $$('.ls-choice').forEach(function(b){ b.addEventListener('click',function(){ begin(b.dataset.mode); }); });
    $('.ls-tap').addEventListener('click',function(){ if(mode==='sounds'||mode==='room'){ count++; cnt.textContent='Sounds noticed: '+count; } });
    $('.ls-again').addEventListener('click',function(){ $('.ls-result').hidden=true; $('.ls-again').hidden=true; $$('.ls-choice').forEach(function(b){ b.hidden=false; }); });
  }

  if(kind==='look'){
    var left=45, timer=null, started=false;
    $('.lk-start').addEventListener('click',function(){
      if(started) return; started=true;
      this.hidden=true; $('.lk-clock').hidden=false; $('.lk-clock').textContent=left+' s';
      timer=setInterval(function(){ left--; $('.lk-clock').textContent=left+' s';
        if(left<=0){ clearInterval(timer); $('.lk-clock').hidden=true; var r=$('.lk-done'); r.hidden=false; reveal(); } },1000);
    });
    $('.lk-skip').addEventListener('click',function(){ if(timer) clearInterval(timer); $('.lk-clock').hidden=true; $('.lk-start').hidden=true; $('.lk-skip').hidden=true; $('.lk-done').hidden=false; reveal(); });
  }

  if(kind==='senses'){
    var seen={};
    $$('.sn-btn').forEach(function(b){
      b.addEventListener('click',function(){
        b.setAttribute('aria-pressed','true');
        var out=$('.sn-out'); out.hidden=false;
        if(!seen[b.dataset.k]){ seen[b.dataset.k]=1; var li=document.createElement('li'); li.textContent=b.dataset.resp; out.querySelector('ul').appendChild(li); }
        if(Object.keys(seen).length===$$('.sn-btn').length){ $('.sn-done').hidden=false; reveal(); }
      });
    });
  }

  if(kind==='observe'){
    var answered={};
    $$('.ob-card').forEach(function(card){
      card.querySelectorAll('button').forEach(function(b){
        b.addEventListener('click',function(){
          card.querySelectorAll('button').forEach(function(o){ o.setAttribute('aria-pressed', o===b?'true':'false'); });
          var fb=card.querySelector('.ob-fb'); fb.hidden=false;
          var right=b.dataset.kind===card.dataset.answer;
          fb.textContent=(right?'Yes. ':'Not quite. ')+card.dataset.explain;
          answered[card.dataset.k]=1;
          if(Object.keys(answered).length===$$('.ob-card').length){ $('.ob-done').hidden=false; reveal(); }
        });
      });
    });
  }

  if(kind==='silence'){
    var left=60, timer=null, count=0, running=false;
    $('.si-start').addEventListener('click',function(){
      if(running) return; running=true; left=60; count=0;
      this.hidden=true; $('.si-run').hidden=false; $('.si-clock').textContent=left+' s'; $('.si-count').textContent='Sounds noticed: 0';
      timer=setInterval(function(){ left--; $('.si-clock').textContent=left+' s';
        if(left<=0){ clearInterval(timer); running=false; $('.si-run').hidden=true; var r=$('.si-result'); r.hidden=false; r.textContent='One minute of silence. You noticed '+count+' sound'+(count===1?'':'s')+'.'; reveal(); } },1000);
    });
    $('.si-tap').addEventListener('click',function(){ if(running){ count++; $('.si-count').textContent='Sounds noticed: '+count; } });
  }

  if(kind==='change'){
    var seen={};
    $$('.ch-btn').forEach(function(b){
      b.addEventListener('click',function(){
        b.setAttribute('aria-pressed','true');
        var out=$('.ch-out'); out.hidden=false;
        if(!seen[b.dataset.k]){ seen[b.dataset.k]=1; var li=document.createElement('li'); li.textContent=b.dataset.resp; out.querySelector('ul').appendChild(li); }
        if(Object.keys(seen).length===$$('.ch-btn').length){ $('.ch-done').hidden=false; reveal(); }
      });
    });
  }
})();