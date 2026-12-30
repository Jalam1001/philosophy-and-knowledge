(function(){
  var KEY='z08.tocScroll';
  document.querySelectorAll('a.to-toc').forEach(function(a){
    a.addEventListener('click',function(ev){
      var saved=null, fromToc=false;
      try{
        saved=sessionStorage.getItem(KEY);
        if(document.referrer){
          var ref=new URL(document.referrer), here=new URL(location.href);
          fromToc = ref.origin===here.origin && ref.pathname.replace(/index\.html$/,'')===here.pathname.replace(/(topic-\d+|references)\.html$/,'');
        }
      }catch(err){}
      if(saved!==null && fromToc && history.length>1){ ev.preventDefault(); history.back(); }
      else if(saved!==null){ ev.preventDefault(); location.href='index.html'; }
    });
  });
  var art=document.querySelector('article[data-topic]');
  if(!art) return;
  var topic=art.dataset.topic;
  var $$=function(s,r){return Array.prototype.slice.call((r||art).querySelectorAll(s));};
  var CKEY='z08.checks.'+topic;
  var boxes=$$('.ck-box'), prog=art.querySelector('.ck-prog');
  var saved=[];
  try{ saved=JSON.parse(localStorage.getItem(CKEY)||'[]'); }catch(err){}
  boxes.forEach(function(b,i){ b.checked = !!saved[i]; });
  function update(){
    var n=boxes.filter(function(b){return b.checked;}).length;
    if(prog) prog.textContent = n===0 ? '' : (n===boxes.length ? 'All '+n+' steps marked. Well done.' : n+' of '+boxes.length+' steps marked.');
    try{ localStorage.setItem(CKEY, JSON.stringify(boxes.map(function(b){return b.checked;}))); }catch(err){}
  }
  boxes.forEach(function(b){ b.addEventListener('change',update); });
  if(boxes.length) { var n0=boxes.filter(function(b){return b.checked;}).length; if(prog && n0) prog.textContent = n0===boxes.length ? 'All '+n0+' steps marked. Well done.' : n0+' of '+boxes.length+' steps marked.'; }

  var mt=art.querySelector('.mini-timer');
  if(mt){
    var total=+mt.dataset.seconds, endAt=0, iv=null, left=total;
    var clock=mt.querySelector('.mt-clock'), start=mt.querySelector('.mt-start'), done=mt.querySelector('.mt-done');
    function fmt(s){ s=Math.max(0,Math.ceil(s)); var m=Math.floor(s/60); s=s%60; return m+':'+(s<10?'0':'')+s; }
    function tick(){
      left=(endAt-Date.now())/1000;
      clock.textContent=fmt(left);
      if(left<=0){ clearInterval(iv); iv=null; done.hidden=false; start.textContent='Start again'; }
    }
    start.addEventListener('click',function(){
      if(iv) return;
      endAt=Date.now()+total*1000; done.hidden=true; tick(); iv=setInterval(tick,250);
    });
    mt.querySelector('.mt-reset').addEventListener('click',function(){ if(iv) clearInterval(iv); iv=null; left=total; clock.textContent=fmt(total); done.hidden=true; });
    clock.textContent=fmt(total);
  }

  var cv=art.querySelector('.ink-canvas');
  if(cv){
    var cx=cv.getContext('2d'), drawing=false, last=null, lastT=0;
    cx.fillStyle='#fdf8ec'; cx.fillRect(0,0,cv.width,cv.height);
    function pos(ev){ var r=cv.getBoundingClientRect(); return {x:(ev.clientX-r.left)*cv.width/r.width, y:(ev.clientY-r.top)*cv.height/r.height}; }
    cv.addEventListener('pointerdown',function(ev){ drawing=true; last=pos(ev); lastT=performance.now(); cv.setPointerCapture(ev.pointerId); ev.preventDefault(); });
    cv.addEventListener('pointermove',function(ev){
      if(!drawing) return;
      var p=pos(ev), now=performance.now();
      var d=Math.hypot(p.x-last.x,p.y-last.y), dt=Math.max(1,now-lastT);
      var w=Math.max(3, Math.min(22, 26 - (d/dt)*12));
      cx.strokeStyle='rgba(30,26,22,.88)'; cx.lineWidth=w; cx.lineCap='round'; cx.lineJoin='round';
      cx.beginPath(); cx.moveTo(last.x,last.y); cx.lineTo(p.x,p.y); cx.stroke();
      last=p; lastT=now; ev.preventDefault();
    });
    function stop(){ drawing=false; }
    cv.addEventListener('pointerup',stop); cv.addEventListener('pointercancel',stop); cv.addEventListener('pointerleave',stop);
    art.querySelector('.ink-clear').addEventListener('click',function(){ cx.fillStyle='#fdf8ec'; cx.fillRect(0,0,cv.width,cv.height); });
  }
  var pb=art.querySelector('.poem-show');
  if(pb){
    pb.addEventListener('click',function(){
      var lines=$$('.poem-line').map(function(i){return i.value.trim();}).filter(Boolean);
      var out=art.querySelector('.poem-out');
      out.textContent='';
      if(!lines.length){ out.textContent='Write a line or two first.'; }
      lines.forEach(function(l){ var d=document.createElement('span'); d.className='poem-out-line'; d.textContent=l; out.appendChild(d); });
      out.hidden=false;
    });
  }
  var dl=$$('.day-line');
  if(dl.length){
    var DK='z08.moments', vals=[];
    try{ vals=JSON.parse(localStorage.getItem(DK)||'[]'); }catch(err){}
    dl.forEach(function(inp,i){ inp.value=vals[i]||''; });
    var note=art.querySelector('.day-saved');
    if(vals.some(Boolean)) note.textContent='Your moments are saved on this device.';
    dl.forEach(function(inp){ inp.addEventListener('input',function(){
      try{ localStorage.setItem(DK, JSON.stringify(dl.map(function(x){return x.value;}))); note.textContent='Saved on this device.'; }catch(err){}
    }); });
  }
})();