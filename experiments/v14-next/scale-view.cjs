'use strict';
/* Staged isolated V14C view helpers, synthetic page only. No external services. */
function validateRows(rows){
 if(!Array.isArray(rows)||rows.length>250)throw Error('page_bound');
 const seen=new Set();
 for(const r of rows){
  if(!r||typeof r.id!=='string'||!/^synthetic:place:[a-f0-9]{32}$/.test(r.id)||seen.has(r.id)||r.synthetic!==true||r.publication_approved!==false||typeof r.name!=='string'||!r.name.startsWith('Sentetik ')||[...r.name].length>512||r.name!==r.name.trim()||/\p{C}/u.test(r.name)||!Number.isFinite(r.lat)||r.lat<35||r.lat>43||!Number.isFinite(r.lon)||r.lon<25||r.lon>46)throw Error('record_scope');
  seen.add(r.id);
 }
}

function normalize(s){return s.toLocaleLowerCase('tr').normalize('NFD').replace(/\p{M}/gu,'').replaceAll('ı','i').trim()}

function searchPage(rows,query){
 validateRows(rows);
 if(typeof query!=='string'||query.length>120)throw Error('query_bound');
 const key=normalize(query);
 return rows.filter(r=>normalize(r.name).includes(key));
}

function viewportClusters(rows,bounds,grid=8){
 validateRows(rows);
 if(!bounds||!['south','north','west','east'].every(k=>Number.isFinite(bounds[k]))||bounds.south<35||bounds.north>43||bounds.west<25||bounds.east>46||bounds.south>=bounds.north||bounds.west>=bounds.east||!Number.isInteger(grid)||grid<1||grid>16)throw Error('viewport_bounds');
 const groups=new Map();
 for(const r of rows){
  if(r.lat<bounds.south||r.lat>bounds.north||r.lon<bounds.west||r.lon>bounds.east)continue;
  const y=Math.min(grid-1,Math.floor((r.lat-bounds.south)/(bounds.north-bounds.south)*grid));
  const x=Math.min(grid-1,Math.floor((r.lon-bounds.west)/(bounds.east-bounds.west)*grid));
  const k=y*grid+x,g=groups.get(k)||{cell:k,lat:0,lon:0,ids:[]};
  g.lat+=r.lat;g.lon+=r.lon;g.ids.push(r.id);groups.set(k,g);
 }
 return [...groups.values()].sort((a,b)=>a.cell-b.cell).map(g=>({cell:g.cell,lat:g.lat/g.ids.length,lon:g.lon/g.ids.length,count:g.ids.length,ids:g.ids.slice().sort()}));
}

function selfTest(){
 const check=(x,msg)=>{if(!x)throw Error(msg)};
 const fails=(fn,msg)=>{try{fn()}catch(e){check(e.message===msg,'unexpected '+e.message);return}throw Error('expected '+msg)};
 const row=(i,name,lat,lon)=>({id:'synthetic:place:'+i.toString(16).padStart(32,'0'),name:'Sentetik '+name,lat,lon,synthetic:true,publication_approved:false});
 const data=Array.from({length:250},(_,i)=>row(i+1,i===0?'İzmit Çeşme':i===1?'IZMIT çeşme':'Ölçek '+i,35+(i%9),25+(i%22)));
 const view={south:35,north:43,west:25,east:46};
 check(searchPage(data,'izmit cesme').length===2,'Turkish search');
 check(searchPage(data,'').length===250,'empty search');
 check(searchPage(data,'no result').length===0,'no matches');
 check(viewportClusters(data,view).reduce((s,g)=>s+g.count,0)===250,'coverage');
 const small={south:35,north:36,west:25,east:26};
 const expected=data.filter(r=>r.lat>=35&&r.lat<=36&&r.lon>=25&&r.lon<=26).map(r=>r.id).sort();
 check(JSON.stringify(viewportClusters(data,small).flatMap(g=>g.ids).sort())===JSON.stringify(expected),'viewport filter');
 const colocated=[row(1,'A',40,30),row(2,'B',40,30)];
 const cl=viewportClusters(colocated,view);
 check(cl.length===1&&cl[0].count===2&&cl[0].ids.length===2,'distinct same-coordinate identities');
 fails(()=>searchPage([...data,data[0]],''),'page_bound');
 fails(()=>searchPage([data[0],data[0]],''),'record_scope');
 fails(()=>searchPage([{...data[0],publication_approved:true}],''),'record_scope');
 fails(()=>viewportClusters(data,{...view,north:35}),'viewport_bounds');
 fails(()=>searchPage(data,'x'.repeat(121)),'query_bound');
 for(const ch of ['\u202e','\u007f','\u0080','\u200b'])fails(()=>searchPage([{...data[0],name:'Sentetik '+ch+'A'}],''),'record_scope');
 check(searchPage([{...data[0],name:'Sentetik '+'😀'.repeat(400)}],'').length===1,'Unicode code point length');
 return 'SCALE VIEW MODEL PASS (16 assertions)';
}

const api=Object.freeze({searchPage,viewportClusters});
if(typeof module!=='undefined'&&module.exports){module.exports=api;if(require.main===module)console.log(selfTest())}
else globalThis.AtlasScaleView=api;
