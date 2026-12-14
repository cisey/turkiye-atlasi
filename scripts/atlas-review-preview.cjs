/* Generates a single local file, never a production bundle or approval. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {registry}=require('./atlas-compiler.cjs');
const root=path.join(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const load=p=>JSON.parse(read('docs/contracts/'+p));
const ledger=registry(load('atlas-identity-v1.json'));
const docs=['institution-review-2026-12-14.json','place-review-kocaeli-sakarya-2026-12-14.json'].map(load);
const coords=load('coordinate-review-kocaeli-sakarya-2026-12-14.json');
if(coords.publication_approved!==false)throw Error('coordinate_review_only');
const candidates=new Map(coords.records.map(r=>[r.id,r]));
const rows=docs.flatMap(doc=>{if(doc.publication_approved!==false)throw Error('review_only');return doc.records}).map(r=>{
 const u=new URL(r.official_url);
 if(!ledger.places.get(r.place_id)?.active||r.identity_evidence_status!=='institution_name_supported'||r.publication_approved!==false||r.map_location_verified!==false||r.navigation_approved!==false||u.protocol!=='https:'||u.username||u.password)throw Error('review_record');
 return {id:r.place_id,name:r.name,type:'gezi',category:r.category,province_code:r.province_code,district_name:null,location_tier:1,lat:null,lon:null,access_points:[],attributes:{},links:{source_url:r.official_url,official_url:null,maps_url:null},review_note:r.note,coordinate_review:(()=>{const c=candidates.get(r.place_id);if(!c)return [];if(c.qid!==r.qid||c.map_location_verified!==false||c.navigation_approved!==false)throw Error('coordinate_review_mismatch');return [{label:'Wikidata aday konumu (incele)',lat:c.lat,lon:c.lon},...(c.official_reference?[{label:'UNESCO referans noktası (incele)',lat:c.official_reference.lat,lon:c.official_reference.lon}]:[])];})()};
});
if(new Set(rows.map(r=>r.id)).size!==rows.length)throw Error('duplicate_id');
const safe=s=>s.replace(/</g,'\\u003c');
const css=":root{color-scheme:light dark;--bg:#f4f6f5;--panel:#fff;--ink:#142b26;--muted:#50645c;--line:#dce6df;--accent:#17664e}@media(prefers-color-scheme:dark){:root{--bg:#101a18;--panel:#1b2925;--ink:#f0f6f2;--muted:#afc5ba;--line:#344a40;--accent:#8dd9bc}}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}header,main{max-width:760px;margin:auto;padding:16px 20px}header{font-weight:800;color:var(--accent)}h1{font-size:clamp(1.65rem,6vw,2.5rem);line-height:1.15;margin:0 0 12px}.notice,.explore-meta{font-size:.82rem;color:var(--muted)}.explore-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:16px 0}.explore-controls input,.explore-controls select,button{min-width:0;min-height:44px;padding:10px;border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--ink);font:inherit}.favorite-card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px;margin:10px 0;overflow-wrap:anywhere}.favorite-card h2{font-size:1.1rem;margin:0 0 8px}.favorite-actions{display:flex;flex-wrap:wrap;gap:8px}.favorite-open,.favorite-actions button{display:inline-flex;align-items:center;min-height:44px;padding:9px 12px;border:1px solid var(--line);border-radius:12px;color:var(--accent);font-size:.85rem;font-weight:650;text-decoration:none}button{cursor:pointer}button[aria-pressed=true]{border-color:var(--accent);color:var(--accent)}";
const app=read('js/atlas-app.js');
if(/<\/script/i.test(app))throw Error('inline_script');
const output=process.argv[2];
if(!output||path.extname(output)!=='.html'||path.resolve(output).startsWith(root+path.sep))throw Error('Choose a new .html file outside repository');
const html='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Türkiye Atlası · Yerel inceleme</title><style>'+css+'</style></head><body><header>Türkiye Atlası · v0.1</header><main></main><script type="application/json" id="atlas-local-review">'+safe(JSON.stringify(rows))+'</script><script>'+app+'</script></body></html>';
fs.writeFileSync(output,html,{flag:'wx'});
console.log(rows.length+' yerel inceleme kartı; yayın onayı veya pin yok.');
