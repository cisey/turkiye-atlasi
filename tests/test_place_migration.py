import unittest
from unittest.mock import patch
from scripts.place_migration import (LEGACY_RELEASE, SNAPSHOT_FIELDS,
                                     candidate, load_registry, plan_bookmark, rehearse)
from scripts.preview_package import collect


class PlaceMigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior, cls.pairs = rehearse()

    def bookmark(self, old):
        return dict({k:self.prior[old][k] for k in SNAPSHOT_FIELDS}, release=LEGACY_RELEASE)

    def test_all_six_map_without_metadata_loss(self):
        self.assertEqual(len(self.pairs), 6)
        self.assertEqual(set(self.prior), set(self.pairs))
        self.assertEqual(len({r["id"] for r in self.pairs.values()}), 6)
        for old, row in self.pairs.items():
            self.assertTrue(row["id"].startswith("synthetic:place:"))
            self.assertEqual(dict(row, id=old), self.prior[old])
            plan = plan_bookmark(self.bookmark(old), self.prior, self.pairs)
            self.assertEqual(plan["status"], "candidate")
            self.assertEqual(plan["snapshot"]["id"], row["id"])
            self.assertNotIn("release", plan["snapshot"])

    def test_same_coordinates_do_not_merge_stations(self):
        rows = [r for r in self.pairs.values() if r["type"] == "sarj"]
        self.assertEqual(len(rows), 2)
        self.assertEqual((rows[0]["lat"], rows[0]["lon"]), (rows[1]["lat"], rows[1]["lon"]))
        self.assertNotEqual(rows[0]["id"], rows[1]["id"])

    def test_wrong_snapshot_never_migrates(self):
        old = next(iter(self.prior))
        for field, value in (("name","Sentetik Yanlış"),("type","other"),("province_code","00"),
                             ("district_name","Yanlış"),("release","0"*64),("id","unknown")):
            bookmark = dict(self.bookmark(old), **{field:value})
            self.assertEqual(plan_bookmark(bookmark,self.prior,self.pairs)["status"], "review_required")
        self.assertEqual(plan_bookmark(None,self.prior,self.pairs)["status"], "review_required")

    def test_unresolved_bookmark_is_retained_for_review(self):
        old = next(iter(self.prior))
        bookmark = self.bookmark(old)
        before = dict(bookmark)
        self.assertEqual(plan_bookmark(bookmark,self.prior,{})["reason"], "identity_unresolved")
        self.assertEqual(bookmark,before)

    def test_registry_digest_pinned(self):
        with patch("scripts.place_migration.LEDGER_BLOB", "0"*40):
            with self.assertRaisesRegex(ValueError,"ledger_blob_mismatch"):
                load_registry()

    def test_wrong_category_fails_closed(self):
        r = load_registry()
        pid = r.lookup("demo-gezi_atlasi","demo-demo-gez-1")["id"]
        r.apply(dict(op="reclassify", id=pid,kind="lezzet",evidence="demo-test"))
        results,_ = collect()
        with self.assertRaisesRegex(ValueError,"registry_kind_conflict"):
            candidate(results,r)

    def test_removed_alias_fails_closed(self):
        r = load_registry()
        pid = r.lookup("demo-gezi_atlasi","demo-demo-gez-1")["id"]
        r.apply(dict(op="detach",id=pid,source="demo-gezi_atlasi",key="demo-demo-gez-1",evidence="demo-test"))
        results,_ = collect()
        with self.assertRaisesRegex(ValueError,"registry_identity_unresolved"):
            candidate(results,r)

    def test_two_rows_resolving_to_one_identity_fail_closed(self):
        r = load_registry()
        a = r.lookup("demo-gezi_atlasi","demo-demo-gez-1")["id"]
        b = r.lookup("demo-gezi_atlasi","demo-demo-gez-2")["id"]
        r.apply(dict(op="redirect",id=a,target=b,evidence="demo-test"))
        results,_ = collect()
        with self.assertRaisesRegex(ValueError,"registry_collision"):
            candidate(results,r)
