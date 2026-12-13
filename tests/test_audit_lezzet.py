import json
import tempfile
import unittest
from pathlib import Path
from scripts.audit_lezzet import audit, failed, normalize, PROVINCES

def row(ident="0x1:0x2", **changes):
    return dict({"id": ident, "e": 40.7, "b": 30.4, "n": "Sentetik", "c": "Merkez"}, **changes)

class LezzetAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, province, rows, filename=None):
        (self.root / (filename or province + ".json")).write_text(
            json.dumps({"schema_version": 2, "il": province, "I": rows}), encoding="utf-8")

    def test_malformed_row_does_not_abort_file(self):
        self.write("Sakarya", [row(), "oops", row("0x3:0x4"), row("0x5:0x6", e=None, b=None)])
        r = audit(self.root)
        self.assertEqual(r["records"], 4)
        self.assertEqual(r["malformed_rows"], 1)
        self.assertEqual(r["bad_coordinates"], 1)
        self.assertEqual(r["null_coordinate_pairs"], 1)
        self.assertTrue(failed(r, 1))

    def test_extreme_coordinates(self):
        self.write("Sakarya", [row(f"0x{i:x}:0x2", e=v) for i,v in enumerate(
            [10**400, float("inf"), float("nan"), True, None, "40.7"])])
        r = audit(self.root)
        self.assertEqual(r["records"], 6)
        self.assertEqual(r["bad_coordinates"], 6)

    def test_cross_province_duplicate(self):
        self.write("Gaziantep", [row()])
        self.write("Kilis", [row()])
        r = audit(self.root)
        self.assertEqual(r["duplicate_ids"], 1)
        self.assertEqual(r["duplicate_locations"][0]["repeat"]["file"], "Kilis.json")
        self.assertTrue(failed(r, 2))

    def test_invalid_documents_continue(self):
        (self.root / "Ankara.json").write_text("[")
        (self.root / "Bursa.json").write_text("[]")
        self.write("Sakarya", [row()])
        r = audit(self.root)
        self.assertEqual(r["records"], 1)
        self.assertEqual(len(r["errors"]), 2)

    def test_missing_province(self):
        for i, p in enumerate(PROVINCES[:-1]):
            self.write(p, [row(f"0x{i:x}:0x2")])
        r = audit(self.root)
        self.assertEqual(r["provinces"], 80)
        self.assertEqual(r["missing_provinces"], ["duzce"])
        self.assertTrue(failed(r))

    def test_valid_and_profile(self):
        self.write("Şanlıurfa", [row(p="4,5", t="")], "Sanliurfa.json")
        r = audit(self.root)
        self.assertFalse(failed(r, 1))
        self.assertEqual(r["field_types"]["p"], {"str": 1})
        self.assertEqual(r["empty_fields"]["t"], 1)
        self.assertEqual(r["field_types"]["s"], {"missing": 1})
        self.assertEqual(normalize("İZMİR"), normalize("Izmir"))

    def test_filename_and_id_mismatch(self):
        self.write("Sakarya", [row("not-a-hex-pair")], "Kocaeli.json")
        r = audit(self.root)
        self.assertEqual(len(r["errors"]), 2)
        self.assertTrue(failed(r, 1))

    def test_case_insensitive_hex_duplicates(self):
        self.write("Gaziantep", [row("0x1a:0x2b")])
        self.write("Kilis", [row("0X1A:0X2B")])
        r = audit(self.root)
        self.assertEqual(r["duplicate_ids"], 1)
        self.assertTrue(failed(r, 2))

    def test_invalid_names(self):
        self.write("Sakarya", [row(f"0x{i:x}:0x2", n=v)
                               for i,v in enumerate(["", "   ", None, 123])])
        r = audit(self.root)
        self.assertEqual(len(r["errors"]), 4)
        self.assertTrue(failed(r, 1))

    def test_hex_length_limit(self):
        self.write("Sakarya", [row("0x" + "a"*17 + ":0x2")])
        self.assertTrue(failed(audit(self.root), 1))
