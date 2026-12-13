import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.source_ingestion import revision, prepare_reference, load_bindings
from scripts.publication_policy import load_policy
from scripts.review_batch import build_review, write_review_batch

ROOT=Path(__file__).resolve().parents[1]
FIX=json.loads((ROOT/"tests/fixtures/ingestion-v1.json").read_text(encoding="utf-8"))
TODAY="2026-12-13"
class ReviewBatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        p,self.ref_rev=self.file("ref",FIX["reference"])
        self.ref=prepare_reference(p,self.ref_rev)
        self.policy=load_policy((ROOT/"docs/contracts/publication-v1.json").read_bytes())
        self.specs=[self.spec(k,k,FIX[k]) for k in FIX["expected"]]
        bindings=[]
        for dataset,kind,ids in (("fuel","akaryakit",["a"]),("charge","sarj",["b","c"])):
            rev=next(x["revision"] for x in self.specs if x["dataset"]==dataset)
            for i,key in enumerate(ids):
                bindings.append({"dataset":dataset,"revision":rev,"row_index":i,"kind":kind,"station_id":"demo-station-"+key*32})
        p,self.bind_rev=self.file("bindings",bindings)
        self.bindings=load_bindings(p,self.bind_rev)
        self.out=self.root/"review-summary.json"
    def file(self,name,data):
        raw=json.dumps(data,ensure_ascii=False,sort_keys=True).encode()
        p=self.root/(name+".json")
        p.write_bytes(raw)
        return p,revision(raw)
    def spec(self,name,dataset,data):
        p,rev=self.file(name,data)
        return {"dataset":dataset,"path":p,"revision":rev}
    def build(self,specs):
        return build_review(specs,self.ref,self.ref_rev,self.bindings,self.bind_rev,self.policy,as_of=TODAY)
    def write(self,specs):
        return write_review_batch(self.out,specs,self.ref,self.ref_rev,self.bindings,self.bind_rev,self.policy,as_of=TODAY)
    def test_golden_batch(self):
        r=self.build(self.specs)
        self.assertEqual((r["total"],r["review_only"],r["rejected"],r["duplicate_quarantine"]),(11,6,5,0))
        self.assertEqual(r["permission_denied_review"],6)
        self.assertFalse(r["publication_approved"])
        self.assertEqual(r["published_records"],0)
    def test_gezi_cross_file_duplicate_invalid_too(self):
        a=dict(FIX["gezi_main"][0])
        b=dict(a,lat=None)
        r=self.build([self.spec("a","gezi_main",[a]),self.spec("b","gezi_other",[b])])
        self.assertEqual(r["duplicate_identity_groups"],1)
        self.assertEqual(r["duplicate_quarantine"],2)
        self.assertEqual(r["review_only"],0)
        self.assertEqual(r["snapshots"][1]["rejection_reasons"],{"duplicate_also_invalid_coordinate":1})
    def test_lezzet_hex_duplicates_across_provinces(self):
        a=dict(FIX["lezzet"]["I"][0])
        b=dict(a,id="0xa:0xb",c="İzmit")
        r=self.build([self.spec("a","lezzet",{"schema_version":2,"il":"Sakarya","I":[a]}),
                      self.spec("b","lezzet",{"schema_version":2,"il":"Kocaeli","I":[b]})])
        self.assertEqual(r["duplicate_quarantine"],2)
    def test_station_duplicate_binding_quarantined(self):
        spec=next(x for x in self.specs if x["dataset"]=="charge")
        self.bindings[("charge",spec["revision"],1)]["station_id"]="demo-station-"+"b"*32
        r=self.build([spec])
        self.assertEqual(r["duplicate_quarantine"],2)
        self.assertEqual(r["rejected"],1)
    def test_distinct_stations_same_coordinate_not_merged(self):
        r=self.build([x for x in self.specs if x["dataset"]=="charge"])
        self.assertEqual(r["review_only"],2)
        self.assertEqual(r["duplicate_quarantine"],0)
    def test_duplicate_snapshot_aborts(self):
        with self.assertRaisesRegex(ValueError,"duplicate_snapshot"):
            self.build([self.specs[0],self.specs[0]])
    def test_report_no_raw_records(self):
        report=self.write(self.specs)
        raw=self.out.read_text()
        self.assertEqual(json.loads(raw),report)
        for value in ("Sentetik Müze","demo-gez-1","0xa:0xb","demo-station-","Sentetik Marka"):
            self.assertNotIn(value,raw)
        self.assertEqual(list(self.root.glob(".review-*.tmp")),[])
    def test_tamper_preserves_previous(self):
        self.write(self.specs)
        previous=self.out.read_bytes()
        self.specs[0]["path"].write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError,"snapshot_revision_mismatch"):
            self.write(self.specs)
        self.assertEqual(self.out.read_bytes(),previous)
    def test_replace_failure_preserves_previous(self):
        self.write(self.specs)
        previous=self.out.read_bytes()
        with patch("scripts.review_batch.os.replace",side_effect=OSError("test")):
            with self.assertRaises(OSError):
                self.write(self.specs[:1])
        self.assertEqual(self.out.read_bytes(),previous)
        self.assertEqual(list(self.root.glob(".review-*.tmp")),[])
    def test_successful_replace(self):
        self.write(self.specs)
        result=self.write(self.specs[:1])
        self.assertEqual(json.loads(self.out.read_bytes()),result)
        self.assertEqual(result["total"],3)
