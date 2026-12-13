import unittest
from scripts import pilot_adaptor as a
from scripts.veri_dogrula import partition

def g():
    return dict(_synthetic=True, id="demo-1", name="Sentetik Gezi",
                city="Sakarya", district="Adapazarı", lat=40.7, lon=30.4,
                gizli="", onem="", google_puan=4.9)
def l():
    return dict(_synthetic=True, id="demo-1", n="Sentetik Lezzet",
                c="İzmit", e=40.8, b=29.9, p="4,8", y=200)
def doc():
    return dict(_synthetic=True, schema_version=2, il="Kocaeli")
def s(tur="yakit"):
    return dict(_synthetic=True, tur=tur, n="Sentetik İstasyon", il="Sakarya",
                ic="Adapazarı", e=40.7, b=30.4, m="Sentetik marka")

class AdapterTests(unittest.TestCase):
    def test_four_types(self):
        rows = [a.gezi(g()), a.lezzet(doc(), l()),
                a.istasyon(s(), "akaryakit", "demo-1"),
                a.istasyon(s("sarj"), "sarj", "demo-1")]
        good, bad = partition(rows)
        self.assertEqual(len(good), 4)
        self.assertEqual(bad, [])
        self.assertEqual(len({r["id"] for r in good}), 4)
        self.assertEqual(rows[1]["province_code"], "41")
        self.assertEqual(rows[1]["district_id"], "demo-41-izmit")
    def test_no_restricted_fields(self):
        for r in (a.gezi(g()), a.lezzet(doc(), l())):
            self.assertTrue(set(r).isdisjoint({"google_puan","p","y","rating","review_count","maps_url","place_id"}))
    def test_hidden(self):
        for v in ("evet", True, False, None, 0, "hayir"):
            with self.assertRaisesRegex(ValueError, "hidden"):
                a.gezi(dict(g(), gizli=v))
    def test_unknown_mapping(self):
        with self.assertRaisesRegex(ValueError, "district_mapping"):
            a.gezi(dict(g(), district="Bilinmeyen"))
        with self.assertRaisesRegex(ValueError, "district_mapping"):
            a.lezzet(dict(doc(), il="Sakarya"), l())
    def test_fixture_only(self):
        with self.assertRaisesRegex(ValueError, "fixture_required"):
            a.gezi(dict(g(), _synthetic=False))
        with self.assertRaisesRegex(ValueError, "fixture_name"):
            a.gezi(dict(g(), name="Gerçek kayıt"))
        with self.assertRaisesRegex(ValueError, "fixture_id"):
            a.gezi(dict(g(), id="real-id"))
    def test_bad_schema_and_coordinates(self):
        with self.assertRaisesRegex(ValueError, "schema_version"):
            a.lezzet(dict(doc(), schema_version=1), l())
        with self.assertRaisesRegex(ValueError, "lat"):
            a.gezi(dict(g(), lat="40.7"))
        with self.assertRaisesRegex(ValueError, "lon"):
            a.istasyon(dict(s("sarj"), b=None), "sarj", "demo-1")
    def test_station_identity(self):
        first = a.istasyon(s(), "akaryakit", "demo-1")
        second = a.istasyon(dict(s(), n="Sentetik Yeni Ad", e=40.71), "akaryakit", "demo-1")
        self.assertEqual(first["id"], second["id"])
        with self.assertRaisesRegex(ValueError, "fixture_id"):
            a.istasyon(s(), "akaryakit", None)
    def test_duplicate_across_batches(self):
        good, bad = partition([a.gezi(g()), a.gezi(g()), a.lezzet(doc(), l())])
        self.assertEqual(len(good), 1)
        self.assertEqual(len(bad), 2)
    def test_gezi_visibility_contract(self):
        self.assertEqual(a.gezi(g())["type"], "gezi")
        for value in ("dusuk", None, False, "unknown"):
            with self.assertRaisesRegex(ValueError, "priority"):
                a.gezi(dict(g(), onem=value))
        for key in ("gizli", "onem"):
            row = g()
            del row[key]
            with self.assertRaises(ValueError):
                a.gezi(row)
        with self.assertRaisesRegex(ValueError, "hidden"):
            a.gezi(dict(g(), gizli="evet", onem="dusuk"))
    def test_station_source_type(self):
        for kind, source in (("akaryakit","yakit"), ("sarj","sarj")):
            self.assertEqual(a.istasyon(s(source), kind, "demo-1")["type"], kind)
            for bad in (None, "", "akaryakit", "sarj" if source == "yakit" else "yakit"):
                with self.assertRaisesRegex(ValueError, "station_source_type"):
                    a.istasyon(s(bad), kind, "demo-1")
    def test_null_lezzet_coordinates(self):
        with self.assertRaisesRegex(ValueError, "lat,lon"):
            a.lezzet(doc(), dict(l(), e=None, b=None))
    def test_optional_station_fields(self):
        row = s("sarj")
        for field in ("kw", "tip", "url"):
            self.assertNotIn(field, row)
        self.assertEqual(a.istasyon(row, "sarj", "demo-1")["type"], "sarj")
