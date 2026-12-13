import unittest
from scripts.pilot_batch import process

def entry(kind="gezi", sid="demo-1"):
    row = dict(_synthetic=True, tur="sarj" if kind == "sarj" else "yakit", id=sid, name="Sentetik Gezi", city="Sakarya",
               district="Adapazarı", lat=40.7, lon=30.4, gizli="", onem="",
               n="Sentetik Mekan", c="İzmit", il="Sakarya", ic="Adapazarı", e=40.8, b=29.9)
    return dict(kind=kind, row=row, fixture_id=sid,
                document=dict(_synthetic=True, schema_version=2, il="Kocaeli"))

class BatchTests(unittest.TestCase):
    def test_four_kinds(self):
        result = process([entry(k) for k in ("gezi","lezzet","akaryakit","sarj")])
        self.assertEqual(len(result["accepted"]), 4)
        self.assertEqual(result["rejected"], [])
        self.assertTrue(result["synthetic"])
    def test_duplicate_even_if_invalid(self):
        bad = entry()
        bad["row"]["lat"] = None
        result = process([entry(), bad, entry(sid="demo-2")])
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(result["error_counts"], {"duplicate_id":2,"lat":1})
        self.assertEqual([r["index"] for r in result["rejected"]], [0,1])
    def test_malformed(self):
        result = process([None, {}, {"kind":[]}, entry()])
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(result["error_counts"], {"entry_kind":2,"entry_type":1})
    def test_empty_and_invalid_batch(self):
        self.assertEqual(process([])["total"], 0)
        with self.assertRaisesRegex(ValueError,"batch_type"):
            process({})
    def test_report_no_raw_values(self):
        bad = entry()
        bad["row"]["name"] = "RAW_SECRET"
        result = process([bad])
        self.assertNotIn("RAW_SECRET", str(result))
        self.assertEqual(result["error_counts"], {"fixture_name":1})
    def test_gezi_visibility_batch(self):
        hidden = entry(sid="demo-2")
        hidden["row"]["gizli"] = "evet"
        low = entry(sid="demo-3")
        low["row"]["onem"] = "dusuk"
        result = process([entry(), hidden, low])
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(result["error_counts"],
                         {"hidden_or_unknown":1, "low_or_unknown_priority":1})
