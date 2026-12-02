// TASEMS Staff app (R25, R33): installable; pages always come fresh from TASEMS (nothing personal is kept on the
// phone). When TASEMS cannot be reached, a short page says so instead of the browser's error.
var OFFLINE = "/staff-app/offline/";
self.addEventListener("install", function (event) {
  event.waitUntil(caches.open("tasems-staff-v1").then(function (c) { return c.add(OFFLINE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (event) { event.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", function (event) {
  if (event.request.mode !== "navigate") return;
  event.respondWith(fetch(event.request).catch(function () { return caches.match(OFFLINE); }));
});
