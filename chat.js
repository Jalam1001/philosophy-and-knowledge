/* Engine adapter and chatbot logic for chat.html ("Ask the book", offline AI prototype).
   One UI, one retriever (rag.js), one engine boundary (window.PK_ENGINE):
   - if an Android WebView bridge (window.AndroidLlama) is present, generation goes to native llama.cpp;
   - otherwise wllama 4.1.0 (llama.cpp compiled to WebAssembly) is loaded from the jsDelivr CDN,
     and only after the reader presses "Download & load model". It runs the same GGUF (Q4_K_M) files
     that the planned Android app will use with native llama.cpp, and keeps them in the browser's
     OPFS storage, so downloaded models can be loaded again offline.
   Retrieval always runs locally, even before any model is loaded. */
(function () {
  "use strict";

  var WLLAMA_VERSION = "4.1.0";
  var WLLAMA_URL = "https://cdn.jsdelivr.net/npm/@wllama/wllama@" + WLLAMA_VERSION + "/esm/index.js";
  var WLLAMA_WASM = "https://cdn.jsdelivr.net/npm/@wllama/wllama@" + WLLAMA_VERSION + "/esm/wasm/wllama.wasm";
  var HF = "https://huggingface.co/";

  /* Models grouped by family, smallest first. Repository ids, files and sizes were checked against the
     Hugging Face API on December 28, 2026. "bytes" is the size of the Q4_K_M GGUF file.
     Models between 2 GB and 4 GB are marked large; models over 4 GB are not offered. */
  var FAMILIES = [
    { id: "lfm3", name: "Liquid AI LFM3", models: [
      { key: "lfm3-1.7b", id: "LiquidAI/LFM3-1.7B-GGUF", file: "LFM3-1.7B-Q4_K_M.gguf", name: "LFM3 1.7B", params: "1.7B parameters",
        bytes: 1099627808, isDefault: true, note: "The default. Liquid AI's LFM3 text model, made for phones and laptops." }
    ] },
    { id: "qwen", name: "Qwen", models: [
      { key: "qwen3.5-0.8b", id: "unsloth/Qwen3.5-0.8B-GGUF", file: "Qwen3.5-0.8B-Q4_K_M.gguf", name: "Qwen3.5 0.8B", params: "0.8B parameters",
        bytes: 532517120, note: "The smallest download. Fast and light, including on phones." },
      { key: "qwen3.5-2b", id: "unsloth/Qwen3.5-2B-GGUF", file: "Qwen3.5-2B-Q4_K_M.gguf", name: "Qwen3.5 2B", params: "2B parameters",
        bytes: 1280835840, note: "Stronger answers; needs more memory and time." },
      { key: "qwen3.5-4b", id: "unsloth/Qwen3.5-4B-GGUF", file: "Qwen3.5-4B-Q4_K_M.gguf", name: "Qwen3.5 4B", params: "4B parameters",
        bytes: 2740937888, large: true, note: "For a desktop or a high-memory device. On phones this size belongs to the native Android app." }
    ] },
    { id: "minicpm", name: "OpenBMB MiniCPM", models: [
      { key: "minicpm5-1b", id: "openbmb/MiniCPM5-1B-GGUF", file: "MiniCPM5-1B-Q4_K_M.gguf", name: "MiniCPM5 1B", params: "1B parameters",
        bytes: 688065920, note: "Small and quick." },
      { key: "minicpm5-2b", id: "openbmb/MiniCPM5-2B-GGUF", file: "MiniCPM5-2B-Q4_K_M.gguf", name: "MiniCPM5 2B", params: "2B parameters",
        bytes: 1561318368, note: "OpenBMB's latest small model; stronger answers, more memory and time." }
    ] }
  ];
  var MODELS = [];
  FAMILIES.forEach(function (f) {
    f.models.forEach(function (m) {
      m.family = f.id; m.familyName = f.name; m.quant = "Q4_K_M";
      m.url = HF + m.id + "/resolve/main/" + m.file;
      MODELS.push(m);
    });
  });
  function defaultModel() {
    for (var i = 0; i < MODELS.length; i++) if (MODELS[i].isDefault) return MODELS[i];
    return MODELS[0];
  }

  function fmtBytes(n) {
    if (n >= 1e9) return (n / 1e9).toFixed(2) + " GB";
    return Math.round(n / 1e6) + " MB";
  }

  /* ---------------- engine boundary ---------------- */
  function detectDevice() {
    if (navigator.gpu && typeof navigator.gpu.requestAdapter === "function") {
      return navigator.gpu.requestAdapter().then(function (a) { return a ? "webgpu" : "wasm"; }, function () { return "wasm"; });
    }
    return Promise.resolve("wasm");
  }

  function browserEngine() {
    var lib = null, wllama = null, loadedKey = null, device = null, controller = null;
    function ensure() {
      if (wllama) return Promise.resolve(wllama);
      return import(WLLAMA_URL).then(function (m) {
        lib = m;
        wllama = new m.Wllama({ default: WLLAMA_WASM }, { allowOffline: true, suppressNativeLog: true });
        return wllama;
      });
    }
    function unload() {
      if (wllama && wllama.isModelLoaded && wllama.isModelLoaded()) return wllama.exit().catch(function () {});
      return Promise.resolve();
    }
    return {
      kind: "browser",
      label: "Browser (wllama, llama.cpp in WebAssembly)",
      device: function () { return device; },
      detect: function () { return detectDevice().then(function (d) { device = d; return d; }); },
      load: function (model, onProgress) {
        return ensure().then(function (w) {
          return unload();
        }).then(function () {
          loadedKey = null;
          var useGpu = device === "webgpu";
          return wllama.loadModelFromUrl(model.url, {
            n_ctx: 4096,
            default_template_kwargs: { enable_thinking: false },
            n_gpu_layers: useGpu ? 999 : 0,
            progressCallback: function (p) {
              if (onProgress) onProgress({ loaded: p.loaded, total: p.total, file: model.file });
            }
          }).then(function () {
            if (onProgress) onProgress({ status: "ready" });
            loadedKey = model.key;
            var gpu = false;
            try { gpu = useGpu; } catch (e) {}
            return { device: gpu ? "WebGPU" : "CPU (WebAssembly)" };
          }, function (e) {
            // If WebGPU fails on this device, try again on the CPU.
            if (!useGpu) throw e;
            device = "wasm";
            return wllama.loadModelFromUrl(model.url, {
              n_ctx: 4096,
              default_template_kwargs: { enable_thinking: false },
              n_gpu_layers: 0,
              progressCallback: function (p) { if (onProgress) onProgress({ loaded: p.loaded, total: p.total, file: model.file }); }
            }).then(function () {
              if (onProgress) onProgress({ status: "ready" });
              loadedKey = model.key;
              return { device: "CPU (WebAssembly)" };
            });
          });
        });
      },
      loaded: function () { return loadedKey; },
      /* Resolves with the full text. opts.maxNewTokens, opts.temperature, opts.signal (AbortSignal). */
      generate: function (messages, onToken, opts) {
        if (!loadedKey) return Promise.reject(new Error("No model loaded"));
        controller = new AbortController();
        if (opts && opts.signal) {
          if (opts.signal.aborted) controller.abort();
          else opts.signal.addEventListener("abort", function () { controller.abort(); });
        }
        var acc = "";
        return wllama.createChatCompletion({
          messages: messages,
          stream: true,
          max_tokens: (opts && opts.maxNewTokens) || 320,
          temperature: (opts && typeof opts.temperature === "number") ? opts.temperature : 0.1,
          top_k: 50,
          chat_template_kwargs: { enable_thinking: false },
          abortSignal: controller.signal,
          onData: function (chunk) {
            var d = chunk && chunk.choices && chunk.choices[0] && chunk.choices[0].delta;
            var t = d && d.content;
            if (t) { acc += t; if (onToken) onToken(t); }
          }
        }).then(function () { return acc; }, function (e) {
          if (controller && controller.signal.aborted) return acc;
          throw e;
        });
      },
      stop: function () { if (controller) controller.abort(); },
      /* Which of our models are already stored in this browser (OPFS). */
      cached: function () {
        if (!wllama || !wllama.modelManager) return Promise.resolve([]);
        return wllama.modelManager.getModels().then(function (list) {
          var urls = list.map(function (m) { return m.url; });
          return MODELS.filter(function (m) { return urls.indexOf(m.url) >= 0; }).map(function (m) { return m.key; });
        }, function () { return []; });
      },
      clearCache: function () {
        return ensure().then(function (w) { return unload().then(function () { loadedKey = null; return w.modelManager.clear(); }); });
      }
    };
  }

  /* Native llama.cpp behind an Android WebView bridge. The bridge is not built yet; this is the
     interface the APK will implement, so the same page and retriever can run unchanged:
       AndroidLlama.isAvailable()            -> true
       AndroidLlama.listModels()             -> JSON [{key, name, path|url, downloaded}]
       AndroidLlama.loadModel(key)           -> loads a downloaded GGUF model
       AndroidLlama.generate(promptJson, cb) -> streams tokens by calling window[cb](text) and finally window[cb](null)
     Until then, if the bridge exists but lacks a method, the call rejects with a clear message. */
  function androidEngine(bridge) {
    var loadedKey = null, seq = 0;
    return {
      kind: "android",
      label: "Android app (native llama.cpp)",
      device: function () { return "native"; },
      detect: function () { return Promise.resolve("native"); },
      load: function (model) {
        if (typeof bridge.loadModel !== "function") return Promise.reject(new Error("The Android bridge has no loadModel method"));
        return Promise.resolve(bridge.loadModel(model.key)).then(function () { loadedKey = model.key; return { device: "native" }; });
      },
      loaded: function () { return loadedKey; },
      generate: function (messages, onToken) {
        if (typeof bridge.generate !== "function") return Promise.reject(new Error("The Android bridge has no generate method"));
        return new Promise(function (resolve, reject) {
          var name = "__pkLlamaCb" + (++seq), acc = "";
          window[name] = function (t) {
            if (t === null || t === undefined) { delete window[name]; resolve(acc); return; }
            acc += t; if (onToken) onToken(t);
          };
          try { bridge.generate(JSON.stringify(messages), name); } catch (e) { delete window[name]; reject(e); }
        });
      },
      stop: function () { if (typeof bridge.stop === "function") bridge.stop(); },
      cached: function () { return Promise.resolve([]); },
      clearCache: function () { return Promise.resolve(); }
    };
  }

  var engine = (window.AndroidLlama && (typeof window.AndroidLlama.isAvailable !== "function" || window.AndroidLlama.isAvailable()))
    ? androidEngine(window.AndroidLlama) : browserEngine();
  window.PK_ENGINE = engine;
  window.PK_MODELS = MODELS;

  /* ---------------- page ---------------- */
  var $ = function (id) { return document.getElementById(id); };
  var form = $("chat-form");
  if (!form || !window.PK_RAG) return;
  var input = $("chat-q");
  var statusEl = $("rag-status");
  var log = $("chat-log");
  var emptyEl = $("chat-empty");
  var firstRun = $("chat-firstrun");
  var firstRunBtn = $("firstrun-download");
  var newBtn = $("chat-new");
  var modelList = $("model-list");
  var loadBtn = $("model-load");
  var progressWrap = $("model-progress");
  var progressBar = $("model-progress-bar");
  var progressText = $("model-progress-text");
  var engineBadge = $("engine-badge");
  var modelState = $("model-state");
  var clearBtn = $("model-clear");
  var stopBtn = $("answer-stop");

  var ragReady = PK_RAG.load("data/rag_chunks.json").then(function () {
    statusEl.textContent = "Passage index ready: " + PK_RAG.size() + " passages from the book, searched in your browser.";
  }, function (e) {
    statusEl.textContent = "The passage index could not be loaded: " + e.message;
  });

  /* ---------------- reader's choices (remembered in localStorage) ---------------- */
  var PREF_KEY = "pk-chat-prefs";
  var PREF_VALUES = { mode: ["open", "book"], style: ["short", "normal", "detailed", "simple"], temp: ["low", "medium", "high"], k: ["3", "5", "8"] };
  var PREF_DEFAULT = { mode: "open", style: "normal", temp: "low", k: "5" };
  var PREF_NAME = { mode: "chat-mode", style: "chat-style", temp: "chat-temp", k: "chat-k" };
  var prefs = loadPrefs();

  function loadPrefs() {
    var p = { mode: PREF_DEFAULT.mode, style: PREF_DEFAULT.style, temp: PREF_DEFAULT.temp, k: PREF_DEFAULT.k };
    try {
      var saved = JSON.parse(localStorage.getItem(PREF_KEY) || "{}");
      Object.keys(p).forEach(function (key) {
        if (saved && PREF_VALUES[key].indexOf(String(saved[key])) >= 0) p[key] = String(saved[key]);
      });
    } catch (e) {}
    return p;
  }
  function savePrefs() {
    try { localStorage.setItem(PREF_KEY, JSON.stringify(prefs)); } catch (e) {}
  }
  function syncPrefControls() {
    Object.keys(PREF_NAME).forEach(function (key) {
      var el = document.querySelector('input[name="' + PREF_NAME[key] + '"][value="' + prefs[key] + '"]');
      if (el) el.checked = true;
    });
  }
  syncPrefControls();
  Object.keys(PREF_NAME).forEach(function (key) {
    Array.prototype.forEach.call(document.querySelectorAll('input[name="' + PREF_NAME[key] + '"]'), function (el) {
      el.addEventListener("change", function () {
        if (el.checked && PREF_VALUES[key].indexOf(el.value) >= 0) { prefs[key] = el.value; savePrefs(); }
      });
    });
  });
  window.PK_CHAT_PREFS = function () { return JSON.parse(JSON.stringify(prefs)); };

  var TEMPERATURE = { low: 0.1, medium: 0.45, high: 0.8 };
  /* Style -> instruction and answer length caps (tokens), kept modest so small models stay quick on phones. */
  var STYLES = {
    short: { text: "Keep it very short: one to three sentences.", max: 110, maxOpen: 170 },
    normal: { text: "Answer in one short paragraph, about 60 to 120 words.", max: 260, maxOpen: 340 },
    detailed: { text: "Give a fuller answer of about 150 to 250 words, in a few short paragraphs.", max: 440, maxOpen: 540 },
    simple: { text: "Explain it simply, in plain everyday words a beginner understands, with short sentences.", max: 240, maxOpen: 320 }
  };
  var STYLE_LABEL = { short: "Short", normal: "Normal", detailed: "Detailed", simple: "Explain simply" };

  /* ---------------- conversation ---------------- */
  /* turns: {question, answer, passages, kind, topic, mode, style} */
  var turns = [];
  var turnSeq = 0;
  var busy = false;
  var aborter = null;
  var device = null;
  var HISTORY_TURNS = 3;
  var LOW_SCORE = 2.0; /* a top BM25 score below this means the book has no real match */

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  function cleanAnswer(s) {
    s = String(s || "");
    s = s.replace(/<think>[\s\S]*?<\/think>/g, "");
    s = s.replace(/<think>[\s\S]*$/g, "");
    s = s.replace(/<\|[^|]*\|>/g, "");
    return s.replace(/^\s+/, "").replace(/\s+$/, "");
  }

  function linkCitations(text, tid, n) {
    return esc(text).replace(/\[(\d)\]/g, function (m, k) {
      var i = parseInt(k, 10);
      if (i < 1 || i > n) return m;
      return "<a class=\"chat-cite\" href=\"#passage-" + tid + "-" + i + "\" aria-label=\"Source " + i + "\">[" + i + "]</a>";
    });
  }

  function paragraphs(html) {
    return html.split(/\n\s*\n/).map(function (p) { return p.trim(); }).filter(Boolean)
      .map(function (p) { return "<p>" + p.replace(/\n/g, "<br>") + "</p>"; }).join("");
  }

  /* Finds the "Beyond the book:" line (also tolerant of bold markers or a dash). */
  var BEYOND_RE = /(^|\n|[.!?][ \t*_]+|[ \t]\*\*)[ \t>*_#]*\**[ \t]*beyond[ \t]+the[ \t]+book[ \t]*\**[ \t]*(?:[:\-–—][ \t]*\**|(?=\n|$))[ \t]*/i;
  function splitBeyond(text) {
    var m = BEYOND_RE.exec(text);
    if (!m) return { book: text, beyond: null };
    var lead = m[1] && m[1] !== "\n" ? m[1].replace(/[*_\s]+$/, "") : "";
    return { book: (text.slice(0, m.index) + lead).replace(/\s+$/, ""), beyond: text.slice(m.index + m[0].length).replace(/^\s+/, "") };
  }

  /* Renders an answer: the book part with linked citations, and, in the open mode, a visually
     separate "Beyond the book" part for the model's general knowledge. */
  function renderAnswer(text, tid, n, mode, kind) {
    text = cleanAnswer(text);
    if (kind === "chat" || mode !== "open") return paragraphs(linkCitations(text, tid, n));
    var parts = splitBeyond(text);
    var html = "<div class=\"chat-book-part\">" + paragraphs(linkCitations(parts.book, tid, n)) + "</div>";
    /* If the model opened with the marker, the whole reply is its answer: show it normally. */
    if (parts.beyond !== null && !parts.book.trim()) return paragraphs(linkCitations(parts.beyond, tid, n));
    if (parts.beyond !== null) {
      html += "<div class=\"chat-beyond\"><p class=\"chat-beyond-label\">Beyond the book · general knowledge</p>" +
        paragraphs(esc(parts.beyond)) + "</div>";
    }
    return html;
  }

  function sourcesHtml(passages, tid, open, weak) {
    if (!passages.length) return "";
    var html = "<details class=\"chat-sources\"" + (open ? " open" : "") + "><summary>" + (weak ? "Closest passages in the book: " : "Sources: ") + passages.length +
      (passages.length === 1 ? " passage" : " passages") + " from the book</summary>" +
      "<p class=\"small\">" + (weak ? "The passages that came closest by word matching (BM25). They may not answer the question. " : "The best-matching passages, found by word matching (BM25) in your browser. ") +
      "Each heading links to that place in the book.</p><ol class=\"chat-plist\">";
    passages.forEach(function (p, i) {
      html += "<li id=\"passage-" + tid + "-" + (i + 1) + "\"><p class=\"chat-pmeta\"><span class=\"chat-pnum\">[" + (i + 1) + "]</span> " +
        "<a href=\"" + esc(p.href) + "\">" + esc(p.h) + "</a> <span class=\"chat-pwhere\">" + esc(p.pt) + "</span></p>" +
        "<p class=\"chat-ptext\">" + esc(p.t) + "</p></li>";
    });
    return html + "</ol></details>";
  }

  function scrollToEnd(el) {
    if (!el) return;
    var r = el.getBoundingClientRect();
    if (r.bottom > window.innerHeight - 90 || r.top < 0) el.scrollIntoView({ behavior: "smooth", block: "end" });
  }

  function addUserBubble(q) {
    var d = document.createElement("div");
    d.className = "chat-msg chat-msg-user";
    d.innerHTML = "<p class=\"chat-who\">You</p><div class=\"chat-bubble\">" + esc(q) + "</div>";
    log.appendChild(d);
    emptyEl.hidden = true;
    return d;
  }

  function addAssistantBubble() {
    var d = document.createElement("div");
    d.className = "chat-msg chat-msg-assistant";
    d.innerHTML = "<p class=\"chat-who\">The book</p><div class=\"chat-bubble\"><p class=\"small chat-note\" role=\"status\"></p>" +
      "<div class=\"chat-answer-text\"></div><div class=\"chat-sources-slot\"></div></div>";
    log.appendChild(d);
    return d;
  }

  function updateFirstRun() {
    firstRun.hidden = !!engine.loaded();
  }

  /* ---------------- understanding the message ---------------- */
  var SMALLTALK = [
    { kind: "greeting", re: /^(hi|hello|hey|hiya|howdy|greetings|good\s+(morning|afternoon|evening|day)|salaam|salam|assalam[ou]?\s*alaikum|namaste|namaskar|hola)(\s+(there|everyone|all|bot|friend|again))?[\s!.,]*$/i },
    { kind: "thanks", re: /^((thank(s| you)|thankyou|thx|ty|much appreciated|great|nice|cool|ok|okay|got it|perfect|wonderful|excellent)(\s+(a lot|so much|very much|you|great|helpful))?)[\s!.,]*$/i },
    { kind: "bye", re: /^(bye|goodbye|good\s*bye|see you( later)?|good night)[\s!.,]*$/i },
    { kind: "howareyou", re: /^(how are you( doing| today)?|how'?s it going|how do you do|what'?s up)[\s!.,?]*$/i },
    { kind: "about", re: /^(what('?s| is) (this|the) (book|site|website|page)( all)? about|tell me about (this|the) book|what is this book|describe (this|the) book|what does (this|the) book cover)[\s!.,?]*$/i },
    { kind: "meta", re: /^(what can you do|what do you do|who are you|what are you|help|how do you work|how does this work|can you help( me)?|what can i ask( you)?)[\s!.,?]*$/i }
  ];
  function smallTalkKind(q) {
    var s = q.trim();
    if (s.split(/\s+/).length > 8) return null;
    for (var i = 0; i < SMALLTALK.length; i++) if (SMALLTALK[i].re.test(s)) return SMALLTALK[i].kind;
    return null;
  }

  var FOLLOW_RE = /^(please\s+|can you\s+|could you\s+)?(explain\s+(more|further|that|this|it|again)|tell me more|more|more details?|elaborate( on (that|this|it))?|go on|continue|keep going|and then|why|why is that|how so|give (me )?an example|give (me )?examples|an example|examples?|for example|show me an example|simpler|simpler please|explain (it |that |this )?(simply|simply please|in simple (words|terms|language))|in simple(r)? (words|terms)|make it simpler|simplify( it| that)?|shorter|make it shorter|briefly|summari[sz]e( it| that| this)?|in short|tl;?dr)[\s!.,?]*$/i;
  function isFollowUpRequest(q) {
    var s = q.trim();
    if (s.split(/\s+/).length > 7) return false;
    return FOLLOW_RE.test(s);
  }
  function followUpStyle(q, style) {
    var s = q.toLowerCase();
    if (/simpl|plain|easy words/.test(s)) return "simple";
    if (/short|brief|summari|in short|tl;?dr/.test(s)) return "short";
    if (/more|detail|elaborate|go on|continue|further|example/.test(s)) return style === "short" || style === "simple" ? "normal" : "detailed";
    return style;
  }
  function followUpAsk(q) {
    var s = q.toLowerCase();
    if (/example/.test(s)) return "Give a concrete example that helps explain your previous answer.";
    if (/simpl|plain/.test(s)) return "Explain your previous answer again, more simply.";
    if (/short|brief|summari|in short|tl;?dr/.test(s)) return "Sum up your previous answer briefly.";
    if (/^why|how so/.test(s.trim())) return "Explain why: give the reasons behind your previous answer.";
    return "Explain more: add detail to your previous answer.";
  }

  var BOOK_ABOUT = "“Philosophy and Knowledge” by Javed Alam is a book of essays on philosophy and knowledge: the Tao Te Ching, the I Ching and The Art of War, " +
    "Suhrawardi and the philosophy of illumination, Iqbal, Nasr, Pirsig and the idea of Quality, and questions about mind, matter, language, mathematics and meaning.";
  var CANNED = {
    greeting: "Hello! Ask me anything about “Philosophy and Knowledge”, or anything else. You can also say “explain more” or “simpler please” after an answer.",
    thanks: "You're welcome! Ask another question whenever you like.",
    bye: "Goodbye! Come back whenever you have another question.",
    howareyou: "I'm ready to help. What would you like to know?",
    about: BOOK_ABOUT,
    meta: "I answer questions about “Philosophy and Knowledge”. I find the passages that match your question and, once a small model is loaded, write an answer from them. In “Book + general knowledge” mode the model may add general knowledge, shown under “Beyond the book”; “Book only” keeps it to the passages. You can choose Short, Normal, Detailed or Explain simply, and ask follow-ups such as “explain more”."
  };
  function smallTalkInstruction(kind) {
    if (kind === "about") return "The reader asks what this book is about. Describe it briefly in two or three sentences, using this description: " + BOOK_ABOUT;
    if (kind === "meta") return "The reader asks what you can do. Say briefly that you answer questions about the book “Philosophy and Knowledge” using its passages, that you can add general knowledge unless “Book only” is chosen, and that the reader can ask follow-ups such as “explain more” or “simpler please”.";
    if (kind === "thanks") return "The reader is thanking you or acknowledging your answer. Reply warmly in one short sentence.";
    if (kind === "bye") return "The reader is saying goodbye. Reply in one short friendly sentence.";
    if (kind === "howareyou") return "The reader is making small talk. Reply in one short friendly sentence and invite a question.";
    return "The reader is greeting you. Greet them back in one short friendly sentence and invite a question about the book.";
  }

  /* ---------------- prompts ---------------- */
  var BOOK = "the book \"Philosophy and Knowledge\" by Javed Alam";
  function systemPrompt(kind, mode, style) {
    var st = STYLES[style] || STYLES.normal;
    if (kind === "chat") return "You are a friendly assistant for " + BOOK + ". Reply naturally and briefly, in English.";
    if (mode === "book") {
      return "You are a careful guide to " + BOOK + ". Answer using ONLY the numbered passages. " +
        "Cite the passages you use inline, like [1] or [2][4]. Say whose view a passage gives when it names a thinker. " +
        "Do not add outside facts, and do not invent quotations. If the passages do not answer the question, say so plainly. " +
        st.text + " Answer in English.";
    }
    return "You are a friendly guide to " + BOOK + ". Answer the question from the numbered passages first, and cite the passages you use inline, like [1] or [2][4]. " +
      "You may then add your own general knowledge, but only after a separate line that says exactly: Beyond the book:\n" +
      "If the passages do not cover the question, say \"The book does not cover this.\", then write the line \"Beyond the book:\" and answer the question itself from your general knowledge. " +
      "Never invent quotations, and never cite a passage for something it does not say. " + st.text + " Answer in English.";
  }

  function clip(t, n) {
    if (t.length <= n) return t;
    var cut = t.lastIndexOf(" ", n);
    return t.slice(0, cut > 0 ? cut : n) + " …";
  }

  /* Passage text is trimmed so the prompt, the recent turns and the answer fit the 4096-token context. */
  function passageLines(passages, budgetChars) {
    var each = Math.max(260, Math.min(900, Math.floor(budgetChars / Math.max(1, passages.length))));
    return passages.map(function (p, i) {
      return "[" + (i + 1) + "] " + p.pt + " — " + p.h + "\n" + clip(p.t, each);
    }).join("\n\n");
  }

  function historyMessages(history, kind) {
    var msgs = [], used = 0;
    history.slice(-HISTORY_TURNS).forEach(function (t) {
      msgs.push({ role: "user", content: clip(t.question, 300) });
      if (t.answer) {
        var a = t.answer;
        /* Keep the model's own "Beyond the book" habit out of strict answers, and keep history short. */
        if (kind !== "chat") a = a.replace(BEYOND_RE, "\n\n");
        msgs.push({ role: "assistant", content: clip(a.trim(), kind === "followup" ? 1200 : 600) });
      }
    });
    msgs.forEach(function (m) { used += m.content.length; });
    msgs.chars = used;
    return msgs;
  }

  function buildMessages(q, passages, history, o) {
    var style = o.style, mode = o.mode, kind = o.kind;
    var msgs = [{ role: "system", content: systemPrompt(kind, mode, style) }];
    var hist = (kind === "followup" || (kind === "question" && o.continuation)) ? historyMessages(history, kind) : [];
    hist.forEach(function (m) { msgs.push(m); });
    var budget = 9000 - (hist.chars || 0) - 1200;
    if (kind === "chat") {
      msgs.push({ role: "user", content: q + "\n\n(" + smallTalkInstruction(o.smallTalk || "greeting") + ")" });
      return msgs;
    }
    var st = STYLES[style] || STYLES.normal;
    if (kind === "followup") {
      var body = "Follow-up from the reader: " + q + "\n" + followUpAsk(q) + " Do not repeat your previous answer word for word, and do not restate the passages or describe your plan: write the reply to the reader directly. Build on your previous answer";
      if (passages.length) body = "Passages:\n\n" + passageLines(passages, budget) + "\n\n" + body + (mode === "book" ? ", using only the passages, with citations like [1]." : ", using the passages where they help, with citations like [1].");
      else body += ".";
      if (mode === "open") body += " If you add general knowledge, put it after a separate line that says exactly: Beyond the book:";
      msgs.push({ role: "user", content: body });
      return msgs;
    }
    if (!passages.length) {
      if (mode === "book") msgs.push({ role: "user", content: "Question: " + q + "\n\nNo passages of the book match this question. Say plainly that the book does not seem to cover it." });
      else msgs.push({ role: "user", content: "Question: " + q + "\n\nNo passages of the book match this question. Say \"The book does not cover this.\", then write the line \"Beyond the book:\" and answer the question itself from your general knowledge. Do not invent quotations." });
      return msgs;
    }
    var tail = mode === "book"
      ? "Answer using only these passages, with inline citations like [1]. If the passages do not cover the question, say so plainly."
      : "First answer from these passages, with inline citations like [1]. Then, if you have something useful to add from your own general knowledge, write a new line \"Beyond the book:\" followed by it. If the passages do not cover the question, say \"The book does not cover this.\", then write \"Beyond the book:\" and answer the question itself from your general knowledge.";
    msgs.push({ role: "user", content: "Passages:\n\n" + passageLines(passages, budget) + "\n\nQuestion: " + q + "\n\n" + tail });
    return msgs;
  }

  function maxTokens(kind, mode, style) {
    if (kind === "chat") return 90;
    var st = STYLES[style] || STYLES.normal;
    return mode === "open" ? st.maxOpen : st.max;
  }

  /* Share of the reader's own query words that occur in the retrieved passages.
     Off-book questions often match a couple of common words ("won", "2022") and score moderately,
     but most of their words are absent from the book. */
  function coverage(q, passages) {
    var w = PK_RAG.queryTerms(q), terms = Object.keys(w).filter(function (t) { return w[t] >= 1; });
    if (!terms.length || !passages.length) return 0;
    var text = passages.map(function (p) { return p.h + " " + p.pt + " " + p.t; }).join(" ").toLowerCase();
    if (text.normalize) text = text.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    var hit = terms.filter(function (t) { return text.indexOf(t) >= 0; }).length;
    return hit / terms.length;
  }

  function lastTopicTurn() {
    for (var i = turns.length - 1; i >= 0; i--) if (turns[i].kind !== "chat" && turns[i].topic) return turns[i];
    return null;
  }

  function ask(q) {
    q = (q || "").trim();
    if (!q) { input.focus(); return; }
    if (busy) return;
    busy = true;
    var history = turns.slice();
    var tid = ++turnSeq;
    addUserBubble(q);
    var bubble = addAssistantBubble();
    var note = bubble.querySelector(".chat-note");
    var textEl = bubble.querySelector(".chat-answer-text");
    var slot = bubble.querySelector(".chat-sources-slot");
    note.textContent = "Searching the book…";
    input.value = "";
    scrollToEnd(bubble);
    var mode = prefs.mode, style = prefs.style, k = parseInt(prefs.k, 10) || 5;
    var temperature = TEMPERATURE[prefs.temp] || 0.1;

    ragReady.then(function () {
      var small = smallTalkKind(q);
      var prevTopic = lastTopicTurn();
      var follow = !small && prevTopic && isFollowUpRequest(q);
      var kind = small ? "chat" : (follow ? "followup" : "question");
      var passages = [], weak = false, topic = "";
      if (kind === "question") {
        passages = PK_RAG.search(q, k);
        /* Short questions that continue the topic ("and Suhrawardi?") are matched with the previous question too. */
        if (prevTopic && /^(and|also|what about|how about|but)\b/i.test(q)) {
          var joined = PK_RAG.search(q + " " + prevTopic.topic, k);
          if (joined.length && (!passages.length || joined[0].score > passages[0].score)) passages = joined;
        }
        topic = q;
        if (passages.length && (passages[0].score < LOW_SCORE || coverage(q, passages) <= 0.5)) weak = true;
      } else if (kind === "followup") {
        topic = prevTopic.topic;
        style = followUpStyle(q, style);
        passages = PK_RAG.search(topic, k);
        if (passages.length && passages[0].score < LOW_SCORE) weak = true;
      }
      var usable = passages.length && !weak ? passages : [];
      var turn = { question: q, answer: "", passages: usable, kind: kind, topic: topic, mode: mode, style: style };
      turns.push(turn);
      var loaded = !!engine.loaded();
      var model = loaded ? modelName(engine.loaded()) : "";

      function showSources(open) {
        if (kind === "chat") { slot.innerHTML = ""; return; }
        slot.innerHTML = sourcesHtml(passages, tid, open, weak);
      }

      /* Without a model: small talk gets a short written reply; everything else shows the passages. */
      if (!loaded) {
        if (kind === "chat") {
          var canned = CANNED[small] || CANNED.greeting;
          textEl.innerHTML = paragraphs(esc(canned));
          turn.answer = canned;
          note.textContent = "";
        } else if (!passages.length) {
          note.textContent = "No passages matched this question. Try different words, or start from Start with a question.";
          slot.innerHTML = "<p>No passages matched. Try different words, or start from <a href=\"questions.html\">Start with a question</a>.</p>";
        } else {
          note.textContent = "No model is loaded, so here are the passages the book offers for this question. Load a model below to get a written answer.";
          showSources(true);
        }
        updateFirstRun();
        busy = false;
        scrollToEnd(bubble);
        return;
      }

      if (kind === "question" && !passages.length && mode === "book") {
        note.textContent = "No passages matched this question, and “Book only” is selected. Try different words, or switch to “Book + general knowledge”.";
        slot.innerHTML = "<p>No passages matched. Try different words, or start from <a href=\"questions.html\">Start with a question</a>.</p>";
        busy = false;
        return;
      }

      note.textContent = kind === "chat" ? "Writing a reply…" : (mode === "book" ? "Writing an answer from the passages of the book…" : "Writing an answer…");
      stopBtn.hidden = false;
      aborter = typeof AbortController === "function" ? new AbortController() : null;
      var acc = "";
      var t0 = performance.now();
      var promptPassages = kind === "chat" ? [] : usable;
      var continuation = kind === "question" && !!prevTopic && /^(and|also|what about|how about|but)\b/i.test(q);
      var messages = buildMessages(q, promptPassages, history, { mode: mode, style: style, kind: kind, smallTalk: small, continuation: continuation });
      turn.messages = messages;
      engine.generate(messages, function (tok) {
        acc += tok;
        textEl.innerHTML = renderAnswer(acc, tid, promptPassages.length, mode, kind);
      }, { signal: aborter ? aborter.signal : null, maxNewTokens: maxTokens(kind, mode, style), temperature: temperature }).then(function (full) {
        var text = cleanAnswer(acc || full || "");
        textEl.innerHTML = renderAnswer(text, tid, promptPassages.length, mode, kind);
        turn.answer = text;
        var secs = ((performance.now() - t0) / 1000).toFixed(1);
        var stopped = aborter && aborter.signal.aborted;
        var by = (stopped ? "Stopped. Partly written" : "Written on this device") + " by " + model + " in " + secs + " s";
        if (kind === "chat") {
          note.textContent = by + ".";
        } else if (!promptPassages.length) {
          if (mode === "book") {
            note.textContent = by + ". No passages of the book matched this question well" + (passages.length ? "; the closest ones are below." : ".");
            slot.innerHTML = sourcesHtml(passages, tid, false, true);
          } else {
            note.textContent = by + ", from the model's general knowledge: no passages of the book matched this question well.";
            slot.innerHTML = "";
          }
        } else if (mode === "book") {
          note.textContent = by + ", from the passages below (Book only). Check the cited passages: a small model can misread them.";
          showSources(false);
        } else {
          var hasBeyond = splitBeyond(text).beyond !== null;
          note.textContent = by + ", from the passages below" + (hasBeyond ? ", with general knowledge under “Beyond the book”" : "") +
            ". Check the cited passages: a small model can misread them, and general knowledge is not from the book.";
          showSources(false);
        }
        if (!text) { note.textContent = "The model did not write an answer." + (passages.length && kind !== "chat" ? " The matching passages are shown below." : ""); showSources(true); }
      }, function (e) {
        note.textContent = "The model could not write an answer (" + errText(e) + ")." + (passages.length && kind !== "chat" ? " The matching passages are shown below." : "");
        showSources(true);
      }).then(function () {
        stopBtn.hidden = true;
        busy = false;
        scrollToEnd(bubble);
      });
    }, function (e) {
      note.textContent = "The passage index could not be loaded: " + e.message;
      busy = false;
    });
  }

  function errText(e) {
    if (e && e.message) return e.message;
    if (typeof e === "number") return "the model engine stopped with an internal error (code " + e + ")";
    return String(e);
  }

  function modelName(key) {
    for (var i = 0; i < MODELS.length; i++) if (MODELS[i].key === key) return MODELS[i].name;
    return "the model";
  }

  function newChat() {
    if (aborter) aborter.abort();
    turns = [];
    log.innerHTML = "";
    emptyEl.hidden = false;
    input.value = "";
    if (history.replaceState && location.search) history.replaceState(null, "", location.pathname);
    input.focus();
  }

  /* model picker, grouped by family */
  function renderModels() {
    var html = "";
    var def = defaultModel();
    FAMILIES.forEach(function (f) {
      html += "<li class=\"chat-family\"><p class=\"chat-family-name\">" + esc(f.name) + "</p><ul class=\"chat-family-list\">";
      f.models.forEach(function (m) {
        html += "<li><label class=\"chat-model\"><input type=\"radio\" name=\"model\" value=\"" + m.key + "\"" + (m === def ? " checked" : "") + ">" +
          "<span class=\"chat-model-body\">" +
          (m.isDefault ? "<span class=\"chat-tier\">Default</span> " : "") +
          (m.large ? "<span class=\"chat-tier chat-tier-large\">Large</span> " : "") +
          "<strong>" + esc(m.name) + "</strong> <span class=\"chat-params\">" + esc(m.params) + "</span>" +
          "<span class=\"chat-model-id\">" + esc(m.id) + " · " + esc(m.quant) + " · about " + fmtBytes(m.bytes) + " download</span>" +
          "<span class=\"chat-model-note\">" + esc(m.note) + "</span>" +
          "<span class=\"chat-model-cached\" data-cached-for=\"" + m.key + "\" hidden>Downloaded: kept in this browser</span></span></label></li>";
      });
      html += "</ul></li>";
    });
    modelList.innerHTML = html;
    markCached();
  }

  /* Models downloaded earlier are remembered in this browser (localStorage), so the list can mark
     them without loading the engine. The engine's own OPFS listing is merged in when available. */
  var CACHE_KEY = "pk-downloaded-models";
  function remembered() {
    try { return JSON.parse(localStorage.getItem(CACHE_KEY) || "[]"); } catch (e) { return []; }
  }
  function remember(keys) {
    try { localStorage.setItem(CACHE_KEY, JSON.stringify(keys)); } catch (e) {}
  }
  function showCached(keys) {
    Array.prototype.forEach.call(modelList.querySelectorAll("[data-cached-for]"), function (el) {
      el.hidden = keys.indexOf(el.getAttribute("data-cached-for")) < 0;
    });
  }
  function markCached() {
    showCached(remembered());
  }

  function selectedModel() {
    var r = modelList.querySelector("input[name=model]:checked");
    var key = r ? r.value : defaultModel().key;
    for (var i = 0; i < MODELS.length; i++) if (MODELS[i].key === key) return MODELS[i];
    return defaultModel();
  }

  function selectModel(key) {
    var r = modelList.querySelector("input[value=\"" + key + "\"]");
    if (r) r.checked = true;
  }

  engine.detect().then(function (d) {
    device = d;
    if (d === "webgpu") engineBadge.textContent = "WebGPU available: faster generation";
    else if (d === "native") engineBadge.textContent = "Native llama.cpp (Android app)";
    else engineBadge.textContent = "WebGPU not available: using the processor with WebAssembly (slower)";
    engineBadge.setAttribute("data-device", d);
    renderModels();
    updateFirstRun();
  });

  function loadSelected() {
    var m = selectedModel();
    loadBtn.disabled = true;
    firstRunBtn.disabled = true;
    progressWrap.hidden = false;
    progressBar.value = 0;
    progressText.textContent = "Starting download of " + m.name + "…";
    modelState.textContent = "";
    engine.load(m, function (p) {
      if (!p) return;
      if (p.total) {
        var pct = Math.min(100, Math.round((p.loaded || 0) / p.total * 100));
        progressBar.value = pct;
        progressText.textContent = "Downloading " + m.name + ": " + pct + "% (" + fmtBytes(p.loaded || 0) + " of " + fmtBytes(p.total) + ")";
      }
      if (p.status === "ready") progressText.textContent = "Preparing " + m.name + "…";
    }).then(function (info) {
      progressBar.value = 100;
      progressText.textContent = m.name + " is loaded.";
      modelState.textContent = "Loaded: " + m.name + " (" + (info && info.device ? info.device : engine.device()) + "). Ask a question to get a written answer. Models you have downloaded stay in this browser, so switching back to them does not download them again, even offline.";
      loadBtn.disabled = false;
      firstRunBtn.disabled = false;
      loadBtn.textContent = "Load selected model";
      updateFirstRun();
      var rem = remembered();
      if (rem.indexOf(m.key) < 0) rem.push(m.key);
      remember(rem);
      markCached();
    }, function (e) {
      progressText.textContent = "The model could not be loaded: " + errText(e);
      modelState.textContent = "Passage search still works without a model.";
      loadBtn.disabled = false;
      firstRunBtn.disabled = false;
    });
  }

  loadBtn.addEventListener("click", loadSelected);
  firstRunBtn.addEventListener("click", function () {
    selectModel(defaultModel().key);
    loadSelected();
    progressWrap.scrollIntoView({ behavior: "smooth", block: "center" });
  });

  clearBtn.addEventListener("click", function () {
    engine.clearCache().then(function () {
      modelState.textContent = "Cached model files removed from this browser. The passage search still works.";
      progressWrap.hidden = true;
      loadBtn.textContent = "Download & load model";
      remember([]);
      updateFirstRun();
      markCached();
    }, function (e) {
      modelState.textContent = "Could not clear the cached models: " + (e && e.message ? e.message : e);
    });
  });

  /* A citation opens the sources under that answer before jumping to the passage. */
  log.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a.chat-cite") : null;
    if (!a) return;
    var msg = a.closest(".chat-msg");
    var det = msg && msg.querySelector("details.chat-sources");
    if (det) det.open = true;
  });

  stopBtn.addEventListener("click", function () {
    if (aborter) aborter.abort();
    if (engine.stop) engine.stop();
  });

  newBtn.addEventListener("click", newChat);

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    ask(input.value);
  });

  Array.prototype.forEach.call(document.querySelectorAll(".chat-sample"), function (b) {
    b.addEventListener("click", function () {
      ask(b.getAttribute("data-q"));
    });
  });

  var params = new URLSearchParams(location.search);
  var initial = params.get("ask");
  if (initial) { input.value = initial; ask(initial); }
})();
