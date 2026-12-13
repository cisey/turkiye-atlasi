import json
import unittest
from shapely.geometry import box
from scripts.audit_topografya import decode,audit

def fixture(refs=[0,1,2,3]):
    return json.dumps({"type":"Topology","transform":{"scale":[0.01,0.01],"translate":[29,40]},
        "arcs":[[[0,0],[10,0]],[[10,0],[0,10]],[[0,10],[10,0]],[[0,0],[0,10]]],
        "objects":{"ilce":{"type":"GeometryCollection","geometries":[{"type":"Polygon",
        "arcs":[refs],"properties":{"il_kodu":"41","il_adi":"Kocaeli","ilce_adi":"A","osm_id":1}}]}}}).encode()

class TopografyaTests(unittest.TestCase):
    def test_reverse_and_delta(self):
        rows=decode(fixture([0,1,-3,-4]),"ilce")
        self.assertAlmostEqual(rows[0][1].area,.01)
    def test_bad_join(self):
        with self.assertRaisesRegex(ValueError,"arc_join"):
            decode(fixture(),"ilce")
    def test_bad_ref(self):
        with self.assertRaisesRegex(ValueError,"arc_ref"):
            decode(fixture([99]),"ilce")
    def test_name_and_area(self):
        props={"il_kodu":"41","il_adi":"Kocaeli"}
        ref=[{"province_code":"41","district_name":"A"}]
        r=audit((props,box(29,40,30,41)),[(dict(props,ilce_adi="A",osm_id=1),box(29,40,30,41))],ref,"41")
        self.assertEqual(r["exact_names"],1)
        self.assertEqual(r["province_uncovered_pct"],0)
        self.assertFalse(r["publication_approved"])
    def test_wrong_parent(self):
        with self.assertRaisesRegex(ValueError,"parent_label"):
            audit(({"il_adi":"Kocaeli"},box(29,40,30,41)),[({"il_kodu":"54"},box(29,40,30,41))],[],"41")
