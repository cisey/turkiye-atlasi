import copy
import unittest
from scripts.location_access import review
from scripts.publication_policy import FIELDS

REV = "sha256:" + "a"*64
DAY = "2026-12-14"
URL = "https://example.invalid/evidence"
def approval():
    return {"evidence_url": URL, "reviewer": "Sentetik", "reviewed_on": "2026-12-01",
            "valid_until": "2026-12-31", "license": "Sentetik", "obligations": ["Sentetik"],
            "scope": "static_publication"}
def policy():
    return {"version": 1, "publication_enabled": False, "sources": {"demo": {
        "reference": URL, "revision": REV,
        "fields": {k: {"status": "approved", "reason": "Sentetik test", "approval": approval()}
                   for k in ("lat", "lon", "access_lat", "access_lon", "access_mode", "access_role")}
    }}}
def lineage(fields):
    return {k: [{"source": "demo", "revision": REV, "field": k}] for k in fields}
def place():
    return {"place_id": "demo:place", "map_point": {"lat": 40, "lon": 30,
            "evidence_url": URL, "lineage": lineage(("lat","lon"))}, "access_points": []}
def access(aid="demo:entrance", mode="driving", role="entrance"):
    return {"id": aid, "mode": mode, "role": role, "lat": 40, "lon": 30,
            "evidence_url": URL, "lineage": lineage(("access_lat","access_lon","access_mode","access_role"))}

class LocationAccessTests(unittest.TestCase):
    def check(self, record, rules=None):
        return review(record, policy() if rules is None else rules, as_of=DAY)

    def test_map_point_never_becomes_entrance(self):
        r = self.check(place())
        self.assertTrue(r["map_declared_permissions_pass"])
        self.assertEqual(r["modes"]["driving"]["status"], "entrance_unknown")
        self.assertFalse(r["publication_approved"])
        self.assertFalse(r["map_location_verified"])

    def test_mode_role_separation_and_no_implicit_approval(self):
        d = place()
        d["access_points"] = [access("walk","walking"), access("exit","driving","exit"),
                              access("parking","driving","parking")]
        r = self.check(d)
        self.assertEqual(r["modes"]["walking"]["entrance_candidates"], 1)
        self.assertEqual(r["modes"]["driving"]["entrance_candidates"], 0)
        self.assertTrue(r["access_points"][0]["coincident_with_map"])
        self.assertTrue(r["access_points"][0]["declared_permissions_pass"])
        self.assertFalse(r["access_points"][0]["navigation_approved"])
        self.assertFalse(r["modes"]["walking"]["navigation_approved"])
        self.assertNotIn("lat", r["access_points"][0])
        self.assertNotIn("lon", r["access_points"][0])

    def test_access_permissions_are_separate(self):
        d = place(); d["access_points"] = [access()]
        p = policy()
        p["sources"]["demo"]["fields"]["access_lat"] = {"status":"pending","reason":"Bekliyor","approval":None}
        r = self.check(d,p)
        self.assertTrue(r["map_declared_permissions_pass"])
        self.assertFalse(r["access_points"][0]["declared_permissions_pass"])
        self.assertEqual(r["access_points"][0]["denied_fields"], {"access_lat":["pending"]})

    def test_missing_lineage_and_wrong_revision(self):
        d = place(); d["access_points"] = [access()]
        d["access_points"][0]["lineage"]["access_lon"][0]["revision"] = "sha256:"+"b"*64
        self.assertEqual(self.check(d)["access_points"][0]["denied_fields"],{"access_lon":["unverified_revision"]})
        del d["access_points"][0]["lineage"]["access_role"]
        with self.assertRaisesRegex(ValueError,"point_lineage_coverage"):
            self.check(d)

    def test_reject_invalid_points_and_roles(self):
        for field, value in (("lat", True), ("lon", float("nan")), ("mode","cycling"),
                             ("role","center"), ("evidence_url","http://example.invalid")):
            d = place(); a = access(); a[field] = value; d["access_points"] = [a]
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(d)

    def test_duplicate_identity_and_capacity(self):
        d = place(); d["access_points"] = [access(), access()]
        with self.assertRaisesRegex(ValueError,"access_identity"):
            self.check(d)
        d["access_points"] = [access(str(i)) for i in range(17)]
        with self.assertRaisesRegex(ValueError,"access_point_limit"):
            self.check(d)
        d["access_points"] = [access(d["place_id"])]
        with self.assertRaisesRegex(ValueError,"access_identity"):
            self.check(d)

    def test_lock_cannot_be_bypassed(self):
        d = place(); d["access_points"] = [access()]
        p = policy(); p["publication_enabled"] = True
        with self.assertRaisesRegex(ValueError,"publication_locked"):
            self.check(d,p)
