'use strict';

const scope = self.registration.scope;
const cachePrefix = `dino-offline:${scope}:`;
// Increment the cache version when releasing changed game files.
const cacheName = `${cachePrefix}v3`;
const files = ['index.html', 'dino.css', 'dino.js', './assets/cloud-name.svg', './assets/social-linkedin.svg', './assets/social-instagram.svg', './assets/social-spotify.svg'].map(file => new URL(file, scope).href);

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(cacheName)
      .then(cache => cache.addAll(files.map(url => new Request(url, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key.startsWith(cachePrefix) && key !== cacheName).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const { request } = event;
  const url = new URL(request.url);
  const isGame = url.origin + url.pathname === scope || url.origin + url.pathname === files[0];
  if (request.method !== 'GET') return;
  if (request.mode === 'navigate' && isGame) {
    event.respondWith(caches.open(cacheName).then(cache => cache.match(files[0])).then(cached => cached || fetch(request)));
  } else if (files.includes(request.url)) {
    event.respondWith(caches.open(cacheName).then(cache => cache.match(request)).then(cached => cached || fetch(request)));
  }
});
