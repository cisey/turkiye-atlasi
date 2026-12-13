import json
import unittest
from scripts.audit_geo_boundaries import profile, parent_report
from shapely.geometry import box

def raw(crs=None):
    d={"type":"FeatureCollection","features":[{"type":"Feature","properties":{"shapeID":"p1","shapeName":"İl","shapeGroup":"TUR","shapeType":"ADM1"},"geometry":{"type":"Polygon","coordinates":[[[29,40],[30,40],[30,41],[29,41],[29,40]]]}}]}
    if crs is not None:
        d["crs"]=crs
    return json.dumps(d).encode()

class AuditGeometryTests(unittest.TestCase):
    def test_legacy_wgs84(self):
        for name in ("urn:ogc:def:crs:OGC:1.3:CRS84","EPSG:4326"):
            _,_,r=profile(raw({"type":"name","properties":{"name":name}}),"ADM1")
            self.assertEqual(r["valid"],1)

    def test_reject_foreign_crs(self):
        with self.assertRaisesRegex(ValueError,"unsupported_crs"):
            profile(raw({"type":"name","properties":{"name":"EPSG:3857"}}),"ADM1")

    def test_exact_parent_vs_representative(self):
        ref=[{"province_name":"İl","province_code":"01","district_name":"Merkez"}]
        p=[("p","il",box(29,40,31,42))]
        d=[("a","merkez",box(29.1,40.1,30,41)),("b","merkez",box(29,40,31.2,42))]
        r=parent_report(p,d,ref)
        self.assertEqual(r["unique_reference_candidates"],1)
        self.assertEqual(r["representative_only"],1)
        self.assertFalse(r["approved"])

    def test_duplicate_reference_candidates(self):
        ref=[{"province_name":"İl","province_code":"01","district_name":"Merkez"}]
        p=[("p","il",box(29,40,31,42))]
        d=[("a","merkez",box(29.1,40.1,30,41)),("b","merkez",box(30,40,31,41))]
        r=parent_report(p,d,ref)
        self.assertEqual(r["unique_reference_candidates"],0)
        self.assertEqual(r["duplicate_reference_candidates"],2)
