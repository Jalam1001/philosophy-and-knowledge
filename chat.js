/* Engine adapter and page logic for chat.html ("Ask the book", offline AI prototype).
   One UI, one retriever (rag.js), one engine boundary (window.PK_ENGINE):
   - if an Android WebView bridge (window.AndroidLlama) is present, generation goes to native llama.cpp;
   - otherwise Transformers.js v3 (@huggingface/transformers) is loaded from the jsDelivr CDN,
     and only after the reader presses "Download & load model".
   Retrieval always runs locally, even before any model is loaded. */
(function () {
  "use strict";

  var TRANSFORMERS_URL = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1";

  /* Three tiers. Repository ids, files and sizes were checked against the Hugging Face API
     on December 28, 2026. "bytes" is the download of the q4 weights plus tokenizer and configs. */
  var MODELS = [
    { key: "small", tier: "Small", id: "onnx-community/Qwen2.5-0.5B-Instruct", name: "Qwen2.5 0.5B Instruct", params: "0.5B parameters",
      dtype: { webgpu: "q4", wasm: "q4" }, bytes: 793197262,
      note: "Fast and light. The best first try, including on phones." },
    { key: "balanced", tier: "Balanced", id: "onnx-community/Llama-3.2-1B-Instruct-ONNX", name: "Llama 3.2 1B Instruct", params: "1B parameters",
      dtype: { webgpu: "q4", wasm: "q4" }, bytes: 1704452405,
      note: "Stronger answers; needs more memory and time." },
    { key: "large", tier: "Larger", id: "onnx-community/Llama-3.2-3B-Instruct-ONNX", name: "Llama 3.2 3B Instruct", params: "3B parameters",
      dtype: { webgpu: "q4f16", wasm: "q4" }, bytes: { webgpu: 2419248639, wasm: 3417317892 },
      note: "For a desktop or a high-memory device with WebGPU. On phones this size belongs to the native Android app." }
  ];
  /* Liquid AI's LFM2 models (onnx-community/LFM2-700M-ONNX, LFM2-1.2B-ONNX) were checked too, but their
     4-bit ONNX files fail to start in Transformers.js 3.8.1 (they load in Transformers.js 4.3.2 in Node),
     so they are left out of the browser picker for now. */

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
    var lib = null, generator = null, loadedKey = null, device = null;
    return {
      kind: "browser",
      label: "Browser (Transformers.js)",
      device: function () { return device; },
      detect: function () { return detectDevice().then(function (d) { device = d; return d; }); },
      load: function (model, onProgress) {
        var start = lib ? Promise.resolve(lib) : import(TRANSFORMERS_URL).then(function (m) { lib = m; return m; });
        return start.then(function (m) {
          if (generator) { try { generator.dispose && generator.dispose(); } catch (e) {} generator = null; loadedKey = null; }
          var dtype = model.dtype[device] || "q4";
          return m.pipeline("text-generation", model.id, {
            dtype: dtype,
            device: device,
            progress_callback: function (p) { if (onProgress) onProgress(p); }
          });
        }).then(function (g) { generator = g; loadedKey = model.key; return { device: device }; });
      },
      loaded: function () { return loadedKey; },
      generate: function (messages, onToken, opts) {
        if (!generator) return Promise.reject(new Error("No model loaded"));
        var m = lib;
        var streamer = new m.TextStreamer(generator.tokenizer, {
          skip_prompt: true,
          skip_special_tokens: true,
          callback_function: function (t) { if (onToken) onToken(t); }
        });
        return generator(messages, {
          max_new_tokens: (opts && opts.maxNewTokens) || 320,
          do_sample: false,
          repetition_penalty: 1.05,
          streamer: streamer
        }).then(function (out) {
          var g = out && out[0] && out[0].generated_text;
          if (Array.isArray(g)) { var last = g[g.length - 1]; return last && last.content ? last.content : ""; }
          return typeof g === "string" ? g : "";
        });
      },
      clearCache: function () {
        var jobs = [];
        if (generator) { try { generator.dispose && generator.dispose(); } catch (e) {} generator = null; loadedKey = null; }
        if (window.caches && caches.keys) {
          jobs.push(caches.keys().then(function (keys) {
            return Promise.all(keys.filter(function (k) { return /transformers/i.test(k); }).map(function (k) { return caches.delete(k); }));
          }));
        }
        return Promise.all(jobs);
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
  var results = $("chat-results");
  var answerBox = $("chat-answer");
  var answerText = $("answer-text");
  var answerNote = $("answer-note");
  var passagesEl = $("chat-passages");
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

  var current = { question: "", passages: [], run: 0 };
  var device = null;

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  function renderPassages(passages) {
    if (!passages.length) {
      passagesEl.innerHTML = "<p>No passages matched this question. Try different words, or start from <a href=\"questions.html\">Start with a question</a>.</p>";
      return;
    }
    var html = "<ol class=\"chat-plist\">";
    passages.forEach(function (p, i) {
      html += "<li id=\"passage-" + (i + 1) + "\"><p class=\"chat-pmeta\"><span class=\"chat-pnum\">[" + (i + 1) + "]</span> " +
        "<a href=\"" + esc(p.href) + "\">" + esc(p.h) + "</a> <span class=\"chat-pwhere\">" + esc(p.pt) + "</span></p>" +
        "<p class=\"chat-ptext\">" + esc(p.t) + "</p></li>";
    });
    html += "</ol>";
    passagesEl.innerHTML = html;
  }

  function linkCitations(text) {
    return esc(text).replace(/\[(\d)\]/g, function (m, n) {
      var i = parseInt(n, 10);
      if (i < 1 || i > current.passages.length) return m;
      return "<a class=\"chat-cite\" href=\"#passage-" + i + "\" aria-label=\"Passage " + i + "\">[" + i + "]</a>";
    });
  }

  function ask(q) {
    q = (q || "").trim();
    if (!q) { input.focus(); return; }
    current.question = q;
    var run = ++current.run;
    results.hidden = false;
    passagesEl.innerHTML = "<p>Searching the book…</p>";
    ragReady.then(function () {
      if (run !== current.run) return;
      var passages = PK_RAG.search(q, 5);
      current.passages = passages;
      renderPassages(passages);
      if (engine.loaded() && passages.length) {
        synthesize(q, passages, run);
      } else {
        answerBox.hidden = false;
        answerText.textContent = "";
        answerNote.textContent = passages.length
          ? "These are the passages the book offers for this question. To have a small language model write an answer from them, download and load a model below."
          : "";
        if (!passages.length) answerBox.hidden = true;
      }
      results.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function synthesize(q, passages, run) {
    answerBox.hidden = false;
    answerText.textContent = "";
    answerNote.textContent = "Writing an answer from the passages below…";
    stopBtn.hidden = true;
    var messages = PK_RAG.buildPrompt(q, passages);
    var acc = "";
    var t0 = performance.now();
    engine.generate(messages, function (tok) {
      if (run !== current.run) return;
      acc += tok;
      answerText.innerHTML = linkCitations(acc.replace(/<think>[\s\S]*?<\/think>/g, "").trim());
    }).then(function (full) {
      if (run !== current.run) return;
      var text = (acc || full || "").replace(/<think>[\s\S]*?<\/think>/g, "").trim();
      answerText.innerHTML = linkCitations(text);
      var secs = ((performance.now() - t0) / 1000).toFixed(1);
      answerNote.textContent = "Written on this device by " + modelName(engine.loaded()) + " in " + secs + " s, from the passages below. Check the cited passages: a small model can misread them.";
    }, function (e) {
      if (run !== current.run) return;
      answerNote.textContent = "The model could not write an answer (" + errText(e) + "). The matching passages are still shown below.";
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

  /* model picker */
  function renderModels() {
    var html = "";
    MODELS.forEach(function (m, i) {
      var size = typeof m.bytes === "number" ? fmtBytes(m.bytes) : fmtBytes(device === "wasm" ? m.bytes.wasm : m.bytes.webgpu);
      html += "<li><label class=\"chat-model\"><input type=\"radio\" name=\"model\" value=\"" + m.key + "\"" + (i === 0 ? " checked" : "") + ">" +
        "<span class=\"chat-model-body\"><span class=\"chat-tier\">" + esc(m.tier) + "</span> <strong>" + esc(m.name) + "</strong> <span class=\"chat-params\">" + esc(m.params) + "</span>" +
        "<span class=\"chat-model-id\">" + esc(m.id) + " · about " + size + " download</span>" +
        "<span class=\"chat-model-note\">" + esc(m.note) + "</span></span></label></li>";
    });
    modelList.innerHTML = html;
  }

  function selectedModel() {
    var r = modelList.querySelector("input[name=model]:checked");
    var key = r ? r.value : "small";
    for (var i = 0; i < MODELS.length; i++) if (MODELS[i].key === key) return MODELS[i];
    return MODELS[0];
  }

  engine.detect().then(function (d) {
    device = d;
    if (d === "webgpu") engineBadge.textContent = "WebGPU available: faster generation";
    else if (d === "native") engineBadge.textContent = "Native llama.cpp (Android app)";
    else engineBadge.textContent = "WebGPU not available: using WebAssembly (slower)";
    engineBadge.setAttribute("data-device", d);
    renderModels();
  });

  var files = {};
  loadBtn.addEventListener("click", function () {
    var m = selectedModel();
    loadBtn.disabled = true;
    progressWrap.hidden = false;
    progressBar.value = 0;
    progressText.textContent = "Starting download of " + m.name + "…";
    modelState.textContent = "";
    files = {};
    engine.load(m, function (p) {
      if (!p) return;
      if (p.file && p.total) files[p.file] = { loaded: p.loaded || 0, total: p.total };
      var loaded = 0, total = 0;
      Object.keys(files).forEach(function (f) { loaded += files[f].loaded; total += files[f].total; });
      if (total > 0) {
        var pct = Math.min(100, Math.round(loaded / total * 100));
        progressBar.value = pct;
        progressText.textContent = "Downloading " + m.name + ": " + pct + "% (" + fmtBytes(loaded) + " of " + fmtBytes(total) + ")";
      }
      if (p.status === "ready") progressText.textContent = "Preparing " + m.name + "…";
    }).then(function (info) {
      progressBar.value = 100;
      progressText.textContent = m.name + " is loaded.";
      modelState.textContent = "Loaded: " + m.name + " (" + (info && info.device ? info.device : engine.device()) + "). Ask a question, or ask the current one again, to get a written answer. Models you have downloaded stay in this browser's cache, so switching back to them does not download them again.";
      loadBtn.disabled = false;
      loadBtn.textContent = "Load selected model";
      if (current.question && current.passages.length) synthesize(current.question, current.passages, ++current.run);
    }, function (e) {
      progressText.textContent = "The model could not be loaded: " + errText(e);
      modelState.textContent = "Passage search still works without a model.";
      loadBtn.disabled = false;
    });
  });

  clearBtn.addEventListener("click", function () {
    engine.clearCache().then(function () {
      modelState.textContent = "Cached model files removed from this browser. The passage search still works.";
      progressWrap.hidden = true;
      loadBtn.textContent = "Download & load model";
    }, function (e) {
      modelState.textContent = "Could not clear the cached models: " + (e && e.message ? e.message : e);
    });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    ask(input.value);
    if (history.replaceState) history.replaceState(null, "", "?ask=" + encodeURIComponent(input.value.trim()));
  });

  Array.prototype.forEach.call(document.querySelectorAll(".chat-sample"), function (b) {
    b.addEventListener("click", function () {
      input.value = b.getAttribute("data-q");
      ask(input.value);
    });
  });

  var params = new URLSearchParams(location.search);
  var initial = params.get("ask");
  if (initial) { input.value = initial; ask(initial); }
})();
