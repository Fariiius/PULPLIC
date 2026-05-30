self.addEventListener("install", (e) => {
  e.waitUntil(caches.open("cash-compass-v1").then((c) => c.addAll(["/", "/css/style.css", "/js/app.js", "/assets/logo.png"])));
  self.skipWaiting();
});

self.addEventListener("fetch", (e) => {
  if (e.request.url.includes("/api/")) return;
  e.respondWith(
    caches.match(e.request).then((cached) => cached || fetch(e.request))
  );
});
