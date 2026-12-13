import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.preview_package import assemble, build, sha, encode, preview_records, fixture_bytes

class PreviewPackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"preview-data"

    def test_golden_package_and_missing_categories(self):
        index,payload=assemble()
        self.assertEqual(index["count"],6)
        self.assertEqual(index["published_records"],0)
        self.assertFalse(index["publication_approved"])
        counts={(p["code"],c["type"]):c["count"] for p in index["provinces"] for c in p["categories"]}
        self.assertEqual(counts,{("41","gezi"):1,("41","lezzet"):0,("41","akaryakit"):1,("41","sarj"):0,
                                 ("54","gezi"):1,("54","lezzet"):1,("54","akaryakit"):0,("54","sarj"):2})
        self.assertEqual(len(payload),6)
        for p in index["provinces"]:
            for c in p["categories"]:
                if c["count"]:
                    self.assertEqual(c["sha256"],sha(payload[c["path"]]))
                    rows=json.loads(payload[c["path"]])["records"]
                    self.assertEqual(len(rows),c["count"])
                    for row in rows:
                        self.assertTrue(row["synthetic"])
                        self.assertTrue(row["id"].startswith("synthetic:"))
                        self.assertNotIn("source_id",row)
                        self.assertNotIn("rating",row)
                        self.assertNotIn("maps_url",row)
                else:
                    self.assertIsNone(c["path"])
        self.assertNotIn(b"0xa:0xb",b"".join(payload.values()))

    def test_deterministic_and_immutable(self):
        a=build(self.root)
        b=build(self.root)
        self.assertEqual(a,b)
        self.assertEqual(json.loads((self.root/"index.json").read_bytes()),a)
        self.assertEqual(len(list((self.root/"releases").iterdir())),1)
        release=dict(a)
        digest=release.pop("release")
        self.assertEqual(digest,sha(encode(release)))

    def test_invalid_fixture_hash(self):
        with patch("scripts.preview_package.FIXTURE_BLOB","0"*40):
            with self.assertRaisesRegex(ValueError,"fixture_blob_mismatch"):
                fixture_bytes()

    def test_index_replace_failure_preserves_previous(self):
        build(self.root)
        previous=(self.root/"index.json").read_bytes()
        with patch("scripts.preview_package.os.replace",side_effect=OSError("test")):
            with self.assertRaises(OSError):
                build(self.root)
        self.assertEqual(previous,(self.root/"index.json").read_bytes())
        self.assertEqual(list(self.root.glob(".index-*")),[])

    def test_corrupt_release_never_reused(self):
        a=build(self.root)
        p=self.root/"releases"/a["release"]/"iller/41/gezi.json"
        p.write_bytes(b"corrupt")
        previous=(self.root/"index.json").read_bytes()
        with self.assertRaisesRegex(ValueError,"release_content_mismatch"):
            build(self.root)
        self.assertEqual(previous,(self.root/"index.json").read_bytes())

    def test_production_output_rejected(self):
        with self.assertRaisesRegex(ValueError,"preview_output_directory"):
            build(self.root.parent/"data")
        self.assertFalse((self.root.parent/"data").exists())

    def test_rejected_duplicate_quarantines_candidate(self):
        from scripts.preview_package import collect
        results,_=collect()
        row=results[0]["review_candidates"][0]["record"]["id"]
        results[1]["identity_keys"][0]=row
        self.assertEqual(len(preview_records(results)),5)

    def test_preview_filter_attributes(self):
        _,payload=assemble()
        museum=json.loads(payload["iller/41/gezi.json"])["records"][0]
        self.assertIs(museum["muzekart"],True)
        self.assertEqual(museum["donem"],"Osmanlı")
        castle=json.loads(payload["iller/54/gezi.json"])["records"][0]
        self.assertIsNone(castle["muzekart"])
        stations=json.loads(payload["iller/54/sarj.json"])["records"]
        self.assertEqual({(r["brand"],r["charge_kw"],r["charge_type"]) for r in stations},
                         {("Sentetik A",22,"AC"),("Sentetik B",150,"AC/DC")})

    def test_identity_directory_and_quarantine_reporting(self):
        from scripts.preview_package import collect, duplicate_quarantine
        index,payload=assemble()
        self.assertEqual(index["quarantine"],{"groups":0,"rows":0})
        ids=[]
        for p in index["provinces"]:
            for c in p["categories"]:
                self.assertEqual(c["ids"],[r["id"] for r in json.loads(payload[c["path"]])["records"]] if c["count"] else [])
                ids.extend(c["ids"])
        self.assertEqual(len(ids),len(set(ids)))
        results,_=collect()
        results[1]["identity_keys"][0]=results[0]["review_candidates"][0]["record"]["id"]
        self.assertEqual(duplicate_quarantine(results),{"groups":1,"rows":2})
