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
                      "evidence_url":"https://muze.gov.tr/","lat":40.7,"lon":30.1,"reference_pin":[40.7001,30.1001],"distance_m":0,"pin_comparison":"within_50m","spatial_status":"spatial_match"}])
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",html)
        self.assertNotIn("<script>alert(1)</script>",html)
        self.assertIn("Yayın ve kesin konum onayı yoktur",html)

    def test_map_contains_both_pins_and_opt_in(self):
        html=render([{"id":"Q1","name":"Sentetik","province":"41","district":"İzmit",
                      "evidence_url":"https://muze.gov.tr/","lat":40.7,"lon":30.1,
                      "reference_pin":[40.7001,30.1001],"distance_m":14,
                      "pin_comparison":"within_50m","spatial_status":"spatial_match"}])
        self.assertIn("data-map=",html)
        self.assertIn("40.7001",html)
        self.assertIn("Haritada karşılaştır",html)
        self.assertIn('id="online-map"',html)
        self.assertNotIn('<script src=',html)

    def test_invalid_map_coordinate_fails_closed(self):
        row={"id":"Q1","name":"Sentetik","province":"41","district":"İzmit",
             "evidence_url":"https://muze.gov.tr/","lat":True,"lon":30.1,
             "distance_m":None,"pin_comparison":"reference_pin_missing","spatial_status":"spatial_match"}
        with self.assertRaises(ValueError):
            render([row])
