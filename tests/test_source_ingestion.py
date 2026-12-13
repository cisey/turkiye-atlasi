import json
import tempfile
import unittest
from pathlib import Path
from scripts.source_ingestion import (revision, read_snapshot, prepare_reference,
    load_bindings, review_snapshot, summarize)
from scripts.publication_policy import load_policy

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/ingestion-v1.json").read_text(encoding="utf-8"))
TODAY="2026-12-13"

class IngestionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.policy=load_policy((ROOT/"docs/contracts/publication-v1.json").read_bytes())
        self.files={k:self.write(k,v) for k,v in FIXTURE.items() if k!="expected"}
        self.ref_rev=self.files["reference"][1]
        self.reference=prepare_reference(*self.files["reference"])
        bindings=[]
        for dataset,kind,ids in (("fuel","akaryakit",["a"]),("charge","sarj",["b","c"])):
            for i,key in enumerate(ids):
                bindings.append({"dataset":dataset,"revision":self.files[dataset][1],"row_index":i,
                                 "kind":kind,"station_id":"demo-station-"+key*32})
        path,self.bindings_rev=self.write("bindings",bindings)
        self.bindings=load_bindings(path,self.bindings_rev)
    def write(self,name,obj):
        raw=json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()
        p=self.root/(name+".json")
        p.write_bytes(raw)
        return p,revision(raw)
    def review(self,dataset,file=None):
        p,rev=self.files[dataset] if file is None else file
        return review_snapshot(dataset,p,rev,self.reference,self.ref_rev,self.bindings,self.bindings_rev,self.policy,as_of=TODAY)
    def test_golden_counts_all_sources(self):
        for dataset,expected in FIXTURE["expected"].items():
            with self.subTest(dataset=dataset):
                result=summarize(self.review(dataset))
                self.assertEqual({k:result[k] for k in expected},expected)
                self.assertEqual(result["permission_denied_candidates"],expected["review_candidates"])
                self.assertFalse(result["publication_approved"])
    def test_gezi_missing_district_preserved(self):
        r=self.review("gezi_main")["review_candidates"][1]
        self.assertIsNone(r["record"]["district_id"])
        self.assertIsNone(r["record"]["district_name"])
        self.assertEqual(r["district_status"],"missing_district")
        self.assertEqual(r["record"]["province_code"],"54")
    def test_gezi_golden_record_and_origin(self):
        r=self.review("gezi_main")["review_candidates"][0]
        self.assertEqual(r["record"],{"id":"gezi_atlasi:demo-gez-1","source":"gezi_atlasi","source_id":"demo-gez-1","name":"Sentetik Müze","province_code":"41","district_id":"demo-41-izmit","district_name":"İzmit","lat":40.76,"lon":29.94,"type":"gezi","category":"Müze"})
        self.assertEqual(r["row_origin"],{"dataset":"gezi_main","revision":self.files["gezi_main"][1],"row_index":0})
        self.assertNotIn("rating",r["record"])
    def test_lezzet_hex_and_root_province(self):
        r=self.review("lezzet")["review_candidates"][0]
        self.assertEqual(r["record"]["source_id"],"0xa:0xb")
        self.assertEqual(r["raw_field_map"]["province_code"],"$root.il")
        self.assertEqual(r["record"]["province_code"],"54")
        self.assertNotIn("review_count",r["record"])
        self.assertIn("unknown_district",[x["reason"] for x in self.review("lezzet")["rejected"]])
    def test_station_same_coordinates_distinct_and_missing_binding(self):
        r=self.review("charge")
        a,b=r["review_candidates"]
        self.assertNotEqual(a["record"]["id"],b["record"]["id"])
        self.assertEqual(a["record"]["lat"],b["record"]["lat"])
        self.assertEqual(r["rejected"],[{"row_index":2,"reason":"station_identity_unresolved"}])
    def test_revision_bound_station_mapping(self):
        rows=list(FIXTURE["fuel"])
        changed=[dict(rows[0],m="Sentetik Yeni")]
        r=self.review("fuel",self.write("changed",changed))
        self.assertEqual(r["rejected"][0]["reason"],"station_identity_unresolved")
    def test_all_output_fields_have_policy_dependencies(self):
        for dataset in FIXTURE["expected"]:
            for r in self.review(dataset)["review_candidates"]:
                self.assertEqual(set(r["record"]),set(r["lineage"]))
                self.assertTrue(all(r["lineage"].values()))
                self.assertFalse(r["publication_approved"])
                self.assertFalse(r["permission"]["provenance_verified"])
        r=self.review("gezi_main")["review_candidates"][0]
        self.assertEqual({x["source"] for x in r["lineage"]["district_id"]},{"gezi_atlasi","tga_district"})
    def test_snapshot_tamper_fails_before_parse(self):
        p,rev=self.files["gezi_main"]
        p.write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError,"snapshot_revision_mismatch"):
            self.review("gezi_main")
    def test_duplicate_key_and_nonfinite_rejected(self):
        for raw,reason in ((b'{"a":1,"a":2}',"duplicate_json_key"),(b'[NaN]',"nonfinite_json")):
            p=self.root/"invalid.json"
            p.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,reason):
                read_snapshot(p,revision(raw))
    def test_bad_lezzet_root(self):
        with self.assertRaisesRegex(ValueError,"lezzet_schema"):
            self.review("lezzet",self.write("bad",{"schema_version":True,"I":[],"il":"Sakarya"}))
    def test_real_name_rejected(self):
        rows=[dict(FIXTURE["gezi_main"][0],name="Real name")]
        r=self.review("gezi_main",self.write("real",rows))
        self.assertEqual(r["rejected"][0]["reason"],"fixture_name_required")
    def test_duplicate_binding_rejected(self):
        row={"dataset":"fuel","revision":self.files["fuel"][1],"row_index":0,"kind":"akaryakit","station_id":"demo-station-"+"a"*32}
        p,rev=self.write("duplicates",[row,row])
        with self.assertRaisesRegex(ValueError,"binding_duplicate"):
            load_bindings(p,rev)

    def test_blank_lezzet_category_preserved(self):
        doc={"schema_version":2,"il":"Sakarya","I":[dict(FIXTURE["lezzet"]["I"][0],t="")]}
        r=self.review("lezzet",self.write("blank_category",doc))
        self.assertEqual(r["rejected"],[])
        self.assertIsNone(r["review_candidates"][0]["record"]["category"])
        self.assertFalse(r["review_candidates"][0]["publication_approved"])

    def test_nontext_lezzet_category_rejected(self):
        for category in (None,123,[]):
            doc={"schema_version":2,"il":"Sakarya","I":[dict(FIXTURE["lezzet"]["I"][0],t=category)]}
            r=self.review("lezzet",self.write("bad_category",doc))
            self.assertEqual(r["rejected"][0]["reason"],"invalid_text")
