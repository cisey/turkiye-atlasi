import unittest
from scripts.veri_dogrula import validate, partition

def sample():
    return dict(id="synthetic:1", source="synthetic", source_id="1",
                name="Sentetik örnek", district_id="demo", district_name="Örnek",
                province_code="54", lat=40.7, lon=30.4, type="gezi")

class DataTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(sample()), [])
    def test_types(self):
        for t in ("gezi","lezzet","akaryakit","sarj"):
            self.assertEqual(validate(dict(sample(), type=t)), [])
    def test_coordinates(self):
        for v in (None, True, "40", float("nan"), float("inf"), 0):
            self.assertIn("lat", validate(dict(sample(), lat=v)))
    def test_province(self):
        for v in ("00","82","1",1,None,"１２"):
            self.assertIn("province_code", validate(dict(sample(), province_code=v)))
    def test_permission(self):
        self.assertIn("publication_permission", validate(dict(sample(), source="gezi")))
        self.assertIn("rating", validate(dict(sample(), rating=4.5)))
    def test_duplicate(self):
        good, bad = partition([sample(), sample()])
        self.assertEqual(good, [])
        self.assertEqual(len(bad), 2)
        self.assertTrue(all("duplicate_id" in x["errors"] for x in bad))
    def test_identity(self):
        self.assertIn("identity", validate(dict(sample(), id="wrong")))
