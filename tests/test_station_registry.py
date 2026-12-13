import sqlite3
import tempfile
import unittest
from pathlib import Path
from scripts.station_registry import StationRegistry

DATA=dict(name="Sentetik İstasyon",brand="Sentetik Marka",lat=40.75,lon=30.4)
class StationRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"registry.sqlite"
        self.r=StationRegistry(self.path)
        self.addCleanup(self.r.close)

    def create(self, key="demo-one", source="demo-operator-a", kind="sarj", **changes):
        return self.r.create(kind,source,"operator_station",key,evidence="Sentetik inceleme",
                             **(DATA | changes))

    def test_same_location_not_merged(self):
        a=self.create()
        b=self.create(source="demo-operator-b")
        c=self.create(key="demo-two")
        self.assertEqual(len({a,b,c}),3)

    def test_persistence_and_brand_coordinate_change(self):
        sid=self.create()
        self.r.update(sid,**(DATA|{"brand":"Sentetik Yeni","lon":30.41}),evidence="Sentetik düzeltme")
        with StationRegistry(self.path) as other:
            rec=other.lookup("demo-operator-a","operator_station","demo-one")
            self.assertEqual(rec["id"],sid)
            self.assertEqual(rec["brand"],"Sentetik Yeni")
            self.assertEqual(rec["lon"],30.41)
            self.assertEqual([e["action"] for e in other.history(sid)],["create","update"])

    def test_duplicate_creation_rejected(self):
        sid=self.create()
        with self.assertRaisesRegex(ValueError,"binding_exists"):
            self.create()
        self.assertEqual(len(self.r.history(sid)),1)

    def test_explicit_attach_idempotent(self):
        sid=self.create()
        args=(sid,"demo-epdk","station","demo-123")
        self.assertTrue(self.r.attach(*args,kind="sarj",evidence="Sentetik kanıt"))
        self.assertFalse(self.r.attach(*args,kind="sarj",evidence="Sentetik tekrar"))
        self.assertEqual(self.r.lookup(*args[1:])["id"],sid)
        self.assertEqual(len(self.r.history(sid)),2)

    def test_conflicting_binding_never_reassigned(self):
        a=self.create()
        b=self.create(key="demo-two")
        with self.assertRaisesRegex(ValueError,"binding_conflict"):
            self.r.attach(b,"demo-operator-a","operator_station","demo-one",kind="sarj",evidence="Sentetik hata")
        self.assertEqual(self.r.lookup("demo-operator-a","operator_station","demo-one")["id"],a)
        self.assertEqual(len(self.r.history(b)),1)

    def test_kind_conflict(self):
        sid=self.create()
        with self.assertRaisesRegex(ValueError,"station_kind_conflict"):
            self.r.attach(sid,"demo-epdk","station","demo-123",kind="akaryakit",evidence="Sentetik hata")

    def test_closure_preserves_key_and_explicit_reopen(self):
        sid=self.create()
        self.r.set_status(sid,"closed",evidence="Sentetik kapanış")
        self.assertEqual(self.r.lookup("demo-operator-a","operator_station","demo-one")["status"],"closed")
        with self.assertRaisesRegex(ValueError,"binding_exists"):
            self.create()
        with self.assertRaisesRegex(ValueError,"station_closed"):
            self.r.update(sid,**DATA,evidence="Sentetik hata")
        with self.assertRaisesRegex(ValueError,"station_closed"):
            self.r.attach(sid,"demo-other","station","demo-x",kind="sarj",evidence="Sentetik hata")
        self.r.set_status(sid,"active",evidence="Sentetik yeniden açılış")
        self.assertEqual(self.r.get(sid)["status"],"active")
        self.assertEqual(len(self.r.history(sid)),3)

    def test_operator_or_licence_not_identity(self):
        for scheme in ("operator","licence"):
            with self.assertRaisesRegex(ValueError,"station_identity_scheme"):
                self.r.create("sarj","demo-epdk",scheme,"demo-x",**DATA,evidence="Sentetik")

    def test_bad_input_and_real_guard(self):
        for changes in ({"lat":float("nan")},{"lon":True},{"name":"Gerçek İstasyon"}):
            with self.assertRaises(ValueError):
                self.create(**changes)
        with self.assertRaisesRegex(ValueError,"synthetic_source_required"):
            self.create(source="epdk")
        self.assertIsNone(self.r.lookup("demo-operator-a","operator_station","demo-one"))

    def test_noop_updates_not_logged(self):
        sid=self.create()
        self.assertFalse(self.r.update(sid,**DATA,evidence="Sentetik tekrar"))
        self.assertFalse(self.r.set_status(sid,"active",evidence="Sentetik tekrar"))
        self.assertEqual(len(self.r.history(sid)),1)

    def test_unrecognized_database_not_replaced(self):
        path=Path(self.tmp.name)/"other.sqlite"
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE unrelated(value TEXT)")
        with self.assertRaisesRegex(ValueError,"unrecognized_database"):
            StationRegistry(path)
        with sqlite3.connect(path) as db:
            self.assertIsNotNone(db.execute("SELECT name FROM sqlite_master WHERE name='unrelated'").fetchone())

    def test_concurrent_connections_reject_duplicate(self):
        sid=self.create()
        with StationRegistry(self.path) as other:
            with self.assertRaisesRegex(ValueError,"binding_exists"):
                other.create("sarj","demo-operator-a","operator_station","demo-one",**DATA,evidence="Sentetik tekrar")
            self.assertEqual(other.lookup("demo-operator-a","operator_station","demo-one")["id"],sid)
