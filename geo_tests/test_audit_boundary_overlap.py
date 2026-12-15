import unittest
from shapely.geometry import box
from scripts.audit_boundary_overlap import diagnose, bucket, project

REF=[{"province_name":"İl","province_code":"01","district_name":"Merkez"},
     {"province_name":"İki","province_code":"02","district_name":"Merkez"}]
P=[("p1","il",box(29,40,30,41)),("p2","iki",box(30,40,31,41))]
class OverlapTests(unittest.TestCase):
    def test_strict_not_review(self):
        r=diagnose(P,[("d","merkez",box(29.1,40.1,29.9,40.9))],REF)
        self.assertEqual(r["counts"]["strict_candidate"],1)
        self.assertFalse(r["publication_approved"])
    def test_small_spill(self):
        r=diagnose(P,[("d","merkez",box(29.1,40.1,30.0001,40.9))],REF)
        self.assertEqual(r["counts"]["high_overlap_exact_label_review"],1)
        self.assertGreater(r["details"][0]["outside_best_km2"],0)
    def test_name_not_assigned(self):
        r=diagnose(P,[("d","unknown",box(29.1,40.1,29.9,40.9))],REF)
        self.assertEqual(r["review_label_status"]["district_name_unmatched"],1)
        self.assertNotIn("high_overlap_exact_label_review",r["counts"])
    def test_cross_border(self):
        r=diagnose(P,[("d","merkez",box(29.5,40.1,30.5,40.9))],REF)
        self.assertEqual(r["counts"]["second_province_ge_1pct"],1)
        self.assertEqual(r["review_overlap_buckets"]["lt_95"],1)
    def test_outside(self):
        r=diagnose(P,[("d","merkez",box(32,40,33,41))],REF)
        self.assertEqual(r["counts"]["no_positive_overlap"],1)
    def test_buckets(self):
        self.assertEqual([bucket(v) for v in (1,.999,.99,.95,.949)],["ge_99_99","99_9_to_99_99","99_to_99_9","95_to_99","lt_95"])
    def test_metric_area(self):
        self.assertGreater(project(box(29,40,30,41)).area,1e9)
