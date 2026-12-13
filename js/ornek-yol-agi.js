/* Fixed synthetic directed network, not actual road data. */
(function(root){
'use strict';
const N={A:{lat:40.76,lon:29.94},B:{lat:40.76,lon:29.99},C:{lat:40.76,lon:30.04},
 S:{lat:40.7605,lon:29.99},D:{lat:40.79,lon:30.04},E:{lat:40.79,lon:29.99}};
const E=[['A','B',4500],['B','C',4500],['C','D',3400],['D','E',4500],['E','S',3400],['S','B',100]];
function shortest(start,end){
 if(!Object.hasOwn(N,start)||!Object.hasOwn(N,end))throw Error('demo_node');
 const dist=new Map([[start,0]]),prev=new Map(),unvisited=new Set(Object.keys(N));
 while(unvisited.size){
  const next=[...unvisited].sort((a,b)=>(dist.get(a)??Infinity)-(dist.get(b)??Infinity))[0];
  const d=dist.get(next);if(d===undefined)break;unvisited.delete(next);
  if(next===end){const nodes=[end];while(nodes[0]!==start)nodes.unshift(prev.get(nodes[0]));return {distance_m:d,nodes}}
  for(const [a,b,w] of E)if(a===next&&unvisited.has(b)&&d+w<(dist.get(b)??Infinity)){dist.set(b,d+w);prev.set(b,next)}
 }
 return null;
}
function scenario(contract){
 const base=shortest('A','C'),to=shortest('A','S'),back=shortest('S','C');
 const near=contract.proximity(base.nodes.map(k=>N[k]),N.S);
 return {base_m:base.distance_m,via_m:to.distance_m+back.distance_m,extra_m:to.distance_m+back.distance_m-base.distance_m,
 geometry_offset_m:near.geometry_offset_m,base_nodes:base.nodes,via_nodes:[...to.nodes,...back.nodes.slice(1)],synthetic:true,access_verified:false};
}
const api=Object.freeze({shortest,scenario});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AtlasDemoRoad=api;
})(globalThis);
