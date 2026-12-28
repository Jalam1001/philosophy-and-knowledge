/* Shared passage retriever for the offline AI prototype (chat.html).
   Loads data/rag_chunks.json (built by tools/build_rag.py) and ranks passages with BM25
   in the browser. No server and no external service: the only request is for the index file
   on this site. Also builds the strict grounded prompt for a small local language model.
   Exposes window.PK_RAG. */
(function () {
  "use strict";

  var STOP = {};
  ("a an the and or of to in on at by for from with about into as is are was were be been being am do does did done can could should would will shall may might must " +
   "i me my we our us you your it its this that these those there here what which who whom whose why how when where whether if then than so such not no nor but also very just " +
   "relate relates related relation relationship between any some all each every have has had having more most other others one ones thing things something anything " +
   "mean means tell tells say says said get gets make makes according book books page please explain describe").split(" ").forEach(function (w) { STOP[w] = 1; });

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
  function rawTokens(s) {
    return norm(s).match(/[a-z0-9\u0370-\u03ff\u0600-\u06ff\u0900-\u097f]+/g) || [];
  }
  function tokens(s) {
    var out = [];
    rawTokens(s).forEach(function (w) { if (!STOP[w] && w.length > 1) out.push(stem(w)); });
    return out;
  }

  /* Related words: when a question uses one spelling or phrasing, also look for the others the book uses.
     Added terms carry a lower weight than the reader's own words. */
  var GROUPS = [
    ["dao", "tao", "daoism", "taoism", "daoist", "taoist"],
    ["wuwei", "wu wei", "nonaction", "non-action"],
    ["sunzi", "sun tzu", "suntzu"],
    ["laozi", "lao tzu", "lao zi", "laotzu", "lao tse"],
    ["i ching", "iching", "yijing", "yi jing", "zhouyi", "book of changes"],
    ["zhuangzi", "chuang tzu"],
    ["water", "softness"],
    ["strategy", "strategic", "war", "warfare"],
    ["light", "illumination"],
    ["consciousness", "awareness"],
    ["self", "selfhood", "khudi"],
    ["sufi", "sufism"],
    ["change", "changes"]
  ].map(function (g) { return g.map(function (x) { return norm(x); }); });

  function escapeRe(s) { return s.replace(/[^a-z0-9 ]/g, "\\$&"); }
  function phraseHit(nq, phrase) {
    var p = escapeRe(phrase).replace(/ /g, "\\s*");
    return new RegExp("(^|[^a-z])" + p + "([^a-z]|$)").test(nq);
  }

  function queryTerms(q) {
    var weights = {};
    tokens(q).forEach(function (t) { weights[t] = 1; });
    var nq = norm(q).replace(/-/g, " ");
    var squeezed = nq.replace(/\s+/g, "");
    GROUPS.forEach(function (g) {
      var hit = g.some(function (phrase) {
        return phraseHit(nq, phrase) || phraseHit(squeezed, phrase.replace(/\s+/g, ""));
      });
      if (!hit) return;
      g.forEach(function (phrase) {
        rawTokens(phrase).forEach(function (w) {
          if (STOP[w]) return;
          var t = stem(w);
          if (!(t in weights)) weights[t] = 0.45;
        });
      });
    });
    if (/\bwu\s*wei\b|wuwei/.test(nq)) { weights.wu = 1; weights.wei = 1; }
    if (/\bi\s*ching\b|iching|yijing|yi jing/.test(nq)) { weights.ching = Math.max(weights.ching || 0, 1); }
    return weights;
  }

  var index = null;

  function build(chunks) {
    var N = chunks.length, df = {}, docs = [], total = 0;
    chunks.forEach(function (c) {
      var tf = {};
      var body = tokens(c.t);
      body.forEach(function (t) { tf[t] = (tf[t] || 0) + 1; });
      tokens(c.h).forEach(function (t) { tf[t] = (tf[t] || 0) + 2; });
      tokens(c.pt).forEach(function (t) { tf[t] = (tf[t] || 0) + 0.5; });
      var len = body.length + 1;
      total += len;
      Object.keys(tf).forEach(function (t) { df[t] = (df[t] || 0) + 1; });
      docs.push({ tf: tf, len: len });
    });
    index = { chunks: chunks, docs: docs, df: df, N: N, avg: total / Math.max(1, N) };
    return index;
  }

  function load(url) {
    if (index) return Promise.resolve(index);
    return fetch(url || "data/rag_chunks.json").then(function (r) {
      if (!r.ok) throw new Error("Could not load the passage index (" + r.status + ")");
      return r.json();
    }).then(build);
  }

  function search(q, k) {
    if (!index) throw new Error("index not loaded");
    k = k || 5;
    var weights = queryTerms(q);
    var terms = Object.keys(weights);
    if (!terms.length) return [];
    var k1 = 1.4, b = 0.72;
    var scored = [];
    for (var i = 0; i < index.N; i++) {
      var d = index.docs[i], s = 0, matched = 0;
      for (var j = 0; j < terms.length; j++) {
        var t = terms[j], f = d.tf[t];
        if (!f) continue;
        var df = index.df[t] || 0;
        var idf = Math.log(1 + (index.N - df + 0.5) / (df + 0.5));
        s += weights[t] * idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * d.len / index.avg));
        if (weights[t] >= 1) matched++;
      }
      if (s > 0) {
        s *= 1 + 0.25 * Math.max(0, matched - 1);
        scored.push({ chunk: index.chunks[i], score: s });
      }
    }
    scored.sort(function (a, b2) { return b2.score - a.score; });
    var perSection = {}, out = [];
    for (var n = 0; n < scored.length && out.length < k; n++) {
      var key = scored[n].chunk.p + "#" + scored[n].chunk.a;
      if ((perSection[key] || 0) >= 2) continue;
      perSection[key] = (perSection[key] || 0) + 1;
      out.push(scored[n]);
    }
    return out.map(function (r) {
      var c = r.chunk;
      return { id: c.id, p: c.p, a: c.a, pt: c.pt, h: c.h, t: c.t, href: c.p + ".html#" + c.a, score: Math.round(r.score * 100) / 100 };
    });
  }

  var SYSTEM = "You are a careful guide to the book \"Philosophy and Knowledge\" by Javed Alam. " +
    "Answer the reader's question using ONLY the numbered passages below. " +
    "Cite the passages you use inline with their numbers, like [1] or [2][4]. " +
    "When a passage names a thinker, say whose view it gives. " +
    "Do not add facts, names or quotations that are not in the passages. " +
    "If the passages do not cover the question, say plainly that the passages found do not answer it. " +
    "Answer in English, in at most about 150 words.";

  function clip(t, n) {
    if (t.length <= n) return t;
    var cut = t.lastIndexOf(" ", n);
    return t.slice(0, cut > 0 ? cut : n) + " …";
  }

  function buildPrompt(question, passages, maxChars) {
    maxChars = maxChars || 900;
    var lines = passages.map(function (p, i) {
      return "[" + (i + 1) + "] " + p.pt + " — " + p.h + "\n" + clip(p.t, maxChars);
    });
    var user = "Passages:\n\n" + lines.join("\n\n") + "\n\nQuestion: " + question +
      "\n\nAnswer using only these passages, with inline citations like [1]:";
    return [{ role: "system", content: SYSTEM }, { role: "user", content: user }];
  }

  window.PK_RAG = {
    load: load,
    search: search,
    buildPrompt: buildPrompt,
    queryTerms: queryTerms,
    size: function () { return index ? index.N : 0; },
    systemPrompt: SYSTEM
  };
})();
