import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.source_provenance import inspect_pin


class SourceProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.path = "data/iller/demo.json"
        self.file = self.root / self.path
        self.file.parent.mkdir(parents=True)
        self.raw = json.dumps({"schema_version": 2, "il": "Sentetik", "I": [{"n": "Sentetik A"}], "ek": [None]}).encode()
        self.file.write_bytes(self.raw)
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.digest = "sha256:" + hashlib.sha256(self.raw).hexdigest()
        self.contract = {"datasets": {"lezzet": {"repo": "cisey/lezzet-atlasi", "ref": self.commit, "path": "data/iller/*.json"}}}
        self.item = {"revision": self.digest, "reference": "https://github.com/cisey/lezzet-atlasi/blob/" + self.commit + "/" + self.path,
                     "fields": {"raw.n": {"status": "approved", "reason": "synthetic fixture only", "approval": {
                         "evidence_url": "https://example.invalid/evidence", "reviewer": "fixture", "reviewed_on": "2026-01-01",
                         "valid_until": "2026-12-31", "license": "fixture", "obligations": ["fixture only"], "scope": "static_publication"}}}}
        self.policy = {"version": 1, "publication_enabled": False, "sources": {"lezzet_atlasi": {
            "reference": "https://github.com/cisey/lezzet-atlasi", "files": {"demo": self.item}}}}

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def inspect(self, **kw):
        args = dict(root=self.root, contract=self.contract, dataset="lezzet", path=self.path,
                    digest=self.digest, policy=self.policy, file_id="demo", fields={"name": "raw.n"}, as_of="2026-12-14")
        args.update(kw)
        return inspect_pin(**args)

    def test_committed_bytes_not_worktree_and_extra_count(self):
        self.file.write_text("modified worktree", encoding="utf-8")
        result = self.inspect()
        self.assertEqual(result["source_collection_counts"], {"I": 1, "ek": 1})
        self.assertEqual(result["malformed_rows"], 1)
        self.assertTrue(result["declared_permissions_pass"])
        self.assertFalse(result["complete_lineage_verified"])
        self.assertFalse(result["publication_approved"])

    def test_digest_mismatch(self):
        with self.assertRaisesRegex(ValueError, "snapshot_revision_mismatch"):
            self.inspect(digest="sha256:" + "0" * 64)

    def test_branch_not_pin(self):
        self.contract["datasets"]["lezzet"]["ref"] = "HEAD"
        with self.assertRaisesRegex(ValueError, "commit_pin_required"):
            self.inspect()

    def test_outside_path(self):
        for path in ("data/iller/../demo.json", "data/iller/./demo.json", "data/iller/nested/demo.json", "other.json"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "path_outside_contract"):
                self.inspect(path=path)

    def test_missing_blob(self):
        with self.assertRaisesRegex(ValueError, "regular_blob_required"):
            self.inspect(path="data/iller/missing.json")

    def test_wrong_policy_path(self):
        self.item["reference"] = self.item["reference"].replace("demo.json", "other.json")
        result = self.inspect()
        self.assertFalse(result["permission_file_bound"])
        self.assertFalse(result["declared_permissions_pass"])

    def test_source_wide_not_enough(self):
        self.policy["sources"]["lezzet_atlasi"] = self.item
        self.assertFalse(self.inspect()["declared_permissions_pass"])

    def test_expired_and_unknown_field(self):
        self.assertFalse(self.inspect(as_of="2027-01-01")["declared_permissions_pass"])
        self.assertFalse(self.inspect(fields={"name": "raw.unknown"})["declared_permissions_pass"])

    def test_wrong_policy_digest(self):
        self.item["revision"] = "sha256:" + "1" * 64
        self.assertFalse(self.inspect()["permission_file_bound"])

    def test_unbound_still_validates_requested_outputs_and_date(self):
        self.item["reference"] = "https://example.invalid/unbound"
        with self.assertRaisesRegex(ValueError, "requested_output_fields"):
            self.inspect(fields={"not_an_output": "raw.n"})
        with self.assertRaisesRegex(ValueError, "review_date"):
            self.inspect(as_of="invalid")

    def test_symlink_not_a_regular_blob(self):
        self.file.unlink()
        self.file.symlink_to("missing")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "symlink")
        self.contract["datasets"]["lezzet"]["ref"] = self.git("rev-parse", "HEAD").strip()
        with self.assertRaisesRegex(ValueError, "regular_blob_required"):
            self.inspect()
