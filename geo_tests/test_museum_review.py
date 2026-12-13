import unittest
from scripts.museum_review import compare, render

class MuseumReviewTests(unittest.TestCase):
    def test_distance_diagnostic(self):
        row={"lat":40.7,"lon":30.1}
        self.assertEqual(compare(row,[40.7,30.1]),(0.0,"within_50m"))
        self.assertEqual(compare(row,None),(None,"reference_pin_missing"))
        self.assertEqual(compare(row,[40.71,30.1])[1],"manual_review")

    def test_invalid_reference(self):
        with self.assertRaises(ValueError):
            compare({"lat":40.7,"lon":30.1},[True,30.1])

    def test_preview_escapes_source_text(self):
        html=render([{"id":"Q1","name":"<script>alert(1)</script>","province":"41","district":"İzmit",
                      "evidence_url":"https://muze.gov.tr/","distance_m":0,"pin_comparison":"within_50m","spatial_status":"spatial_match"}])
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",html)
        self.assertNotIn("<script>alert(1)</script>",html)
        self.assertIn("Yayın ve kesin konum onayı yoktur",html)
