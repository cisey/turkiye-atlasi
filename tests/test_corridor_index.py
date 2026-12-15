import unittest
from scripts.scale_preview import assemble, generate, decode, encode, digest
from scripts.corridor_index import build, verify_sidecar


class CorridorIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = list(generate(501, skew=True))
        for i, row in enumerate(rows):
            row["lat"] = 40.1234567 + (i % 20) * .01
            row["lon"] = 29.8765432 + (i % 30) * .01
        cls.index, cls.payload = assemble(rows)

    def test_every_page_and_outward_bounds(self):
        raw = build(self.index, self.payload)
        doc = decode(raw)
        self.assertEqual(doc["release"], self.index["release"])
        self.assertEqual(sum(p[4] for p in doc["pages"]), 501)
        self.assertEqual(len(doc["pages"]), sum(p.startswith("data/") for p in self.payload))
        for code, kind, district, n, count, s, w, north, east in doc["pages"]:
            rows = decode(self.payload[f"data/{code}/{kind}/{district}/{n:04d}.json"])["records"]
            self.assertEqual(count, len(rows))
            for row in rows:
                self.assertLessEqual(s / 100000, row["lat"])
                self.assertLessEqual(row["lat"], north / 100000)
                self.assertLessEqual(w / 100000, row["lon"])
                self.assertLessEqual(row["lon"], east / 100000)
        self.assertEqual(verify_sidecar(raw, self.index, self.payload), digest(raw))

    def test_wrong_bounds_and_missing_page_rejected(self):
        doc = decode(build(self.index, self.payload))
        doc["pages"][0][5] += 1
        with self.assertRaisesRegex(ValueError, "corridor_index_mismatch"):
            verify_sidecar(encode(doc), self.index, self.payload)
        doc = decode(build(self.index, self.payload))
        doc["pages"].pop()
        with self.assertRaisesRegex(ValueError, "corridor_index_mismatch"):
            verify_sidecar(encode(doc), self.index, self.payload)

    def test_corrupt_payload_rejected(self):
        bad = dict(self.payload)
        path = next(p for p in bad if p.startswith("data/"))
        bad[path] = b"{}"
        with self.assertRaisesRegex(ValueError, "part_digest"):
            build(self.index, bad)

    def test_empty_release(self):
        index, payload = assemble([])
        doc = decode(build(index, payload))
        self.assertEqual(doc["pages"], [])
        self.assertEqual(doc["count"], 0)
