import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import scale_preview as v3, scale_release as disk
from scripts.place_registry import PlaceRegistry
import lifecycle_contract as lifecycle
import discovery_contract as discovery
import bundle_release as bundle


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"scale-bundle-data"
        rows=list(v3.generate(12))
        registry=PlaceRegistry()
        for row in rows:
            registry.apply(dict(op="create",id=row["id"],kind=row["type"],evidence="demo-create"))
        self.shell={"discovery-demo.html":b"<!doctype html><title>Sentetik</title>"}
        def parts(rows):
            index,payload=v3.assemble(rows)
            ledger=registry.export()
            life,life_parts=lifecycle.assemble(ledger,index,payload)
            search,search_parts=discovery.assemble(index,payload)
            return ledger,index,payload,life,life_parts,search,search_parts,self.shell
        self.a=parts(rows)
        registry.apply(dict(op="tombstone",id=rows[0]["id"],evidence="demo-retire"))
        self.b=parts(rows[1:])
        registry.apply(dict(op="tombstone",id=rows[1]["id"],evidence="demo-retire"))
        self.c=parts(rows[2:])
        self.ad,self.af=bundle.build(*self.a)
        self.bd,self.bf=bundle.build(*self.b)
        self.cd,self.cf=bundle.build(*self.c)

    def pub(self,doc,files,old=None):
        return bundle.publish(self.root,files,expected_release=doc["release"],
                              expected_pointer=old["release"] if old else None)

    def test_bundle_atomic_history_rollback_and_forward(self):
        a=self.pub(self.ad,self.af)
        b=self.pub(self.bd,self.bf,a)
        self.assertEqual(bundle.active(self.root,expected_pointer=b["release"])[1],self.bd)
        old=bundle.rollback(self.root,expected_pointer=b["release"],expected_release=self.ad["release"])
        self.assertEqual(old["history"],b["history"])
        self.assertEqual(bundle.active(self.root,expected_pointer=old["release"])[1],self.ad)
        c=self.pub(self.cd,self.cf,old)
        self.assertEqual(c["history"],[self.ad["release"],self.bd["release"],self.cd["release"]])
        self.assertEqual(c["sequence"],4)
        for doc in (self.ad,self.bd,self.cd):
            self.assertTrue((self.root/"releases"/doc["release"]).is_dir())

    def test_stale_pointer_independent_pin_and_aba(self):
        with self.assertRaisesRegex(ValueError,"bundle_pin"):
            bundle.publish(self.root,self.af,expected_release="0"*64,expected_pointer=None)
        a=self.pub(self.ad,self.af)
        b=self.pub(self.bd,self.bf,a)
        old=bundle.rollback(self.root,expected_pointer=b["release"],expected_release=self.ad["release"])
        with self.assertRaisesRegex(ValueError,"bundle_stale_pointer"):
            self.pub(self.cd,self.cf,a)
        with self.assertRaisesRegex(ValueError,"bundle_rollback_required"):
            self.pub(self.ad,self.af,old)
        with self.assertRaisesRegex(ValueError,"bundle_unknown_history"):
            bundle.rollback(self.root,expected_pointer=old["release"],expected_release=self.cd["release"])
        self.assertEqual(bundle.active(self.root,expected_pointer=old["release"])[1],self.ad)

    def test_rollback_does_not_reset_ledger_high_water(self):
        a=self.pub(self.ad,self.af)
        b=self.pub(self.bd,self.bf,a)
        old=bundle.rollback(self.root,expected_pointer=b["release"],expected_release=self.ad["release"])
        doc,files=bundle.build(*self.a[:-1],{"discovery-demo.html":b"changed shell"})
        with self.assertRaisesRegex(ValueError,"bundle_ledger_rewrite"):
            self.pub(doc,files,old)
        # Rewriting earlier events rather than truncating also fails.
        ledger=dict(self.b[0],events=[dict(e) for e in self.b[0]["events"]])
        ledger["events"][0]["evidence"]="demo-rewritten"
        life,parts=lifecycle.assemble(ledger,self.b[1],self.b[2])
        doc,files=bundle.build(ledger,self.b[1],self.b[2],life,parts,*self.b[5:])
        with self.assertRaisesRegex(ValueError,"bundle_ledger_rewrite"):
            self.pub(doc,files,old)

    def test_mixed_components_and_shell_tamper(self):
        with self.assertRaises(ValueError):
            bundle.build(*self.b[:5],*self.a[5:])
        with self.assertRaises(ValueError):
            bundle.build(*self.b[:-1],{"../secret":b"x"})
        with self.assertRaises(ValueError):
            bundle.validate(dict(self.af,**{"shell/discovery-demo.html":b"changed"}),self.ad["release"])
        for key in ("ledger.json","data/index.json","lifecycle/index.json","discovery/index.json"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                bundle.validate(dict(self.af,**{key:b"{}"}),self.ad["release"])

    def test_aggregate_rejected_before_graph_rebuild(self):
        total=sum(map(len,self.af.values()))
        with patch("bundle_release.MAX_BUNDLE_BYTES",total-1):
            with self.assertRaisesRegex(ValueError,"bundle_total_budget"):
                bundle.validate(self.af,self.ad["release"])
        with patch("bundle_release.MAX_BUNDLE_FILES",len(self.af)-1):
            with self.assertRaisesRegex(ValueError,"bundle_file_budget"):
                bundle.validate(self.af,self.ad["release"])
        # The 1.338GB stress result is larger than this local bundle cap.
        self.assertGreater(382995430+955901718,bundle.MAX_BUNDLE_BYTES)

    def test_retained_store_budget_and_no_pruning(self):
        a=self.pub(self.ad,self.af)
        old=(self.root/"index.json").read_bytes()
        before=list((self.root/"releases").iterdir())
        current=sum(p.stat().st_size for p in self.root.rglob("*") if p.is_file())
        with patch("bundle_release.MAX_STORE_BYTES",current+100):
            with self.assertRaisesRegex(ValueError,"bundle_store_budget"):
                self.pub(self.bd,self.bf,a)
        self.assertEqual((self.root/"index.json").read_bytes(),old)
        self.assertEqual(list((self.root/"releases").iterdir()),before)
        self.assertEqual(bundle.active(self.root,expected_pointer=a["release"])[1],self.ad)

    def test_pointer_failure_orphan_not_rollback_history(self):
        a=self.pub(self.ad,self.af)
        with patch("scripts.scale_release.os.replace",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                self.pub(self.bd,self.bf,a)
        self.assertEqual(bundle.active(self.root,expected_pointer=a["release"])[1],self.ad)
        with self.assertRaisesRegex(ValueError,"bundle_unknown_history"):
            bundle.rollback(self.root,expected_pointer=a["release"],expected_release=self.bd["release"])
        b=self.pub(self.bd,self.bf,a)
        self.assertEqual(bundle.active(self.root,expected_pointer=b["release"])[1],self.bd)

    def test_staged_failure_and_lock(self):
        a=self.pub(self.ad,self.af)
        with patch("scripts.scale_release.write_file",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                self.pub(self.bd,self.bf,a)
        self.assertFalse(list((self.root/"releases").glob(".staging-*")))
        with disk.writer_lock(self.root):
            with self.assertRaisesRegex(ValueError,"release_writer_busy"):
                self.pub(self.bd,self.bf,a)
        self.assertEqual(bundle.active(self.root,expected_pointer=a["release"])[1],self.ad)

    def test_corrupt_retained_bundle_rejected_on_rollback(self):
        a=self.pub(self.ad,self.af)
        b=self.pub(self.bd,self.bf,a)
        target=self.root/"releases"/self.ad["release"]/"shell/discovery-demo.html"
        target.write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            bundle.rollback(self.root,expected_pointer=b["release"],expected_release=self.ad["release"])
        self.assertEqual(bundle.active(self.root,expected_pointer=b["release"])[1],self.bd)


class ProvinceCapacityTests(unittest.TestCase):
    def test_conservative_bound_for_v3_record_contract(self):
        # All valid names have 512 code points including the fixed prefix.
        # 4 bytes per remaining code point bounds UTF-8 and JSON escaping
        # because control characters are disallowed. 32 chars for each
        # numeric coordinate conservatively bounds Python binary64 repr
        # for the finite 35..46 coordinate range.
        row=dict(next(v3.generate(1)),province_code="41",type="akaryakit",
                 district_id="demo-41-1",name="Sentetik "+"😀"*503,lat=0,lon=0)
        row_bound=len(v3.encode(row))-1+2*31
        envelope=dict(v3.LOCK,province="41",kind="akaryakit",district="demo-41-1",records=[])
        full_min=min(v3.PAGE_SIZE,(v3.MAX_PART-len(v3.encode(envelope)))//(row_bound+1))
        groups=4*len(v3.KINDS)
        # Each group has at most one smaller first page and one tail.
        page_bound=v3.MAX_RECORDS//full_min+2*groups
        self.assertLess(page_bound,10000)
        descriptor=dict(path="data/41/akaryakit/demo-41-1/9999.json",
                        sha256="f"*64,count=v3.PAGE_SIZE)
        doc=dict(v3.LOCK,province="41",groups=[
            dict(kind="akaryakit",district="demo-41-1",count=v3.MAX_RECORDS,pages=[])
            for _ in range(groups)])
        upper=len(v3.encode(doc))+page_bound*len(v3.encode(descriptor))
        print("PROVINCE CAPACITY",dict(row_bound=row_bound,min_full=full_min,
                                       pages_upper=page_bound,directory_upper=upper,
                                       limit=v3.MAX_PART),flush=True)
        self.assertLessEqual(upper,v3.MAX_PART)
