import unittest
from scripts.district_index import DistrictIndex, normalize

def row(code, province, did, district):
    return dict(province_code=code, province_name=province, district_id=did, district_name=district)

ROWS = [row("41", "Kocaeli", "demo-1", "İzmit"), row("54", "Sakarya", "demo-2", "Adapazarı"),
        row("14", "Bolu", "demo-3", "Merkez"), row("81", "Düzce", "demo-4", "Merkez"),
        row("41", "Kocaeli", "demo-5", "Körfez")]
def alias(source, code, did, name):
    return dict(source=source, province_code=code, district_id=did, alias=name)

class DistrictIndexTests(unittest.TestCase):
    def setUp(self):
        self.index = DistrictIndex(ROWS, [alias("gezi", "41", "demo-1", "Izmit")])

    def test_turkish_case_and_nfc(self):
        self.assertEqual(normalize("  İZMİT  "), "izmit")
        self.assertEqual(normalize("I\u0307zmit"), "izmit")
        self.assertEqual(self.index.resolve("KOCAELİ", "İZMİT")["district_id"], "demo-1")
        self.assertEqual(normalize("KIRŞEHİR"), "kırşehir")

    def test_alias_source_scope(self):
        self.assertEqual(self.index.resolve("Kocaeli", "Izmit", source="gezi")["status"], "alias")
        self.assertEqual(self.index.resolve("Kocaeli", "Izmit", source="lezzet")["status"], "unknown_district")

    def test_province_scope(self):
        self.assertEqual(self.index.resolve("Bolu", "Merkez")["district_id"], "demo-3")
        self.assertEqual(self.index.resolve("Düzce", "Merkez")["district_id"], "demo-4")
        self.assertEqual(self.index.resolve("Sakarya", "Merkez")["status"], "unknown_district")
        self.assertEqual(self.index.resolve("Sakarya", "İzmit")["status"], "unknown_district")

    def test_missing_invalid_unknown(self):
        for value in (None, "", "  "):
            r = self.index.resolve("Kocaeli", value)
            self.assertEqual(r["status"], "missing_district")
            self.assertIsNone(r["district_id"])
            self.assertEqual(r["province_code"], "41")
        self.assertEqual(self.index.resolve("Kocaeli", [])["status"], "invalid_district")
        self.assertEqual(self.index.resolve("Kocaeli", "İz\u202emit")["status"], "invalid_district")
        self.assertEqual(self.index.resolve("Bilinmeyen", "Merkez")["status"], "unknown_province")
        self.assertEqual(self.index.resolve(None, "Merkez")["status"], "invalid_province")

    def test_alias_collision(self):
        idx = DistrictIndex(ROWS, [alias("gezi", "41", "demo-5", "İzmit")])
        r = idx.resolve("Kocaeli", "İzmit", source="gezi")
        self.assertEqual(r["status"], "ambiguous_district")
        self.assertIsNone(r["district_id"])

    def test_canonical_collision(self):
        idx = DistrictIndex(ROWS + [row("41", "Kocaeli", "demo-6", "İZMİT")])
        self.assertEqual(idx.resolve("Kocaeli", "İzmit")["status"], "ambiguous_district")

    def test_bad_table(self):
        with self.assertRaisesRegex(ValueError, "duplicate_district_id"):
            DistrictIndex(ROWS + ROWS[:1])
        with self.assertRaisesRegex(ValueError, "province_conflict"):
            DistrictIndex(ROWS + [row("41", "Bolu", "demo-6", "Merkez")])
        with self.assertRaisesRegex(ValueError, "invalid_alias_target"):
            DistrictIndex(ROWS, [alias("gezi", "54", "demo-1", "Izmit")])

    def test_station_province_alias_source_and_reference_scope(self):
        idx = DistrictIndex(ROWS + [row("30", "Hakkâri", "demo-30", "Merkez")])
        self.assertEqual(idx.resolve("HAKKARİ", "Merkez", source="yakit_sarj_atlasi"),
                         dict(status="alias", province_code="30", district_id="demo-30", district_name="Merkez"))
        self.assertEqual(idx.resolve("Hakkâri", "Merkez")["status"], "exact")
        self.assertEqual(idx.resolve("HAKKARİ", None, source="yakit_sarj_atlasi")["status"], "missing_district")
        for source in (None, "lezzet_atlasi", "gezi_atlasi", []):
            self.assertEqual(idx.resolve("HAKKARİ", "Merkez", source=source)["status"], "unknown_province")
        self.assertEqual(self.index.resolve("HAKKARİ", "Merkez", source="yakit_sarj_atlasi")["status"], "unknown_province")
        wrong = DistrictIndex([row("30", "Başka İl", "demo-wrong", "Merkez")])
        self.assertEqual(wrong.resolve("HAKKARİ", "Merkez", source="yakit_sarj_atlasi")["status"], "unknown_province")

    def test_province_alias_collision_fails_closed(self):
        idx = DistrictIndex([row("30", "Hakkâri", "demo-30", "Merkez"),
                             row("31", "HAKKARİ", "demo-31", "Merkez")])
        result = idx.resolve("HAKKARİ", "Merkez", source="yakit_sarj_atlasi")
        self.assertEqual(result["status"], "ambiguous_province")
        self.assertIsNone(result["province_code"])

    def test_malformed_rows(self):
        for bad in (None, [], {}, {"province_code":"41"}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "district_row_shape"):
                DistrictIndex([bad])

    def test_malformed_aliases(self):
        for bad in (None, [], {}, {"source":"gezi"}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "alias_row_shape"):
                DistrictIndex(ROWS, [bad])
        for key in ("district_id", "province_code"):
            bad = alias("gezi", "41", "demo-1", "Izmit")
            bad[key] = []
            with self.assertRaisesRegex(ValueError, "invalid_alias_target"):
                DistrictIndex(ROWS, [bad])

if __name__ == "__main__":
    unittest.main()
