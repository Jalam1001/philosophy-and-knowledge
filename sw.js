/* Service worker for the offline web app shell (experimental prototype).
   Same-origin GET requests use stale-while-revalidate: the cached copy is served at once and a fresh
   copy is fetched in the background, so updates to the site always reach readers on their next visit.
   Requests to other sites (fonts, the Transformers.js library, model files from Hugging Face) are not
   handled here; Transformers.js keeps downloaded models in its own browser cache. */
var VERSION = "pk-shell-2026-12-28-1";
var CORE = [
  "./", "index.html", "questions.html", "chat.html", "style.css", "listen.js", "questions.js",
  "rag.js", "chat.js", "data/rag_chunks.json", "manifest.webmanifest", "img/icon-192.png", "img/icon-512.png",
  "thinkers.html", "knowledge-graph.html", "knowledge-graph.js", "readings.html",
  "selfhood-myth-meaning.html", "knowledge-language-reality.html", "reason-revelation-experience.html",
  "mathematics-physical-reality.html", "pattern-form-wholeness.html", "mind-matter-life.html",
  "muhammad-iqbal.html", "robert-pirsig.html", "suhrawardi.html", "suhrawardi-essay.html",
  "seyyed-hossein-nasr.html", "nasr-essay.html", "nasr-tao-te-ching.html",
  "tao-te-ching.html", "art-of-war.html", "chinese-classics.html", "fonts/noto-serif-tc-subset.woff2"
];

self.addEventListener("install", function (event) {
  event.waitUntil(caches.open(VERSION).then(function (cache) {
    return Promise.all(CORE.map(function (url) {
      return cache.add(new Request(url, { cache: "reload" })).catch(function () {});
    }));
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (event) {
  event.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf("pk-shell-") === 0 && k !== VERSION; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener("fetch", function (event) {
  var req = event.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (/\.pdf$/i.test(url.pathname)) return;
  event.respondWith(caches.open(VERSION).then(function (cache) {
    return cache.match(req, { ignoreSearch: true }).then(function (cached) {
      var fresh = fetch(req).then(function (res) {
        if (res && res.ok && res.type === "basic") cache.put(req, res.clone());
        return res;
      }).catch(function () {
        return cached || (req.mode === "navigate" ? cache.match("index.html") : undefined);
      });
      if (cached) { event.waitUntil(fresh.catch(function () {})); return cached; }
      return fresh;
    });
  }));
});
