/* Read-aloud for the home page. Uses only the browser's speechSynthesis. */
(function () {
  if (!("speechSynthesis" in window) || typeof SpeechSynthesisUtterance === "undefined") return;

  var listen = document.getElementById("listen");
  var stopBtn = document.getElementById("listen-stop");
  if (!listen) return;

  listen.hidden = false;

  var chunks = [];
  var index = 0;
  var active = null;
  var state = "idle"; // idle | speaking | paused

  function setState(next) {
    state = next;
    if (next === "idle") {
      listen.textContent = "Listen";
      listen.setAttribute("aria-label", "Listen to this page");
      listen.setAttribute("aria-pressed", "false");
      if (stopBtn) stopBtn.hidden = true;
    } else if (next === "speaking") {
      listen.textContent = "Pause";
      listen.setAttribute("aria-label", "Pause reading");
      listen.setAttribute("aria-pressed", "true");
      if (stopBtn) stopBtn.hidden = false;
    } else {
      listen.textContent = "Resume";
      listen.setAttribute("aria-label", "Resume reading");
      listen.setAttribute("aria-pressed", "true");
      if (stopBtn) stopBtn.hidden = false;
    }
  }

  function skipped(el) {
    return !el || !!el.closest("nav, .toc, .essay-nav, .listen-bar, .bar-actions, footer, header.site, .credit, .no-listen");
  }

  function textOf(el) {
    var clone = el.cloneNode(true);
    var drop = clone.querySelectorAll("nav, .credit, .no-listen, .gi-rel, .listen-bar, .bar-actions, script, style, svg");
    for (var i = 0; i < drop.length; i++) drop[i].parentNode.removeChild(drop[i]);
    // Detached nodes may not insert breaks between a heading/link and a following <p>.
    var blocks = clone.querySelectorAll("p, h1, h2, h3, h4, h5, h6, li, blockquote, dd, dt, figcaption");
    for (var b = 0; b < blocks.length; b++) {
      if (blocks[b].parentNode === clone || blocks[b].previousSibling)
        blocks[b].insertAdjacentText("beforebegin", " ");
    }
    return (clone.innerText || clone.textContent || "").replace(/\s+/g, " ").trim();
  }

  // Split a long paragraph at sentence ends so Chrome/Android does not cut off ~15s utterances.
  function splitChunk(text) {
    if (text.length <= 280) return [text];
    var parts = [];
    var buf = "";
    var pieces = text.match(/[^.?!;:]+[.?!;:]+(?:\s+|$)|[^.?!;:]+$/g);
    if (!pieces || pieces.length === 1) pieces = text.match(/[^,]+,\s*|[^,]+$/g);
    if (!pieces) pieces = [text];
    for (var p = 0; p < pieces.length; p++) pieces[p] = pieces[p].trim();
    if (pieces.length === 1) {
      for (var i = 0; i < text.length; i += 280) parts.push(text.slice(i, i + 280));
      return parts;
    }
    for (var j = 0; j < pieces.length; j++) {
      var next = buf ? buf + " " + pieces[j] : pieces[j];
      if (buf && next.length > 280) {
        parts.push(buf);
        buf = pieces[j];
      } else {
        buf = next;
      }
    }
    if (buf) parts.push(buf);
    return parts;
  }

  function collect() {
    var main = document.querySelector("main");
    if (!main) return [];
    var nodes = main.querySelectorAll("h1, h2, h3, h4, h5, h6, p, blockquote, li, dt, dd, figcaption");
    var out = [];
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (skipped(el)) continue;
      if (el.tagName === "FIGCAPTION") {
        var cap = el.querySelector(".cap");
        var t = cap ? textOf(cap) : textOf(el);
        if (t) out.push(t);
        continue;
      }
      // Prefer the list item as one chunk (home-page cards); skip nested p/headings already covered.
      var li = el.closest("li");
      if (li && li !== el && !skipped(li) && main.contains(li)) continue;
      var text = textOf(el);
      if (text) {
        var bits = splitChunk(text);
        for (var k = 0; k < bits.length; k++) out.push(bits[k]);
      }
    }
    return out;
  }

  function pickVoice() {
    var lang = (document.documentElement.lang || "en").toLowerCase();
    var voices = speechSynthesis.getVoices() || [];
    var english = [];
    for (var i = 0; i < voices.length; i++) {
      if ((voices[i].lang || "").toLowerCase().indexOf("en") === 0) english.push(voices[i]);
    }
    for (var j = 0; j < english.length; j++) {
      if ((english[j].lang || "").toLowerCase().indexOf(lang) === 0) return english[j];
    }
    for (var k = 0; k < english.length; k++) {
      if (english[k].default) return english[k];
    }
    return english[0] || null;
  }

  function speakNext() {
    if (state !== "speaking") return;
    if (index >= chunks.length) {
      active = null;
      setState("idle");
      return;
    }
    var u = new SpeechSynthesisUtterance(chunks[index]);
    var voice = pickVoice();
    if (voice) u.voice = voice;
    u.lang = (voice && voice.lang) || document.documentElement.lang || "en";
    u.onend = function () {
      if (active !== u) return;
      index += 1;
      speakNext();
    };
    u.onerror = function () {
      if (active !== u) return;
      index += 1;
      speakNext();
    };
    active = u;
    speechSynthesis.speak(u);
  }

  function start() {
    chunks = collect();
    index = 0;
    if (!chunks.length) return;
    speechSynthesis.cancel();
    setState("speaking");
    // First speak() must run in the user-gesture turn (iOS).
    speakNext();
  }

  function pause() {
    speechSynthesis.pause();
    if (speechSynthesis.paused || speechSynthesis.speaking) setState("paused");
  }

  function resume() {
    setState("speaking");
    if (speechSynthesis.paused) {
      speechSynthesis.resume();
      // Chrome sometimes ignores resume(); if so, restart the current chunk.
      setTimeout(function () {
        if (state === "speaking" && !speechSynthesis.speaking) speakNext();
      }, 80);
    } else {
      speakNext();
    }
  }

  function stop() {
    active = null;
    chunks = [];
    index = 0;
    speechSynthesis.cancel();
    setState("idle");
  }

  listen.addEventListener("click", function () {
    if (state === "idle") start();
    else if (state === "speaking") pause();
    else resume();
  });
  if (stopBtn) stopBtn.addEventListener("click", stop);

  window.addEventListener("pagehide", stop);
  window.addEventListener("beforeunload", stop);

  if (typeof speechSynthesis.addEventListener === "function") {
    speechSynthesis.addEventListener("voiceschanged", function () { pickVoice(); });
  }
  try { speechSynthesis.getVoices(); } catch (e) {}
})();
