"""V13A synthetic, replayable place identity ledger; no publication authority.

Caller must retain the ledger between releases. No automatic spatial/name matching.
Only explicit decisions can create, attach, detach, reclassify, redirect or retire.
"""
import re
import uuid

ID = re.compile(r"synthetic:place:[a-f0-9]{32}")
KEY = re.compile(r"demo-[A-Za-z0-9._:-]{1,120}")
KINDS = frozenset(("gezi", "lezzet", "akaryakit", "sarj"))
FIELDS = {
    "create": {"id", "kind"},
    "attach": {"id", "source", "key"},
    "detach": {"id", "source", "key"},
    "reclassify": {"id", "kind"},
    "redirect": {"id", "target"},
    "tombstone": {"id"},
}


def valid_id(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def valid_key(value):
    return isinstance(value, str) and KEY.fullmatch(value) is not None


class PlaceRegistry:
    """Single-writer in-memory projection of a serializable, ordered event ledger.

    Source aliases are case-sensitive and reserved even after detach. An old
    alias cannot silently identify another place. Redirects are irreversible;
    tombstones are terminal. Every event needs a synthetic decision reference.
    """

    def __init__(self, document=None):
        self._places = {}
        self._aliases = {}
        self._events = []
        if document is not None:
            if (not isinstance(document, dict)
                    or set(document) != {"version", "synthetic", "events"}
                    or type(document["version"]) is not int
                    or document["version"] != 1
                    or document["synthetic"] is not True
                    or not isinstance(document["events"], list)):
                raise ValueError("registry_format")
            for event in document["events"]:
                self.apply(event)

    def export(self):
        return {"version": 1, "synthetic": True,
                "events": [dict(event) for event in self._events]}

    def get(self, place_id):
        if not valid_id(place_id):
            raise ValueError("place_id")
        row = self._places.get(place_id)
        return dict(row) if row is not None else None

    def resolve(self, place_id):
        """Return final record, including a tombstone; never guess an unknown ID."""
        row = self.get(place_id)
        seen = set()
        while row is not None and row["status"] == "redirect":
            if row["id"] in seen:
                raise ValueError("redirect_cycle")
            seen.add(row["id"])
            row = self.get(row["target"])
        return row

    def lookup(self, source, key):
        if not valid_key(source) or not valid_key(key):
            raise ValueError("source_alias")
        binding = self._aliases.get((source, key))
        return self.resolve(binding[0]) if binding and binding[1] else None

    def create(self, kind, *, evidence):
        place_id = "synthetic:place:" + uuid.uuid4().hex
        self.apply({"op": "create", "id": place_id, "kind": kind,
                    "evidence": evidence})
        return place_id

    def apply(self, event):
        if not isinstance(event, dict):
            raise ValueError("event_shape")
        op = event.get("op")
        if not isinstance(op, str) or op not in FIELDS:
            raise ValueError("event_operation")
        if set(event) != FIELDS[op] | {"op", "evidence"}:
            raise ValueError("event_shape")
        pid = event["id"]
        if not valid_id(pid) or not valid_key(event["evidence"]):
            raise ValueError("event_identity_or_evidence")
        if op in ("create", "reclassify"):
            kind = event["kind"]
            if not isinstance(kind, str) or kind not in KINDS:
                raise ValueError("place_kind")
        current = self._places.get(pid)
        if op == "create":
            if current is not None:
                raise ValueError("place_exists")
            self._places[pid] = {"id": pid, "kind": kind, "status": "active",
                                 "target": None}
        else:
            if current is None or current["status"] != "active":
                raise ValueError("place_not_active")
            if op in ("attach", "detach"):
                source, key = event["source"], event["key"]
                if not valid_key(source) or not valid_key(key):
                    raise ValueError("source_alias")
                alias = (source, key)
                previous = self._aliases.get(alias)
                if op == "attach":
                    if previous is not None and previous[0] != pid:
                        raise ValueError("alias_reserved")
                    if previous == (pid, True):
                        raise ValueError("alias_already_attached")
                    self._aliases[alias] = (pid, True)
                else:
                    if previous != (pid, True):
                        raise ValueError("alias_not_attached")
                    self._aliases[alias] = (pid, False)
            elif op == "reclassify":
                if current["kind"] == kind:
                    raise ValueError("same_kind")
                current["kind"] = kind
            elif op == "redirect":
                target = event["target"]
                other = self.get(target)
                if (target == pid or other is None or other["status"] != "active"
                        or other["kind"] != current["kind"]):
                    raise ValueError("redirect_target")
                current.update(status="redirect", target=target)
            elif op == "tombstone":
                current["status"] = "tombstone"
        self._events.append(dict(event))
