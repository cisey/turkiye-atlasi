import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.scale_preview import assemble, generate
from scripts.scale_release import (publish, active, restore, writer_lock,
                                   PointerDurabilityError, sync_dir)


class ScaleReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "scale-preview-data"
        self.a = assemble(generate(15))
        self.b = assemble(generate(30))

    def test_atomic_switch_and_restore(self):
        a = publish(self.root, *self.a)
        old_bytes = (self.root / "index.json").read_bytes()
        b = publish(self.root, *self.b)
        self.assertNotEqual(a["release"], b["release"])
        self.assertEqual(active(self.root), b)
        self.assertEqual(restore(self.root, a["release"]), a)
        self.assertEqual((self.root / "index.json").read_bytes(), old_bytes)
        self.assertEqual(active(self.root), a)
        self.assertEqual(publish(self.root, *self.a), a)

    def test_pointer_switch_failure_retains_previous(self):
        a = publish(self.root, *self.a)
        before = (self.root / "index.json").read_bytes()
        with patch("scripts.scale_release.os.replace", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                publish(self.root, *self.b)
        self.assertEqual((self.root / "index.json").read_bytes(), before)
        self.assertEqual(active(self.root), a)
        self.assertFalse(list(self.root.glob(".index-*")))

    def test_partial_write_failure_retains_previous(self):
        a = publish(self.root, *self.a)
        with patch("scripts.scale_release.write_file", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                publish(self.root, *self.b)
        self.assertEqual(active(self.root), a)
        self.assertFalse(list((self.root / "releases").glob(".staging-*")))

    def test_corrupt_release_cannot_replace_active(self):
        a = publish(self.root, *self.a)
        b = publish(self.root, *self.b)
        restore(self.root, a["release"])
        target = self.root / "releases" / b["release"] / next(iter(self.b[1]))
        target.write_bytes(b"bad")
        with self.assertRaises(ValueError):
            restore(self.root, b["release"])
        with self.assertRaises(ValueError):
            publish(self.root, *self.b)
        self.assertEqual(active(self.root), a)

    def test_symlink_payload_rejected(self):
        a = publish(self.root, *self.a)
        b = publish(self.root, *self.b)
        restore(self.root, a["release"])
        target = self.root / "releases" / b["release"] / next(iter(self.b[1]))
        other = Path(self.tmp.name) / "outside"
        other.write_bytes(target.read_bytes())
        target.unlink()
        target.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "release_symlink"):
            restore(self.root, b["release"])
        self.assertEqual(active(self.root), a)

    def test_invalid_destination_and_restore_id(self):
        with self.assertRaisesRegex(ValueError, "scale_output_directory"):
            publish(self.root.parent / "preview-data", *self.a)
        a = publish(self.root, *self.a)
        with self.assertRaisesRegex(ValueError, "release_id"):
            restore(self.root, "../outside")
        self.assertEqual(active(self.root), a)

    def test_bad_candidate_never_switches(self):
        a = publish(self.root, *self.a)
        index, payload = self.b
        bad = dict(payload)
        bad.pop(next(iter(bad)))
        with self.assertRaises(ValueError):
            publish(self.root, index, bad)
        self.assertEqual(active(self.root), a)

    def test_concurrent_writer_rejected_and_retry(self):
        a = publish(self.root, *self.a)
        with writer_lock(self.root):
            with self.assertRaisesRegex(ValueError, "release_writer_busy"):
                publish(self.root, *self.b)
            with self.assertRaisesRegex(ValueError, "release_writer_busy"):
                restore(self.root, a["release"])
            self.assertEqual(active(self.root), a)
        b = publish(self.root, *self.b)
        self.assertEqual(active(self.root), b)
        self.assertTrue((self.root / ".writer.lock").is_file())

    def test_post_replace_sync_failure_is_distinct(self):
        a = publish(self.root, *self.a)
        b = publish(self.root, *self.b)
        restore(self.root, a["release"])

        def fail_root(path):
            if path == self.root:
                raise OSError("injected root fsync")
            return sync_dir(path)

        with patch("scripts.scale_release.sync_dir", side_effect=fail_root):
            with self.assertRaises(PointerDurabilityError) as exc:
                restore(self.root, b["release"])
        self.assertEqual(exc.exception.release, b["release"])
        self.assertEqual(active(self.root), b)
        self.assertEqual(restore(self.root, a["release"]), a)

    def test_aggregate_release_limits(self):
        a = publish(self.root, *self.a)
        with patch("scripts.scale_release.MAX_RELEASE_FILES", 1):
            with self.assertRaisesRegex(ValueError, "release_file_count"):
                active(self.root)
            with self.assertRaisesRegex(ValueError, "release_total_budget"):
                publish(self.root, *self.b)
        with patch("scripts.scale_release.MAX_RELEASE_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "release_total_budget"):
                active(self.root)
            with self.assertRaisesRegex(ValueError, "release_total_budget"):
                publish(self.root, *self.b)
        self.assertEqual(active(self.root), a)

    def test_lock_symlink_rejected(self):
        self.root.mkdir()
        outside = Path(self.tmp.name) / "outside"
        outside.write_text("unchanged")
        (self.root / ".writer.lock").symlink_to(outside)
        with self.assertRaises(OSError):
            publish(self.root, *self.a)
        self.assertEqual(outside.read_text(), "unchanged")
        self.assertFalse((self.root / "index.json").exists())
