"""Isolated V14 lifecycle sidecar; V3 package format and favorites stay unchanged.

Only explicit replayed ledger events may retire/redirect IDs. An absent V3
record is NOT evidence of retirement. Root binds the exact V3 release and
ledger; callers must independently trust the lifecycle root before use.
No real data, disk writes, or deployment.
"""
from scripts.place_registry import PlaceRegistry
from scripts import scale_preview as v3

FORMAT = "atlas-synthetic-lifecycle-v1"
LOCK = dict(format=FORMAT, synthetic=True, publication_approved=False)
MAX_IDENTITIES = 400_000


def assemble(ledger, index, payload):
    """Build bounded inactive-ID shards from the same verified active release."""
    v3.verify(index, payload)
    registry = PlaceRegistry(ledger)
    document = registry.export()
    ids = [event["id"] for event in document["events"] if event["op"] == "create"]
    v3.require(len(ids) <= MAX_IDENTITIES, "lifecycle_count")
    states = {pid: registry.get(pid) for pid in ids}
    active = {}
    for path, raw in payload.items():
        if path.startswith("data/"):
            for row in v3.decode(raw)["records"]:
                active[row["id"]] = row["type"]
    expected = {pid: row["kind"] for pid, row in states.items() if row["status"] == "active"}
    v3.require(active == expected, "lifecycle_active_coverage")

    # Resolve redirect chains once, not once per chain member. The ledger
    # rejects cycles; still check the projected graph independently.
    terminals = {}
    def terminal(pid):
        chain, seen = [], set()
        while pid not in terminals:
            v3.require(pid in states and pid not in seen, "lifecycle_target")
            seen.add(pid)
            row = states[pid]
            if row["status"] != "redirect":
                terminals[pid] = row
                break
            chain.append(pid)
            pid = row["target"]
        end = terminals[pid]
        for member in chain:
            terminals[member] = end
        return end

    buckets = {}
    for pid, row in sorted(states.items()):
        if row["status"] == "active":
            continue
        end = terminal(pid)
        if row["status"] == "tombstone":
            entry = dict(id=pid, status="tombstone", target_id=None, target_status=None)
        else:
            entry = dict(id=pid, status="redirect", target_id=end["id"], target_status=end["status"])
        buckets.setdefault(v3.bucket(pid), []).append(entry)

    parts = {}
    def put(path, doc, count):
        raw = v3.encode(doc)
        v3.require(len(raw) <= v3.MAX_PART and path not in parts, "lifecycle_part_budget")
        parts[path] = raw
        return dict(path=path, sha256=v3.digest(raw), count=count)

    directory = {}
    for prefix, entries in sorted(buckets.items()):
        descriptors = []
        for start in range(0, len(entries), v3.PAGE_SIZE):
            chunk = entries[start:start + v3.PAGE_SIZE]
            path = f"lifecycle/{prefix}/{start // v3.PAGE_SIZE:04d}.json"
            descriptors.append(dict(put(path, dict(LOCK, bucket=prefix, entries=chunk), len(chunk)),
                                    first=chunk[0]["id"], last=chunk[-1]["id"]))
        directory[prefix] = put(f"lifecycle/{prefix}/index.json",
                                dict(LOCK, bucket=prefix, parts=descriptors), len(entries))
    root = dict(LOCK, data_release=index["release"], ledger_sha256=v3.digest(v3.encode(document)),
                active_count=len(active), inactive_count=len(states)-len(active), buckets=directory)
    root["release"] = v3.digest(v3.encode(root))
    v3.require(len(v3.encode(root)) <= v3.MAX_ROOT, "lifecycle_root_budget")
    return root, parts


def verify(root, parts, ledger, index, payload):
    """Offline independent reconstruction; missing, extra or modified bytes fail."""
    v3.require(isinstance(root, dict) and isinstance(parts, dict), "lifecycle_schema")
    expected, expected_parts = assemble(ledger, index, payload)
    v3.require(root == expected and parts == expected_parts, "lifecycle_mismatch")
    return root["inactive_count"]
