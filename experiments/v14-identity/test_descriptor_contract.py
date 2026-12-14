import json
import unittest
import descriptor_contract as v4
from scripts import scale_preview as v3

class DescriptorTests(unittest.TestCase):
    def setUp(self):
        self.old, self.payload = v3.assemble(v3.generate(1000))
        self.index, self.new = v4.upgrade(self.old, self.payload)

    def test_coverage_and_version_isolation(self):
        self.assertEqual(v4.verify(self.index, self.new),1000)
        self.assertEqual(v3.verify(self.old,self.payload),1000)
        self.assertNotEqual(self.index["release"],self.old["release"])
        for path, raw in self.payload.items():
            if not path.startswith("identity/"):
                self.assertEqual(self.new[path],raw)
        with self.assertRaises(ValueError):
            v3.verify(self.index,self.new)

    def mutate_entry(self, fn):
        prefix, desc = next(iter(self.index["identity"].items()))
        directory = json.loads(self.new[desc["path"]])
        part = directory["parts"][0]
        doc = json.loads(self.new[part["path"]])
        fn(doc["entries"][0])
        self.new[part["path"]]=v4.encode(doc)
        part["sha256"]=v4.digest(self.new[part["path"]])
        self.new[desc["path"]]=v4.encode(directory)
        desc["sha256"]=v4.digest(self.new[desc["path"]])
        self.index=v4.seal(self.index)

    def test_resigned_wrong_page_digest(self):
        self.mutate_entry(lambda e:e.update(page_sha256="0"*64))
        with self.assertRaisesRegex(ValueError,"identity_descriptor_mismatch"):
            v4.verify(self.index,self.new)

    def test_resigned_wrong_page_count(self):
        self.mutate_entry(lambda e:e.update(page_count=e["page_count"]+1))
        with self.assertRaisesRegex(ValueError,"identity_descriptor_mismatch"):
            v4.verify(self.index,self.new)

    def test_wrong_identity_even_with_valid_page_descriptor(self):
        pages=v4.page_descriptors(self.index,self.new)
        def change(e):
            other=next(p for p in pages.values() if p["path"]!=e["page"])
            e.update(page=other["path"],page_sha256=other["sha256"],page_count=other["count"])
        self.mutate_entry(change)
        with self.assertRaisesRegex(ValueError,"entry_target"):
            v4.verify(self.index,self.new)

    def test_corrupt_raw_page(self):
        path=next(p for p in self.new if p.startswith("data/"))
        self.new[path]=b"{}"
        with self.assertRaisesRegex(ValueError,"part_digest"):
            v4.verify(self.index,self.new)

    def test_unversioned_shard_rejected(self):
        prefix, desc=next(iter(self.index["identity"].items()))
        doc=json.loads(self.new[desc["path"]])
        doc["format"]=v3.FORMAT
        self.new[desc["path"]]=v4.encode(doc)
        desc["sha256"]=v4.digest(self.new[desc["path"]])
        self.index=v4.seal(self.index)
        with self.assertRaisesRegex(ValueError,"part_lock"):
            v4.verify(self.index,self.new)

    def test_malformed_root_fields_are_controlled(self):
        for value in ([], None, "bad"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                v4.verify(v4.seal(dict(self.index, provinces=value)), self.new)
        missing = dict(self.index)
        del missing["provinces"]
        with self.assertRaises(ValueError):
            v4.verify(v4.seal(missing), self.new)

    def test_bad_province_hash_precedes_parsing(self):
        desc = self.index["provinces"]["01"]
        self.new[desc["path"]] = b'not-json'
        with self.assertRaisesRegex(ValueError, "part_digest"):
            v4.verify(self.index, self.new)

    def test_resigned_bad_province_groups(self):
        desc = self.index["provinces"]["01"]
        doc = json.loads(self.new[desc["path"]])
        doc["groups"] = "bad"
        self.new[desc["path"]] = v4.encode(doc)
        desc["sha256"] = v4.digest(self.new[desc["path"]])
        with self.assertRaisesRegex(ValueError, "province_schema"):
            v4.verify(v4.seal(self.index), self.new)

    def test_resigned_duplicate_key(self):
        desc = self.index["provinces"]["01"]
        self.new[desc["path"]] = b'{"groups":[],"groups":[]}\n'
        desc["sha256"] = v4.digest(self.new[desc["path"]])
        with self.assertRaisesRegex(ValueError, "duplicate_json_key"):
            v4.verify(v4.seal(self.index), self.new)

if __name__=="__main__":
    unittest.main()
