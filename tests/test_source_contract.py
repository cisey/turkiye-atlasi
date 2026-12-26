import json
import tempfile
import unittest
from pathlib import Path
from scripts.source_contract import CONTRACT, inspect, field_ok, object_errors

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.spec = {"path":"test.json","files":1,"baseline_records":1,
                     "required":{"name":{"types":["string"],"nonblank":True},
                                 "lat":{"types":["number"]}},
                     "optional":{"flags":{"types":["array"],"items":"string"}}}

    def write(self, data):
        (self.root / "test.json").write_text(json.dumps(data), encoding="utf-8")

    def test_valid_not_permission(self):
        self.write([{"name":"Sentetik","lat":40}])
        report = inspect(self.root, self.spec)
        self.assertTrue(report["schema_ok"])
        self.assertFalse(report["publication_allowed"])

    def test_drift(self):
        self.write([{"name":"", "lat":True,"flags":[1],"extra":"SECRET"}])
        report = inspect(self.root, self.spec)
        self.assertEqual(set(report["errors"]), {"invalid:name","invalid:lat","invalid:flags","unknown_fields"})
        self.assertNotIn("SECRET",str(report))

    def test_missing_and_count(self):
        self.write([{}, {}])
        report = inspect(self.root, self.spec)
        self.assertEqual(report["errors"]["missing:name"], 2)
        self.assertIn("baseline_count_changed",report["errors"])

    def test_wrong_root(self):
        self.write({})
        self.assertIn("root_not_array", inspect(self.root,self.spec)["errors"])

    def test_types(self):
        self.assertFalse(field_ok(float("nan"),{"types":["number"]}))
        self.assertFalse(field_ok(True,{"types":["integer"]}))
        self.assertTrue(field_ok(None,{"types":["number","null"]}))

    def test_contract_has_five_sources(self):
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        self.assertEqual(set(contract["datasets"]), {"gezi_main","gezi_other","lezzet","fuel","charge"})
        for spec in contract["datasets"].values():
            self.assertEqual(len(spec["ref"]),40)
            self.assertFalse(set(spec["required"]) & set(spec["optional"]))

    def test_lezzet_extra_rows_count_and_validate_combined_ids(self):
        spec = dict(self.spec, root={"required":{"I":{"types":["array"]}}, "other_keys":["ek"], "rows":"I", "extra_rows":["ek"]},
                    required={"id":{"types":["string"],"nonblank":True}, "name":{"types":["string"],"nonblank":True}})
        self.write({"I":[{"id":"a","name":"Main"}],"ek":[{"id":"a","name":"Extra"},{"id":"b","name":5}]})
        result=inspect(self.root,spec)
        self.assertEqual((result["records"],result["main_records"],result["extra_records"]),(3,1,2))
        self.assertEqual(result["errors"],{"duplicate_id":1,"invalid:name":1})
        self.write({"I":[{"id":"a","name":"Main"}],"ek":{}})
        self.assertIn("invalid:ek",inspect(self.root,spec)["errors"])
        spec["baseline_extra_records"]=1
        self.assertIn("baseline_extra_count_changed",inspect(self.root,spec)["errors"])

    def test_bad_document(self):
        spec = dict(self.spec, root={"required":{"I":{"types":["array"]}}, "other_keys":[], "rows":"I"})
        self.write({"I":"not an array"})
        self.assertIn("invalid:I",inspect(self.root,spec)["errors"])
