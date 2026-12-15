const CACHE='turkiye-atlasi-shell-v1';
const SHELL=new URL('./yerel-atlas.html',self.registration.scope).href;
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE).then(cache=>cache.add(new Request(SHELL,{cache:'reload'}))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('turkiye-atlasi-shell-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);
 if(req.method!=='GET'||url.origin!==self.location.origin||req.mode!=='navigate'||url.href!==SHELL)return;
 event.respondWith(fetch(req,{cache:'no-store'}).then(res=>{if(res.ok){const copy=res.clone();event.waitUntil(caches.open(CACHE).then(c=>c.put(SHELL,copy)).catch(()=>{}))}return res}).catch(()=>caches.match(SHELL).then(res=>res||new Response('İnternet bağlantısı gerekli.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}}))));
});