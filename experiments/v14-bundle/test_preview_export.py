import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import scale_preview as v3
from scripts.place_registry import PlaceRegistry
import bundle_release as bundle
import lifecycle_contract as lifecycle
import discovery_contract as discovery
import preview_export as preview


class PreviewExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"bundle-http-preview"
        self.root.mkdir()
        rows=list(v3.generate(3))
        registry=PlaceRegistry()
        for r in rows:
            registry.apply(dict(op="create",id=r["id"],kind=r["type"],evidence="demo-create"))
        ledger=registry.export()
        i,p=v3.assemble(rows)
        l,lp=lifecycle.assemble(ledger,i,p)
        d,dp=discovery.assemble(i,p)
        self.args=(ledger,i,p,l,lp,d,dp)
        self.shell={name:b"synthetic shell" for name in preview.REQUIRED}
        self.doc,self.files=bundle.build(*self.args,self.shell)

    def test_projection_exact_allowlist_and_pin(self):
        projected=preview.project(self.files,self.doc["release"])
        self.assertNotIn("ledger.json",projected)
        self.assertNotIn("manifest.json",projected)
        self.assertNotIn("index.json",projected)
        self.assertTrue(all(p in preview.REQUIRED|{"trusted-fixture.js"} or
            p.startswith(("scale-preview-data/","discovery-preview-data/","lifecycle-preview-data/"))
            for p in projected))
        for key in ("data_release","discovery_release","lifecycle_release","release"):
            self.assertIn(self.doc[key].encode(),projected["trusted-fixture.js"])
        self.assertEqual(projected["scale-preview-data/index.json"],self.files["data/index.json"])
        self.assertEqual(projected["discovery-preview-data/index.json"],self.files["discovery/index.json"])
        self.assertEqual(projected["lifecycle-preview-data/index.json"],self.files["lifecycle/index.json"])

    def test_reject_mixed_pin_missing_shell_and_extra_private_file(self):
        with self.assertRaises(ValueError):
            preview.project(self.files,"0"*64)
        doc,files=bundle.build(*self.args,{"bundle-demo.html":b"missing scripts"})
        with self.assertRaisesRegex(ValueError,"preview_shell_missing"):
            preview.project(files,doc["release"])
        with self.assertRaises(ValueError):
            preview.project(dict(self.files,**{"private.txt":b"not public"}),self.doc["release"])

    def test_export_immutable_and_failure_cleanup(self):
        with patch("scripts.scale_release.write_file",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                preview.export(self.root,self.files,self.doc["release"])
        self.assertFalse(list(self.root.glob(".preview-*")))
        dest=preview.export(self.root,self.files,self.doc["release"])
        self.assertEqual({p.relative_to(dest).as_posix():p.read_bytes() for p in dest.rglob("*") if p.is_file()},
                         preview.project(self.files,self.doc["release"]))
        with self.assertRaisesRegex(ValueError,"preview_immutable"):
            preview.export(self.root,self.files,self.doc["release"])
