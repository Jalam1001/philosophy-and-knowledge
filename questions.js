/* "Start with a question" (questions.html). Plain JavaScript, no libraries.
   Everything runs in the browser over three data blocks inlined at build time:
   the knowledge graph (data/graph.json), the curated questions (data/questions_curated.json)
   and a section index of the book (data/questions_index.json). No network requests. */
(function () {
  "use strict";
  function readJSON(id) {
    var el = document.getElementById(id);
    return el ? JSON.parse(el.textContent) : null;
  }
  var G = readJSON("qd-graph"), C = readJSON("qd-curated"), S = readJSON("qd-sections");
  if (!G || !C || !S) return;

  var nodes = {}, adj = {};
  G.nodes.forEach(function (n) { nodes[n.id] = n; adj[n.id] = []; });
  G.edges.forEach(function (e) {
    if (adj[e.s] && adj[e.t]) { adj[e.s].push({ o: e.t, e: e }); adj[e.t].push({ o: e.s, e: e }); }
  });
  var KIND = { essay: "Essay or chapter", question: "Question", thinker: "Thinker", concept: "Concept", work: "Work", text: "Text", mechanism: "Scientific mechanism", discipline: "Discipline" };
  var ORDER = ["essay", "question", "concept", "thinker", "work", "text", "mechanism", "discipline"];

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function graphHref(id) { return "knowledge-graph.html#n=" + encodeURIComponent(id); }
  function secHref(s) { return s.p + ".html#" + s.a; }
  function short(s, n) { s = s || ""; return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, "") + "…" : s; }

  /* ---------- text matching ---------- */
  var STOP = {};
  ("a an the and or of to in on at by for from with about into as is are was were be been being am do does did done can could should would will shall may might must " +
   "i me my we our us you your it its this that these those there here what which who whom whose why how when where whether if then than so such not no nor but also very just " +
   "relate relates related relation relationship between does's any some all each every have has had having more most other others one ones thing things something anything " +
   "mean means meaning tell tells say says said get gets make makes").split(" ").forEach(function (w) { STOP[w] = 1; });
  function norm(s) {
    s = String(s || "").toLowerCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    return s.replace(/[\u2018\u2019']/g, "");
  }
  function stem(w) {
    if (w.length > 5 && /ies$/.test(w)) return w.slice(0, -3) + "y";
    if (w.length > 5 && /(ing|ed)$/.test(w)) return w.replace(/(ing|ed)$/, "");
    if (w.length > 4 && /(ches|shes|sses|xes)$/.test(w)) return w.slice(0, -2);
    if (w.length > 3 && /s$/.test(w) && !/ss$/.test(w)) return w.slice(0, -1);
    return w;
  }
  function tokens(s) {
    var m = norm(s).match(/[a-z0-9\u0370-\u03ff\u0600-\u06ff\u0900-\u097f\u4e00-\u9fff]+/g) || [];
    var out = [];
    m.forEach(function (w) { if (!STOP[w] && w.length > 1) out.push(stem(w)); });
    return out;
  }
  /* Query expansions: words a reader may use, mapped to words the notes use. */
  var EXPAND = [
    [/\bwu ?wei\b|non-?action|effortless action|without forcing/, ["wu", "wei", "wuwei"]],
    [/\bdao\b|\btao\b|taoism|daoism|taoist|daoist/, ["tao", "dao", "laozi"]],
    [/\bstrateg|\bwar\b|warfare|military|conflict|battle|fighting|\bfight\b|general/, ["strategy", "war", "sunzi", "art"]],
    [/i ?ching|yijing|book of changes|hexagram|trigram|divination|oracle/, ["ching", "change", "changes"]],
    [/\bwater\b|\briver|\bstream/, ["water", "softness"]],
    [/yield|yielding|\bsoft/, ["yielding", "softness", "soft"]],
    [/empt(y|iness)|hollow|\bvoid\b/, ["emptiness", "empty"]],
    [/lao ?tzu|lao ?zi|lao ?tse/, ["laozi"]],
    [/sun ?tzu|sun ?zi/, ["sunzi"]],
    [/conscious/, ["consciousness"]],
    [/language|linguistic|words?\b/, ["language"]],
    [/self|myself|identity|ego/, ["self", "selfhood"]],
    [/freedom|free will|liberty/, ["freedom"]],
    [/myth|stories|story|tale/, ["myth", "story"]],
    [/dream/, ["dream"]],
    [/math|equation|axiom|proof/, ["mathematics", "equation"]],
    [/pattern/, ["pattern"]],
    [/light|illumination/, ["light"]],
    [/sufi|sufism/, ["sufi", "sufism"]],
    [/translat/, ["translation"]],
    [/memory|remember/, ["memory"]],
    [/quality/, ["quality"]],
    [/god|sacred|religio|revelation|scripture/, ["sacred", "revelation"]]
  ];
  function queryTerms(q) {
    var base = tokens(q), extra = [], nq = norm(q);
    EXPAND.forEach(function (pair) { if (pair[0].test(nq)) pair[1].forEach(function (w) { extra.push(stem(w)); }); });
    var seen = {}, terms = [];
    base.forEach(function (w) { if (!seen[w]) { seen[w] = 1; terms.push({ w: w, wt: 1 }); } });
    extra.forEach(function (w) { if (!seen[w]) { seen[w] = 1; terms.push({ w: w, wt: 0.6 }); } });
    return terms;
  }
  function bag(text) {
    var b = {};
    tokens(text).forEach(function (w) { b[w] = (b[w] || 0) + 1; });
    return b;
  }
  function hits(b, w) {
    if (b[w]) return 1;
    if (w.length >= 4) { for (var k in b) { if (k.length >= 4 && (k.indexOf(w) === 0 || w.indexOf(k) === 0)) return 0.6; } }
    return 0;
  }

  /* Sections that belong to each node (its own link, further passages, edge references). */
  var secByHref = {};
  S.forEach(function (s, i) { s.i = i; secByHref[secHref(s)] = s; if (!secByHref[s.p + ".html"] && s.a) { /* first section is not the page */ } });
  function nodeSections(n) {
    var hrefs = [n.h].concat(n.also || []);
    adj[n.id].forEach(function (x) { (x.e.refs || []).forEach(function (r) { hrefs.push(r[1]); }); });
    var out = [], seen = {};
    hrefs.forEach(function (h) { var s = secByHref[h]; if (s && !seen[s.i]) { seen[s.i] = 1; out.push(s); } });
    return out;
  }

  var docs = G.nodes.map(function (n) {
    var nb = adj[n.id].map(function (x) { return nodes[x.o].l + " " + (x.e.l || ""); }).join(" ");
    var secs = nodeSections(n);
    return {
      n: n,
      label: bag(n.l), alias: bag((n.a || []).join(" ")), desc: bag(n.d || ""),
      near: bag(nb), heads: bag(secs.map(function (s) { return s.h; }).join(" ")),
      text: bag(secs.map(function (s) { return s.x; }).join(" ")),
      secs: secs
    };
  });
  var sdocs = S.map(function (s) { return { s: s, head: bag(s.h), text: bag(s.x), page: bag(s.pt) }; });
  var df = {};
  docs.forEach(function (d) {
    var all = {};
    [d.label, d.alias, d.desc, d.near, d.heads].forEach(function (b) { for (var k in b) all[k] = 1; });
    for (var k in all) df[k] = (df[k] || 0) + 1;
  });
  var NDOC = docs.length;
  function idf(w) { return Math.log(1 + NDOC / (1 + (df[w] || 0))); }

  function scoreDoc(d, terms) {
    var score = 0, matched = 0;
    terms.forEach(function (t) {
      var f = 6 * hits(d.label, t.w) + 5 * hits(d.alias, t.w) + 2.2 * hits(d.desc, t.w) + 1.6 * hits(d.heads, t.w) + 0.9 * hits(d.near, t.w) + 0.6 * hits(d.text, t.w);
      if (f > 0) { matched += t.wt >= 1 ? 1 : 0.5; score += f * t.wt * idf(t.w); }
    });
    return { score: score, matched: matched };
  }
  function scoreSection(d, terms) {
    var score = 0, matched = 0;
    terms.forEach(function (t) {
      var f = 5 * hits(d.head, t.w) + 1.2 * hits(d.text, t.w) + 0.8 * hits(d.page, t.w);
      if (f > 0) { matched += t.wt >= 1 ? 1 : 0.5; score += f * t.wt * idf(t.w); }
    });
    return { score: score, matched: matched };
  }

  /* ---------- curated questions ---------- */
  var curated = [];
  C.themes.forEach(function (th) {
    th.questions.forEach(function (q) {
      var item = { id: q.id, theme: th.title, editorial: !q.node };
      if (q.node) {
        var n = nodes[q.node];
        item.qnode = q.node; item.q = n.l; item.d = n.d; item.href = n.h; item.sub = n.sub;
        item.seeds = [q.node].concat(adj[q.node].map(function (x) { return x.o; }));
        item.sections = [];
      } else {
        item.q = q.q; item.d = q.d; item.seeds = q.seeds.slice(); item.sections = q.sections || [];
      }
      item.bag = bag(item.q + " " + item.d);
      curated.push(item);
    });
  });
  var curatedById = {};
  curated.forEach(function (c) { curatedById[c.id] = c; });

  /* ---------- rendering ---------- */
  var results = document.getElementById("qd-results");

  function nodeItem(id, note) {
    var n = nodes[id];
    if (!n) return "";
    var h = '<li class="qd-node qd-t-' + esc(n.t) + '"><span class="qd-chip qd-chip-' + esc(n.t) + '">' + esc(KIND[n.t] || n.t) + "</span> ";
    h += '<a class="qd-node-link" href="' + esc(n.h) + '">' + esc(n.l) + "</a>";
    h += ' <a class="qd-graph-link" href="' + esc(graphHref(id)) + '" aria-label="Show ' + esc(n.l) + ' in the knowledge graph">graph</a>';
    if (n.d) h += '<span class="qd-desc">' + esc(short(n.d, 170)) + "</span>";
    if (note) h += '<span class="qd-desc qd-why">' + esc(note) + "</span>";
    var also = (n.also || []).filter(function (a) { return a !== n.h; }).slice(0, 3);
    if (also.length) h += '<span class="qd-desc">Also: ' + also.map(function (a, i) { return '<a href="' + esc(a) + '">passage ' + (i + 1) + "</a>"; }).join(", ") + "</span>";
    return h + "</li>";
  }

  function connectionsAmong(ids) {
    var set = {}; ids.forEach(function (i) { set[i] = 1; });
    var out = [];
    G.edges.forEach(function (e) { if (set[e.s] && set[e.t]) out.push(e); });
    return out;
  }

  function miniMap(ids, edges) {
    ids = ids.slice(0, 10);
    if (ids.length < 2) return "";
    var W = 360, H = 300, cx = W / 2, cy = H / 2 + 4, R = 104;
    var pos = {};
    ids.forEach(function (id, i) {
      var a = -Math.PI / 2 + (2 * Math.PI * i) / ids.length;
      pos[id] = { x: cx + R * Math.cos(a), y: cy + R * Math.sin(a) * 0.86, a: a };
    });
    var set = {}; ids.forEach(function (i) { set[i] = 1; });
    var svg = '<svg class="qd-mini" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Mini-map of ' + ids.length + ' connected nodes. The same nodes are listed below.">';
    edges.forEach(function (e) {
      if (!set[e.s] || !set[e.t]) return;
      var p = pos[e.s], q = pos[e.t];
      var cmp = e.k === "compared" || e.k === "parallel";
      svg += '<line class="qd-me' + (cmp ? " qd-me-cmp" : "") + '" x1="' + p.x.toFixed(1) + '" y1="' + p.y.toFixed(1) + '" x2="' + q.x.toFixed(1) + '" y2="' + q.y.toFixed(1) + '"><title>' + esc(nodes[e.s].l + " – " + (e.l || e.k) + " – " + nodes[e.t].l) + "</title></line>";
    });
    ids.forEach(function (id) {
      var n = nodes[id], p = pos[id];
      var shape;
      if (n.t === "thinker") shape = '<circle r="8"/>';
      else if (n.t === "question") shape = '<path d="M0,-9 L9,0 L0,9 L-9,0 Z"/>';
      else if (n.t === "concept" || n.t === "mechanism" || n.t === "discipline") shape = '<path d="M-5,-8 L5,-8 L10,0 L5,8 L-5,8 L-10,0 Z"/>';
      else shape = '<rect x="-9" y="-7" width="18" height="14" rx="3"/>';
      var lab = n.short || n.l;
      lab = lab.replace(/^(Essay \d+|Chapter|Thinker page|Thinker essay|Map|Essay on \w+): /, "");
      lab = short(lab, 22);
      var right = Math.cos(p.a) >= -0.01;
      var lx = p.x + (right ? 13 : -13), ly = p.y + (Math.abs(Math.cos(p.a)) < 0.3 ? (Math.sin(p.a) < 0 ? -13 : 19) : 4);
      svg += '<g class="qd-mn qd-mn-' + esc(n.t) + '"><g transform="translate(' + p.x.toFixed(1) + "," + p.y.toFixed(1) + ')">' + shape + "</g>" +
        '<text x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="' + (Math.abs(Math.cos(p.a)) < 0.3 ? "middle" : right ? "start" : "end") + '">' + esc(lab) + "</text></g>";
    });
    return svg + "</svg>";
  }

  function pathHTML(opts) {
    /* opts: title, lead, seeds, sections [[label, href]], qnode */
    var seeds = opts.seeds.filter(function (id) { return nodes[id]; });
    var ids = seeds.slice();
    /* add a few well-connected neighbours of the seeds if the set is small */
    if (ids.length < 6) {
      var cand = {};
      seeds.forEach(function (id) { adj[id].forEach(function (x) { if (ids.indexOf(x.o) < 0) cand[x.o] = (cand[x.o] || 0) + 1; }); });
      Object.keys(cand).sort(function (a, b) { return cand[b] - cand[a] || nodes[b].deg - nodes[a].deg; }).slice(0, 6 - ids.length).forEach(function (id) { ids.push(id); });
    }
    ids = ids.slice(0, 12);
    var edges = connectionsAmong(ids);
    var h = '<div class="qd-path">';
    h += '<p class="qd-kicker">' + esc(opts.kicker || "A reading path") + "</p>";
    h += '<h3 class="qd-path-title" tabindex="-1">' + esc(opts.title) + "</h3>";
    if (opts.lead) h += "<p>" + esc(opts.lead) + "</p>";
    if (opts.qnode) h += '<p class="small">This is a question node in the knowledge graph: <a href="' + esc(graphHref(opts.qnode)) + '">see it in the graph</a>' + (opts.href ? ', or <a href="' + esc(opts.href) + '">go straight to where it is raised</a>' : "") + ".</p>";
    var mm = miniMap(ids, edges);
    if (mm) h += '<figure class="qd-mini-fig">' + mm + '<figcaption class="small">How these nodes connect in the knowledge graph. Dashed lines are comparisons or parallels, not influences. Each node is linked in the lists below.</figcaption></figure>';
    /* sections to read */
    var secs = (opts.sections || []).slice(), seen = {};
    secs.forEach(function (s) { seen[s[1]] = 1; });
    ids.forEach(function (id) {
      var n = nodes[id];
      if (n.t === "question") return;
      var href = n.h;
      if (!seen[href] && secs.length < 9) { seen[href] = 1; secs.push([n.l + (n.page || /\.html#/.test(href) || !/^thinkers/.test(href) ? "" : " (Thinker index)"), href]); }
    });
    if (secs.length) {
      h += '<h4>Where to read</h4><ol class="qd-secs">';
      secs.forEach(function (s) { h += '<li><a href="' + esc(s[1]) + '">' + esc(s[0]) + "</a></li>"; });
      h += "</ol>";
    }
    /* nodes by kind */
    ORDER.forEach(function (k) {
      var group = ids.filter(function (id) { return nodes[id].t === k && id !== opts.qnode; });
      if (!group.length) return;
      var title = { essay: "Essays and chapters", question: "Related questions", concept: "Concepts", thinker: "Thinkers", work: "Works", text: "Texts", mechanism: "Scientific mechanisms", discipline: "Disciplines" }[k];
      h += "<h4>" + title + '</h4><ul class="qd-nodes">';
      group.forEach(function (id) { h += nodeItem(id); });
      h += "</ul>";
    });
    if (edges.length) {
      h += '<h4>How they connect</h4><ul class="qd-conns">';
      edges.slice(0, 12).forEach(function (e) {
        var ref = (e.refs || [])[0];
        h += "<li><a href=\"" + esc(graphHref(e.s)) + "\">" + esc(nodes[e.s].l) + "</a> <span class=\"qd-rel\">" + esc(e.l || e.k) + "</span> <a href=\"" + esc(graphHref(e.t)) + "\">" + esc(nodes[e.t].l) + "</a>";
        if (e.w) h += '<span class="qd-desc">' + esc(short(e.w, 200)) + "</span>";
        if (ref && !/^https?:/.test(ref[1])) h += '<span class="qd-desc">Source: <a href="' + esc(ref[1]) + '">' + esc(short(ref[0], 90)) + "</a></span>";
        h += "</li>";
      });
      h += "</ul>";
    }
    h += "</div>";
    return h;
  }

  function openCurated(id, push) {
    var c = curatedById[id];
    if (!c) return;
    document.querySelectorAll(".qd-qbtn").forEach(function (b) {
      var on = b.getAttribute("data-q") === id;
      if (on) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
      b.parentNode.classList.toggle("qd-open", on);
    });
    results.innerHTML = pathHTML({ kicker: c.editorial ? "A reading path · editorial question" : "A reading path · " + (c.sub || "question") + " from the book", title: c.q, lead: c.d, seeds: c.seeds, sections: c.sections, qnode: c.qnode, href: c.href });
    if (push && history.replaceState) history.replaceState(null, "", "#q=" + encodeURIComponent(id));
    var t = results.querySelector(".qd-path-title");
    if (t) { t.focus({ preventScroll: true }); results.scrollIntoView({ behavior: "smooth", block: "start" }); }
  }

  function ask(q, push) {
    var terms = queryTerms(q);
    if (!terms.length) {
      results.innerHTML = '<div class="qd-path"><h3 class="qd-path-title" tabindex="-1">Please type a question with a few content words.</h3><p>For example: “how does water relate to strategy and wu wei?”</p></div>';
      return;
    }
    var nbase = terms.filter(function (t) { return t.wt >= 1; }).length || 1;
    var ranked = docs.map(function (d) { var r = scoreDoc(d, terms); return { d: d, score: r.score, matched: r.matched }; })
      .filter(function (r) { return r.score > 0; });
    /* reward covering more of the question */
    ranked.forEach(function (r) { r.score *= 0.5 + 0.5 * Math.min(1, r.matched / nbase); });
    ranked.sort(function (a, b) { return b.score - a.score; });
    var top = ranked.length ? ranked[0].score : 0;
    ranked = ranked.filter(function (r) { return r.score >= top * 0.22; }).slice(0, 12);

    var sr = sdocs.map(function (d) { var r = scoreSection(d, terms); return { s: d.s, score: r.score * (0.5 + 0.5 * Math.min(1, r.matched / nbase)), matched: r.matched }; })
      .filter(function (r) { return r.score > 0; }).sort(function (a, b) { return b.score - a.score; });
    var stop = sr.length ? sr[0].score : 0;
    sr = sr.filter(function (r) { return r.score >= stop * 0.3; }).slice(0, 8);

    var cq = curated.map(function (c) {
      var m = 0; terms.forEach(function (t) { m += hits(c.bag, t.w) * t.wt; });
      return { c: c, m: m };
    }).filter(function (x) { return x.m >= 1; }).sort(function (a, b) { return b.m - a.m; }).slice(0, 4);

    var h = '<div class="qd-path qd-answer">';
    h += '<p class="qd-kicker">Here\'s where to start</p>';
    h += '<h3 class="qd-path-title" tabindex="-1">“' + esc(q) + "”</h3>";
    if (!ranked.length && !sr.length) {
      h += "<p>No close match in the notes. Try fewer or different words, or pick one of the curated questions below.</p></div>";
      results.innerHTML = h;
      return;
    }
    h += '<p class="small">Matched on the words: ' + terms.filter(function (t) { return t.wt >= 1; }).map(function (t) { return "<span class=\"qd-term\">" + esc(t.w) + "</span>"; }).join(" ") +
      (terms.some(function (t) { return t.wt < 1; }) ? ' <span class="qd-desc">also looked for related words: ' + terms.filter(function (t) { return t.wt < 1; }).map(function (t) { return esc(t.w); }).join(", ") + "</span>" : "") + "</p>";

    var ids = ranked.map(function (r) { return r.d.n.id; });
    var mapIds = ids.filter(function (id) { return nodes[id].t !== "question"; }).slice(0, 9);
    var edges = connectionsAmong(mapIds);
    var mm = miniMap(mapIds, edges);
    if (mm) h += '<figure class="qd-mini-fig">' + mm + '<figcaption class="small">The best-matching nodes and the connections the book draws between them. Dashed lines are comparisons or parallels. Each node is linked in the lists below.</figcaption></figure>';

    if (sr.length) {
      h += '<h4>Sections to read</h4><ol class="qd-secs qd-ranked">';
      sr.forEach(function (r) {
        h += '<li><a href="' + esc(secHref(r.s)) + '">' + esc(r.s.h) + '</a> <span class="qd-where">' + esc(r.s.pt) + "</span>";
        if (r.s.x) h += '<span class="qd-desc">' + esc(short(r.s.x.replace(/^(English \([^)]*\)|Chinese \(received text\))\s*/, ""), 190)) + "</span>";
        h += "</li>";
      });
      h += "</ol>";
    }
    ORDER.forEach(function (k) {
      var group = ranked.filter(function (r) { return r.d.n.t === k; });
      if (!group.length) return;
      var title = { essay: "Essays and chapters", question: "Questions in the graph", concept: "Concepts", thinker: "Thinkers", work: "Works", text: "Texts", mechanism: "Scientific mechanisms", discipline: "Disciplines" }[k];
      h += "<h4>" + title + '</h4><ul class="qd-nodes">';
      group.forEach(function (r) { h += nodeItem(r.d.n.id); });
      h += "</ul>";
    });
    var allEdges = connectionsAmong(ids);
    if (allEdges.length) {
      h += '<h4>Connections between these results</h4><ul class="qd-conns">';
      allEdges.slice(0, 10).forEach(function (e) {
        h += "<li><a href=\"" + esc(graphHref(e.s)) + "\">" + esc(nodes[e.s].l) + "</a> <span class=\"qd-rel\">" + esc(e.l || e.k) + "</span> <a href=\"" + esc(graphHref(e.t)) + "\">" + esc(nodes[e.t].l) + "</a>";
        if (e.w) h += '<span class="qd-desc">' + esc(short(e.w, 180)) + "</span>";
        h += "</li>";
      });
      h += "</ul>";
    }
    if (cq.length) {
      h += '<h4>Curated questions close to yours</h4><ul class="qd-near">';
      cq.forEach(function (x) { h += '<li><button type="button" class="qd-qlink" data-q="' + esc(x.c.id) + '">' + esc(x.c.q) + "</button></li>"; });
      h += "</ul>";
    }
    h += '<p class="small qd-local">These results were assembled in your browser from the site\'s notes and knowledge graph. Nothing was sent anywhere.</p>';
    h += "</div>";
    results.innerHTML = h;
    if (push && history.replaceState) history.replaceState(null, "", "#ask=" + encodeURIComponent(q));
    var t = results.querySelector(".qd-path-title");
    if (t) { t.focus({ preventScroll: true }); results.scrollIntoView({ behavior: "smooth", block: "start" }); }
  }

  document.addEventListener("click", function (ev) {
    var b = ev.target.closest(".qd-qbtn, .qd-qlink");
    if (!b) return;
    if (b.classList.contains("qd-qbtn")) ev.preventDefault();
    openCurated(b.getAttribute("data-q"), true);
  });
  var form = document.getElementById("qd-form");
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var q = document.getElementById("qd-ask").value.trim();
    if (q) ask(q, true);
  });

  function fromHash() {
    var m = /^#q=(.+)$/.exec(location.hash);
    if (m) { openCurated(decodeURIComponent(m[1]), false); return; }
    m = /^#ask=(.+)$/.exec(location.hash);
    if (m) { var q = decodeURIComponent(m[1]); document.getElementById("qd-ask").value = q; ask(q, false); }
  }
  window.addEventListener("hashchange", fromHash);
  fromHash();
  document.documentElement.classList.add("qd-js");
})();
