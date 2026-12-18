// 有網路時抓最新版，離線時用上次存下來的內容
const CACHE = 'sl-trip-v2';
const DAYS = Array.from({ length: 10 }, (_, i) => `day/${i + 1}/`);
const FILES = ['./', ...DAYS, 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(
  caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  const font = /^fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (e.request.method !== 'GET' || (url.origin !== location.origin && !font)) return;
  const fromNetwork = () => fetch(e.request).then(res => {
    if (res.ok) {
      const copy = res.clone();
      e.waitUntil(caches.open(CACHE).then(c => c.put(e.request, copy)));
    }
    return res;
  });
  // 字型檔不會變，優先用快取；其他檔案優先用網路
  e.respondWith(url.hostname === 'fonts.gstatic.com'
    ? caches.match(e.request).then(hit => hit || fromNetwork())
    : fromNetwork().catch(() => caches.match(e.request, { ignoreSearch: !font }).then(hit => hit || Response.error())));
});
