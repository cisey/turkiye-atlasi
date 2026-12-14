"""V15 pinned review integration; synthetic adapter only, never publishes."""
from pathlib import Path
import tempfile

from scripts.publication_policy import assess, day, validate_policy
from scripts.source_ingestion import SOURCES, ADAPTER_REV, review_snapshot
from scripts.source_provenance import read_pinned_blob, policy_file_bound
from scripts.review_batch import MAX_ROWS, MAX_SNAPSHOTS, _summarize_results


def build_pinned_review(snapshots, contract, reference, ref_rev, bindings,
                        bindings_rev, policy, *, as_of, spatial=None):
    """Read exact Git objects, bind all generated source dependencies to files,
    reuse duplicate quarantine, and return only aggregate review information.

    Reference, binding and adapter approvals are still declarations; this is
    not a production trust boundary. The existing synthetic-only adapter lock
    is deliberately unchanged. No records or source bytes are returned.
    """
    validate_policy(policy)
    day(as_of)
    if not isinstance(snapshots, (list, tuple)) or not 0 < len(snapshots) <= MAX_SNAPSHOTS:
        raise ValueError("snapshot_batch")
    seen, results, pins = set(), [], []
    total = 0
    with tempfile.TemporaryDirectory(prefix="atlas-pinned-") as directory:
        temporary = Path(directory) / "source.json"
        for spec in snapshots:
            if not isinstance(spec, dict) or set(spec) != {"root", "dataset", "path", "revision", "file_id"}:
                raise ValueError("snapshot_spec")
            dataset, path, rev, file_id = (spec[k] for k in ("dataset", "path", "revision", "file_id"))
            if not all(isinstance(x, str) for x in (dataset, path, rev, file_id)) or dataset not in SOURCES:
                raise ValueError("snapshot_spec")
            key = (dataset, path)
            if key in seen:
                raise ValueError("duplicate_snapshot")
            seen.add(key)
            raw, pin = read_pinned_blob(spec["root"], contract, dataset, path, rev)
            bound = policy_file_bound(policy, pin, file_id)
            temporary.write_bytes(raw)
            result = review_snapshot(dataset, temporary, rev, reference, ref_rev,
                                     bindings, bindings_rev, policy, as_of=as_of, spatial=spatial)
            temporary.unlink()
            total += result["total"]
            if total > MAX_ROWS:
                raise ValueError("batch_row_limit")
            for candidate in result["review_candidates"]:
                lineage = candidate["lineage"]
                for deps in lineage.values():
                    # Every derived value depends on the exact adapter revision.
                    adapter = {"source": "atlas_derived", "revision": ADAPTER_REV, "field": "rule.adapter"}
                    if adapter not in deps:
                        deps.append(adapter)
                    for dependency in deps:
                        if dependency["source"] == SOURCES[dataset]:
                            if dependency["revision"] != rev:
                                raise ValueError("lineage_revision_mismatch")
                            dependency["file"] = file_id
                permission = assess(policy, lineage, as_of=as_of)
                if not bound:
                    permission["declared_permissions_pass"] = False
                    for field in lineage:
                        reasons = permission["denied_fields"].setdefault(field, [])
                        if "file_pin_not_bound" not in reasons:
                            reasons.append("file_pin_not_bound")
                candidate["permission"] = permission
            results.append(result)
            pins.append({"dataset": dataset, "path": path, "commit": pin["commit"],
                         "revision": rev, "blob": pin["blob"], "bytes": pin["bytes"],
                         "permission_file_bound": bound,
                         "source_collection_counts": result["source_collection_counts"]})
    report = _summarize_results(results, total)
    report.update(format="atlas-pinned-review-summary-v1", source_pins=pins,
                  complete_lineage_verified=False, location_verified=False,
                  publication_lock=True)
    return report
