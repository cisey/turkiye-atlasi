"""V14B reproducible synthetic benchmarks, isolated temporary files only."""
import json
import platform
import resource
import statistics
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

from scripts.scale_preview import assemble, benchmark, generate
from scripts.scale_release import active, publish, restore


def timed(fn, *args):
    start = time.perf_counter()
    result = fn(*args)
    return result, round(time.perf_counter() - start, 3)


def disk_trial():
    with tempfile.TemporaryDirectory(prefix="atlas-scale-") as tmp:
        root = Path(tmp) / "scale-preview-data"
        old, old_payload = assemble(generate(10_000))
        new, new_payload = assemble(generate(200_000, skew=True))
        _, old_seconds = timed(publish, root, old, old_payload)
        before = (root / "index.json").read_bytes()
        # Candidate is fully written and verified, but pointer update fails.
        with patch("scripts.scale_release.os.replace", side_effect=OSError("injected pointer failure")):
            try:
                publish(root, new, new_payload)
            except OSError as exc:
                if str(exc) != "injected pointer failure":
                    raise
            else:
                raise AssertionError("pointer failure not exercised")
        assert (root / "index.json").read_bytes() == before
        assert active(root) == old
        # Reuse only a verified immutable candidate.
        _, retry_seconds = timed(publish, root, new, new_payload)
        current, active_seconds = timed(active, root)
        assert current == new and current["count"] == 200_000
        _, restore_seconds = timed(restore, root, old["release"])
        assert active(root) == old
        assert (root / "index.json").read_bytes() == before
        # Corrupt a real large candidate and demonstrate rollback remains usable.
        target = root / "releases" / new["release"] / next(iter(new_payload))
        target.write_bytes(b"corrupt")
        try:
            restore(root, new["release"])
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt restore accepted")
        assert active(root) == old
        assert not list(root.glob(".index-*"))
        assert not list((root / "releases").glob(".staging-*"))
        return {"old_records": 10_000, "candidate_records": 200_000,
                "old_publish_seconds": old_seconds, "verified_retry_seconds": retry_seconds,
                "active_verify_seconds": active_seconds, "restore_seconds": restore_seconds,
                "pointer_failure_preserved": True, "corrupt_restore_rejected": True,
                "old_release": old["release"], "new_release": new["release"],
                "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                "synthetic": True, "published_records": 0}


def main():
    print(json.dumps({"environment": platform.platform(), "python": platform.python_version(),
                      "repetitions": 3, "storage": "runner temporary local disk"}, sort_keys=True), flush=True)
    for count, skew in ((10_000, False), (200_000, False), (200_000, True)):
        trials = [benchmark(count, skew=skew) for _ in range(3)]
        assert len({x["release"] for x in trials}) == 1
        summary = {"count": count, "skew": skew, "release": trials[0]["release"],
                   "root_bytes": trials[0]["root_bytes"],
                   "first_view_max_raw_bytes": trials[0]["first_view_max_raw_bytes"]}
        for field in ("build_seconds", "verify_seconds"):
            values = [x[field] for x in trials]
            summary[field] = {"samples": values, "median": statistics.median(values), "worst": max(values)}
        print("V14_REPEAT " + json.dumps(summary, sort_keys=True), flush=True)
    print("V14_DISK " + json.dumps(disk_trial(), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
