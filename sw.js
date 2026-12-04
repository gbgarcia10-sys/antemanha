/* Antemanhã — funcionamento sem internet.
   A página e os textos são guardados no aparelho depois da primeira visita.
   Ao mudar o site, aumente VERSION para que todos recebam a versão nova. */
const VERSION = 'antemanha-v33';
const SHELL = [
  './', 'index.html', 'manifest.webmanifest',
  'data/pt.meta.json', 'data/en.meta.json',
  'img/capa-pt-560.jpg', 'img/capa-en-560.jpg', 'img/autor-240.jpg',
  'img/icon-limiar-192.png', 'img/icon-limiar-512.png'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;   // formulário, fontes etc. passam direto
  if (/^\/(en\/)?(tiktok|reels|insta|instagram|youtube|yt|wattpad|zap|whatsapp|x)\/?$/.test(url.pathname)) return; // endereços curtos de divulgação: o servidor redireciona
  if (url.pathname.includes('/baixar/') || url.pathname.startsWith('/api/') || url.pathname.startsWith('/painel')) return; // downloads, contador e painel sempre direto da rede

  // Página e textos: tenta a rede primeiro (para pegar a versão nova); sem internet, usa a cópia guardada.
  const fresh = req.mode === 'navigate' || url.pathname.endsWith('.html') || url.pathname.endsWith('.json') || url.pathname.endsWith('/');
  if (fresh) {
    e.respondWith(
      fetch(req).then(res => {
        if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
        return res;
      }).catch(() => caches.match(req, {ignoreSearch: true}).then(r => r || caches.match('index.html')))
    );
    return;
  }
  // Imagens e demais arquivos: cópia guardada primeiro.
  e.respondWith(
    caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return res;
    }))
  );
});
