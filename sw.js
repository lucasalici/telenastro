// Telenastro: prima la rete, poi la copia salvata. Salva solo i file di questa cartella, mai YouTube.
const C = 'telenastro-2';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(['./', 'fonts/fonts.css', 'fonts/archivo-black-latin-400-normal.woff2', 'fonts/barlow-condensed-latin-600-normal.woff2', 'fonts/permanent-marker-latin-400-normal.woff2', 'fonts/space-mono-latin-400-normal.woff2', 'manifest.webmanifest', 'icons/favicon.svg', 'icons/icon-192.png', 'icons/apple-touch-icon.png'])).catch(() => {})); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || !r.url.startsWith(self.registration.scope)) return;
  e.respondWith(fetch(r).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(C).then(c => c.put(r, copy)).catch(() => {}); }
    return res;
  }).catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || Response.error())));
});
