import json
import tempfile
import unittest
from pathlib import Path
from scripts.identity_preview import assemble_identity_preview, FORMAT
from scripts.place_migration import LEGACY_RELEASE, rehearse, LEDGER_BLOB
from scripts.preview_package import assemble, build, encode, sha


class IdentityPreviewTests(unittest.TestCase):
    def test_manifest_integrity_and_separate_format(self):
        index, payload = assemble_identity_preview()
        self.assertEqual(index["format"], FORMAT)
        self.assertEqual(index["count"], 6)
        self.assertEqual(index["published_records"], 0)
        self.assertIs(index["publication_approved"], False)
        self.assertEqual(len(payload), 7)
        manifest = dict(index)
        release = manifest.pop("release")
        self.assertEqual(release, sha(encode(manifest)))
        self.assertNotEqual(release, LEGACY_RELEASE)
        self.assertEqual(index["migration"]["from_release"], LEGACY_RELEASE)
        self.assertEqual(index["migration"]["sha256"], sha(payload["identity-migration.json"]))
        self.assertEqual(index["versions"]["sha256"], sha(payload["veri-surumleri.json"]))
        self.assertEqual(json.loads(payload["veri-surumleri.json"])["identity_ledger_blob"], LEDGER_BLOB)

    def test_mapping_exact_and_all_targets_present(self):
        index, payload = assemble_identity_preview()
        prior, pairs = rehearse()
        migration = json.loads(payload["identity-migration.json"])
        self.assertEqual(migration["from_release"], LEGACY_RELEASE)
        self.assertIs(migration["publication_approved"], False)
        self.assertEqual(len(migration["entries"]), 6)
        actual = {}
        for p in index["provinces"]:
            for c in p["categories"]:
                if not c["count"]:
                    self.assertEqual(c["ids"], [])
                    self.assertIsNone(c["path"])
                    continue
                self.assertEqual(c["sha256"], sha(payload[c["path"]]))
                doc = json.loads(payload[c["path"]])
                self.assertEqual(doc["format"], FORMAT)
                self.assertEqual(c["ids"], [r["id"] for r in doc["records"]])
                for r in doc["records"]:
                    self.assertNotIn(r["id"], actual)
                    self.assertEqual(r["type"], c["type"])
                    self.assertEqual(r["province_code"], p["code"])
                    actual[r["id"]] = r
        for e in migration["entries"]:
            old = e["old"]["id"]
            self.assertEqual(e["old"], {k:prior[old][k] for k in ("id","name","type","province_code","district_name")})
            self.assertEqual(actual[e["new_id"]], pairs[old])
        self.assertEqual(set(actual), {e["new_id"] for e in migration["entries"]})
        raw = b"".join(payload.values())
        for restricted in (b"source_id", b"maps_url", b"google_puan", b"0xa:0xb", b"demo-station-"):
            self.assertNotIn(restricted, raw)

    def test_v1_and_v2_builds_are_deterministic_and_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            v1 = Path(tmp) / "preview-data"
            v2 = Path(tmp) / "identity-preview-data"
            old = build(v1)
            before = (v1 / "index.json").read_bytes()
            new = build(v2, identity_v2=True)
            self.assertEqual(new, build(v2, identity_v2=True))
            self.assertEqual(old, assemble()[0])
            self.assertEqual(old["release"], LEGACY_RELEASE)
            self.assertEqual((v1 / "index.json").read_bytes(), before)
            self.assertEqual(json.loads((v2 / "index.json").read_bytes()), new)
            for path, raw in assemble_identity_preview()[1].items():
                self.assertEqual((v2 / "releases" / new["release"] / path).read_bytes(), raw)
            with self.assertRaisesRegex(ValueError, "preview_output_directory"):
                build(v1, identity_v2=True)
            with self.assertRaisesRegex(ValueError, "preview_output_directory"):
                build(v2)

    def test_corrupt_v2_payload_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "identity-preview-data"
            index = build(root, identity_v2=True)
            before = (root / "index.json").read_bytes()
            (root / "releases" / index["release"] / "identity-migration.json").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "release_content_mismatch"):
                build(root, identity_v2=True)
            self.assertEqual((root / "index.json").read_bytes(), before)
