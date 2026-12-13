"""Synthetic-only persistent station registry. Explicit decisions, never proximity merges."""
import json
import math
import re
import sqlite3
import unicodedata
import uuid
from contextlib import contextmanager

VERSION = 1
KINDS = {"akaryakit", "sarj"}
SCHEMES = {"station", "operator_station"}  # a licence/operator alone is not a station
DEMO = re.compile(r"demo-[A-Za-z0-9._-]{1,100}")

def clean(value, limit=200):
    if (not isinstance(value, str) or not value or value != value.strip()
            or len(value) > limit or any(unicodedata.category(c).startswith("C") for c in value)):
        raise ValueError("invalid_text")
    return value

def external(source, scheme, external_id):
    if not isinstance(source, str) or not DEMO.fullmatch(source):
        raise ValueError("synthetic_source_required")
    if not isinstance(scheme, str) or scheme not in SCHEMES:
        raise ValueError("station_identity_scheme")
    if not isinstance(external_id, str) or not DEMO.fullmatch(external_id):
        raise ValueError("synthetic_external_id_required")
    return source, scheme, external_id

def metadata(name, brand, lat, lon):
    clean(name)
    clean(brand)
    if not name.startswith("Sentetik "):
        raise ValueError("synthetic_name_required")
    for v, lo, hi in ((lat, 35, 43), (lon, 25, 46)):
        if type(v) not in (int, float) or not lo <= v <= hi or not math.isfinite(v):
            raise ValueError("invalid_coordinate")
    return dict(name=name, brand=brand, lat=lat, lon=lon)

class StationRegistry:
    """Local SQLite prototype; IDs are assigned once, persisted, and not recycled.

    Only explicit evidence-bearing decisions write. Source IDs are case-sensitive
    and namespace-scoped; no name/brand/location matching or automatic revival.
    The demo marker is a test guard, not source provenance authentication.
    """
    def __init__(self, path):
        self._db = sqlite3.connect(path, timeout=5, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        try:
            self._db.execute("PRAGMA foreign_keys=ON")
            with self._transaction():
                version = self._db.execute("PRAGMA user_version").fetchone()[0]
                if version == 0:
                    if self._db.execute("SELECT 1 FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' LIMIT 1").fetchone():
                        raise ValueError("unrecognized_database")
                    self._db.execute("""CREATE TABLE stations(
                        id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('akaryakit','sarj')),
                        status TEXT NOT NULL CHECK(status IN ('active','closed')),
                        name TEXT NOT NULL, brand TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL)""")
                    self._db.execute("""CREATE TABLE bindings(
                        source TEXT NOT NULL, scheme TEXT NOT NULL, external_id TEXT NOT NULL,
                        station_id TEXT NOT NULL REFERENCES stations(id),
                        PRIMARY KEY(source,scheme,external_id))""")
                    self._db.execute("""CREATE TABLE events(
                        seq INTEGER PRIMARY KEY AUTOINCREMENT, station_id TEXT NOT NULL REFERENCES stations(id),
                        action TEXT NOT NULL, evidence TEXT NOT NULL, payload TEXT NOT NULL)""")
                    self._db.execute("PRAGMA user_version=1")
                elif version != VERSION:
                    raise ValueError("registry_version")
                else:
                    # Fail on missing expected tables instead of silently resetting state.
                    for table in ("stations", "bindings", "events"):
                        self._db.execute("SELECT 1 FROM " + table + " LIMIT 1")
        except Exception:
            self._db.close()
            raise

    @contextmanager
    def _transaction(self):
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._db.commit()
        except BaseException:
            self._db.rollback()
            raise

    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.close()
    def close(self):
        self._db.close()

    def _event(self, sid, action, evidence, payload):
        self._db.execute("INSERT INTO events(station_id,action,evidence,payload) VALUES(?,?,?,?)",
                         (sid, action, evidence, json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)))

    def get(self, sid):
        row = self._db.execute("SELECT * FROM stations WHERE id=?", (sid,)).fetchone()
        return dict(row) if row else None

    def _require(self, sid):
        clean(sid)
        row = self.get(sid)
        if row is None:
            raise ValueError("unknown_station")
        return row

    def lookup(self, source, scheme, external_id):
        key = external(source, scheme, external_id)
        row = self._db.execute("SELECT station_id FROM bindings WHERE source=? AND scheme=? AND external_id=?", key).fetchone()
        return self.get(row[0]) if row else None

    def create(self, kind, source, scheme, external_id, *, name, brand, lat, lon, evidence):
        if not isinstance(kind, str) or kind not in KINDS:
            raise ValueError("station_kind")
        key = external(source, scheme, external_id)
        data = metadata(name, brand, lat, lon)
        clean(evidence, 1000)
        with self._transaction():
            if self.lookup(*key) is not None:
                raise ValueError("binding_exists")
            sid = "demo-station-" + uuid.uuid4().hex
            self._db.execute("INSERT INTO stations VALUES(?,?,?,?,?,?,?)",
                             (sid, kind, "active", name, brand, lat, lon))
            self._db.execute("INSERT INTO bindings VALUES(?,?,?,?)", (*key, sid))
            self._event(sid, "create", evidence, {"kind":kind, "binding":key, **data})
        return sid

    def attach(self, sid, source, scheme, external_id, *, kind, evidence):
        key = external(source, scheme, external_id)
        clean(evidence, 1000)
        with self._transaction():
            current = self._require(sid)
            if current["kind"] != kind:
                raise ValueError("station_kind_conflict")
            previous = self.lookup(*key)
            if previous is not None:
                if previous["id"] != sid:
                    raise ValueError("binding_conflict")
                return False  # idempotent; no duplicate event
            if current["status"] != "active":
                raise ValueError("station_closed")
            self._db.execute("INSERT INTO bindings VALUES(?,?,?,?)", (*key, sid))
            self._event(sid, "attach", evidence, {"binding":key})
        return True

    def update(self, sid, *, name, brand, lat, lon, evidence):
        data = metadata(name, brand, lat, lon)
        clean(evidence, 1000)
        with self._transaction():
            current = self._require(sid)
            if current["status"] != "active":
                raise ValueError("station_closed")
            before = {k:current[k] for k in data}
            if before == data:
                return False
            self._db.execute("UPDATE stations SET name=?,brand=?,lat=?,lon=? WHERE id=?",
                             (name, brand, lat, lon, sid))
            self._event(sid, "update", evidence, {"before":before, "after":data})
        return True

    def set_status(self, sid, status, *, evidence):
        if not isinstance(status, str) or status not in ("active","closed"):
            raise ValueError("station_status")
        clean(evidence, 1000)
        with self._transaction():
            current = self._require(sid)
            if current["status"] == status:
                return False
            self._db.execute("UPDATE stations SET status=? WHERE id=?", (status,sid))
            self._event(sid, "status", evidence, {"before":current["status"],"after":status})
        return True

    def history(self, sid):
        self._require(sid)
        return [{"seq":r["seq"], "action":r["action"], "evidence":r["evidence"],
                 "payload":json.loads(r["payload"])}
                for r in self._db.execute("SELECT * FROM events WHERE station_id=? ORDER BY seq",(sid,))]
