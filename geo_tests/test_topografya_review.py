import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from shapely.geometry import box
from scripts.topografya_review import match_boundaries, PilotReference, TGA_REV, TopografyaReview, bounded

def inputs():
    p=[({"il_kodu":"41","il_adi":"Kocaeli"},box(29,40,30,41)),
       ({"il_kodu":"54","il_adi":"Sakarya"},box(30,40,31,41))]
    d={"41":[({"il_kodu":"41","il_adi":"Kocaeli","ilce_adi":"İzmit","osm_id":1},p[0][1])],
       "54":[({"il_kodu":"54","il_adi":"Sakarya","ilce_adi":"Adapazarı","osm_id":2},p[1][1])]}
    rows=[{"province_code":"41","province_name":"Kocaeli","district_id":"tga:1","district_name":"İzmit"},
          {"province_code":"54","province_name":"Sakarya","district_id":"tga:2","district_name":"Adapazarı"}]
    return p,d,rows

class TopografyaReviewTests(unittest.TestCase):
    @patch("scripts.topografya_review.EXPECTED",{"41":1,"54":1})
    def test_exact_scoped_mapping(self):
        ref,p,d=match_boundaries(*inputs())
        self.assertEqual(d.locate(40.5,29.5)["id"],"tga:1")
        self.assertEqual(p.locate(40.5,30.5)["id"],"54")
        self.assertEqual(ref.resolve("Kocaeli","İzmit")["district_id"],"tga:1")

    @patch("scripts.topografya_review.EXPECTED",{"41":1,"54":1})
    def test_wrong_parent_rejected(self):
        p,d,rows=inputs()
        d["41"][0][0]["il_kodu"]="54"
        with self.assertRaisesRegex(ValueError,"district_parent"):
            match_boundaries(p,d,rows)

    @patch("scripts.topografya_review.EXPECTED",{"41":1,"54":1})
    def test_unknown_name_rejected(self):
        p,d,rows=inputs()
        d["41"][0][0]["ilce_adi"]="Başka"
        with self.assertRaisesRegex(ValueError,"district_label"):
            match_boundaries(p,d,rows)

    def test_reference_revision_and_raw_paths(self):
        ref=PilotReference(inputs()[2])
        self.assertEqual(ref.dependencies(TGA_REV,("district_id",)),
                         [{"source":"tga_district","revision":TGA_REV,"field":"raw.ilceler.ilce_kodu"}])
        with self.assertRaisesRegex(ValueError,"reference_revision_mismatch"):
            ref.dependencies("sha256:"+"0"*64,("district_id",))

    def test_hash_guard_before_decoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad"
            p.write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError,"reference_revision_mismatch"):
                TopografyaReview(p,p,p,p)
            with self.assertRaisesRegex(ValueError,"boundary_size"):
                bounded(p,1)
