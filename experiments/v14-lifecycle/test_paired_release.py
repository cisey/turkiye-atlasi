import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import scale_preview as v3, scale_release as disk
from scripts.place_registry import PlaceRegistry
import lifecycle_contract as lifecycle
import paired_release as pair


class PairedReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "scale-pair-data"
        rows = list(v3.generate(12))
        registry = PlaceRegistry()
        for row in rows:
            registry.apply(dict(op="create", id=row["id"], kind=row["type"], evidence="demo-create"))
        def build(rows):
            ledger = registry.export()
            index, payload = v3.assemble(rows)
            sidecar, parts = lifecycle.assemble(ledger, index, payload)
            return ledger, index, payload, sidecar, parts
        self.a = build(rows)
        registry.apply(dict(op="redirect", id=rows[0]["id"], target=rows[1]["id"], evidence="demo-merge"))
        registry.apply(dict(op="tombstone", id=rows[2]["id"], evidence="demo-retire"))
        self.b = build([row for i,row in enumerate(rows) if i not in (0,2)])

    def test_publish_restore_and_keep_old(self):
        a = pair.publish(self.root, *self.a)
        b = pair.publish(self.root, *self.b)
        self.assertEqual(pair.active(self.root), b)
        self.assertEqual((b["active_count"], b["inactive_count"]), (10,2))
        self.assertNotEqual(a["data_release"], b["data_release"])
        self.assertNotEqual(a["lifecycle_release"], b["lifecycle_release"])
        self.assertEqual(pair.restore(self.root, a["release"]), a)
        self.assertEqual(pair.active(self.root), a)
        self.assertEqual(pair.read_pair(self.root/"releases"/b["release"], b["release"]), b)

    def test_mixed_versions_rejected(self):
        a = pair.publish(self.root, *self.a)
        ledger,index,payload,_,_ = self.b
        with self.assertRaises(ValueError):
            pair.publish(self.root, ledger,index,payload,self.a[3],self.a[4])
        self.assertEqual(pair.active(self.root), a)

    def test_pointer_failure_preserves_both(self):
        a = pair.publish(self.root,*self.a)
        raw = (self.root/"index.json").read_bytes()
        with patch("scripts.scale_release.os.replace",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                pair.publish(self.root,*self.b)
        self.assertEqual((self.root/"index.json").read_bytes(),raw)
        self.assertEqual(pair.active(self.root),a)
        b = pair.publish(self.root,*self.b)
        self.assertEqual(pair.active(self.root),b)

    def test_partial_write_preserves_both(self):
        a = pair.publish(self.root,*self.a)
        with patch("scripts.scale_release.write_file",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                pair.publish(self.root,*self.b)
        self.assertEqual(pair.active(self.root),a)
        self.assertFalse(list((self.root/"releases").glob(".staging-*")))

    def test_corruption_in_each_component_rejects_restore(self):
        a = pair.publish(self.root,*self.a)
        b = pair.publish(self.root,*self.b)
        pair.restore(self.root,a["release"])
        base = self.root/"releases"/b["release"]
        for rel in ("ledger.json","data/index.json","lifecycle/index.json",
                    "data/"+next(iter(self.b[2])),"lifecycle/"+next(iter(self.b[4]))):
            with self.subTest(rel=rel):
                target=base/rel
                old=target.read_bytes()
                target.write_bytes(b"{}")
                try:
                    with self.assertRaises(ValueError):
                        pair.restore(self.root,b["release"])
                    self.assertEqual(pair.active(self.root),a)
                finally:
                    target.write_bytes(old)

    def test_extra_file_and_symlink_rejected(self):
        a=pair.publish(self.root,*self.a)
        b=pair.publish(self.root,*self.b)
        pair.restore(self.root,a["release"])
        extra=self.root/"releases"/b["release"]/"extra.json"
        extra.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            pair.restore(self.root,b["release"])
        extra.unlink()
        extra.symlink_to(self.root/"index.json")
        with self.assertRaisesRegex(ValueError,"pair_symlink"):
            pair.restore(self.root,b["release"])
        self.assertEqual(pair.active(self.root),a)

    def test_lock_and_post_commit_sync(self):
        a=pair.publish(self.root,*self.a)
        b=pair.publish(self.root,*self.b)
        pair.restore(self.root,a["release"])
        with disk.writer_lock(self.root):
            with self.assertRaisesRegex(ValueError,"release_writer_busy"):
                pair.restore(self.root,b["release"])
        with patch("scripts.scale_release.sync_dir",side_effect=OSError("injected fsync")):
            with self.assertRaises(disk.PointerDurabilityError) as exc:
                pair.restore(self.root,b["release"])
        self.assertEqual(exc.exception.release,b["release"])
        self.assertEqual(pair.active(self.root),b)

    def test_aggregate_limits_and_destination(self):
        with self.assertRaisesRegex(ValueError,"pair_output_directory"):
            pair.publish(self.root.parent/"preview-data",*self.a)
        a=pair.publish(self.root,*self.a)
        with patch("paired_release.MAX_BYTES",1):
            with self.assertRaises(ValueError):
                pair.publish(self.root,*self.b)
            with self.assertRaises(ValueError):
                pair.active(self.root)
        self.assertEqual(pair.active(self.root),a)
