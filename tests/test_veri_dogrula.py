import unittest
from scripts.veri_dogrula import validate, partition

def sample(kind="gezi"):
    return dict(id="synthetic:" + kind + "-demo-1", source="synthetic", source_id=kind + "-demo-1",
                name="Sentetik örnek", district_id="demo", district_name="Örnek",
                province_code="54", lat=40.7, lon=30.4, type=kind)

class DataTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(sample()), [])
    def test_types(self):
        for t in ("gezi","lezzet","akaryakit","sarj"):
            self.assertEqual(validate(sample(t)), [])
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
    def test_malformed_records(self):
        for v in (None, [], 3, "bad"):
            self.assertEqual(validate(v), ["record_type"])
        good, bad = partition([None, sample(), []])
        self.assertEqual(len(good), 1)
        self.assertEqual([x["index"] for x in bad], [0, 2])
    def test_malformed_fields(self):
        for v in ([], {}, None, True):
            self.assertIn("type", validate(dict(sample(), type=v)))
        self.assertIn("lat", validate(dict(sample(), lat=10**1000)))
        self.assertIn("identity", validate(dict(sample(), source_id="1 ", id="synthetic:1 ")))
    def test_unapproved_fields(self):
        for key in ("google_puan", "attributes", "source_commit", "source_url"):
            self.assertTrue(validate(dict(sample(), **{key: "blocked"})))
    def test_invalid_batch(self):
        for v in (None, {}, "abc", iter([sample()])):
            with self.assertRaises(ValueError):
                partition(v)
    def test_copy_and_duplicate_invalid(self):
        r = sample()
        good, bad = partition([r])
        good[0]["name"] = "changed"
        self.assertEqual(r["name"], "Sentetik örnek")
        good, bad = partition([r, dict(r, lat=None)])
        self.assertEqual(good, [])
        self.assertEqual(len(bad), 2)

    def test_type_namespace(self):
        self.assertIn("identity", validate(dict(sample(), type="lezzet")))
        self.assertIn("identity", validate(dict(sample(), source_id="demo-1", id="synthetic:demo-1")))

    def test_control_characters(self):
        for v in ("Sentetik\x00ad", "Sentetik\nAd", "Sentetik\u202ead"):
            self.assertIn("name", validate(dict(sample(), name=v)))

    def test_case_insensitive_pilot_duplicate(self):
        first = sample()
        second = dict(first, source_id="gezi-demo-1".replace("demo", "DEMO"),
                      id="synthetic:gezi-DEMO-1")
        good, bad = partition([first, second])
        self.assertEqual(good, [])
        self.assertEqual(len(bad), 2)

    def test_non_fixture_cannot_poison_duplicate(self):
        good, bad = partition([sample(), dict(sample(), source="external")])
        self.assertEqual(len(good), 1)
        self.assertEqual(len(bad), 1)
