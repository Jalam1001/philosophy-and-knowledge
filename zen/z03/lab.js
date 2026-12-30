(function(){
  var KEY='z03.tocScroll';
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
  var lab=document.querySelector('.lab');
  if(!lab) return;
  var kind=lab.dataset.lab;
  var $=function(s,r){return (r||lab).querySelector(s);};
  var $$=function(s,r){return Array.prototype.slice.call((r||lab).querySelectorAll(s));};
  function shuffle(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
  function mean(a){return a.length?Math.round(a.reduce(function(x,y){return x+y;},0)/a.length):null;}
  function show(el){el.hidden=false;}

  if(kind==='stroop'){
    var COLS=[['RED','#b3261e'],['BLUE','#1d4f91'],['GREEN','#2e6b34'],['YELLOW','#b8860b']];
    var N=12, trials=[], idx=0, t0=0, res=[], active=false;
    var start=$('.lab-start'), stim=$('.stroop-stim'), answers=$('.stroop-answers'), prog=$('.lab-prog'), result=$('.lab-result'), fb=$('.lab-fb');
    function build(){
      trials=[];
      for(var i=0;i<N;i++){
        var w=i%4, c=(i%2===0)?w:(w+1+(i%3))%4;
        if(c===w && i%2===1) c=(w+1)%4;
        trials.push({w:w,c:c});
      }
      shuffle(trials);
    }
    function next(){
      if(idx>=N){ finish(); return; }
      var t=trials[idx];
      stim.textContent=COLS[t.w][0];
      stim.style.color=COLS[t.c][1];
      prog.textContent='Trial '+(idx+1)+' of '+N;
      t0=performance.now();
    }
    start.addEventListener('click',function(){
      build(); idx=0; res=[]; active=true;
      start.hidden=true; show(answers); show(stim); result.hidden=true; fb.textContent='';
      next();
    });
    $$('.stroop-answers button').forEach(function(b){
      b.addEventListener('click',function(){
        if(!active) return;
        var rt=performance.now()-t0, t=trials[idx];
        var ok=b.dataset.color===COLS[t.c][0];
        res.push({cong:t.w===t.c, ok:ok, rt:rt});
        fb.textContent=ok?'Correct':'Not quite — the ink was '+COLS[t.c][0].toLowerCase()+'.';
        idx++; next();
      });
    });
    function finish(){
      active=false; stim.hidden=true; answers.hidden=true; prog.textContent='';
      var c=res.filter(function(r){return r.cong;}), ic=res.filter(function(r){return !r.cong;});
      var mc=mean(c.filter(function(r){return r.ok;}).map(function(r){return r.rt;}));
      var mi=mean(ic.filter(function(r){return r.ok;}).map(function(r){return r.rt;}));
      var ec=c.filter(function(r){return !r.ok;}).length, ei=ic.filter(function(r){return !r.ok;}).length;
      var h='<p><b>Matching word and ink:</b> '+(mc===null?'—':mc+' ms average')+', '+ec+' error'+(ec===1?'':'s')+' in '+c.length+' trials.</p>'+
            '<p><b>Word and ink different:</b> '+(mi===null?'—':mi+' ms average')+', '+ei+' error'+(ei===1?'':'s')+' in '+ic.length+' trials.</p>';
      if(mc!==null && mi!==null){
        h+='<p>'+(mi>mc?'In this run, naming the ink took longer when the word named a different colour.':'In this short run, the mismatch did not slow you down. Results vary from run to run.')+'</p>';
      }
      h+='<p class="lab-note">A browser demo is not a psychological experiment or a diagnosis. Timing depends on your device, your screen and your situation.</p>';
      result.innerHTML=h; show(result);
      start.textContent='Try again'; show(start);
    }
  }

  if(kind==='illusion'){
    $$('.ill-toggle').forEach(function(b){
      b.addEventListener('click',function(){
        var box=b.closest('.ill');
        var on=b.getAttribute('aria-pressed')!=='true';
        b.setAttribute('aria-pressed', on?'true':'false');
        box.classList.toggle('revealed', on);
        b.textContent=on?b.dataset.off:b.dataset.on;
      });
    });
    var necker=$('.necker'), flip=$('.necker-flip'), nstate=$('.necker-state');
    var view=0;
    function setView(){
      necker.classList.toggle('view-b', view===1);
      nstate.textContent= view===0 ? 'Seeing it as drawn.' : 'Now try to see the other orientation: which face is in front?';
    }
    flip.addEventListener('click',function(){ view=1-view; setView(); });
    $$('.kanizsa-toggle').forEach(function(b){
      b.addEventListener('click',function(){
        var on=b.getAttribute('aria-pressed')!=='true';
        b.setAttribute('aria-pressed', on?'true':'false');
        $('.kanizsa').classList.toggle('outlined', on);
        b.textContent=on?'Hide the outline':'Show where the triangle is seen';
      });
    });
  }

  if(kind==='switch'){
    var N2=16, seq=[], k=0, t1=0, out=[], running=false, prevTask=null;
    var start2=$('.lab-start'), cue=$('.sw-cue'), num=$('.sw-num'), ans=$('.sw-answers'), prog2=$('.lab-prog'), res2=$('.lab-result'), fb2=$('.lab-fb');
    function build2(){
      seq=[]; var task=Math.random()<0.5?'parity':'magnitude';
      for(var i=0;i<N2;i++){
        if(i>0 && Math.random()<0.5) task = task==='parity'?'magnitude':'parity';
        var n; do{ n=1+Math.floor(Math.random()*9);}while(n===5);
        seq.push({task:task,n:n});
      }
    }
    function labels(task){
      var bs=$$('.sw-answers button');
      if(task==='parity'){ bs[0].textContent='Odd'; bs[0].dataset.v='odd'; bs[1].textContent='Even'; bs[1].dataset.v='even'; }
      else { bs[0].textContent='Lower than 5'; bs[0].dataset.v='low'; bs[1].textContent='Higher than 5'; bs[1].dataset.v='high'; }
    }
    function truth(t){
      if(t.task==='parity') return t.n%2===0?'even':'odd';
      return t.n<5?'low':'high';
    }
    function next2(){
      if(k>=N2){ finish2(); return; }
      var t=seq[k];
      cue.textContent = t.task==='parity' ? 'Task: ODD or EVEN?' : 'Task: LOWER or HIGHER than 5?';
      cue.className='sw-cue '+(t.task==='parity'?'cue-a':'cue-b');
      labels(t.task);
      num.textContent=t.n;
      prog2.textContent='Trial '+(k+1)+' of '+N2;
      t1=performance.now();
    }
    start2.addEventListener('click',function(){
      build2(); k=0; out=[]; running=true; prevTask=null;
      start2.hidden=true; show(ans); show(cue); show(num); res2.hidden=true; fb2.textContent='';
      next2();
    });
    $$('.sw-answers button').forEach(function(b){
      b.addEventListener('click',function(){
        if(!running) return;
        var rt=performance.now()-t1, t=seq[k];
        var ok=b.dataset.v===truth(t);
        var sw = prevTask!==null && prevTask!==t.task;
        if(prevTask!==null) out.push({sw:sw, ok:ok, rt:rt});
        prevTask=t.task;
        fb2.textContent= ok?'Correct':'Not quite.';
        k++; next2();
      });
    });
    function finish2(){
      running=false; cue.hidden=true; num.hidden=true; ans.hidden=true; prog2.textContent='';
      var s=out.filter(function(r){return r.sw;}), rp=out.filter(function(r){return !r.sw;});
      var ms=mean(s.filter(function(r){return r.ok;}).map(function(r){return r.rt;}));
      var mr=mean(rp.filter(function(r){return r.ok;}).map(function(r){return r.rt;}));
      var es=s.filter(function(r){return !r.ok;}).length, er=rp.filter(function(r){return !r.ok;}).length;
      var h='<p><b>After a switch of task:</b> '+(ms===null?'—':ms+' ms average')+', '+es+' error'+(es===1?'':'s')+' in '+s.length+' trials.</p>'+
            '<p><b>When the task repeated:</b> '+(mr===null?'—':mr+' ms average')+', '+er+' error'+(er===1?'':'s')+' in '+rp.length+' trials.</p>';
      if(ms!==null && mr!==null) h+='<p>'+(ms>mr?'In this run, answers after a switch took longer than answers when the task repeated.':'In this short run, switching did not slow you down. Results vary from run to run.')+'</p>';
      h+='<p class="lab-note">A browser demo is not a psychological experiment or a diagnosis.</p>';
      res2.innerHTML=h; show(res2);
      start2.textContent='Try again'; show(start2);
    }
  }

  if(kind==='label'){
    var stage=$('.lbl-stage'), word=$('.lbl-word'), choices=$('.lbl-choices'), after=$('.lbl-after');
    var rounds=[
      {word:'Cloud', labels:[['Weather','A cloud as weather: rain may be coming.'],['Shape','A cloud as a shape: a face, an animal, a mountain.'],['Sign of change','A cloud as a sign of change: it forms and dissolves.']]},
      {word:'Old bowl', labels:[['A tool','A bowl as a tool: something to eat from.'],['An heirloom','A bowl as an heirloom: a family memory.'],['Clay and glaze','A bowl as material: earth, fire and glaze.']]}
    ];
    var r=0, picked=[];
    function renderRound(){
      var R=rounds[r];
      word.textContent=R.word;
      choices.innerHTML='';
      R.labels.forEach(function(l,i){
        var b=document.createElement('button'); b.type='button'; b.className='ix-btn'; b.textContent=l[0]; b.dataset.i=i;
        b.addEventListener('click',function(){
          picked.push(l);
          $$('button',choices).forEach(function(o){o.disabled=true;});
          var p=document.createElement('p'); p.className='lbl-pick'; p.textContent='You chose “'+l[0]+'”. '+l[1];
          after.appendChild(p);
          var nb=document.createElement('button'); nb.type='button'; nb.className='ix-btn lbl-next';
          nb.textContent = r<rounds.length-1 ? 'Try another word' : 'See what the labels did';
          nb.addEventListener('click',function(){
            nb.remove();
            if(r<rounds.length-1){ r++; renderRound(); }
            else {
              var s=document.createElement('p'); s.className='lbl-summary';
              s.textContent='Each label picked out one side of the same thing and left others aside. The thing itself did not change; the label guided what you noticed.';
              after.appendChild(s);
            }
          });
          after.appendChild(nb);
        });
        choices.appendChild(b);
      });
    }
    renderRound();
  }

  if(kind==='thoughts'){
    var DUR=60, left=DUR, count=0, timer=null, marks=[];
    var st=$('.lab-start'), tap=$('.th-tap'), clock=$('.th-clock'), res3=$('.lab-result'), cnt=$('.th-count');
    function tick(){
      left--;
      clock.textContent=left+' s';
      if(left<=0){ end(); }
    }
    st.addEventListener('click',function(){
      left=DUR; count=0; marks=[];
      st.hidden=true; show(tap); show(clock); res3.hidden=true;
      cnt.textContent='Thoughts noticed: 0'; show(cnt);
      clock.textContent=left+' s';
      tap.focus();
      timer=setInterval(tick,1000);
    });
    tap.addEventListener('click',function(){
      if(timer===null) return;
      count++; marks.push(DUR-left);
      cnt.textContent='Thoughts noticed: '+count;
    });
    function end(){
      clearInterval(timer); timer=null;
      tap.hidden=true; clock.hidden=true;
      var h='<p><b>'+count+'</b> thought'+(count===1?'':'s')+' noticed in '+DUR+' seconds.</p>';
      if(count>0){
        var half=marks.filter(function(m){return m<DUR/2;}).length;
        h+='<p>'+half+' in the first 30 seconds, '+(count-half)+' in the second 30 seconds.</p>';
      } else {
        h+='<p>No taps were recorded. That may mean few thoughts were noticed, or that tapping was forgotten; either way it is only one short observation.</p>';
      }
      h+='<p class="lab-note">This is a personal observation, not a measurement of your mind and not a diagnosis.</p>';
      res3.innerHTML=h; show(res3);
      st.textContent='Try again'; show(st);
    }
  }

  if(kind==='self'){
    var steps=$$('.self-step'), si=0;
    var nb=$('.self-next'), choices=$('.self-choices'), out=$('.self-out');
    function showStep(){
      steps.forEach(function(s,i){ s.hidden = i!==si; });
      if(si>=steps.length-1){ nb.hidden=true; show(choices); }
    }
    nb.addEventListener('click',function(){ if(si<steps.length-1){ si++; showStep(); } });
    $$('button',choices).forEach(function(b){
      b.addEventListener('click',function(){
        $$('button',choices).forEach(function(o){o.setAttribute('aria-pressed', o===b?'true':'false');});
        out.textContent=b.dataset.resp; show(out);
      });
    });
    showStep();
  }
})();