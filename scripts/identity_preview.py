"""V13B/2 versioned synthetic identity package; isolated from active preview."""
from collections import defaultdict
from scripts.place_migration import rehearse, LEGACY_RELEASE, SNAPSHOT_FIELDS, LEDGER_BLOB
from scripts.preview_package import assemble, encode, sha, PROVINCES, KINDS

FORMAT = "atlas-synthetic-preview-v2"


def assemble_identity_preview():
    prior, pairs = rehearse()
    old_index, old_payload = assemble()
    grouped = defaultdict(list)
    for row in pairs.values():
        grouped[row["province_code"], row["type"]].append(row)
    payload = {}
    provinces = []
    for code, name in PROVINCES.items():
        categories = []
        for kind in KINDS:
            rows = sorted(grouped[code, kind], key=lambda r: r["id"])
            path = f"iller/{code}/{kind}.json" if rows else None
            if path:
                payload[path] = encode(dict(format=FORMAT, synthetic=True,
                    publication_approved=False, province=code, type=kind, records=rows))
            categories.append(dict(type=kind, count=len(rows), path=path,
                sha256=sha(payload[path]) if path else None, ids=[r["id"] for r in rows]))
        provinces.append(dict(code=code, name=name, categories=categories))
    # Bind old exact snapshots to new IDs; no real source IDs or raw data.
    mapping = dict(format="atlas-synthetic-migration-v1", synthetic=True,
        publication_approved=False, from_release=LEGACY_RELEASE,
        entries=[dict(old={k: prior[old][k] for k in SNAPSHOT_FIELDS},
                      new_id=pairs[old]["id"]) for old in sorted(prior)])
    payload["identity-migration.json"] = encode(mapping)
    # Preserve old provenance metadata while binding the new ledger revision.
    import json
    versions = json.loads(old_payload["veri-surumleri.json"])
    versions["format"] = FORMAT
    versions["identity_ledger_blob"] = LEDGER_BLOB
    payload["veri-surumleri.json"] = encode(versions)
    manifest = dict(format=FORMAT, synthetic=True, publication_approved=False,
        published_records=0, count=len(pairs), provinces=provinces,
        quarantine=old_index["quarantine"],
        versions=dict(path="veri-surumleri.json", sha256=sha(payload["veri-surumleri.json"])),
        migration=dict(path="identity-migration.json", sha256=sha(payload["identity-migration.json"]),
                       from_release=LEGACY_RELEASE))
    return dict(manifest, release=sha(encode(manifest))), payload
