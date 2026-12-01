// TASEMS Staff app (R25): installable; pages always come fresh from TASEMS (nothing personal is stored offline).
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (event) { event.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", function () {});
