import copy
import unittest

from scripts import favorite_bridge as bridge, scale_preview as v3


class FavoriteBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc, cls.index, cls.payload, cls.rows = bridge.build()

    def plan(self, items, version=1, **kwargs):
        args = dict(source_version=version, target_index=self.index,
                    target_payload=self.payload)
        args.update(kwargs)
        return bridge.plan(items, **args)

    def test_known_source_both_versions(self):
        self.assertEqual(len(self.doc["entries"]), 6)
        for version in (1, 2):
            items = [e["v"+str(version)] for e in self.doc["entries"]]
            before = copy.deepcopy(items)
            result = self.plan(items, version)
            self.assertEqual(items, before)
            self.assertFalse(result["publication_approved"])
            self.assertEqual(result["target_release"], self.index["release"])
            self.assertEqual(sum(p["status"] == "review_required"
                                 for p in result["proposals"]), 5)
            self.assertEqual(sum(p["status"] == "retain"
                                 for p in result["proposals"]), 1)
            for proposal in result["proposals"]:
                if proposal["status"] == "review_required":
                    self.assertEqual(proposal["target"]["lat"], proposal["old_lat"])
                    self.assertEqual(proposal["target"]["lon"], proposal["old_lon"])

    def test_missing_district_retained(self):
        entry = next(e for e in self.doc["entries"] if e["target_id"] is None)
        self.assertEqual(self.plan([entry["v2"]], 2)["proposals"][0]["reason"],
                         "district_unresolved")

    def test_equal_coordinates_not_identity(self):
        rows = [r for r in self.rows.values() if r["type"] == "sarj"]
        self.assertEqual(len(rows), 2)
        self.assertEqual((rows[0]["lat"], rows[0]["lon"]),
                         (rows[1]["lat"], rows[1]["lon"]))
        self.assertNotEqual(rows[0]["id"], rows[1]["id"])

    def test_sequential_id_collision_rejected(self):
        index, payload = v3.assemble(v3.generate(6))
        self.assertTrue(set(self.rows) & {r["id"] for r in v3.generate(6)})
        with self.assertRaisesRegex(ValueError, "bridge_target_mismatch"):
            self.plan([], target_index=index, target_payload=payload)

    def test_rehashed_foreign_target_rejected(self):
        rows = [dict(r) for r in self.rows.values()]
        rows[0]["lat"] += 0.01
        index, payload = v3.assemble(rows)
        with self.assertRaisesRegex(ValueError, "bridge_target_mismatch"):
            self.plan([], target_index=index, target_payload=payload)

    def test_modified_target_bytes_rejected(self):
        payload = dict(self.payload)
        path = next(iter(payload))
        payload[path] += b" "
        with self.assertRaisesRegex(ValueError, "bridge_target_mismatch"):
            self.plan([], target_payload=payload)

    def test_stale_release_and_metadata_retained(self):
        item = self.doc["entries"][0]["v2"]
        for change in (dict(release="0"*64), dict(name="Sentetik Yanlış"),
                       dict(id="unknown"), dict(district_name="Yanlış")):
            result = self.plan([dict(item, **change)], 2)
            self.assertEqual(result["proposals"][0]["status"], "retain")

    def test_wrong_source_version_retained(self):
        item = self.doc["entries"][0]["v1"]
        self.assertEqual(self.plan([item], 2)["proposals"][0]["status"], "retain")

    def test_duplicate_and_malformed_batch_rejected(self):
        item = self.doc["entries"][0]["v1"]
        for items in ([item, item], [None], [dict(item, extra=True)],
                      [dict(item, id=[])], [item]*501):
            with self.assertRaises(ValueError):
                self.plan(items)
        with self.assertRaisesRegex(ValueError, "bridge_source_version"):
            self.plan([], True)

    def test_deterministic_and_no_publication(self):
        self.assertEqual(bridge.build(), bridge.build())
        self.assertFalse(self.doc["publication_approved"])
        self.assertEqual(self.doc["ledger_blob"], bridge.LEDGER_BLOB)
        self.assertEqual(self.index["count"], 5)
