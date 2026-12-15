/* Isolated V14-012 synthetic discovery cursor. No real data or API calls. */
(() => {
'use strict';
const FORMAT='atlas-synthetic-discovery-v1', HEX=/^[a-f0-9]{64}$/, ID=/^synthetic:place:[a-f0-9]{32}$/;
const lock=['format','synthetic','publication_approved'], kinds=['gezi','lezzet','akaryakit','sarj'];
const check=(ok,code)=>{if(!ok)throw Error(code)};
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const exact=(x,keys)=>object(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
const hex=x=>typeof x==='string'&&HEX.test(x), idOK=x=>typeof x==='string'&&ID.test(x);
const integer=x=>Number.isInteger(x)&&x>=0&&x<=200000;
const encoder=new TextEncoder(),decoder=new TextDecoder('utf-8',{fatal:true});
const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':object(x)?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const locked=x=>object(x)&&x.format===FORMAT&&x.synthetic===true&&x.publication_approved===false;
const freeze=x=>{if(object(x)||Array.isArray(x)){Object.values(x).forEach(freeze);Object.freeze(x)}return x};
const cut=(x,n)=>Array.from(x).slice(0,n).join('');
// Python compares Unicode code points, not UTF-16 code units.
function compare(a,b){
 const x=Array.from(a),y=Array.from(b);
 for(let i=0;i<Math.min(x.length,y.length);i++){const d=x[i].codePointAt(0)-y[i].codePointAt(0);if(d)return d}
 return x.length-y.length;
}
const strip=x=>x.replace(/^[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+|[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$/gu,'');
const normalize=x=>strip(x.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/ı/g,'i'));
const nameBucket=async key=>(await hash(encoder.encode(cut(key,2)))).slice(0,2);
const cell=(lat,lon)=>String(Math.min(7,Math.floor(lat-35))).padStart(2,'0')+'-'+String(Math.min(20,Math.floor(lon-25))).padStart(2,'0');
const cellOK=x=>/^0[0-7]-(?:0[0-9]|1[0-9]|20)$/.test(x);
const base=new URL('./discovery-preview-data/',location.href);
function descriptor(d,path,extra=[]){check(exact(d,['path','sha256','count',...extra])&&d.path===path&&hex(d.sha256)&&integer(d.count)&&d.count>0,'discovery_descriptor')}
async function read(path,limit,signal){
 const url=new URL(path,base);check(url.origin===base.origin&&url.href.startsWith(base.href),'discovery_path');
 const c=new AbortController(),abort=()=>c.abort(signal?.reason);
 if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
 const timer=setTimeout(()=>c.abort(Error('discovery_timeout')),15000);
 try{
  if(c.signal.aborted)throw c.signal.reason;
  const res=await fetch(url,{cache:'no-cache',redirect:'error',signal:c.signal});
  check(res.ok,'discovery_http_'+res.status);
  const stream=res.body?.getReader();check(stream,'discovery_body');
  let size=0;const chunks=[];
  try{while(true){const {value,done}=await stream.read();if(done)break;size+=value.length;check(size<=limit,'discovery_budget');chunks.push(value)}}finally{stream.cancel().catch(()=>{})}
  if(c.signal.aborted)throw c.signal.reason;
  const raw=new Uint8Array(size);let off=0;
  for(const bytes of chunks){raw.set(bytes,off);off+=bytes.length}
  return raw;
 }catch(e){if(c.signal.aborted)throw c.signal.reason;throw e}
 finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
async function open(signal,{expectedRelease,expectedDataRelease}={}){
 check(hex(expectedRelease)&&hex(expectedDataRelease),'discovery_pin_required');
 check(globalThis.AtlasScaleReader?.open,'discovery_data_reader');
 const data=await AtlasScaleReader.open(signal,{expectedRelease:expectedDataRelease});
 const raw=await read('index.json',100*1024,signal),text=decoder.decode(raw),root=AtlasScaleReader.parseJSON(text);
 check(locked(root)&&exact(root,[...lock,'data_release','count','names','cells','release'])&&root.data_release===expectedDataRelease&&integer(root.count)&&root.count===data.index.count&&hex(root.release)&&object(root.names)&&object(root.cells),'discovery_root');
 check(canonical(root)+'\n'===text,'discovery_encoding');
 const copy={...root};delete copy.release;
 check(await hash(encoder.encode(canonical(copy)+'\n'))===root.release&&root.release===expectedRelease,'discovery_pin_mismatch');
 for(const mode of ['names','cells']){
  let total=0;
  for(const [group,d] of Object.entries(root[mode])){
   check(mode==='names'?/^[a-f0-9]{2}$/.test(group):cellOK(group),'discovery_group');
   descriptor(d,mode+'/'+group+'/index.json');total+=d.count;
  }
  check(total===root.count,'discovery_count');
 }
 freeze(root);
 async function part(d,signal){
  const raw=await read('releases/'+root.release+'/'+d.path,256*1024,signal);
  check(await hash(raw)===d.sha256,'discovery_digest');
  const doc=AtlasScaleReader.parseJSON(decoder.decode(raw));check(locked(doc),'discovery_lock');return doc;
 }
 function ranges(p,last){
  check(typeof p.first==='string'&&typeof p.last==='string'&&[...p.first].length<=16&&[...p.last].length<=16&&compare(p.first,p.last)<=0&&(last===null||compare(last,p.first)<=0),'discovery_range');
 }
 function validatePages(pages,mode,group,start,count){
  check(Array.isArray(pages)&&pages.length>0,'discovery_directory');
  let total=0,last=null;
  pages.forEach((p,i)=>{
   descriptor(p,mode+'/'+group+'/'+String(start+i).padStart(4,'0')+'.json',mode==='names'?['first','last']:[]);
   check(p.count<=250,'discovery_page_count');total+=p.count;
   if(mode==='names'){ranges(p,last);last=p.last}
  });
  check(total===count,'discovery_count');return pages;
 }
 async function directory(mode,group,signal){
  const d=root[mode][group],doc=await part(d,signal);
  check(doc.mode===mode&&doc.group===group,'discovery_directory');
  if(exact(doc,[...lock,'mode','group','pages']))return {pages:validatePages(doc.pages,mode,group,0,d.count)};
  check(exact(doc,[...lock,'mode','group','blocks'])&&Array.isArray(doc.blocks)&&doc.blocks.length>0,'discovery_directory');
  let total=0,start=0,last=null;
  doc.blocks.forEach((b,i)=>{
   descriptor(b,mode+'/'+group+'/directories/'+String(i).padStart(4,'0')+'.json',['start','page_count',...(mode==='names'?['first','last']:[])]);
   check(b.start===start&&Number.isInteger(b.page_count)&&b.page_count>0&&b.page_count<=250,'discovery_block_range');
   start+=b.page_count;total+=b.count;
   if(mode==='names'){ranges(b,last);last=b.last}
  });
  check(total===d.count,'discovery_count');return {blocks:doc.blocks};
 }
 async function block(mode,group,b,signal){
  const doc=await part(b,signal);
  check(exact(doc,[...lock,'mode','group','start','pages'])&&doc.mode===mode&&doc.group===group&&doc.start===b.start&&Array.isArray(doc.pages)&&doc.pages.length===b.page_count,'discovery_block');
  const pages=validatePages(doc.pages,mode,group,b.start,b.count);
  if(mode==='names')check(pages[0].first===b.first&&pages[pages.length-1].last===b.last,'discovery_block_range');
  return pages;
 }
 async function page(mode,group,d,signal){
  const doc=await part(d,signal);
  check(exact(doc,[...lock,'mode','group','entries'])&&doc.mode===mode&&doc.group===group&&Array.isArray(doc.entries)&&doc.entries.length===d.count,'discovery_page');
  let prev=null;const seen=new Set();
  for(const e of doc.entries){
   check(exact(e,['id','province','kind',...(mode==='names'?['key']:['lat','lon'])])&&idOK(e.id)&&!seen.has(e.id)&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(e.province)&&kinds.includes(e.kind),'discovery_entry');
   seen.add(e.id);
   if(mode==='names'){
    check(typeof e.key==='string'&&[...e.key].length<=2048&&await nameBucket(e.key)===group,'discovery_name');
    check(!prev||compare(prev.key,e.key)<0||(prev.key===e.key&&prev.id<e.id),'discovery_order');
   }else{
    check(Number.isFinite(e.lat)&&e.lat>=35&&e.lat<=43&&Number.isFinite(e.lon)&&e.lon>=25&&e.lon<=46&&cell(e.lat,e.lon)===group&&(!prev||prev.id<e.id),'discovery_coordinate');
   }
   prev=e;
  }
  if(mode==='names')check(cut(doc.entries[0].key,16)===d.first&&cut(prev.key,16)===d.last,'discovery_range');
  return freeze(doc.entries);
 }
 function cursor(mode,groups,select,match,limit=50){
  // One group directory, one descriptor block and one data page retained.
  // Four new parts maximum per explicit step, with transactional retry.
  let state={g:0,dir:null,b:0,pages:null,p:0,rows:null,i:0},busy=false;
  async function next(signal){
   check(!busy,'discovery_cursor_busy');busy=true;
   const s={...state},results=[];let requests=0,examined=0;
   function finish(){
    while(s.dir&&s.pages&&s.p>=s.pages.length){
     s.pages=null;s.p=0;s.rows=null;s.i=0;s.b++;
     if(!s.dir.blocks||s.b>=s.dir.blocks.length){s.g++;s.dir=null;s.b=0}
    }
    if(s.dir?.blocks&&s.b>=s.dir.blocks.length){s.g++;s.dir=null;s.b=0}
   }
   try{
    while(s.g<groups.length&&results.length<limit&&examined<1000){
     if(signal?.aborted)throw signal.reason;
     finish();if(s.g>=groups.length)break;
     const group=groups[s.g];
     if(!s.dir){
      if(requests===4)break;
      const d=await directory(mode,group,signal);requests++;
      s.dir=d.blocks?{blocks:select(d.blocks)}:{direct:true};
      if(d.pages)s.pages=select(d.pages);
      finish();if(!s.dir)continue;
     }
     if(!s.pages){
      if(requests===4)break;
      s.pages=select(await block(mode,group,s.dir.blocks[s.b],signal));requests++;
      finish();if(!s.pages)continue;
     }
     if(!s.rows){
      if(requests===4)break;
      s.rows=await page(mode,group,s.pages[s.p],signal);requests++;
     }
     while(s.i<s.rows.length&&results.length<limit&&examined<1000){
      const e=s.rows[s.i++];examined++;const hit=match(e);if(hit)results.push(hit===true?e:hit);
     }
     if(s.i===s.rows.length){s.p++;s.rows=null;s.i=0}
    }
    finish();if(signal?.aborted)throw signal.reason;
    state=s;
    return freeze({status:s.g>=groups.length?'complete':'partial',results,requests,examined});
   }finally{busy=false}
  }
  return Object.freeze({next});
 }
 async function search(query){
  check(typeof query==='string'&&[...query].length<=512,'search_text');
  const key=normalize(query);check([...key].length>=2&&[...key].length<=120,'search_query_length');
  const group=await nameBucket(key),probe=cut(key,16);
  return cursor('names',root.names[group]?[group]:[],pages=>pages.filter(d=>compare(d.last,probe)>=0&&(compare(d.first,probe)<=0||d.first.startsWith(probe))),e=>e.key.startsWith(key));
 }
 function bbox(s,w,n,e){
  check([s,w,n,e].every(Number.isFinite)&&35<=s&&s<=n&&n<=43&&25<=w&&w<=e&&e<=46,'bbox_bounds');
  const [y0,x0]=cell(s,w).split('-').map(Number),[y1,x1]=cell(n,e).split('-').map(Number),groups=[];
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const group=String(y).padStart(2,'0')+'-'+String(x).padStart(2,'0');if(root.cells[group])groups.push(group);
  }
  return cursor('cells',groups,p=>p,r=>s<=r.lat&&r.lat<=n&&w<=r.lon&&r.lon<=e);
 }
 function corridorCursor(geometry,width,limit){
  check(globalThis.AtlasCorridor?.plan,'corridor_unavailable');
  const plan=AtlasCorridor.plan(geometry,width);
  const groups=plan.groups.filter(group=>Object.hasOwn(root.cells,group));
  return cursor('cells',groups,p=>p,e=>{
   const hit=plan.hit(e);return hit?{...e,...hit}:null;
  },limit);
 }
 function corridor(geometry,width){return corridorCursor(geometry,width,50)}
 // Exact first 50 by the represented geometry after a complete scan.
 // Intermediate rankings are explicitly provisional; never auto-drain.
 function rankedCorridor(geometry,width){
  const scan=corridorCursor(geometry,width,1000);
  let best=[],matched=0,examined=0,complete=false,busy=false;
  const order=(a,b)=>a.along_geometry_m-b.along_geometry_m||a.geometry_offset_m-b.geometry_offset_m||(a.id<b.id?-1:a.id>b.id?1:0);
  return Object.freeze({async next(signal){
   check(!busy,'discovery_cursor_busy');busy=true;
   try{
    if(complete)return freeze({status:'complete',results:best,matched,examined_total:examined,requests:0,examined:0,ranking:'first50'});
    const batch=await scan.next(signal);
    best=[...best,...batch.results].sort(order).slice(0,50);
    matched+=batch.results.length;examined+=batch.examined;complete=batch.status==='complete';
    return freeze({status:batch.status,results:best,matched,examined_total:examined,requests:batch.requests,examined:batch.examined,ranking:complete?'first50':'provisional'});
   }finally{busy=false}
  }});
 }
 // Counts are for complete one-degree cells from the verified root, not
 // exact counts in a clipped rectangle. No data parts are fetched.
 function overview(s,w,n,e){
  check([s,w,n,e].every(Number.isFinite)&&35<=s&&s<=n&&n<=43&&25<=w&&w<=e&&e<=46,'bbox_bounds');
  const [y0,x0]=cell(s,w).split('-').map(Number),[y1,x1]=cell(n,e).split('-').map(Number);
  const cells=[];let lower=0,upper=0;
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const group=String(y).padStart(2,'0')+'-'+String(x).padStart(2,'0'),d=root.cells[group];
   if(!d)continue;
   const south=35+y,west=25+x,north=south+1,east=west+1;
   const full=s<=south&&w<=west&&n>=north&&e>=east;
   cells.push({group,south,west,north,east,count:d.count,coverage:full?'full':'partial'});
   upper+=d.count;if(full)lower+=d.count;
  }
  return freeze({cells,lower,upper,exact:lower===upper,scope:'whole-cell-counts'});
 }
 // Index rows are candidates, not current place metadata. Resolve selected
 // ID against the same pinned V3 release before showing actual details.
 async function resolve(candidate,signal){
  check(candidate&&idOK(candidate.id),'discovery_candidate');
  const hit=await data.resolve(candidate.id,signal),row=hit?.record;
  check(row&&row.province_code===candidate.province&&row.type===candidate.kind,'discovery_candidate_mismatch');
  if(Object.hasOwn(candidate,'key'))check(normalize(row.name.slice('Sentetik '.length))===candidate.key,'discovery_candidate_mismatch');
  else check(row.lat===candidate.lat&&row.lon===candidate.lon,'discovery_candidate_mismatch');
  return hit;
 }
 return Object.freeze({index:root,search,bbox,corridor,rankedCorridor,overview,resolve});
}
globalThis.AtlasDiscoveryReader=Object.freeze({open});
})();
