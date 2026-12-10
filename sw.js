const C='choros-v3';
const CORE=['./','index.html','mqtt.min.js','manifest.webmanifest','icon.svg','icon-180.png','icon-192.png','icon-512.png','img/plamen.webp','img/mikroskop.webp','img/ph.webp','img/pomucky.webp','img/rozlisovacka.webp','img/vysky.webp','img/casova-osa.webp','img/schody.webp','img/der-die-das.webp','img/kolobeh.webp'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
 if(u.protocol!=='https:'&&u.protocol!=='http:')return;
 const net=fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res});
 if(r.mode==='navigate'){e.respondWith(net.catch(()=>caches.match('index.html')));return}
 e.respondWith(caches.match(r).then(hit=>{if(hit){net.catch(()=>{});return hit}return net}))});
