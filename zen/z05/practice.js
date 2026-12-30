(function(){
  var KEY='z05.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\.html$/,'')===here.pathname.replace(/(page-\d+|references)\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
  var root=document.querySelector('.lab');
  if(!root) return;
  var kind=root.dataset.page;
  var $=function(s,r){return (r||root).querySelector(s);};
  var $$=function(s,r){return Array.prototype.slice.call((r||root).querySelectorAll(s));};

  if(kind==='postures'){
    var cards=$$('.posture');
    function sel(n){
      cards.forEach(function(c,i){ c.hidden = i!==n; });
      $$('.posture-tabs button').forEach(function(b){ b.setAttribute('aria-pressed', (+b.dataset.p===n)?'true':'false'); });
    }
    $$('.posture-tabs button').forEach(function(b){ b.addEventListener('click',function(){ sel(+b.dataset.p); }); });
    sel(0);
  }

  if(kind==='guided'){
    var steps=$$('.guide-step'), si=0;
    var prev=$('.guide-prev'), next=$('.guide-next'), prog=$('.guide-prog');
    function show(){
      steps.forEach(function(s,i){ s.hidden = i!==si; });
      prog.textContent='Step '+(si+1)+' of '+steps.length;
      prev.disabled = si===0;
      next.textContent = si===steps.length-1 ? 'Begin again' : 'Next step';
    }
    prev.addEventListener('click',function(){ if(si>0){ si--; show(); } });
    next.addEventListener('click',function(){ si = si===steps.length-1 ? 0 : si+1; show(); });
    show();
  }

  if(kind==='breath'){
    var n=0, out=$('.br-count');
    $('.br-tap').addEventListener('click',function(){ n = n>=10 ? 1 : n+1; out.textContent='Breaths counted: '+n+(n===10?' — begin again at one.':''); });
    $('.br-reset').addEventListener('click',function(){ n=0; out.textContent='Breaths counted: 0'; });
  }

  if(kind==='timer'){
    var SKEY='z05.timer';
    var st={min:20, open:true, close:true, silent:false, prep:false};
    try{ var saved=JSON.parse(localStorage.getItem(SKEY)||'null'); if(saved){ for(var k in st){ if(k in saved) st[k]=saved[k]; } } }catch(err){}
    st.min=Math.min(180, Math.max(1, parseInt(st.min,10)||20));
    var minutes=$('.tm-minutes'), open=$('.tm-open'), close=$('.tm-close'), silent=$('.tm-silent'), prep=$('.tm-prepbell');
    function save(){ try{ localStorage.setItem(SKEY, JSON.stringify(st)); }catch(err){} }
    function sync(){
      minutes.value=st.min;
      $$('.tm-preset').forEach(function(b){ b.setAttribute('aria-pressed', (+b.dataset.min===st.min)?'true':'false'); });
      open.checked=st.open; close.checked=st.close; silent.checked=st.silent; prep.checked=st.prep;
      open.disabled=st.silent; close.disabled=st.silent;
    }
    $$('.tm-preset').forEach(function(b){ b.addEventListener('click',function(){ st.min=+b.dataset.min; sync(); save(); }); });
    minutes.addEventListener('change',function(){ st.min=Math.min(180, Math.max(1, parseInt(minutes.value,10)||20)); sync(); save(); });
    open.addEventListener('change',function(){ st.open=open.checked; save(); });
    close.addEventListener('change',function(){ st.close=close.checked; save(); });
    silent.addEventListener('change',function(){ st.silent=silent.checked; sync(); save(); });
    prep.addEventListener('change',function(){ st.prep=prep.checked; save(); });
    sync();

    var ctx=null, bells=0;
    function audio(){ if(!ctx){ var AC=window.AudioContext||window.webkitAudioContext; if(AC) ctx=new AC(); } if(ctx && ctx.state==='suspended') ctx.resume(); return ctx; }
    function bell(){
      if(st.silent) return;
      var c=audio(); if(!c) return;
      bells++; root.dataset.bells=String(bells);
      var t=c.currentTime+0.02;
      [1, 2.71, 4.07, 5.43].forEach(function(m,i){
        var o=c.createOscillator(), g=c.createGain();
        o.type='sine'; o.frequency.value=330*m;
        g.gain.setValueAtTime(0.0001,t);
        g.gain.exponentialRampToValueAtTime(0.22/(i+1), t+0.01);
        g.gain.exponentialRampToValueAtTime(0.0001, t+4.5/(1+i*0.5));
        o.connect(g); g.connect(c.destination); o.start(t); o.stop(t+5);
      });
    }
    $('.tm-test').addEventListener('click',function(){ if(st.silent){ $('.tm-saved').textContent='Silent practice mode is on, so the bell is off.'; return; } bell(); });

    var run=$('.tm-run'), setup=$('.tm-setup'), clock=$('.tm-clock'), phase=$('.tm-phase'), done=$('.tm-done'), wakeNote=$('.tm-wake');
    var endAt=0, remaining=0, total=0, paused=false, running=false, iv=null, opened=false, prepUntil=0, lock=null;
    function fmt(ms){ var s=Math.max(0, Math.ceil(ms/1000)); var m=Math.floor(s/60); s=s%60; return m+':'+(s<10?'0':'')+s; }
    function wake(on){
      if(!('wakeLock' in navigator)){ wakeNote.textContent = on ? '' : ''; return; }
      if(on){ navigator.wakeLock.request('screen').then(function(l){ lock=l; wakeNote.textContent='The screen is kept awake while the timer runs.'; }).catch(function(){ wakeNote.textContent=''; }); }
      else if(lock){ try{ lock.release(); }catch(err){} lock=null; }
    }
    document.addEventListener('visibilitychange',function(){ if(document.visibilityState==='visible' && running && !paused){ wake(true); tick(); } });
    function finish(early){
      running=false; clearInterval(iv); iv=null; wake(false);
      run.hidden=true; setup.hidden=false;
      if(!early && st.close) bell();
      done.hidden=false;
      done.textContent = early ? 'The sitting was ended early.' : 'The period is complete.';
      $('.tm-start').textContent='Start again';
    }
    function tick(){
      if(!running || paused) return;
      var now=Date.now();
      if(prepUntil && now < prepUntil){ phase.textContent='Prepare'; clock.textContent=fmt(prepUntil-now); return; }
      if(prepUntil && !opened){ opened=true; if(st.open) bell(); endAt = prepUntil + total; }
      var left = endAt - now;
      phase.textContent='Sitting';
      clock.textContent=fmt(left);
      if(left<=0) finish(false);
    }
    $('.tm-start').addEventListener('click',function(){
      audio();
      total = st.min*60*1000;
      var now=Date.now();
      opened=false; prepUntil=0;
      if(st.prep){ prepUntil = now + 10000; }
      else { opened=true; if(st.open) bell(); endAt = now + total; }
      running=true; paused=false;
      setup.hidden=true; run.hidden=false; done.hidden=true;
      $('.tm-pause').textContent='Pause';
      wake(true);
      tick();
      iv=setInterval(tick, 250);
    });
    $('.tm-pause').addEventListener('click',function(){
      if(!running) return;
      if(!paused){ paused=true; remaining = (prepUntil && !opened ? prepUntil : endAt) - Date.now(); this.textContent='Resume'; phase.textContent='Paused'; }
      else { paused=false; var now=Date.now(); if(prepUntil && !opened) prepUntil = now + remaining; else endAt = now + remaining; this.textContent='Pause'; tick(); }
    });
    $('.tm-stop').addEventListener('click',function(){ if(running) finish(true); });
  }
})();