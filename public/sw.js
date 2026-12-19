// Service worker: lets the game install as an app and play offline.
// The page itself is fetched fresh from the network whenever there is one (the cached copy is only for offline), so
// a new version shows on the next launch; a game left open in the background checks version.txt when it comes back.
// Everything else is kept in one cache for good (ASSETS), not thrown away with each new version (Steve 2026-12-18: the
// loading screen was slow and came twice after a deploy, every model fetched again): scripts have hashed names, and the
// game asks for public/'s files with their contents' hash on the end (`?v=`, src/ui/asset.ts), so a changed file is a
// new address, fetched once, its old copy dropped. VERSION names only the small shell cache; bump it when files in
// public/ are added or removed.
const VERSION = 'warrior-v243'; // (zone scenery like WoW's) // (charge at cleave's angle) // (dragon frames) // (interrupt icons) // (a magus at the Mage's Tower) // (bags that grow) // (painted bags) // (recorded UI sounds) // (painted loot pouch) // (assets kept between versions) // (harp for objectives complete) // (one chunky boot) // (boots like boots) // (townsfolk in medieval clothes) // (grand city gate, hero statues) // (painted boots and gloves) // (gryphon roost) // (subtle music) // (landmark review: war camp, frostfur den) // (the orchard for the dam) // (no bees) // (ridgesail basker) // (re-coloured mobs: fen creeper, emerald ooze, blackveil, black brood, icepelt, rotpelt) // (iconic weapons) // (clean loading) // (sword app icon) // loading art // (stylized nature rolled back) // (modular men removed) // (village rolled back) stylized nature // modular men folk // village houses // icetusk, crimson oath, redwake // zone icons // census landmarks // sickly fel trees // jadeblight weald // (the Highwold) crater // (alliance city, tree shrine, race folk) // (ambience) // mossflayers // (mob voices) (premium sfx) // (rope bridge) cryptfiends // mossrot // plaguehounds // troggs // dreadlords // grubs // abominations // infernals // imps // voidwalkers // gargoyles // tarbeasts // felguards // gorillas // plagued beasts // ebonpact // hyenas // (felhound) necromancers // succubi // silvermanes // owlbeasts // (premium sfx) oxkin // (new classes' icons) gnomes // trolls // orcs // ghost tail swirls (KayKit 2.0 shields, bow) // (farm props) nospectre (muted fields) (painted icons) (lioness) (Quaternius weapons) // (faerie one form) // (one banshee) (golem fields) starfallen // one owl // (Sanctum in the city's colours) chimaeras // (farmstead) (Wizard's Sanctum) (daggers) (races) (the Mage) (orange pterrordax) (treants) (thunder lizards) faeries // (shredders) banshees pterrordax // (giants) owls // (kodos) snakes // lions silithids // (dryads) (harvest golems) (striders) moonkin // (bats) yetis // (makrura) gryphons // (wind serpents) (oozes) (hippogryphs) crabs // (tigers) snapjaws crocolisks // (basilisks) (fire + air redone) (worgen) (air elementals) (water elementals) (rock elementals) (fire elementals) (vultures) scorpids // (boars) devilsaur // bears // (canyon wolves) // raptors // satyrs // (landmarks) (spiders) (wolves rebuilt) // furbolgs // (goblins rebuilt) // tauren /* redmask */ (more landmarks) (five landmarks) (vanilla flavours)
const SHELL = [
  './', 'index.html', 'manifest.webmanifest',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png', 'logo.webp',
];
const ASSETS = 'questfall-assets';

self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's own HTTP cache, which can hold a page for 10 minutes on GitHub Pages.
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== ASSETS).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin) return;
  const url = new URL(e.request.url);
  if (url.pathname.endsWith('/version.txt')) return; // (always the network: which build is live)
  // The page: network first (bypassing the HTTP cache), the cached copy only when offline.
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request, { cache: 'no-store' })
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put('./', copy)); return res; })
      .catch(() => caches.match('./')));
    return;
  }
  // A file asked for by its hash (`?v=`): the cached copy if it's this one, else fetched once and kept, any older copy
  // of the same file dropped.
  if (url.searchParams.has('v')) {
    e.respondWith(caches.open(ASSETS).then(async cache => {
      const hit = await cache.match(e.request);
      if (hit) return hit;
      const res = await fetch(e.request, { cache: 'no-cache' });
      if (res.ok) {
        const copy = res.clone();
        cache.keys(e.request, { ignoreSearch: true })
          .then(old => Promise.all(old.filter(r => r.url !== e.request.url).map(r => cache.delete(r))))
          .then(() => cache.put(e.request, copy));
      }
      return res;
    }));
    return;
  }
  // The rest (hashed scripts, and anything asked for without a hash): the cached copy at once, refreshed behind it.
  e.respondWith(caches.open(ASSETS).then(async cache => {
    const cached = await cache.match(e.request) ?? await caches.match(e.request);
    const network = fetch(e.request)
      .then(res => { if (res.ok) cache.put(e.request, res.clone()); return res; })
      .catch(() => cached);
    return cached || network;
  }));
});
