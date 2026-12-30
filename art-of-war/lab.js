(function(){
  var lab=document.querySelector('.lab');
  if(!lab) return;
  var kind=lab.dataset.lab;
  var $=function(s,r){return (r||lab).querySelector(s);};
  var $$=function(s,r){return Array.prototype.slice.call((r||lab).querySelectorAll(s));};
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

  if(kind==='planning'){
    var FACTORS=[
      ['Shared purpose','道 · the Moral Law: people in accord with their leadership'],
      ['Leadership','將 · the Commander: which side has the more able leadership'],
      ['Timing and situation','天 and 地 · Heaven and Earth: timing, conditions, position'],
      ['Organization and discipline','法 · Method and discipline'],
      ['Strength and resources','Which side is stronger'],
      ['Training and preparation','How well the people involved are prepared'],
      ['Fairness and consistency','Constancy in reward and punishment']
    ];
    var FIVE=[
      ['Purpose and shared aim','道 · the Moral Law: the people in accord with their leadership'],
      ['Timing and conditions','天 · Heaven: times and seasons'],
      ['Situation and environment','地 · Earth: distances, position, open or difficult ground'],
      ['Leadership','將 · the Commander: wisdom, sincerity, benevolence, courage, strictness'],
      ['Organization and method','法 · Method and discipline: roles, order, supplies']
    ];
    var FIVE_SCEN={business:[4,3,3,4,3], team:[3,3,3,3,2], move:[4,3,2,3,3], custom:[3,3,3,3,3]};
    var SCEN={
      business:{text:'You plan to open a small bakery. The alternative is to keep your current job and sell online on weekends.', a:[4,3,3,4,3,2,3,4], b:[3,3,4,3,3,3,3,3]},
      team:{text:'You plan to reorganize a team into small project groups. The alternative is to keep the current structure and improve communication.', a:[3,3,3,3,2,3,2,3], b:[3,3,3,3,4,3,3,3]},
      move:{text:'You are considering moving to another city for a new job. The alternative is to stay and look for opportunities where you are.', a:[4,3,2,3,3,3,3,3], b:[3,3,4,3,3,3,3,3]},
      custom:{text:'Enter your own ratings for your plan and the main alternative.', a:[3,3,3,3,3,3,3,3], b:[3,3,3,3,3,3,3,3]}
    };
    var fl=$('.ff-list');
    FIVE.forEach(function(f,i){
      var row=document.createElement('div'); row.className='ff-row';
      var s='<select class="ff-score" data-i="'+i+'" aria-label="'+esc(f[0])+'">';
      for(var v=1;v<=5;v++) s+='<option value="'+v+'">'+v+'</option>';
      s+='</select>';
      row.innerHTML='<span class="ff-name">'+esc(f[0])+'<span class="pl-orig">'+esc(f[1])+'</span></span>'+s;
      fl.appendChild(row);
    });
    function five(){
      var sum=0, weak=[];
      $$('.ff-score').forEach(function(sel){ var v=+sel.value; sum+=v; if(v<=2) weak.push(FIVE[+sel.dataset.i][0]); });
      var h='<p><b>Five factors:</b> '+sum+' of 25.</p>';
      h+= weak.length ? '<p>Look more closely at: '+esc(weak.join(', '))+'. A plan is weaker where one of these is neglected.</p>' : '<p>No factor is rated weak. Still check the assumptions behind each rating.</p>';
      $('.ff-out').innerHTML=h;
    }
    var tb=$('.pl-table tbody');
    FACTORS.forEach(function(f,i){
      var tr=document.createElement('tr');
      var opts=function(side){ var s='<select class="pl-score" data-i="'+i+'" data-side="'+side+'" aria-label="'+esc(f[0])+', '+(side==='a'?'your plan':'alternative')+'">'; for(var v=1;v<=5;v++) s+='<option value="'+v+'">'+v+'</option>'; return s+'</select>'; };
      tr.innerHTML='<th scope="row">'+esc(f[0])+'<span class="pl-orig">'+esc(f[1])+'</span></th><td>'+opts('a')+'</td><td>'+opts('b')+'</td>';
      tb.appendChild(tr);
    });
    function setScenario(){
      var s=SCEN[$('.pl-scenario').value];
      $('.pl-scenario-text').textContent=s.text;
      $$('.pl-score').forEach(function(sel){ sel.value=String(s[sel.dataset.side][+sel.dataset.i]); });
      var fv=FIVE_SCEN[$('.pl-scenario').value];
      $$('.ff-score').forEach(function(sel){ sel.value=String(fv[+sel.dataset.i]); });
      result(); five();
    }
    function result(){
      var a=0,b=0,weak=[];
      $$('.pl-score').forEach(function(sel){ var v=+sel.value; if(sel.dataset.side==='a'){ a+=v; if(v<=2) weak.push(FACTORS[+sel.dataset.i][0]); } else b+=v; });
      var h='<p><b>Your plan:</b> '+a+' of 35. <b>Alternative:</b> '+b+' of 35.</p>';
      h+='<p>'+(a>b?'In this assessment, your plan scores higher than the alternative.':a<b?'In this assessment, the alternative scores higher than your plan.':'In this assessment, the two score equally.')+'</p>';
      if(weak.length) h+='<p>Weak points in your plan to examine: '+esc(weak.join(', '))+'.'+'</p>';
      $('.pl-result').innerHTML=h;
    }
    $('.pl-scenario').addEventListener('change',setScenario);
    $$('.pl-score').forEach(function(s){ s.addEventListener('change',result); });
    $$('.ff-score').forEach(function(s){ s.addEventListener('change',five); });
    setScenario();

    var CRIT=['Benefit or value','Cost','Time needed','Feasibility','Risk (5 = low risk)'];
    var cb=$('.ca-table tbody');
    CRIT.forEach(function(c,i){
      var tr=document.createElement('tr');
      var sel=function(cls,label,max,val){ var s='<select class="'+cls+'" aria-label="'+esc(label)+'">'; for(var v=1;v<=max;v++) s+='<option value="'+v+'"'+(v===val?' selected':'')+'>'+v+'</option>'; return s+'</select>'; };
      var h='<th scope="row">'+esc(c)+'</th><td>'+sel('ca-w','Weight of '+c,3,2)+'</td>';
      for(var o=0;o<3;o++) h+='<td>'+sel('ca-s','Score of option '+(o+1)+' on '+c,5,3)+'</td>';
      tr.innerHTML=h; cb.appendChild(tr);
    });
    function compare(){
      var names=$$('.ca-name').map(function(i){return i.value.trim()||'Option';});
      names.forEach(function(n,o){ $('.ca-h'+o).textContent=n; });
      var totals=[0,0,0], max=0;
      $$('.ca-table tbody tr').forEach(function(tr){
        var w=+tr.querySelector('.ca-w').value;
        Array.prototype.forEach.call(tr.querySelectorAll('.ca-s'), function(s,o){ totals[o]+=w*(+s.value); });
      });
      max=Math.max.apply(null,totals);
      var best=names.filter(function(n,o){return totals[o]===max;});
      var h=totals.map(function(t,o){ return '<div class="bar-row"><span class="bar-label">'+esc(names[o])+'</span><span class="bar"><span class="bar-fill'+(t===max?' best':'')+'" style="width:'+(t/75*100)+'%"></span></span><span class="bar-val">'+t+'</span></div>'; }).join('');
      h+='<p class="lab-note">Highest: '+esc(best.join(' and '))+'. Weighted total, maximum 75.</p>';
      $('.ca-chart').innerHTML=h;
    }
    $$('.ca-name, .ca-w, .ca-s').forEach(function(el){ el.addEventListener('input',compare); el.addEventListener('change',compare); });
    compare();
  }

  if(kind==='resources'){
    function chart(el, series, opts){
      opts=opts||{};
      var W=360,H=200,pl=38,pb=26,pt=10,pr=8;
      var n=series[0].pts.length;
      var maxY=opts.maxY||Math.max.apply(null, series.reduce(function(a,s){return a.concat(s.pts.map(function(p){return p[1];}));},[1]));
      var maxX=Math.max.apply(null, series[0].pts.map(function(p){return p[0];}));
      var X=function(x){return pl+(maxX? x/maxX:0)*(W-pl-pr);};
      var Y=function(y){return H-pb-(y/maxY)*(H-pb-pt);};
      var s='<svg viewBox="0 0 '+W+' '+H+'" class="aw-svg" role="img" aria-label="'+esc(opts.label||'Chart')+'">';
      s+='<line x1="'+pl+'" y1="'+(H-pb)+'" x2="'+(W-pr)+'" y2="'+(H-pb)+'" class="ax"/><line x1="'+pl+'" y1="'+pt+'" x2="'+pl+'" y2="'+(H-pb)+'" class="ax"/>';
      s+='<text x="'+(pl-4)+'" y="'+(pt+8)+'" class="tk" text-anchor="end">'+Math.round(maxY)+'</text><text x="'+(pl-4)+'" y="'+(H-pb)+'" class="tk" text-anchor="end">0</text>';
      s+='<text x="'+(W-pr)+'" y="'+(H-6)+'" class="tk" text-anchor="end">'+esc(opts.xlab||'')+' '+maxX+'</text>';
      if(opts.hline!=null){ s+='<line x1="'+pl+'" y1="'+Y(opts.hline)+'" x2="'+(W-pr)+'" y2="'+Y(opts.hline)+'" class="hl"/>'; }
      series.forEach(function(se){
        s+='<polyline class="ln '+se.cls+'" points="'+se.pts.map(function(p){return X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1);}).join(' ')+'"/>';
      });
      s+='</svg>';
      el.innerHTML=s;
    }
    function cost(){
      var budget=+$('.rs-budget').value, c=+$('.rs-cost').value, m=+$('.rs-months').value, g=+$('.rs-growth').value/100;
      $('.rs-budget-o').textContent=budget; $('.rs-cost-o').textContent=c; $('.rs-months-o').textContent=m; $('.rs-growth-o').textContent=Math.round(g*100);
      var pts=[[0,0]], cum=0, over=null, monthly=c;
      for(var i=1;i<=m;i++){ cum+=monthly; pts.push([i,cum]); if(over===null && cum>budget) over=i; monthly*=1+g; }
      chart($('.rs-chart'), [{pts:pts, cls:'ln-a'}], {label:'Cumulative cost over months, compared with the budget', xlab:'month', hline:budget, maxY:Math.max(budget,cum)*1.05});
      var t='<p><b>Total cost after '+m+' month'+(m===1?'':'s')+':</b> '+Math.round(cum)+'. <b>Budget:</b> '+budget+'.</p>';
      t+= over? '<p>The cumulative cost passes the budget in month '+over+'.</p>' : '<p>The cumulative cost stays within the budget over this period.</p>';
      t+='<p>The dashed line marks the budget.</p>';
      $('.rs-cost-out').innerHTML=t;
    }
    $$('.rs-budget,.rs-cost,.rs-months,.rs-growth').forEach(function(el){ el.addEventListener('input',cost); });
    cost();
    function dr(){
      var x=+$('.dr-x').value, k=+$('.dr-k').value;
      $('.dr-x-o').textContent=x; $('.dr-k-o').textContent=k;
      var f=function(v){ return 100*v/(v+k); };
      var pts=[]; for(var i=0;i<=20;i++) pts.push([i,f(i)]);
      chart($('.dr-chart'), [{pts:pts, cls:'ln-b'}], {label:'Output against resources applied, with diminishing returns', xlab:'resources', maxY:100});
      var gain=f(x)-f(Math.max(0,x-1));
      $('.dr-out').innerHTML='<p><b>Result at '+x+' units:</b> '+f(x).toFixed(1)+' of 100.</p><p>'+(x>0?'The last unit added '+gain.toFixed(1)+'. ':'')+'Each further unit adds less than the one before.</p>';
    }
    $$('.dr-x,.dr-k').forEach(function(el){ el.addEventListener('input',dr); });
    dr();
    function sc(){
      var sunk=+$('.sc-sunk').value, fut=+$('.sc-future').value, ben=+$('.sc-benefit').value, alt=+$('.sc-alt').value;
      $('.sc-sunk-o').textContent=sunk; $('.sc-future-o').textContent=fut; $('.sc-benefit-o').textContent=ben; $('.sc-alt-o').textContent=alt;
      var net=ben-fut, netAlt=alt-fut;
      var h='<p><b>Already spent:</b> '+sunk+' (sunk: it cannot be recovered whichever you choose).</p>';
      h+='<p><b>Continuing:</b> future benefit '+ben+' minus future cost '+fut+' = '+net+'.</p>';
      h+='<p><b>Opportunity cost:</b> the best alternative use would bring '+alt+'. Compared with it, continuing gives '+(net-alt)+'.</p>';
      h+='<p>'+(ben-fut>alt-fut && ben>fut ? 'On these figures, continuing gives more than stopping, judged only on future costs and benefits.' : 'On these figures, continuing does not give more than the alternative, judged only on future costs and benefits.')+'</p>';
      $('.sc-out').innerHTML=h;
    }
    $$('.sc-sunk,.sc-future,.sc-benefit,.sc-alt').forEach(function(el){ el.addEventListener('input',sc); });
    sc();
  }

  if(kind==='negotiation'){
    var partner=$('.pd-partner'), me=$('.pd-me');
    var hist=[], myScore=0, pScore=0, pGrudge=false;
    function partnerMove(){
      var s=partner.value, last=hist.length?hist[hist.length-1].me:null;
      if(s==='always-c') return 'C';
      if(s==='always-d') return 'D';
      if(s==='random') return Math.random()<0.5?'C':'D';
      if(s==='grudger') return pGrudge?'D':'C';
      return last===null?'C':last;
    }
    function myAuto(){
      var s=me.value, last=hist.length?hist[hist.length-1].p:null;
      if(s==='always-c') return 'C';
      if(s==='always-d') return 'D';
      return last===null?'C':last;
    }
    function play(m){
      var p=partnerMove();
      var pay={CC:[3,3],CD:[0,5],DC:[5,0],DD:[1,1]}[m+p];
      myScore+=pay[0]; pScore+=pay[1];
      if(m==='D') pGrudge=true;
      hist.push({me:m,p:p});
      $('.pd-last').textContent='Round '+hist.length+': you '+(m==='C'?'cooperated':'competed')+', partner '+(p==='C'?'cooperated':'competed')+'. You +'+pay[0]+', partner +'+pay[1]+'.';
      $('.pd-score').textContent='Round '+hist.length+'. You '+myScore+', partner '+pScore+'.';
      var li=document.createElement('li'); li.textContent='You '+(m==='C'?'cooperate':'compete')+' · partner '+(p==='C'?'cooperates':'competes');
      $('.pd-history').appendChild(li);
    }
    function syncManual(){ $('.pd-manual').hidden = me.value!=='manual'; $('.pd-auto').hidden = me.value==='manual'; }
    me.addEventListener('change',syncManual); syncManual();
    $('.pd-c').addEventListener('click',function(){ play('C'); });
    $('.pd-d').addEventListener('click',function(){ play('D'); });
    $('.pd-auto').addEventListener('click',function(){ if(me.value==='manual') return; for(var i=0;i<10;i++) play(myAuto()); });
    $('.pd-reset').addEventListener('click',function(){ hist=[]; myScore=0; pScore=0; pGrudge=false; $('.pd-history').innerHTML=''; $('.pd-last').textContent=''; $('.pd-score').textContent='Round 0. You 0, partner 0.'; });
    partner.addEventListener('change',function(){ $('.pd-reset').click(); });

    $('.ip-go').addEventListener('click',function(){
      var ai=$('.ip-ai').value, bi=$('.ip-bi').value;
      var A={client:'a quiet, private place for a video call with a client', team:'a room for eight people'}[ai];
      var Bi={write:'uninterrupted time to finish a report', team:'a room for eight people'}[bi];
      var t='Both positions are “the meeting room”. A’s interest: '+A+'. B’s interest: '+Bi+'. ';
      if(ai==='team' && bi==='team') t+='Here the interests really do conflict: both need a large room. A fair solution might be to share the time or find another room together.';
      else if(ai==='team' || bi==='team') t+='One needs the large room and the other needs quiet. The other could use a quiet office, a library corner or headphones, so both interests can be met.';
      else t+='Neither necessarily needs this particular room: one needs privacy for a call and the other needs quiet to write. Looking at interests opens options that arguing over positions hides.';
      var out=$('.ip-out'); out.textContent=t; out.hidden=false;
    });
    var WS={
      talk:'Understanding the cause may show that the delay came from a problem that can be fixed together. This keeps the relationship intact, closest to achieving the aim without destructive confrontation.',
      terms:'Renegotiating terms, such as delivery dates or penalties, can settle the matter while keeping the relationship. It asks both sides to adjust.',
      pressure:'Threatening to end the contract may bring quick results, but it can damage trust and invite retaliation. It is a costly form of confrontation.',
      legal:'Legal action may be necessary in serious cases, but it is slow and expensive, and usually ends the working relationship. Chapter 2 warns about the cost of prolonged conflict.'
    };
    $$('.ws-btn').forEach(function(b){
      b.addEventListener('click',function(){
        $$('.ws-btn').forEach(function(o){ o.setAttribute('aria-pressed', o===b?'true':'false'); });
        var out=$('.ws-out'); out.textContent=WS[b.dataset.k]; out.hidden=false;
      });
    });
  }
})();