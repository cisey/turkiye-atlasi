import json
import unittest
from scripts.audit_admin_comparison import compare, boundary_profile, independent_keys

def raw(obj):
    return json.dumps(obj, ensure_ascii=False).encode()

TGA = raw([{"il_kodu": 1, "il_adi": "Sentetik İl", "ilceler": [{"ilce_kodu": 1, "ilce_adi": "Merkez"}, {"ilce_kodu": 2, "ilce_adi": "İzmit"}]}, {"il_kodu": 2, "il_adi": "Sentetik İki", "ilceler": [{"ilce_kodu": 3, "ilce_adi": "Merkez"}]}])
OTHER = [{"provinceId": 1, "name": "MERKEZ"}, {"provinceId": 1, "name": "İZMİT"}, {"provinceId": 2, "name": "Merkez"}]

def feature(sid, name):
    return {"properties": {"shapeGroup":"TUR", "shapeType":"ADM2", "shapeID":sid, "shapeName":name}, "geometry":{"type":"Polygon","coordinates":[]}}

class AdminComparisonTests(unittest.TestCase):
    def test_full_label_match_not_code_or_permission(self):
        r = compare(TGA, raw(OTHER))
        self.assertEqual(r["exact"], 3)
        self.assertTrue(r["full_label_match"])
        self.assertFalse(r["official_code_verified"])
        self.assertFalse(r["publication_approved"])

    def test_wrong_parent_not_matched(self):
        r = compare(TGA, raw(OTHER[:1]+[{"provinceId":2,"name":"İzmit"}]+OTHER[2:]))
        self.assertEqual(r["exact"], 2)
        self.assertEqual(r["only_tga"], [("01", "izmit")])
        self.assertEqual(r["only_other"], [("02", "izmit")])

    def test_same_name_in_different_provinces(self):
        self.assertEqual(len(independent_keys(raw({"data": OTHER}))), 3)

    def test_duplicate_and_bad_province(self):
        for data in (OTHER+OTHER[:1], [{"provinceId": True,"name":"Merkez"}]):
            with self.assertRaises(ValueError):
                independent_keys(raw(data))

    def test_boundary_counts_do_not_imply_parent(self):
        r = boundary_profile(raw({"type":"FeatureCollection","features":[feature("a","Merkez"),feature("b","İzmit"),feature("c","Yabancı")]}), TGA)
        self.assertEqual(r["label_multiset_overlap"], 2)
        self.assertEqual(r["reference_only_labels"], 1)
        self.assertEqual(r["boundary_only_labels"], 1)
        self.assertFalse(r["parent_verified"])
        self.assertFalse(r["geometry_verified"])

    def test_duplicate_boundary_ids(self):
        with self.assertRaisesRegex(ValueError, "boundary_id"):
            boundary_profile(raw({"type":"FeatureCollection","features":[feature("a","Merkez"),feature("a","İzmit")]}), TGA)
