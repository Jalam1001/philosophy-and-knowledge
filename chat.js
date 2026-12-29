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
      /* Resolves with the full text. opts.maxNewTokens, opts.signal (AbortSignal). */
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
          temperature: 0.1,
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

  /* conversation: turns of {question, answer, passages, prevQuestion} */
  var turns = [];
  var turnSeq = 0;
  var busy = false;
  var pending = null; /* a question asked before the index or a model finished loading */
  var aborter = null;
  var device = null;
  var HISTORY_TURNS = 3;

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  function cleanAnswer(s) {
    s = String(s || "");
    s = s.replace(/<think>[\s\S]*?<\/think>/g, "");
    s = s.replace(/<think>[\s\S]*$/g, "");
    return s.replace(/^\s+/, "").replace(/\s+$/, "");
  }

  function linkCitations(text, tid, n) {
    return esc(text).replace(/\[(\d)\]/g, function (m, k) {
      var i = parseInt(k, 10);
      if (i < 1 || i > n) return m;
      return "<a class=\"chat-cite\" href=\"#passage-" + tid + "-" + i + "\" aria-label=\"Source " + i + "\">[" + i + "]</a>";
    });
  }

  function sourcesHtml(passages, tid, open) {
    if (!passages.length) return "";
    var html = "<details class=\"chat-sources\"" + (open ? " open" : "") + "><summary>Sources: " + passages.length +
      (passages.length === 1 ? " passage" : " passages") + " from the book</summary>" +
      "<p class=\"small\">The best-matching passages, found by word matching (BM25) in your browser. Each heading links to that place in the book.</p><ol class=\"chat-plist\">";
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

  /* Build the prompt: system prompt, the last few turns (questions and answers only),
     then the current question with its retrieved passages. */
  function buildMessages(q, passages, history) {
    var msgs = [{ role: "system", content: PK_RAG.systemPrompt +
      " You are in a conversation: the reader may ask follow-up questions, which refer to earlier questions and answers." }];
    history.slice(-HISTORY_TURNS).forEach(function (t) {
      msgs.push({ role: "user", content: t.question });
      if (t.answer) msgs.push({ role: "assistant", content: t.answer.length > 700 ? t.answer.slice(0, 700) + " …" : t.answer });
    });
    var lines = passages.map(function (p, i) {
      var t = p.t;
      if (t.length > 900) { var cut = t.lastIndexOf(" ", 900); t = t.slice(0, cut > 0 ? cut : 900) + " …"; }
      return "[" + (i + 1) + "] " + p.pt + " — " + p.h + "\n" + t;
    });
    msgs.push({ role: "user", content: "Passages:\n\n" + lines.join("\n\n") + "\n\nQuestion: " + q +
      "\n\nAnswer using only these passages, with inline citations like [1]. If the passages do not cover the question, say so plainly." });
    return msgs;
  }

  function ask(q) {
    q = (q || "").trim();
    if (!q) { input.focus(); return; }
    if (busy) return;
    busy = true;
    var prevQuestion = turns.length ? turns[turns.length - 1].question : "";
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

    ragReady.then(function () {
      // Follow-up questions are matched together with the previous question, so short
      // follow-ups such as "and what about his view of change?" still find the right passages.
      var query = prevQuestion ? q + " " + prevQuestion : q;
      var passages = PK_RAG.search(query, 5);
      var turn = { question: q, answer: "", passages: passages, prevQuestion: prevQuestion };
      turns.push(turn);

      if (!passages.length) {
        note.textContent = "No passages matched this question. Try different words, or start from Start with a question.";
        slot.innerHTML = "<p>No passages matched. Try different words, or start from <a href=\"questions.html\">Start with a question</a>.</p>";
        busy = false;
        return;
      }

      if (!engine.loaded()) {
        note.textContent = "No model is loaded, so here are the passages the book offers for this question. Load a model below to get a written answer.";
        slot.innerHTML = sourcesHtml(passages, tid, true);
        updateFirstRun();
        busy = false;
        scrollToEnd(bubble);
        return;
      }

      note.textContent = "Writing an answer from the passages of the book…";
      stopBtn.hidden = false;
      aborter = typeof AbortController === "function" ? new AbortController() : null;
      var acc = "";
      var t0 = performance.now();
      var messages = buildMessages(q, passages, history);
      engine.generate(messages, function (tok) {
        acc += tok;
        textEl.innerHTML = linkCitations(cleanAnswer(acc), tid, passages.length);
      }, { signal: aborter ? aborter.signal : null }).then(function (full) {
        var text = cleanAnswer(acc || full || "");
        textEl.innerHTML = linkCitations(text, tid, passages.length);
        turn.answer = text;
        var secs = ((performance.now() - t0) / 1000).toFixed(1);
        var stopped = aborter && aborter.signal.aborted;
        note.textContent = (stopped ? "Stopped. Partly written" : "Written on this device") + " by " + modelName(engine.loaded()) + " in " + secs +
          " s, from the passages below. Check the cited passages: a small model can misread them.";
        slot.innerHTML = sourcesHtml(passages, tid, false);
        if (!text) note.textContent = "The model did not write an answer. The matching passages are shown below.";
      }, function (e) {
        note.textContent = "The model could not write an answer (" + errText(e) + "). The matching passages are shown below.";
        slot.innerHTML = sourcesHtml(passages, tid, true);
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
