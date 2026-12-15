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
// Minimum Euclidean distance from a closed segment to a closed rectangle.
// Intersection uses a slab test; otherwise a closest pair is an endpoint
// or a rectangle corner. Degenerate segments and point rectangles work too.
const EPS=1e-8;
function pointSegment(p,a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;
 const t=den?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/den)):0;
 return {distance:Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy),t};
}
function segmentBox(a,b,box){
 const [w,s,e,n]=box;
 let lo=0,hi=1;
 for(let axis=0;axis<2;axis++){
  const min=box[axis],max=box[axis+2],d=b[axis]-a[axis];
  if(d===0){if(a[axis]<min||a[axis]>max){lo=1;hi=0;break}continue}
  const u=(min-a[axis])/d,v=(max-a[axis])/d;
  lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v));
 }
 if(lo<=hi)return {distance:0,t:lo};
 const pointBox=p=>Math.hypot(Math.max(w-p[0],0,p[0]-e),Math.max(s-p[1],0,p[1]-n));
 let best={distance:pointBox(a),t:0};
 const last=pointBox(b);if(last<best.distance)best={distance:last,t:1};
 for(const corner of [[w,s],[w,n],[e,s],[e,n]]){
  const hit=pointSegment(corner,a,b);if(hit.distance<best.distance)best=hit;
 }
 return best;
}
function candidates(pages,points,radius,kind='',excluded=[]){
 check(Array.isArray(pages)&&Array.isArray(points)&&points.length>=2&&points.length<=12&&points.every(p=>p&&Number.isFinite(p.lat)&&p.lat>=35&&p.lat<=43&&Number.isFinite(p.lon)&&p.lon>=25&&p.lon<=46)&&[2,5,10,25].includes(radius)&&(!kind||KINDS.includes(kind))&&Array.isArray(excluded)&&excluded.length<=4&&new Set(excluded).size===excluded.length,'corridor_selection');
 const lat0=points.reduce((s,p)=>s+p.lat,0)/points.length,lon0=points.reduce((s,p)=>s+p.lon,0)/points.length;
 const kx=R*Math.PI/180*Math.cos(rad(lat0)),ky=R*Math.PI/180;
 const xy=(lat,lon)=>[(lon-lon0)*kx,(lat-lat0)*ky];
 const line=points.map(p=>xy(p.lat,p.lon)),segments=[];
 let along=0;
 for(let i=1;i<line.length;i++){
  const a=line[i-1],b=line[i],length=Math.hypot(b[0]-a[0],b[1]-a[1]);
  segments.push({a,b,along,length});along+=length;
 }
 const excludedKeys=new Set(excluded),hits=[];
 for(const p of pages){
  if((kind&&p[1]!==kind)||excludedKeys.has(key(p)))continue;
  const [w,s]=xy(p[5]/SCALE,p[6]/SCALE),[e,n]=xy(p[7]/SCALE,p[8]/SCALE);
  let best=null;
  for(const seg of segments){
   const h=segmentBox(seg.a,seg.b,[w,s,e,n]),at=seg.along+h.t*seg.length;
   if(h.distance<=radius+EPS&&(!best||h.distance<best.distance||(h.distance===best.distance&&at<best.along)))best={distance:h.distance,along:at};
  }
  // Smaller rectangles are a better heuristic than broad overlapping ones.
  // This is not a guarantee that a page contains a nearby record.
  if(best)hits.push({p,...best,area:(e-w)*(n-s)});
 }
 hits.sort((a,b)=>a.distance-b.distance||a.area-b.area||a.along-b.along||key(a.p).localeCompare(key(b.p)));
 return Object.freeze(hits.map(h=>h.p));
}
function select(pages,points,radius,kind='',excluded=[]){
 const hits=candidates(pages,points,radius,kind,excluded);
 const selected=hits.slice(0,4-excluded.length);
 return Object.freeze({selected:Object.freeze(selected),candidatePages:hits.length,omittedPages:hits.length-selected.length,selectedRecords:selected.reduce((sum,p)=>sum+p[4],0),complete:false});
}
// Stateless continuation over one immutable candidate order. Four pages per
// batch, not four for the entire search. Caller must bind order to one query.
function batch(ordered,offset=0){
 check(Array.isArray(ordered)&&Object.isFrozen(ordered)&&Number.isInteger(offset)&&offset>=0&&offset<=ordered.length,'corridor_cursor');
 const selected=ordered.slice(offset,offset+4),next=offset+selected.length;
 return Object.freeze({selected:Object.freeze(selected),next,remaining:ordered.length-next,done:next===ordered.length,selectedRecords:selected.reduce((sum,p)=>sum+p[4],0)});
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
globalThis.AtlasCorridor=Object.freeze({open,select,key,load,candidates,batch});
})();
