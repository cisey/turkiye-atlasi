const CACHE='turkiye-atlasi-shell-v10-neutral-province';
const SCOPE=new URL(self.registration.scope);
const SHELL=new URL('yerel-atlas.html',SCOPE).href;
const ASSETS=['vendor/leaflet.js','vendor/leaflet.css','manifest.webmanifest','atlas-icon.svg','atlas-icon-192.png','atlas-icon-512.png'].map(path=>new URL(path,SCOPE).href);
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE).then(cache=>cache.add(new Request(SHELL,{cache:'reload'}))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('turkiye-atlasi-shell-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
function shellNavigation(url){return url.origin===SCOPE.origin&&[SCOPE.pathname,new URL('index.html',SCOPE).pathname,new URL(SHELL).pathname].includes(url.pathname)}
async function networkFirst(request,key,isShell){
 const cache=await caches.open(CACHE);
 try{
  const response=await fetch(request,{cache:'no-store'});
  if(response.ok){try{await cache.put(key,response.clone())}catch{}return response}
  if(response.status!==404&&response.status<500)return response;
  return await cache.match(key)||response;
 }catch{
  return await cache.match(key)||new Response(isShell?'Uygulama ilk açılış için internet bağlantısı gerektirir.':'Dosya çevrimdışı kullanılamıyor.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}});
 }
}
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);
 if(req.method!=='GET'||url.origin!==SCOPE.origin)return;
 if(req.mode==='navigate'&&shellNavigation(url)){
  // Normalize root/index/query navigation to the app shell, never cache the redirect stub.
  event.respondWith(networkFirst(new Request(SHELL,{credentials:'same-origin'}),SHELL,true));return;
 }
 if(ASSETS.includes(url.href))event.respondWith(networkFirst(req,url.href,false));
});