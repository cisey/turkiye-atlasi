import copy
import json
import unittest
from scripts.scale_preview import (assemble, verify, generate, encode, digest,
                                   MAX_ROOT, MAX_PART, MAX_FIRST_PAGE, MAX_FIRST_VIEW, PAGE_SIZE, decode)


def resign(index):
    index["release"] = digest(encode({k:v for k,v in index.items() if k != "release"}))


class ScalePreviewTests(unittest.TestCase):
    def test_10000_records_all_provinces(self):
        index, payload = assemble(generate(10_000))
        self.assertEqual(verify(index, payload), 10_000)
        self.assertEqual(len(index["provinces"]), 81)
        self.assertEqual(len(index["identity"]), 256)
        self.assertLessEqual(len(encode(index)), MAX_ROOT)
        self.assertLessEqual(max(map(len, payload.values())), MAX_PART)
        self.assertNotIn(b"synthetic:place:", encode(index))
        self.assertEqual(index["published_records"], 0)
        # Three reads for a first data page, with exact byte budget.
        p = index["provinces"]["41"]
        directory = json.loads(payload[p["path"]])
        first = directory["groups"][0]["pages"][0]
        self.assertLessEqual(len(encode(index))+len(payload[p["path"]])+len(payload[first["path"]]), 512*1024)

    def test_deterministic_order(self):
        rows = list(generate(500))
        a = assemble(rows)
        self.assertEqual(a, assemble(reversed(rows)))
        self.assertEqual(verify(*a), 500)

    def test_duplicate_even_across_provinces(self):
        rows = list(generate(2))
        rows[1]["id"] = rows[0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate_id"):
            assemble(rows)

    def test_invalid_and_real_data_rejected(self):
        row = next(generate(1))
        for k, value in (("synthetic", False), ("publication_approved", True),
                         ("province_code", "99"), ("lat", float("nan")),
                         ("name", "Real place"), ("district_id", "unknown")):
            with self.subTest(k=k), self.assertRaises(ValueError):
                assemble([dict(row, **{k:value})])

    def test_skew_is_split_and_all_ids_distinct(self):
        index, payload = assemble(generate(10_000, skew=True))
        self.assertEqual(verify(index, payload), 10_000)
        directory = json.loads(payload[index["provinces"]["41"]["path"]])
        group = next(g for g in directory["groups"] if g["kind"]=="sarj" and g["district"]=="demo-41-1")
        self.assertGreaterEqual(len(group["pages"]), 36)
        self.assertTrue(all(0 < p["count"] <= PAGE_SIZE for p in group["pages"]))

    def test_corrupt_missing_or_extra_file_rejected(self):
        index, payload = assemble(generate(20))
        path = next(iter(payload))
        for altered in ({**payload, path:b"bad"},
                        {k:v for k,v in payload.items() if k != path},
                        {**payload, "extra.json":b"{}"}):
            with self.assertRaises(ValueError):
                verify(index, altered)

    def test_resigned_wrong_identity_target_rejected(self):
        index, payload = assemble(generate(20))
        prefix, desc = next(iter(index["identity"].items()))
        directory = json.loads(payload[desc["path"]])
        part = directory["parts"][0]
        data = json.loads(payload[part["path"]])
        data["entries"][0]["page"] = "data/99/gezi/unknown/0000.json"
        payload[part["path"]] = encode(data)
        part["sha256"] = digest(payload[part["path"]])
        payload[desc["path"]] = encode(directory)
        desc["sha256"] = digest(payload[desc["path"]])
        resign(index)
        with self.assertRaisesRegex(ValueError, "entry_target"):
            verify(index, payload)

    def test_resigned_traversal_descriptor_rejected(self):
        index, payload = assemble(generate(20))
        desc = next(iter(index["provinces"].values()))
        desc["path"] = "../outside.json"
        resign(index)
        with self.assertRaisesRegex(ValueError, "descriptor_path"):
            verify(index, payload)

    def test_resigned_missing_identity_rejected(self):
        index, payload = assemble(generate(20))
        prefix = next(iter(index["identity"]))
        desc = index["identity"].pop(prefix)
        directory = json.loads(payload.pop(desc["path"]))
        for part in directory["parts"]:
            del payload[part["path"]]
        resign(index)
        with self.assertRaisesRegex(ValueError, "coverage"):
            verify(index, payload)

    def test_long_utf8_names_split_by_bytes_without_loss(self):
        rows = [dict(row, province_code="41", type="sarj", district_id="demo-41-1",
                     name="Sentetik " + "ğ" * 503) for row in generate(500)]
        index, payload = assemble(rows)
        self.assertEqual(verify(index, payload), 500)
        self.assertEqual((index, payload), assemble(reversed(rows)))
        group = json.loads(payload["provinces/41.json"])["groups"][0]
        self.assertGreater(len(group["pages"]), 2)
        self.assertLessEqual(len(group["pages"]), 4)
        self.assertEqual(sum(p["count"] for p in group["pages"]), 500)
        self.assertTrue(all(0 < p["count"] <= PAGE_SIZE and
                            len(payload[p["path"]]) <= MAX_PART for p in group["pages"]))
        self.assertLess(group["pages"][0]["count"], PAGE_SIZE)
        self.assertEqual([r["id"] for p in group["pages"]
                          for r in json.loads(payload[p["path"]])["records"]],
                         [r["id"] for r in rows])

    def test_empty_release(self):
        index, payload = assemble([])
        self.assertEqual(verify(index, payload), 0)
        self.assertEqual(index["provinces"], {})
        self.assertEqual(payload, {})

    def test_strict_json_rejects_duplicate_constant_and_deep_input(self):
        for raw in (b'{"a":1,"a":2}\n', b'{"a":NaN}\n',
                    b'{"a":Infinity}\n', b'[' * 1500 + b'0' + b']' * 1500):
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                decode(raw)

    def test_unicode_name_code_points_and_controls(self):
        row = next(generate(1))
        for ch in ("\u202e", "\u007f", "\u0080", "\u200b", "\ud800"):
            with self.subTest(ch=repr(ch)), self.assertRaisesRegex(ValueError, "record_name"):
                assemble([dict(row, name="Sentetik " + ch + "A")])
        self.assertEqual(verify(*assemble([dict(row, name="Sentetik " + "😀" * 400)])), 1)
        with self.assertRaisesRegex(ValueError, "record_name"):
            assemble([dict(row, name="Sentetik A ")])

    def test_malformed_v3_manifest_controlled(self):
        index, payload = assemble(generate(10))
        for value in ([], None, "bad"):
            damaged = dict(index, provinces=value)
            resign(damaged)
            with self.assertRaises(ValueError):
                verify(damaged, payload)

    def test_first_page_reserves_directory_and_root_budget(self):
        name="Sentetik "+"😀"*503
        rows=[dict(row, province_code="41", type="akaryakit", district_id="demo-41-1",
                   name=name) for row in generate(600)]
        index,payload=assemble(rows)
        self.assertEqual(verify(index,payload),600)
        group=decode(payload["provinces/41.json"])["groups"][0]
        pages=group["pages"]
        self.assertLessEqual(len(payload[pages[0]["path"]]),MAX_FIRST_PAGE)
        self.assertGreater(len(payload[pages[1]["path"]]),MAX_FIRST_PAGE)
        self.assertTrue(all(len(payload[p["path"]])<=MAX_PART for p in pages))
        self.assertLessEqual(len(encode(index))+len(payload["provinces/41.json"])+
                             len(payload[pages[0]["path"]]),MAX_FIRST_VIEW)
        self.assertEqual(MAX_ROOT+MAX_PART+MAX_FIRST_PAGE,MAX_FIRST_VIEW)
