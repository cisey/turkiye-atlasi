import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from scripts.audit_lezzet import PROFILE_FIELDS
from scripts.lezzet_inventory import inventory


class LezzetInventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.folder = self.root / "data/iller"
        self.folder.mkdir(parents=True)
        self.row = dict.fromkeys(PROFILE_FIELDS, "")
        self.row.update(id="0x01:0x02", n="fixture-never-report", e=40, b=30)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def commit(self):
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD").strip()

    def write(self, name, rows, extra):
        (self.folder / (name + ".json")).write_text(json.dumps({
            "schema_version": 2, "il": name, "I": rows, "ek": extra}), encoding="utf-8")

    def test_extra_and_canonical_duplicates_no_values(self):
        self.write("Sakarya", [self.row], [dict(self.row, id="0X1:0X2")])
        result = inventory(self.root, self.commit(), ["Sakarya"])
        self.assertEqual(result["totals"]["total"], 2)
        self.assertEqual(result["totals"]["ek"], 1)
        self.assertEqual(result["totals"]["duplicate_rows"], 2)
        self.assertEqual(result["totals"]["duplicate_excess"], 1)
        self.assertNotIn("fixture-never-report", json.dumps(result))
        self.assertFalse(result["quality_pass"])
        self.assertFalse(result["publication_approved"])

    def test_clean_and_committed_bytes(self):
        self.write("İzmir", [self.row], [])
        commit = self.commit()
        self.write("İzmir", [], [])
        result = inventory(self.root, commit, ["İzmir"])
        self.assertEqual(result["totals"]["I"], 1)
        self.assertTrue(result["quality_pass"])
        self.assertFalse(result["location_verified"])

    def test_missing_province(self):
        self.write("Sakarya", [], [])
        with self.assertRaisesRegex(ValueError, "province_coverage"):
            inventory(self.root, self.commit(), ["Sakarya", "Kocaeli"])

    def test_unknown_fields_and_malformed(self):
        self.write("Sakarya", [dict(self.row, private_fixture="secret"), None], [])
        result = inventory(self.root, self.commit(), ["Sakarya"])
        self.assertEqual(result["totals"]["unknown_field_occurrences"], 1)
        self.assertEqual(result["totals"]["malformed_rows"], 1)
        self.assertNotIn("private_fixture", json.dumps(result))
        self.assertFalse(result["quality_pass"])

    def test_bad_extra_schema(self):
        self.write("Sakarya", [], {})
        with self.assertRaisesRegex(ValueError, "lezzet_extra_schema"):
            inventory(self.root, self.commit(), ["Sakarya"])
