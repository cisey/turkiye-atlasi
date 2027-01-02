import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class LodgingCandidateContractTests(unittest.TestCase):
    def test_candidate_contract_and_route_guard(self):
        html = (ROOT / "yerel-atlas.html").read_text(encoding="utf-8")
        self.assertIn("const LODGING_ARCHIVE_VIEW_ENABLED=true;", html)
        self.assertIn("r.kind==='konaklama'||typeof r.key", html)
        self.assertIn("if(!routePointEligible(r))return;", html)
        self.assertIn("const hit=routePointEligible(r)?nearest", html)
        self.assertIn("const kinds=k==='all'?enabledKinds(journeyMode)", html)
        start = html.index("const LODGING_TYPES=")
        end = html.index("let rows=", start)
        declarations = html[start:end]
        start = html.index("async function checkedLodgingPackage")
        end = html.index("async function getSourceDoc", start)
        validation = html[start:end]
        start = html.index("function sourceRating")
        end = html.index("function decisionMatches", start)
        ratings = html[start:end]
        start = html.index("function adaptLodgingCandidates")
        end = html.index("function adapt(docs", start)
        adapter = html[start:end]
        # The same production function bodies run against entirely synthetic input.
        js = """const assert=require('node:assert/strict'), crypto=require('node:crypto').webcrypto;
const {createHash}=require('node:crypto');
const config={provinces:Array.from({length:81},(_,i)=>({name:'Fixture '+i}))};
const types={gezi:'Gezi',lezzet:'Yemek',fuel:'Yakıt',charge:'Şarj',konaklama:'Konaklama'};
let LODGING_ARCHIVE_VIEW_ENABLED=true, journeyMode=false;
const LODGING_CANDIDATES={sourceRevision:'a'.repeat(40),count:81};
const revision=()=>LODGING_CANDIDATES.sourceRevision;
""" + declarations + ratings + validation + adapter + r"""
function fixture(){
 const docs={};
 for(let i=0;i<81;i++){
  docs['konaklama-'+String(i+1).padStart(2,'0')+'.json']=JSON.stringify({
   format:'private-lr-lodging-v1',province:config.provinces[i].name,revision:LODGING_CANDIDATES.sourceRevision,
   records:[{id:'private:'+String(i).padStart(64,'0'),name:'Fixture & Test',district:'District',type:'otel',rating:4.5,reviews:30,official_stars:null,source_lat:40,source_lon:33,quality_status:'lexical_consistent_candidate'}]});
 }
 return {format:'lr-lodging-public-v1',docs};
}
function pack(doc){const b=new TextEncoder().encode(JSON.stringify(doc));LODGING_CANDIDATES.bytes=b.byteLength;LODGING_CANDIDATES.sha256=createHash('sha256').update(b).digest('hex');return b}
function change(doc,i,fn){const k='konaklama-'+String(i+1).padStart(2,'0')+'.json';const v=JSON.parse(doc.docs[k]);fn(v);doc.docs[k]=JSON.stringify(v)}
(async()=>{
 const same=pack(fixture()), data=await checkedLodgingPackage(same);
 assert.equal(data.size,81);
 const r=adaptLodgingCandidates([data],'Fixture 0',true).result[0];
 assert.equal(r.lat,null);assert.equal(r.lon,null);assert.equal(r.sourceLat,40);assert.equal(r.routeEligible,false);assert.equal(routePointEligible(r),false);
 assert.equal(r.ref[2],LODGING_CANDIDATES.sourceRevision);assert.equal(r.mapTarget.kind,'search');assert(r.mapTarget.url.includes('Fixture%20%26%20Test'));assert.equal(r.rating,4.5);
 assert(!enabledKinds(true).includes('konaklama'));assert(enabledKinds(false).includes('konaklama'));
 assert.throws(()=>adaptLodgingCandidates([data],'Fixture 0',false));
 journeyMode=true;assert.throws(()=>adaptLodgingCandidates([data],'Fixture 0',true));journeyMode=false;
 const tampered=same.slice();tampered[0]^=1;await assert.rejects(()=>checkedLodgingPackage(tampered));
 for(const mutate of [
  d=>{delete d.docs['konaklama-01.json']},
  d=>change(d,1,v=>{v.province='Fixture 0'}),
  d=>change(d,1,v=>{v.revision='b'.repeat(40)}),
  d=>change(d,1,v=>{v.records[0].id='private:'+String(0).padStart(64,'0')}),
  d=>change(d,1,v=>{v.records[0].type='yurt'}),
  d=>change(d,1,v=>{v.records[0].source_lat=90}),
  d=>change(d,1,v=>{v.records[0].rating=8})
 ]){const d=fixture();mutate(d);await assert.rejects(()=>checkedLodgingPackage(pack(d)))}
 LODGING_ARCHIVE_VIEW_ENABLED=false;assert(!enabledKinds().includes('konaklama'));await assert.rejects(()=>checkedLodgingPackage(pack(fixture())));
})().catch(e=>{console.error(e);process.exit(1)});
"""
        result = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == '__main__':
    unittest.main()
