/* Interactive knowledge graph. Plain JS + SVG, no libraries. Data: <script id="graph-data"> (made by tools/build_graph.py). */
(function () {
  "use strict";
  var dataEl = document.getElementById("graph-data");
  var root = document.getElementById("kg");
  if (!dataEl || !root) return;
  var D = JSON.parse(dataEl.textContent);
  var W = D.w, H = D.h, portrait = false;
  var NS = "http://www.w3.org/2000/svg";
  var svg = document.getElementById("kg-svg");
  var stage = document.getElementById("kg-stage");
  var panel = document.getElementById("kg-panel");
  var status = document.getElementById("kg-status");
  var qEl = document.getElementById("kg-q");
  var resEl = document.getElementById("kg-results");
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  root.hidden = false;

  var TYPE = { essay: "Essay", question: "Question", thinker: "Thinker", concept: "Concept", work: "Work",
    text: "Religious text", mechanism: "Scientific mechanism", discipline: "Research discipline" };
  var TYPE_PLURAL = { essay: "Essays", question: "Questions", thinker: "Thinkers", concept: "Concepts", work: "Works",
    text: "Religious texts", mechanism: "Mechanisms", discipline: "Disciplines" };
  var TYPES = ["essay", "question", "thinker", "concept", "work", "text", "mechanism", "discipline"];
  var MINPX = { essay: 11, question: 5, thinker: 4, concept: 5, work: 4.5, text: 6, mechanism: 5, discipline: 5 };
  var PHRASE = {
    appears: ["Appears in", "Thinkers who appear"], subject: ["Has a thinker essay or page", "About"],
    compared: ["Compared with", "Compared with"], crosslink: ["Cross-linked with", "Cross-linked with"],
    treated: ["Treated in", "Concepts treated"], develops: ["Develops", "Developed by"], relates: ["Related", "Related"],
    opens: ["Raised in", "Questions raised"], guides: ["Leads to", "Raised by questions"], names: ["Names", "Named in questions"],
    influenced: ["Influenced (documented)", "Influenced by (documented)"], authored: ["Wrote", "Written by"],
    translated: ["Translated", "Translated by"], commentary: ["Commentary on", "Commentary by"], studied: ["Wrote about", "Written about by"],
    discusses: ["Discusses", "Discussed in"], part: ["Part of", "Includes"], distinguished: ["Distinguished from", "Distinguished from"],
    collaborated: ["Worked with", "Worked with"],
    precursor: ["Preceded (precursor, not a documented influence)", "Preceded by (precursor, not a documented influence)"],
    interpreted: ["Interpreted", "Interpreted by"], parallel: ["Philosophical parallel with", "Philosophical parallel with"],
    foundation: ["Theological foundation for", "Theological foundation"],
    mechanism: ["Scientific mechanism: leads to", "Scientific mechanism: comes from"],
    crossdisc: ["Cross-disciplinary connection to", "Cross-disciplinary connection from"],
    field: ["Studied in (field)", "Studies"], researched: ["Investigated", "Investigated by"],
    theme: ["Takes up the theme of", "A theme for"]
  };
  /* connection families for the connection filter */
  var FAMILY = [
    ["influence", "Influence and interpretation", ["influenced", "precursor", "interpreted", "studied", "collaborated"]],
    ["parallel", "Comparisons and parallels", ["compared", "parallel"]],
    ["theology", "Theological foundation", ["foundation"]],
    ["science", "Scientific mechanism and research", ["mechanism", "field", "researched"]],
    ["cross", "Cross-disciplinary and conceptual", ["crossdisc", "theme", "relates", "distinguished"]],
    ["writings", "Writings and pages", ["authored", "translated", "commentary", "discusses", "part", "subject"]],
    ["book", "Where it sits in the book", ["appears", "treated", "develops", "crosslink", "opens", "guides", "names"]]
  ];
  var FAM_OF = {}; FAMILY.forEach(function (f) { f[2].forEach(function (k) { FAM_OF[k] = f[0]; }); });
  var ORDER = ["subject", "part", "foundation", "influenced", "precursor", "interpreted", "authored", "commentary", "translated", "collaborated",
    "studied", "mechanism", "field", "researched", "crossdisc", "theme", "parallel", "discusses", "distinguished",
    "relates", "compared", "develops", "treated", "appears", "crosslink", "opens", "guides", "names"];

  var nodes = {}, list = D.nodes, edges = D.edges, adj = {};
  list.forEach(function (n) { nodes[n.id] = n; adj[n.id] = []; n.on = true; n.lx = n.x; n.ly = n.y; });
  edges.forEach(function (e, i) {
    e.i = i; adj[e.s].push({ o: e.t, e: e, side: "s" }); adj[e.t].push({ o: e.s, e: e, side: "t" });
  });

  function el(tag, attrs, parent) {
    var x = document.createElementNS(NS, tag);
    for (var k in attrs) x.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(x);
    return x;
  }
  function h(tag, attrs, text, parent) {
    var x = document.createElement(tag);
    if (attrs) for (var k in attrs) x.setAttribute(k, attrs[k]);
    if (text != null) x.textContent = text;
    if (parent) parent.appendChild(x);
    return x;
  }

  /* ---------- build the SVG ---------- */
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  var vp = el("g", { id: "kg-vp" }, svg);
  var gE = el("g", { "class": "kg-edges" }, vp), gN = el("g", { "class": "kg-nodes" }, vp);
  edges.forEach(function (e) {
    var a = nodes[e.s], b = nodes[e.t];
    e.el = el("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, "class": "e e-" + e.k }, gE);
    e.fam = FAM_OF[e.k] || "book";
  });
  function shapeFor(n, g) {
    var r = n.r, t = n.t;
    if (t === "essay") return el("rect", { x: -r, y: -r, width: 2 * r, height: 2 * r, rx: r * 0.35 }, g);
    if (t === "question") return el("path", { d: "M0 " + (-r * 1.25) + " L" + r * 1.25 + " 0 L0 " + r * 1.25 + " L" + (-r * 1.25) + " 0Z" }, g);
    if (t === "concept") {
      var pts = [];
      for (var i = 0; i < 6; i++) pts.push((r * 1.15 * Math.cos(Math.PI / 3 * i)).toFixed(1) + "," + (r * 1.15 * Math.sin(Math.PI / 3 * i)).toFixed(1));
      return el("polygon", { points: pts.join(" ") }, g);
    }
    if (t === "work") return el("path", { d: "M0 " + (-r * 1.2) + " L" + r * 1.1 + " " + r * 0.85 + " L" + (-r * 1.1) + " " + r * 0.85 + "Z" }, g);
    if (t === "text" || t === "discipline") {
      var n2 = t === "text" ? 8 : 5, a0 = t === "text" ? Math.PI / 8 : -Math.PI / 2, rr = r * (t === "text" ? 1.12 : 1.2), p2 = [];
      for (var j = 0; j < n2; j++) p2.push((rr * Math.cos(a0 + 2 * Math.PI / n2 * j)).toFixed(1) + "," + (rr * Math.sin(a0 + 2 * Math.PI / n2 * j)).toFixed(1));
      return el("polygon", { points: p2.join(" ") }, g);
    }
    if (t === "mechanism") return el("rect", { x: -r * 1.35, y: -r * 0.8, width: r * 2.7, height: r * 1.6, rx: r * 0.8 }, g);
    return el("circle", { r: r }, g);
  }
  list.forEach(function (n) {
    var cls = "n n-" + n.t + (n.t === "essay" ? " k-" + n.key : "") + (n.guide ? " guide" : "") + (n.hub ? " hub" : "");
    var g = el("g", { "class": cls, "data-id": n.id, role: "button", "aria-label": n.l + ", " + (n.sub || TYPE[n.t]).toLowerCase() + ", " + n.deg + " connections" }, gN);
    if (n.t === "essay") g.setAttribute("tabindex", "0");
    n.g = g;
    el("circle", { "class": "halo", r: n.r * 1.9 + 3 }, g);
    if (n.hub) el("circle", { "class": "hub-ring", r: n.r * 1.55 }, g);
    shapeFor(n, g);
    n.lab = el("text", { "class": "lab", "aria-hidden": "true", y: n.r + 13, "text-anchor": "middle" }, g);
    n.lab.textContent = n.t === "essay" ? (n.profile ? (n.sl || n.short.split(" ").slice(-1)[0] + " essay") : n.num + " " + n.short.split(",")[0].split(" and ")[0]) : n.l;
    if (n.t === "essay") g.setAttribute("aria-label", n.lab.textContent + ", " + n.l + ", " + n.deg + " connections");
  });

  /* ---------- view (pan / zoom) ---------- */
  var view = { k: 1, tx: 0, ty: 0 };
  var geo = { pu0: 1, offX: 0, offY: 0, w: 0, h: 0 };
  function setLayout(p) {
    portrait = p; W = p ? D.pw : D.w; H = p ? D.ph : D.h;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    list.forEach(function (n) { n.x = p ? n.px : n.lx; n.y = p ? n.py : n.ly; });
    edges.forEach(function (e) {
      var a = nodes[e.s], b = nodes[e.t];
      e.el.setAttribute("x1", a.x); e.el.setAttribute("y1", a.y); e.el.setAttribute("x2", b.x); e.el.setAttribute("y2", b.y);
    });
  }
  function measure() {
    var r = svg.getBoundingClientRect();
    var wantPortrait = r.width > 0 && r.height / r.width > 1.05;
    if (wantPortrait !== portrait) { setLayout(wantPortrait); view.k = 1; view.tx = 0; view.ty = 0; }
    geo.w = r.width; geo.h = r.height;
    geo.pu0 = Math.min(r.width / W, r.height / H);
    geo.offX = (r.width - W * geo.pu0) / 2; geo.offY = (r.height - H * geo.pu0) / 2;
  }
  function toView(cx, cy) { // client px -> viewBox units
    var r = svg.getBoundingClientRect();
    return [(cx - r.left - geo.offX) / geo.pu0, (cy - r.top - geo.offY) / geo.pu0];
  }
  var labelTick = 0;
  function applyView() {
    vp.setAttribute("transform", "translate(" + view.tx.toFixed(2) + "," + view.ty.toFixed(2) + ") scale(" + view.k.toFixed(4) + ")");
    var pu = geo.pu0 * view.k;
    list.forEach(function (n) {
      var s = Math.max(1, MINPX[n.t] / (n.r * pu));
      n.g.setAttribute("transform", "translate(" + n.x + "," + n.y + ") scale(" + s.toFixed(3) + ")");
      n.s = s;
      var fs = (n.t === "essay" ? 12.5 : 11) / (pu * s);
      n.lab.setAttribute("font-size", fs.toFixed(2));
      n.lab.setAttribute("y", (n.r * 1.25 + 12 / (pu * s)).toFixed(1));
    });
    updateLabels();
  }
  function updateLabels() {
    var pu = geo.pu0 * view.k;
    list.forEach(function (n) {
      var show = n.t === "essay" || n.hub || n === selected || neigh[n.id] || hits[n.id] ||
        (!selected && (n.deg * pu * (n.t === "thinker" || n.t === "work" ? 1 : 0.85) >= 8));
      n.g.classList.toggle("lab-on", !!show);
    });
  }
  function clampK(k) { return Math.max(0.85, Math.min(9, k)); }
  function zoomAt(f, vx, vy) {
    var k2 = clampK(view.k * f), r = k2 / view.k;
    view.tx = vx - (vx - view.tx) * r; view.ty = vy - (vy - view.ty) * r; view.k = k2;
    applyView();
  }
  function centerOnPoint(wx, wy, k, targetFracY) {
    var tvx = W / 2, tvy = H * (targetFracY == null ? 0.5 : targetFracY);
    // target position in viewBox units of the visible area (centre of the visible part of the stage)
    view.k = k;
    view.tx = tvx - wx * k; view.ty = tvy - wy * k;
  }
  var anim = 0;
  function animateTo(k, tx, ty) {
    cancelAnimationFrame(anim);
    if (reduce) { view.k = k; view.tx = tx; view.ty = ty; applyView(); return; }
    var k0 = view.k, x0 = view.tx, y0 = view.ty, t0 = performance.now(), dur = 320;
    (function step(now) {
      var p = Math.min(1, (now - t0) / dur); p = 1 - Math.pow(1 - p, 3);
      view.k = k0 + (k - k0) * p; view.tx = x0 + (tx - x0) * p; view.ty = y0 + (ty - y0) * p;
      applyView();
      if (p < 1) anim = requestAnimationFrame(step);
    })(t0);
  }
  function panelCoversBottom() { return window.matchMedia("(max-width: 1099px)").matches; }
  function visibleFrac() { // vertical centre of the part of the stage not covered by the bottom sheet
    if (panelCoversBottom() && selected) return Math.max(0.2, 0.5 * (1 - panel.offsetHeight / geo.h));
    return 0.5;
  }
  function focusNode(n, minK) {
    var k = Math.max(view.k, minK || 1);
    // work out the translation that puts the node at the centre of the visible area (in viewBox units)
    var fy = visibleFrac();
    var vy = (geo.h * fy - geo.offY) / geo.pu0, vx = (geo.w / 2 - geo.offX) / geo.pu0;
    animateTo(k, vx - n.x * k, vy - n.y * k);
  }
  function resetView() {
    measure();
    animateTo(1, 0, 0);
  }

  /* ---------- selection ---------- */
  var selected = null, neigh = {}, nEdges = {}, hits = {};
  function edgeShown(e) { return famOn[e.fam] !== false && nodes[e.s].on && nodes[e.t].on; }
  var focusOn = false;
  function setFocus(on) {
    focusOn = !!on && !!selected;
    root.classList.toggle("focus", focusOn);
    var fb = panel.querySelector(".kg-focus");
    if (fb) { fb.setAttribute("aria-pressed", focusOn ? "true" : "false"); fb.textContent = focusOn ? "Show the whole map" : "Focus on this neighbourhood"; }
    if (focusOn) fitNeighbourhood(); 
    status.textContent = focusOn ? "Showing only " + selected.l + " and its connections." : "Showing the whole map.";
  }
  function fitNeighbourhood() {
    var ids = [selected.id].concat(Object.keys(neigh)), x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    ids.forEach(function (i) { var q = nodes[i]; x0 = Math.min(x0, q.x); y0 = Math.min(y0, q.y); x1 = Math.max(x1, q.x); y1 = Math.max(y1, q.y); });
    var pad = 40, bw = Math.max(80, x1 - x0 + 2 * pad), bh = Math.max(80, y1 - y0 + 2 * pad);
    var fy = visibleFrac(), visH = (panelCoversBottom() ? geo.h * 2 * fy : geo.h) / geo.pu0, visW = geo.w / geo.pu0;
    var k = clampK(Math.min(visW / bw, visH / bh));
    var vy = (geo.h * fy - geo.offY) / geo.pu0, vx = (geo.w / 2 - geo.offX) / geo.pu0;
    animateTo(k, vx - (x0 + x1) / 2 * k, vy - (y0 + y1) / 2 * k);
  }
  function clearSel() {
    selected = null; neigh = {}; nEdges = {};
    focusOn = false; root.classList.remove("focus");
    root.classList.remove("has-sel"); panel.classList.remove("open");
    list.forEach(function (n) { n.g.classList.remove("sel", "nb"); });
    edges.forEach(function (e) { e.el.classList.remove("on"); });
    panelEmpty(); updateLabels();
    if (history.replaceState && /^#n=/.test(location.hash)) history.replaceState(null, "", location.pathname + location.search);
  }
  function select(id, opts) {
    opts = opts || {};
    var n = nodes[id]; if (!n) return;
    if (!n.on) { setType(n.t, true); }
    clearSelQuiet();
    selected = n; root.classList.add("has-sel");
    n.g.classList.add("sel");
    adj[id].forEach(function (a) {
      if (!edgeShown(a.e)) return;
      neigh[a.o] = true; nEdges[a.e.i] = true;
      nodes[a.o].g.classList.add("nb"); a.e.el.classList.add("on");
    });
    gN.appendChild(n.g); // bring to front
    adj[id].forEach(function (a) { gN.appendChild(nodes[a.o].g); }); gN.appendChild(n.g);
    renderPanel(n);
    panel.classList.add("open");
    updateLabels();
    status.textContent = "Selected " + n.l + ", " + (n.sub || TYPE[n.t]).toLowerCase() + ", with " + n.deg + " connections.";
    if (history.replaceState) history.replaceState(null, "", "#n=" + encodeURIComponent(id));
    if (focusOn) { root.classList.add("focus"); fitNeighbourhood(); }
    else if (opts.center !== false) focusNode(n, opts.k || 1);
  }
  function clearSelQuiet() {
    list.forEach(function (n) { n.g.classList.remove("sel", "nb"); });
    edges.forEach(function (e) { e.el.classList.remove("on"); });
    neigh = {}; nEdges = {};
  }

  /* ---------- panel ---------- */
  function panelEmpty() {
    panel.innerHTML = "";
    var d = h("div", { "class": "kg-panel-empty" }, null, panel);
    h("p", null, "Select a node to see what it is, where it appears in the book, and what it connects to.", d);
    h("p", { "class": "small" }, "The links in this panel go straight to the passage in the book.", d);
  }
  function passageName(href) {
    var pg = href.split("#")[0], ess = null;
    list.forEach(function (x) { if (x.t === "essay" && x.h === pg) ess = x; });
    return ess ? ess.l : href;
  }
  function link(text, href, cls) { var a = h("a", { href: href }, text); if (cls) a.className = cls; return a; }
  function renderPanel(n) {
    panel.innerHTML = "";
    var head = h("div", { "class": "kg-ph" }, null, panel);
    var badge = h("span", { "class": "kg-badge b-" + n.t }, (n.sub || TYPE[n.t]), head);
    var close = h("button", { type: "button", "class": "kg-close", "aria-label": "Close details" }, "×", head);
    close.addEventListener("click", function () { clearSel(); });
    h("h2", { "class": "kg-pt" }, n.l, panel);
    if (n.d) h("p", { "class": "kg-pd" }, n.d, panel);
    if (n.cau) { var cz = h("p", { "class": "kg-cau" }, null, panel); h("strong", null, "Caution: ", cz); cz.appendChild(document.createTextNode(n.cau)); }
    var po = h("p", { "class": "kg-po" }, null, panel);
    po.appendChild(link(n.t === "essay" ? "Read this page →" : "Read in the book →", n.h, "kg-open"));
    var fbtn2 = h("button", { type: "button", "class": "kg-focus", "aria-pressed": focusOn ? "true" : "false" }, focusOn ? "Show the whole map" : "Focus on this neighbourhood", po);
    fbtn2.addEventListener("click", function () { setFocus(!focusOn); });
    if (n.nox) {
      var nx = h("div", { "class": "kg-read kg-ext kg-noext" }, null, panel);
      h("p", { "class": "kg-read-h" }, "In the companion book, The Energy of Life", nx);
      h("p", { "class": "kg-ext-note" }, n.nox, nx);
    }
    if (n.ext && n.ext.length) {
      var ex = h("div", { "class": "kg-read kg-ext" }, null, panel);
      h("p", { "class": "kg-read-h" }, "In the companion book, The Energy of Life", ex);
      var ulx = h("ul", null, null, ex);
      n.ext.forEach(function (x) { var a2 = link(x[0], x[1], "ext"); h("li", null, null, ulx).appendChild(a2); });
      h("p", { "class": "kg-ext-note" }, "These links leave this book and open the companion book.", ex);
    }
    // essays and pages about this node (a thinker's own page and essays, or the thinker page an essay belongs to)
    var reads = adj[n.id].filter(function (a) { return (a.e.k === "subject" || a.e.k === "part") && nodes[a.o].t === "essay"; });
    if (n.also) n.also.forEach(function (hh) { reads.push({ href: hh }); });
    if (reads.length) {
      var rd = h("div", { "class": "kg-read" }, null, panel);
      h("p", { "class": "kg-read-h" }, n.t === "essay" ? "Also read" : "Read more", rd);
      var ul0 = h("ul", null, null, rd), seen = {};
      reads.forEach(function (a) {
        var href = a.href || nodes[a.o].h, txt = a.href ? passageName(a.href) : nodes[a.o].l;
        if (seen[href] || href === n.h) return; seen[href] = 1;
        h("li", null, null, ul0).appendChild(link(txt + " →", href));
      });
      if (!ul0.children.length) rd.remove();
    }
    var groups = {}, order = [];
    var sorted = adj[n.id].slice().sort(function (x, y) { return ORDER.indexOf(x.e.k) - ORDER.indexOf(y.e.k); });
    sorted.forEach(function (a) {
      var k = a.e.k, key = (k === "relates" && !a.e.cur) ? "Related concepts" : PHRASE[k][a.side === "s" ? 0 : 1];
      if (k === "relates" && a.e.cur) key = "Related concepts";
      if (!groups[key]) { groups[key] = []; order.push(key); }
      groups[key].push(a);
    });
    var cnt = h("p", { "class": "kg-pc" }, n.deg + " connection" + (n.deg === 1 ? "" : "s"), panel);
    order.forEach(function (key) {
      var sec = h("section", { "class": "kg-g" }, null, panel);
      h("h3", null, key, sec);
      var ul = h("ul", null, null, sec);
      groups[key].sort(function (x, y) { return nodes[x.o].l.localeCompare(nodes[y.o].l); });
      groups[key].forEach(function (a) {
        var o = nodes[a.o], li = h("li", null, null, ul);
        var b = h("button", { type: "button", "class": "kg-nb t-" + o.t }, o.l, li);
        b.addEventListener("click", function () { select(o.id, { center: true }); });
        var note = "";
        if (a.e.k === "relates") note = a.side === "s" ? " (" + a.e.l + ")" : " (" + a.e.l + " this)";
        else if (a.e.k === "compared") note = " (" + a.e.l.replace("compared in ", "") + ")";
        else if ((a.e.k === "mechanism" || a.e.k === "crossdisc") && a.e.l) note = " (" + a.e.l.replace(/:$/, "") + ")";
        if (note) li.appendChild(document.createTextNode(note));
        if (!edgeShown(a.e)) { li.classList.add("kg-hidden-edge"); li.appendChild(document.createTextNode(" (hidden on the map by a filter)")); }
        if (a.e.w && a.e.cur) h("span", { "class": "kg-why" }, a.e.w, li);
        if (a.e.refs && a.e.refs.length && (a.e.k === "appears" || a.e.k === "compared" || a.e.cur || a.e.k === "treated")) {
          var refs = h("span", { "class": "kg-refs" }, null, li);
          a.e.refs.forEach(function (r, j) { if (j) refs.appendChild(document.createTextNode(" · ")); refs.appendChild(link(r[0], r[1])); });
        }
        if (!a.e.cur) b.title = a.e.w || "";
      });
    });
  }

  /* ---------- filters ---------- */
  var fbox = document.getElementById("kg-filters");
  var counts = {}; list.forEach(function (n) { counts[n.t] = (counts[n.t] || 0) + 1; });
  var fbtn = {};
  TYPES.forEach(function (t) {
    var b = h("button", { type: "button", "class": "kg-f f-" + t, "aria-pressed": "true", "data-t": t }, null, fbox);
    var ic = el("svg", { viewBox: "-12 -12 24 24", "class": "kg-ico i-" + t, "aria-hidden": "true" });
    var tmp = { r: 8, t: t }; shapeFor(tmp, ic); b.appendChild(ic);
    b.appendChild(document.createTextNode(TYPE_PLURAL[t] + " "));
    h("span", { "class": "kg-cnt" }, counts[t], b);
    b.addEventListener("click", function () { setType(t, b.getAttribute("aria-pressed") !== "true"); });
    fbtn[t] = b;
  });
  var famOn = {}, rbox = document.getElementById("kg-rfilters"), rbtn = {};
  if (rbox) FAMILY.forEach(function (f) {
    famOn[f[0]] = true;
    var n0 = edges.filter(function (e) { return e.fam === f[0]; }).length;
    var b = h("button", { type: "button", "class": "kg-f kg-rf rf-" + f[0], "aria-pressed": "true" }, null, rbox);
    var ic = el("svg", { viewBox: "0 0 24 12", "class": "kg-ico kg-lico", "aria-hidden": "true" });
    el("line", { x1: 1, y1: 6, x2: 23, y2: 6, "class": "e-" + f[2][0] }, ic); b.appendChild(ic);
    b.appendChild(document.createTextNode(f[1] + " "));
    h("span", { "class": "kg-cnt" }, n0, b);
    b.addEventListener("click", function () { setFam(f[0], b.getAttribute("aria-pressed") !== "true"); });
    rbtn[f[0]] = b;
  });
  function setFam(f, on) {
    famOn[f] = on; rbtn[f].setAttribute("aria-pressed", on ? "true" : "false");
    refreshEdges();
    if (selected) select(selected.id, { center: false });
    status.textContent = rbtn[f].textContent.replace(/\s*\d+$/, "") + (on ? " connections shown." : " connections hidden.");
  }
  function refreshEdges() { edges.forEach(function (e) { e.el.classList.toggle("off", !edgeShown(e)); }); }
  var more = document.getElementById("kg-more");
  if (more && window.matchMedia && matchMedia("(min-width: 821px)").matches) more.open = true;
  function setType(t, on) {
    fbtn[t].setAttribute("aria-pressed", on ? "true" : "false");
    list.forEach(function (n) { if (n.t === t) { n.on = on; n.g.classList.toggle("off", !on); } });
    refreshEdges();
    if (selected && !selected.on) clearSel();
    runSearch();
    status.textContent = TYPE_PLURAL[t] + (on ? " shown." : " hidden.");
  }

  /* ---------- search ---------- */
  function fold(s) { return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f\u02bf\u02be\u2019']/g, "").replace(/\s+/g, " ").trim(); }
  list.forEach(function (n) { n.f = fold(n.l + " " + (n.sub || "") + " " + (n.a ? n.a.join(" ") : "")); n.fd = fold(n.d || ""); });
  var results = [];
  function runSearch() {
    var q = fold(qEl.value);
    hits = {}; results = [];
    if (q.length >= 2) {
      list.forEach(function (n) {
        if (!n.on) return;
        var i = n.f.indexOf(q), score = -1;
        if (i === 0) score = 3; else if (i > 0 && n.f.charAt(i - 1) === " ") score = 2; else if (i > 0) score = 1.5; else if (n.fd.indexOf(q) > -1) score = 1;
        if (score > 0) { results.push([score, n]); hits[n.id] = true; }
      });
      results.sort(function (a, b) { return b[0] - a[0] || b[1].deg - a[1].deg; });
    }
    list.forEach(function (n) { n.g.classList.toggle("hit", !!hits[n.id]); });
    root.classList.toggle("has-hits", results.length > 0 && !selected);
    resEl.innerHTML = "";
    if (q.length >= 2) {
      results.slice(0, 8).forEach(function (r) {
        var li = h("li", null, null, resEl);
        var b = h("button", { type: "button", tabindex: "-1" }, r[1].l, li);
        h("span", { "class": "kg-rt" }, " " + (r[1].sub || TYPE[r[1].t]).toLowerCase(), b);
        b.addEventListener("click", function () { pick(r[1]); });
      });
      if (!results.length) h("li", { "class": "none" }, "No match.", resEl);
    }
    resEl.hidden = q.length < 2; 
    updateLabels();
    if (q.length >= 2) status.textContent = results.length + " match" + (results.length === 1 ? "" : "es") + ".";
  }
  function pick(n) {
    resEl.hidden = true; 
    select(n.id, { center: true, k: Math.max(view.k, 1.8) });
  }
  qEl.addEventListener("input", runSearch);
  qEl.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && results.length) { e.preventDefault(); pick(results[0][1]); }
    if (e.key === "Escape") { qEl.value = ""; runSearch(); }
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".kg-search")) { resEl.hidden = true;  } });
  qEl.addEventListener("focus", function () { if (fold(qEl.value).length >= 2) { resEl.hidden = false;  } });

  /* ---------- pointer interaction ---------- */
  var ptrs = {}, np = 0, moved = false, startX = 0, startY = 0, pinch = null;
  function nearest(cx, cy, maxPx) {
    var v = toView(cx, cy), pu = geo.pu0 * view.k, best = null, bd = 1e9;
    var wx = (v[0] - view.tx) / view.k, wy = (v[1] - view.ty) / view.k;
    list.forEach(function (n) {
      if (!n.on) return;
      var d = Math.sqrt((n.x - wx) * (n.x - wx) + (n.y - wy) * (n.y - wy)) * pu - Math.max(n.r * pu, MINPX[n.t]) * 0.6;
      if (d < bd) { bd = d; best = n; }
    });
    return bd <= maxPx ? best : null;
  }
  svg.addEventListener("pointerdown", function (e) {
    if (e.button && e.button !== 0) return;
    svg.setPointerCapture(e.pointerId);
    ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; np++;
    cancelAnimationFrame(anim);
    if (np === 1) { moved = false; startX = e.clientX; startY = e.clientY; }
    if (np === 2) {
      var ids = Object.keys(ptrs), a = ptrs[ids[0]], b = ptrs[ids[1]];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), k: view.k, tx: view.tx, ty: view.ty };
      moved = true;
    }
  });
  svg.addEventListener("pointermove", function (e) {
    var p = ptrs[e.pointerId]; if (!p) return;
    if (np === 1) {
      if (!moved && Math.hypot(e.clientX - startX, e.clientY - startY) > 6) moved = true;
      if (moved) {
        view.tx += (e.clientX - p.x) / geo.pu0; view.ty += (e.clientY - p.y) / geo.pu0;
        applyView();
      }
    } else if (np === 2 && pinch) {
      p.x = e.clientX; p.y = e.clientY;
      var ids = Object.keys(ptrs), a = ptrs[ids[0]], b = ptrs[ids[1]];
      var d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      var c = toView((a.x + b.x) / 2, (a.y + b.y) / 2);
      var k2 = clampK(pinch.k * d / pinch.d), r = k2 / view.k;
      view.tx = c[0] - (c[0] - view.tx) * r; view.ty = c[1] - (c[1] - view.ty) * r; view.k = k2;
      applyView();
    }
    p.x = e.clientX; p.y = e.clientY;
  });
  function endPointer(e) {
    if (!ptrs[e.pointerId]) return;
    delete ptrs[e.pointerId]; np = Math.max(0, np - 1);
    if (np < 2) pinch = null;
    if (np === 0 && !moved && e.type === "pointerup") {
      var t = e.target.closest && e.target.closest(".n");
      var n = t ? nodes[t.getAttribute("data-id")] : nearest(e.clientX, e.clientY, e.pointerType === "mouse" ? 6 : 20);
      if (n && n.on) select(n.id, { center: false }); else if (selected) clearSel();
    }
  }
  svg.addEventListener("pointerup", endPointer);
  svg.addEventListener("pointercancel", endPointer);
  svg.addEventListener("wheel", function (e) {
    if (!(e.ctrlKey || e.metaKey)) return;
    e.preventDefault();
    var v = toView(e.clientX, e.clientY);
    zoomAt(Math.exp(-e.deltaY * 0.01), v[0], v[1]);
  }, { passive: false });
  svg.addEventListener("keydown", function (e) {
    var step = 40 / geo.pu0 * 0.5, handled = true;
    if (e.key === "ArrowLeft") view.tx += step; else if (e.key === "ArrowRight") view.tx -= step;
    else if (e.key === "ArrowUp") view.ty += step; else if (e.key === "ArrowDown") view.ty -= step;
    else if (e.key === "+" || e.key === "=") zoomAt(1.3, W / 2, H / 2); else if (e.key === "-") zoomAt(1 / 1.3, W / 2, H / 2);
    else if (e.key === "Escape") clearSel();
    else if ((e.key === "Enter" || e.key === " ") && e.target.closest && e.target.closest(".n")) select(e.target.closest(".n").getAttribute("data-id"), { center: true });
    else handled = false;
    if (handled) { e.preventDefault(); applyView(); }
  });
  document.getElementById("kg-zin").addEventListener("click", function () { zoomAt(1.4, W / 2, H / 2); });
  document.getElementById("kg-zout").addEventListener("click", function () { zoomAt(1 / 1.4, W / 2, H / 2); });
  document.getElementById("kg-reset").addEventListener("click", function () {
    qEl.value = ""; Object.keys(fbtn).forEach(function (t) { if (fbtn[t].getAttribute("aria-pressed") !== "true") setType(t, true); });
    Object.keys(rbtn).forEach(function (f) { if (!famOn[f]) { famOn[f] = true; rbtn[f].setAttribute("aria-pressed", "true"); } }); refreshEdges();
    runSearch(); clearSel(); resetView(); status.textContent = "View reset.";
  });

  /* ---------- start ---------- */
  panelEmpty();
  measure(); applyView();
  var ro = window.ResizeObserver ? new ResizeObserver(function () { measure(); applyView(); }) : null;
  if (ro) ro.observe(svg); else window.addEventListener("resize", function () { measure(); applyView(); });
  var m = /^#n=(.+)$/.exec(location.hash);
  if (m && nodes[decodeURIComponent(m[1])]) select(decodeURIComponent(m[1]), { center: true, k: 1.8 });
  window.addEventListener("hashchange", function () {
    var mm = /^#n=(.+)$/.exec(location.hash);
    if (mm && nodes[decodeURIComponent(mm[1])]) select(decodeURIComponent(mm[1]), { center: true, k: 1.8 });
  });
  window.kg = { select: select, nodes: nodes, view: view, resetView: resetView, setFocus: setFocus, setFam: setFam, setType: setType };
})();
