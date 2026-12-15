import unittest
from shapely.geometry import box
from scripts.audit_open_poi import profile

P=[({"il_kodu":"41"},box(29,40,30,41)),({"il_kodu":"54"},box(30,40,31,41))]
def row(sid="a",lon=29.5,lat=40.5,status="open",sources=None):
    return (sid,lon,lat,"restaurant",["food_and_drink","restaurant"],status,.9,"Sentetik",sources)
class OpenPoiTests(unittest.TestCase):
    def test_food_and_provenance(self):
        s=[{"property":"","dataset":"Foursquare","license":"Apache-2.0"}]
        r=profile([row(sources=s)],P)
        c=r["pilot"]["41"]["counts"]
        self.assertEqual(c["food_and_drink"],1)
        self.assertEqual(c["foursquare_root_source"],1)
        self.assertFalse(r["publication_approved"])
    def test_closed_and_outside(self):
        r=profile([row(status="permanently_closed"),row("b",lon=32)],P)
        self.assertEqual(r["pilot"]["41"]["counts"]["permanently_closed"],1)
        self.assertEqual(r["skipped"]["outside_or_ambiguous"],1)
    def test_boundary_and_duplicate(self):
        r=profile([row(),row(),row("b",lon=30)],P)
        self.assertEqual(r["skipped"]["missing_or_duplicate_id"],1)
        self.assertEqual(r["skipped"]["outside_or_ambiguous"],1)
    def test_unknown_license_and_source_property(self):
        r=profile([row(sources=[{"property":"/geometry","dataset":"Foursquare"}])],P)
        c=r["pilot"]["41"]["counts"]
        self.assertEqual(c["foursquare_source_any"],1)
        self.assertNotIn("foursquare_root_source",c)
        self.assertEqual(c["missing_license_metadata"],1)
