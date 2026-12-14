/* Release-bound synthetic corridor sidecar; no real road or location claims. */
(() => {
'use strict';
const FORMAT='atlas-synthetic-corridor-v1',HEX=/^[a-f0-9]{64}$/,KINDS=['gezi','lezzet','akaryakit','sarj'],SCALE=100000,MAX_BYTES=256*1024,R=6371.0088;
const check=(ok,msg)=>{if(!ok)throw Error(msg)};
const codeOK=x=>typeof x==='string'&&/^(0[1-9]|[1-7][0-9]|8[01])$/.test(x);
const exact=(x,fields)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===fields.length&&fields.every(k=>Object.hasOwn(x,k));
const rad=x=>x*Math.PI/180;
const key=p=>p.slice(0,4).join(':');
function validate(doc,index){
 check(exact(doc,['format','synthetic','publication_approved','release','count','pages'])&&doc.format===FORMAT&&doc.synthetic===true&&doc.publication_approved===false&&doc.release===index.release&&doc.count===index.count&&Array.isArray(doc.pages)&&doc.pages.length<=10000,'corridor_schema');
 const counts=new Map(),seen=new Set();let total=0;
 for(const p of doc.pages){
  check(Array.isArray(p)&&p.length===9,'corridor_page');
  const [code,kind,district,n,count,s,w,t,e]=p;
  check(codeOK(code)&&Object.hasOwn(index.provinces,code)&&KINDS.includes(kind)&&typeof district==='string'&&new RegExp('^demo-'+code+'-[1-4]$').test(district)&&Number.isInteger(n)&&n>=0&&n<10000&&Number.isInteger(count)&&count>0&&count<=250&&[s,w,t,e].every(Number.isInteger)&&s>=35*SCALE&&t<=43*SCALE&&w>=25*SCALE&&e<=46*SCALE&&s<=t&&w<=e,'corridor_page');
  check(!seen.has(key(p)),'corridor_duplicate');seen.add(key(p));
  counts.set(code,(counts.get(code)||0)+count);total+=count;
 }
 check(total===index.count&&Object.entries(index.provinces).every(([code,d])=>counts.get(code)===d.count),'corridor_count');
 return Object.freeze(doc.pages.map(p=>Object.freeze(p.slice())));
}
async function open(bytes,index,expectedDigest){
 // This pin must come from a trusted build, not from the downloaded sidecar.
 check(bytes instanceof Uint8Array&&bytes.length>0&&bytes.length<=MAX_BYTES&&typeof expectedDigest==='string'&&HEX.test(expectedDigest)&&globalThis.crypto?.subtle,'corridor_pin');
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 check(digest===expectedDigest,'corridor_digest');
 return validate(AtlasScaleReader.parseJSON(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),index);
}
function select(pages,points,radius,kind='',excluded=[]){
 check(Array.isArray(pages)&&Array.isArray(points)&&points.length>=2&&points.length<=12&&points.every(p=>p&&Number.isFinite(p.lat)&&p.lat>=35&&p.lat<=43&&Number.isFinite(p.lon)&&p.lon>=25&&p.lon<=46)&&[2,5,10,25].includes(radius)&&(!kind||KINDS.includes(kind))&&Array.isArray(excluded)&&excluded.length<=4,'corridor_selection');
 const lat0=points.reduce((s,p)=>s+p.lat,0)/points.length;
 // Same local equirectangular approximation as the journey preview.
 const dy=radius/(R*Math.PI/180),dx=dy/Math.cos(rad(lat0)),segments=[];
 for(let i=1;i<points.length;i++){
  const a=points[i-1],b=points[i];
  segments.push([Math.min(a.lat,b.lat)-dy,Math.min(a.lon,b.lon)-dx,Math.max(a.lat,b.lat)+dy,Math.max(a.lon,b.lon)+dx]);
 }
 const excludedKeys=new Set(excluded),hits=[];
 for(const p of pages){
  if(kind&&p[1]!==kind)continue;
  if(excludedKeys.has(key(p)))continue;
  const s=p[5]/SCALE,w=p[6]/SCALE,n=p[7]/SCALE,e=p[8]/SCALE;
  const segment=segments.findIndex(b=>s<=b[2]&&n>=b[0]&&w<=b[3]&&e>=b[1]);
  if(segment>=0)hits.push({p,segment});
 }
 hits.sort((a,b)=>a.segment-b.segment||key(a.p).localeCompare(key(b.p)));
 const limit=4-excludedKeys.size,selected=hits.slice(0,limit).map(h=>h.p);
 return Object.freeze({selected:Object.freeze(selected),candidatePages:hits.length,omittedPages:hits.length-selected.length,selectedRecords:selected.reduce((sum,p)=>sum+p[4],0),complete:false});
}
async function load(index,pin,signal){
 check(typeof pin==='string'&&/^[a-f0-9]{64}:[a-f0-9]{64}$/.test(pin),'corridor_pin');
 const [release,digest]=pin.split(':');check(release===index.release,'corridor_release');
 const controller=new AbortController(),abort=()=>controller.abort(signal?.reason);
 if(signal?.aborted)abort();else signal?.addEventListener('abort',abort,{once:true});
 const timer=setTimeout(()=>controller.abort(Error('corridor_timeout')),15000);
 try{
  const response=await fetch(new URL('./scale-preview-data/corridor-index.json',location.href),{cache:'no-cache',redirect:'error',signal:controller.signal});
  check(response.ok,'corridor_http_'+response.status);
  const reader=response.body?.getReader();check(reader,'corridor_body');
  const chunks=[];let size=0;
  try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;check(size<=MAX_BYTES,'corridor_index_budget');chunks.push(value)}}finally{reader.cancel().catch(()=>{})}
  const bytes=new Uint8Array(size);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length}
  if(controller.signal.aborted)throw controller.signal.reason;
  return await open(bytes,index,digest);
 }finally{clearTimeout(timer);signal?.removeEventListener('abort',abort)}
}
globalThis.AtlasCorridor=Object.freeze({open,select,key,load});
})();
