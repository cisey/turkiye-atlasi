import copy
import unittest
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
from lifecycle_contract import assemble, verify


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(v3.generate(6))
        self.registry = PlaceRegistry()
        self.ids = [r["id"] for r in self.rows]
        for row in self.rows:
            self.registry.apply(dict(op="create", id=row["id"], kind=row["type"], evidence="demo-create"))
        self.a, self.b, self.c, self.d, self.e, self.f = self.ids

    def event(self, op, pid, **fields):
        self.registry.apply(dict(op=op, id=pid, evidence="demo-review", **fields))

    def build(self, active_ids):
        index, payload = v3.assemble(row for row in self.rows if row["id"] in active_ids)
        ledger = self.registry.export()
        root, parts = assemble(ledger, index, payload)
        return root, parts, ledger, index, payload

    def entries(self, parts):
        return {e["id"]: e for path, raw in parts.items() if not path.endswith("/index.json")
                for e in v3.decode(raw)["entries"]}

    def test_active_only(self):
        root, parts, *args = self.build(self.ids)
        self.assertEqual(verify(root, parts, *args), 0)
        self.assertEqual(parts, {})
        self.assertEqual(root["active_count"], 6)
        self.assertFalse(root["publication_approved"])

    def test_redirect_chain_and_retirement(self):
        self.event("redirect", self.a, target=self.b)
        self.event("redirect", self.b, target=self.c)
        self.event("tombstone", self.d)
        root, parts, *args = self.build([self.c,self.e,self.f])
        self.assertEqual(verify(root, parts, *args), 3)
        entries = self.entries(parts)
        self.assertEqual(entries[self.a], dict(id=self.a,status="redirect",target_id=self.c,target_status="active"))
        self.assertEqual(entries[self.d], dict(id=self.d,status="tombstone",target_id=None,target_status=None))
        self.event("tombstone", self.c)
        root, parts, *args = self.build([self.e,self.f])
        self.assertEqual(verify(root, parts, *args), 4)
        self.assertEqual(self.entries(parts)[self.a]["target_status"], "tombstone")

    def test_missing_active_not_retired(self):
        with self.assertRaisesRegex(ValueError, "lifecycle_active_coverage"):
            self.build(self.ids[:-1])

    def test_retired_in_active_data_rejected(self):
        self.event("tombstone", self.a)
        with self.assertRaisesRegex(ValueError, "lifecycle_active_coverage"):
            self.build(self.ids)

    def test_unknown_or_changed_kind_rejected(self):
        self.event("reclassify", self.a, kind="sarj")
        with self.assertRaisesRegex(ValueError, "lifecycle_active_coverage"):
            self.build(self.ids)
        index,payload=v3.assemble([dict(self.rows[0],id="synthetic:place:"+"f"*32)])
        with self.assertRaisesRegex(ValueError, "lifecycle_active_coverage"):
            assemble(self.registry.export(),index,payload)

    def test_modified_sidecar_and_stale_release_rejected(self):
        self.event("tombstone", self.a)
        root,parts,ledger,index,payload=self.build(self.ids[1:])
        wrong=copy.deepcopy(root);wrong["ledger_sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"lifecycle_mismatch"):
            verify(wrong,parts,ledger,index,payload)
        path=next(iter(parts))
        with self.assertRaisesRegex(ValueError,"lifecycle_mismatch"):
            verify(root,dict(parts,**{path:b"{}"}),ledger,index,payload)
        index2,payload2=v3.assemble(dict(row,name=row["name"]+" güncel") for row in self.rows[1:])
        with self.assertRaisesRegex(ValueError,"lifecycle_mismatch"):
            verify(root,parts,ledger,index2,payload2)


if __name__ == "__main__":
    unittest.main()
