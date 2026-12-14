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
        self.assertEqual(r["record"],{"id":"gezi_atlasi:demo-gez-1","source":"gezi_atlasi","source_id":"demo-gez-1","name":"Sentetik Müze","province_code":"41","district_id":"demo-41-izmit","district_name":"İzmit","lat":40.76,"lon":29.94,"type":"gezi","category":"Müze","muzekart":None,"donem":None,"donem_kaynagi":None})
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
        self.assertEqual({x["source"] for x in r["lineage"]["district_id"]},{"gezi_atlasi","demo_reference","atlas_derived"})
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

    def test_gezi_optional_attributes_and_raw_dependencies(self):
        rows=[dict(FIXTURE["gezi_main"][0],muzekart="evet",donem="Osmanlı",donem_kaynagi="Sentetik kaynak")]
        r=self.review("gezi_main",self.write("gezi_attrs",rows))["review_candidates"][0]
        self.assertIs(r["record"]["muzekart"],True)
        self.assertEqual(r["record"]["donem"],"Osmanlı")
        self.assertEqual(r["record"]["donem_kaynagi"],"Sentetik kaynak")
        self.assertIn("raw.muzekart",{x["field"] for x in r["lineage"]["muzekart"]})
        self.assertIn("raw.city",{x["field"] for x in r["lineage"]["province_code"]})
        self.assertNotIn("province_code",{x["field"] for x in r["lineage"]["province_code"] if x["source"]=="gezi_atlasi"})

    def test_missing_district_has_no_fabricated_reference_dependency(self):
        r=self.review("gezi_main")["review_candidates"][1]
        self.assertIsNone(r["record"]["district_id"])
        self.assertNotIn("demo_reference",{x["source"] for x in r["lineage"]["district_id"]})

    def test_source_declared_update_date(self):
        doc=dict(FIXTURE["lezzet"],guncelleme="26.11.2026")
        r=self.review("lezzet",self.write("lezzet_update",doc))["review_candidates"][0]
        self.assertEqual(r["record"]["updated_at"],"2026-11-26")
        self.assertIn("raw.root.guncelleme",{x["field"] for x in r["lineage"]["updated_at"]})
        self.assertNotIn("source_commit",r["record"])

    def test_invalid_update_date_rejected(self):
        doc=dict(FIXTURE["lezzet"],guncelleme="31.02.2026")
        r=self.review("lezzet",self.write("invalid_date",doc))
        self.assertEqual(r["rejected"][0]["reason"],"invalid_source_update")

    def test_charge_optional_power_and_type(self):
        rows=[dict(FIXTURE["charge"][0],kw=120,tip="DC/AC")]
        file=self.write("charge_attrs",rows)
        self.bindings[("charge",file[1],0)]={"kind":"sarj","station_id":"demo-station-"+"b"*32}
        r=self.review("charge",file)["review_candidates"][0]
        self.assertEqual(r["record"]["charge_kw"],120)
        self.assertEqual(r["record"]["charge_type"],"AC/DC")
        self.assertIn("raw.kw",{x["field"] for x in r["lineage"]["charge_kw"]})
        self.assertNotIn("source_id",{x["field"] for x in r["lineage"]["source_id"] if x["source"]=="yakit_sarj_atlasi"})

    def test_charge_unknown_power_is_null_not_zero(self):
        rows=[dict(FIXTURE["charge"][0],kw=0,tip="")]
        file=self.write("charge_unknown",rows)
        self.bindings[("charge",file[1],0)]={"kind":"sarj","station_id":"demo-station-"+"b"*32}
        r=self.review("charge",file)["review_candidates"][0]
        self.assertIsNone(r["record"]["charge_kw"])
        self.assertIsNone(r["record"]["charge_type"])

    def test_invalid_charge_power_rejected(self):
        for kw in (True,-10,"120"):
            file=self.write("bad_kw",[dict(FIXTURE["charge"][0],kw=kw)])
            self.bindings[("charge",file[1],0)]={"kind":"sarj","station_id":"demo-station-"+"b"*32}
            self.assertEqual(self.review("charge",file)["rejected"][0]["reason"],"invalid_charge_kw")

    def test_unrecognized_charge_type_rejected(self):
        file=self.write("bad_type",[dict(FIXTURE["charge"][0],tip="unknown")])
        self.bindings[("charge",file[1],0)]={"kind":"sarj","station_id":"demo-station-"+"b"*32}
        self.assertEqual(self.review("charge",file)["rejected"][0]["reason"],"unknown_charge_type")


    def test_lezzet_extra_rows_and_lineage(self):
        row=dict(FIXTURE["lezzet"]["I"][0],id="0x9:0xa")
        doc=dict(FIXTURE["lezzet"],ek=[row])
        r=self.review("lezzet",self.write("extra",doc))
        self.assertEqual(r["total"],len(doc["I"])+1)
        self.assertEqual(r["source_collection_counts"],{"I":len(doc["I"]),"ek":1})
        self.assertEqual(len(r["review_candidates"])+len(r["rejected"]),r["total"])
        extra=r["review_candidates"][-1]
        self.assertEqual(extra["row_origin"]["collection"],"ek")
        self.assertEqual(extra["row_origin"]["collection_index"],0)
        self.assertEqual(extra["row_origin"]["row_index"],len(doc["I"]))
        self.assertIn("raw.root.ek",{x["field"] for x in extra["lineage"]["name"]})
        self.assertNotIn("raw.root.I",{x["field"] for x in extra["lineage"]["name"]})
        self.assertFalse(extra["permission"]["declared_permissions_pass"])
        self.assertFalse(extra["publication_approved"])
        self.assertEqual(r["candidate_unmapped_field_counts"]["s"],2)

    def test_bad_extra_collection_is_not_silently_ignored(self):
        for extra in (None,{}, "wrong",True):
            with self.assertRaisesRegex(ValueError,"lezzet_extra_schema"):
                self.review("lezzet",self.write("bad_extra",dict(FIXTURE["lezzet"],ek=extra)))

    def test_extra_duplicate_even_when_rejected_is_counted(self):
        row=dict(FIXTURE["lezzet"]["I"][0],e=None)
        r=self.review("lezzet",self.write("extra_dup",dict(FIXTURE["lezzet"],ek=[row])))
        self.assertEqual(r["identity_keys"][0],r["identity_keys"][-1])
        self.assertEqual(r["rejected"][-1]["row_index"],len(FIXTURE["lezzet"]["I"]))

    def test_station_feature_lineage_and_empty_list(self):
        for dataset,kind,values in (("fuel","akaryakit",["market","yikama","lpg","sarj"]),
                                    ("charge","sarj",["sarj","dc","ac"])):
            for f in (values,[]):
                file=self.write("features",[dict(FIXTURE[dataset][0],f=f)])
                self.bindings[(dataset,file[1],0)]={"kind":kind,"station_id":"demo-station-"+"a"*32}
                item=self.review(dataset,file)["review_candidates"][0]
                self.assertEqual(item["record"]["station_features"],f)
                self.assertEqual(item["raw_field_map"]["station_features"],"f")
                self.assertIn("raw.f",{d["field"] for d in item["lineage"]["station_features"]})
                self.assertFalse(item["permission"]["declared_permissions_pass"])
        self.assertNotIn("station_features",self.review("fuel")["review_candidates"][0]["record"])

    def test_invalid_station_features_quarantined(self):
        for value in (None,"lpg",["lpg","lpg"],["unknown"],[True],[[]]):
            file=self.write("bad_features",[dict(FIXTURE["fuel"][0],f=value)])
            self.bindings[("fuel",file[1],0)]={"kind":"akaryakit","station_id":"demo-station-"+"a"*32}
            self.assertEqual(self.review("fuel",file)["rejected"][0]["reason"],"invalid_station_features")
