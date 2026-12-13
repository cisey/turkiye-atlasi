import json
import tempfile
import unittest
from pathlib import Path
from scripts.source_ingestion import revision, prepare_reference, review_snapshot
from scripts.publication_policy import load_policy
from scripts.spatial_review import SpatialReview

ROOT=Path(__file__).resolve().parents[1]
FIX=json.loads((ROOT/"tests/fixtures/ingestion-v1.json").read_text(encoding="utf-8"))
def rect(x1,y1,x2,y2):
    return {"type":"Polygon","coordinates":[[[x1,y1],[x2,y1],[x2,y2],[x1,y2],[x1,y1]]]}
def row(sid,geom,parent=None):
    return {"id":sid,"geometry":geom,"parent_id":parent}
class SpatialIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        ref,self.ref_rev=self.write("ref",FIX["reference"])
        self.ref=prepare_reference(ref,self.ref_rev)
        self.policy=load_policy((ROOT/"docs/contracts/publication-v1.json").read_bytes())
        self.doc={"provinces":[row("41",rect(29.5,40.5,30.0,41.0)),row("54",rect(30.0,40.5,31.0,41.0))],
                  "districts":[row("demo-41-izmit",rect(29.5,40.5,30.0,41.0),"41"),
                               row("demo-54-adapazari",rect(30.0,40.5,31.0,41.0),"54")]}
        self.spatial=SpatialReview(*self.write("boundary",self.doc))
    def write(self,name,data):
        raw=json.dumps(data,ensure_ascii=False).encode()
        p=self.path/(name+".json")
        p.write_bytes(raw)
        return p,revision(raw)
    def review(self,rows,spatial=True):
        p,rev=self.write("rows",rows)
        return review_snapshot("gezi_main",p,rev,self.ref,self.ref_rev,{},"sha256:"+"a"*64,
            self.policy,as_of="2026-12-13",spatial=self.spatial if spatial else None)
    def test_match_and_dependency(self):
        result=self.review([FIX["gezi_main"][0]])
        candidate=result["review_candidates"][0]
        self.assertEqual(candidate["spatial_status"],"spatial_match")
        self.assertIn({"source":"demo_boundary","revision":self.spatial.revision,"field":"geometry"},candidate["lineage"]["lat"])
        self.assertFalse(candidate["permission"]["declared_permissions_pass"])
        self.assertFalse(candidate["publication_approved"])
    def test_outside(self):
        result=self.review([dict(FIX["gezi_main"][0],lon=29.3)])
        self.assertEqual(result["rejected"],[{"row_index":0,"reason":"province_outside"}])
    def test_wrong_province(self):
        result=self.review([dict(FIX["gezi_main"][0],lon=30.4)])
        self.assertEqual(result["rejected"][0]["reason"],"province_mismatch")
    def test_missing_district_derived_with_coordinates(self):
        candidate=self.review([FIX["gezi_main"][1]])["review_candidates"][0]
        self.assertEqual(candidate["district_status"],"missing_district")
        self.assertEqual(candidate["spatial_status"],"district_derived")
        self.assertEqual(candidate["record"]["district_id"],"demo-54-adapazari")
        self.assertIn("raw.lat",{d["field"] for d in candidate["lineage"]["district_id"]})
        self.assertIn({"source":"demo_reference","revision":self.ref_rev,"field":"raw.district_id"},candidate["lineage"]["district_id"])
    def test_boundary_not_autoaccepted(self):
        result=self.review([dict(FIX["gezi_main"][0],lon=30.0)])
        self.assertEqual(result["rejected"][0]["reason"],"province_ambiguous")
    def test_missing_checker_explicit(self):
        candidate=self.review([FIX["gezi_main"][0]],spatial=False)["review_candidates"][0]
        self.assertEqual(candidate["spatial_status"],"not_checked")
    def test_unverified_district_reference(self):
        self.doc["districts"][1]["id"]="demo-unknown"
        self.spatial=SpatialReview(*self.write("changed_boundary",self.doc))
        self.assertEqual(self.review([FIX["gezi_main"][1]])["rejected"][0]["reason"],"spatial_reference_unverified")

    def test_batch_keeps_spatial_rejection(self):
        from scripts.review_batch import build_review
        p,rev=self.write("outside_batch",[dict(FIX["gezi_main"][0],lon=29.3)])
        r=build_review([{"dataset":"gezi_main","path":p,"revision":rev}],
                       self.ref,self.ref_rev,{},"sha256:"+"a"*64,self.policy,
                       as_of="2026-12-13",spatial=self.spatial)
        self.assertEqual(r["rejected"],1)
        self.assertEqual(r["snapshots"][0]["rejection_reasons"],{"province_outside":1})
        self.assertEqual(r["published_records"],0)
