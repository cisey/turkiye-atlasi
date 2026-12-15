import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.pinned_review import build_pinned_review
from scripts.source_ingestion import revision, prepare_reference, ADAPTER_REV
from scripts.publication_policy import DEPENDENCY_FIELDS

ROOT = Path(__file__).resolve().parents[1]
FIX = json.loads((ROOT / "tests/fixtures/ingestion-v1.json").read_text(encoding="utf-8"))


class PinnedReviewTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.git("init", "-q")
        self.reference_path = self.root / "ref.json"
        raw = json.dumps(FIX["reference"]).encode()
        self.reference_path.write_bytes(raw)
        self.ref_rev = revision(raw)
        self.reference = prepare_reference(self.reference_path, self.ref_rev)
        self.path = "data/iller/Sakarya.json"
        self.row = dict(FIX["lezzet"]["I"][0])
        self.file = self.root / self.path
        self.file.parent.mkdir(parents=True)
        self.write_doc([self.row], [])
        self.pin()
        self.policy = self.make_policy()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def write_doc(self, rows, extra):
        self.file.write_text(json.dumps({"schema_version": 2, "il": "Sakarya",
                                        "I": rows, "ek": extra}), encoding="utf-8")

    def pin(self):
        self.git("add", self.path)
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.rev = revision(self.file.read_bytes())
        self.contract = {"datasets": {"lezzet": {"repo": "cisey/lezzet-atlasi",
                         "ref": self.commit, "path": "data/iller/*.json"}}}
        self.spec = {"root": self.root, "dataset": "lezzet", "path": self.path,
                     "revision": self.rev, "file_id": "sakarya"}

    def make_policy(self):
        def item(rev, ref):
            approval = {"evidence_url": "https://example.invalid/evidence", "reviewer": "fixture",
                        "reviewed_on": "2026-01-01", "valid_until": "2026-12-31",
                        "license": "synthetic", "obligations": ["synthetic only"], "scope": "static_publication"}
            return {"revision": rev, "reference": ref,
                    "fields": {k: {"status": "approved", "reason": "fixture only", "approval": dict(approval)}
                               for k in DEPENDENCY_FIELDS}}
        url = "https://github.com/cisey/lezzet-atlasi"
        return {"version": 1, "publication_enabled": False, "sources": {
            "lezzet_atlasi": {"reference": url, "files": {"sakarya": item(self.rev, url + "/blob/" + self.commit + "/" + self.path)}},
            "demo_reference": item(self.ref_rev, "https://example.invalid/reference"),
            "atlas_derived": item(ADAPTER_REV, "https://example.invalid/adapter")}}

    def review(self, specs=None):
        return build_pinned_review([self.spec] if specs is None else specs, self.contract,
                                   self.reference, self.ref_rev, {}, self.ref_rev, self.policy, as_of="2026-12-14")

    def test_all_declared_fields_pass_but_never_publish(self):
        self.file.write_text("uncommitted", encoding="utf-8")
        r = self.review()
        self.assertEqual(r["review_only"], 1)
        self.assertEqual(r["permission_denied_review"], 0)
        self.assertTrue(r["source_pins"][0]["permission_file_bound"])
        self.assertFalse(r["complete_lineage_verified"])
        self.assertFalse(r["publication_approved"])
        self.assertEqual(r["published_records"], 0)
        self.assertNotIn(self.row["n"], json.dumps(r, ensure_ascii=False))

    def test_wrong_path_permission_blocks(self):
        self.policy["sources"]["lezzet_atlasi"]["files"]["sakarya"]["reference"] += ".wrong"
        r = self.review()
        self.assertFalse(r["source_pins"][0]["permission_file_bound"])
        self.assertEqual(r["permission_denied_review"], 1)

    def test_missing_derived_or_raw_permission_blocks(self):
        del self.policy["sources"]["atlas_derived"]["fields"]["rule.adapter"]
        self.assertEqual(self.review()["permission_denied_review"], 1)
        self.policy = self.make_policy()
        del self.policy["sources"]["lezzet_atlasi"]["files"]["sakarya"]["fields"]["raw.root.I"]
        self.assertEqual(self.review()["permission_denied_review"], 1)

    def test_duplicate_extra_invalid_quarantines_both(self):
        self.write_doc([self.row], [dict(self.row, e=None)])
        self.pin()
        self.policy = self.make_policy()
        r = self.review()
        self.assertEqual(r["total"], 2)
        self.assertEqual(r["duplicate_quarantine"], 2)
        self.assertEqual(r["review_only"], 0)

    def test_wrong_digest_aborts(self):
        self.spec["revision"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "snapshot_revision_mismatch"):
            self.review()

    def test_repeat_snapshot_aborts(self):
        with self.assertRaisesRegex(ValueError, "duplicate_snapshot"):
            self.review([self.spec, self.spec])

    def test_actual_names_still_rejected(self):
        self.write_doc([dict(self.row, n="Not a synthetic fixture")], [])
        self.pin()
        self.policy = self.make_policy()
        r = self.review()
        self.assertEqual(r["rejected"], 1)
        self.assertEqual(r["review_only"], 0)
