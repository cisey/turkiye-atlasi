import json
import unittest
from scripts.place_registry import PlaceRegistry


class PlaceRegistryTests(unittest.TestCase):
    def setUp(self):
        self.r = PlaceRegistry()
        self.a = self.r.create("gezi", evidence="demo-create-a")
        self.b = self.r.create("gezi", evidence="demo-create-b")

    def event(self, op, pid=None, **fields):
        self.r.apply(dict(op=op, id=pid or self.a, evidence="demo-review", **fields))

    def attach(self, pid=None, source="demo-source", key="demo-key"):
        self.event("attach", pid, source=source, key=key)

    def test_identity_survives_source_and_kind_change(self):
        self.attach()
        self.event("reclassify", kind="lezzet")
        self.attach(source="demo-new-source", key="demo-new-key")
        self.event("detach", source="demo-source", key="demo-key")
        self.assertIsNone(self.r.lookup("demo-source", "demo-key"))
        self.assertEqual(self.r.lookup("demo-new-source", "demo-new-key")["id"], self.a)
        self.assertEqual(self.r.get(self.a)["kind"], "lezzet")
        restored = PlaceRegistry(json.loads(json.dumps(self.r.export())))
        self.assertEqual(restored.export(), self.r.export())
        self.assertEqual(restored.get(self.a), self.r.get(self.a))

    def test_detach_reserves_alias_and_can_reattach_original(self):
        self.attach()
        self.event("detach", source="demo-source", key="demo-key")
        before = self.r.export()
        with self.assertRaisesRegex(ValueError, "alias_reserved"):
            self.attach(self.b)
        self.assertEqual(before, self.r.export())
        self.attach()
        self.assertEqual(self.r.lookup("demo-source", "demo-key")["id"], self.a)

    def test_namespaces_and_case_are_distinct(self):
        self.attach()
        self.attach(self.b, source="demo-other")
        self.attach(self.b, key="demo-Key")
        self.assertEqual(self.r.lookup("demo-source", "demo-key")["id"], self.a)
        self.assertEqual(self.r.lookup("demo-other", "demo-key")["id"], self.b)
        self.assertEqual(self.r.lookup("demo-source", "demo-Key")["id"], self.b)

    def test_redirect_chain_and_tombstone(self):
        c = self.r.create("gezi", evidence="demo-create-c")
        self.attach()
        self.event("redirect", target=self.b)
        self.event("redirect", self.b, target=c)
        self.assertEqual(self.r.resolve(self.a)["id"], c)
        self.assertEqual(self.r.lookup("demo-source", "demo-key")["id"], c)
        self.event("tombstone", c)
        self.assertEqual(self.r.resolve(self.a)["status"], "tombstone")
        self.assertEqual(self.r.lookup("demo-source", "demo-key")["status"], "tombstone")
        restored = PlaceRegistry(self.r.export())
        self.assertEqual(restored.resolve(self.a), self.r.resolve(self.a))

    def test_bad_redirects_do_not_mutate(self):
        other = self.r.create("sarj", evidence="demo-other")
        before = self.r.export()
        for target in (self.a, other, "synthetic:place:"+"f"*32, None):
            with self.assertRaises(ValueError):
                self.event("redirect", target=target)
        self.assertEqual(before, self.r.export())
        self.event("redirect", target=self.b)
        before = self.r.export()
        with self.assertRaises(ValueError):
            self.event("redirect", self.b, target=self.a)
        self.assertEqual(before, self.r.export())

    def test_terminal_identity_cannot_be_reused_or_revived(self):
        self.event("tombstone")
        before = self.r.export()
        for op, fields in (("create", {"kind":"gezi"}), ("reclassify", {"kind":"sarj"}),
                           ("attach", {"source":"demo-s","key":"demo-k"}), ("tombstone", {})):
            with self.assertRaises(ValueError):
                self.event(op, **fields)
        self.assertEqual(before, self.r.export())

    def test_strict_synthetic_and_schema_guards(self):
        before = self.r.export()
        for bad in (None, [], {"op":[]}, {"op":"attach","id":self.a,"source":"real",
                                          "key":"demo-k","evidence":"demo-e"},
                    {"op":"reclassify","id":self.a,"kind":[],"evidence":"demo-e"},
                    {"op":"tombstone","id":self.a,"evidence":"unverified"},
                    {"op":"tombstone","id":self.a,"evidence":"demo-e","extra":True}):
            with self.assertRaises(ValueError):
                self.r.apply(bad)
        self.assertEqual(before, self.r.export())
        for bad in ({"version":True,"synthetic":True,"events":[]},
                    {"version":1,"synthetic":False,"events":[]},
                    {"version":1,"synthetic":True,"events":[before["events"][0]]*2}):
            with self.assertRaises(ValueError):
                PlaceRegistry(bad)

    def test_external_copies_do_not_mutate_registry(self):
        doc = self.r.export()
        doc["events"][0]["kind"] = "sarj"
        row = self.r.get(self.a)
        row["kind"] = "sarj"
        self.assertEqual(self.r.get(self.a)["kind"], "gezi")
        self.assertEqual(self.r.export()["events"][0]["kind"], "gezi")
        self.assertIsNone(self.r.resolve("synthetic:place:"+"f"*32))
