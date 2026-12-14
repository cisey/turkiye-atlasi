import unittest
from unittest.mock import patch
from discovery_contract import directory_pages
from scripts import scale_preview as v3
from discovery_contract import (assemble, verify, normalize, name_key, name_plan,
                                candidate_name_pages, bbox_plan, cell)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        base=list(v3.generate(610))
        labels=["İzmit Çeşme", "IZMIT Çeşme", "İzmir Müze", "Şarj İstasyonu", "Iğdır Parkı",
                "Çanakkale Kale", "İzmit Çeşme"]
        coordinates=[(35,25),(36,26),(43,46),(35.999,25.999),(42.999,45.999),
                     (40.25,30.25),(35,25)]
        self.rows=[dict(r,name="Sentetik "+labels[i%7],lat=coordinates[i%7][0],
                        lon=coordinates[i%7][1]) for i,r in enumerate(base)]
        self.index,self.payload=v3.assemble(self.rows)
        self.root,self.files=assemble(self.index,self.payload)

    def name_results(self,query):
        key,desc=name_plan(self.root,query)
        if not desc:
            return []
        directory=v3.decode(self.files[desc["path"]])
        return [e for p in directory_pages(directory,self.files,key)
                for e in v3.decode(self.files[p["path"]])["entries"] if e["key"].startswith(key)]

    def spatial_results(self,bounds):
        s,w,n,e=bounds
        return [row for d in bbox_plan(self.root,*bounds)
                for p in directory_pages(v3.decode(self.files[d["path"]]),self.files)
                for row in v3.decode(self.files[p["path"]])["entries"]
                if s<=row["lat"]<=n and w<=row["lon"]<=e]

    def test_complete_and_deterministic(self):
        self.assertEqual(verify(self.root,self.files,self.index,self.payload),610)
        self.assertEqual((self.root,self.files),assemble(*v3.assemble(reversed(self.rows))))
        self.assertEqual(sum(d["count"] for d in self.root["names"].values()),610)
        self.assertEqual(sum(d["count"] for d in self.root["cells"].values()),610)
        self.assertLessEqual(len(v3.encode(self.root)),v3.MAX_ROOT)
        self.assertTrue(all(len(raw)<=v3.MAX_PART for raw in self.files.values()))
        self.assertFalse(self.root["publication_approved"])

    def test_turkish_prefix_and_collocated_distinct_ids(self):
        for query in ("iz","İZMİT","ızmıt çeş","SArJ","ığdır","canakkale","absent"):
            with self.subTest(query=query):
                actual=self.name_results(query)
                expected={r["id"] for r in self.rows if name_key(r["name"]).startswith(normalize(query))}
                self.assertEqual({e["id"] for e in actual},expected)
                self.assertEqual(len(actual),len(expected))
        self.assertGreater(len(self.name_results("izmit")),250)

    def test_spatial_boundaries_and_exact_filter(self):
        for bounds in ((35,25,35,25),(35,25,36,26),(36,26,36,26),
                       (42.9,45.9,43,46),(43,46,43,46),(35,25,43,46),
                       (38,28,39,29),(40.2,30.2,40.3,30.3)):
            with self.subTest(bounds=bounds):
                s,w,n,e=bounds
                expected={r["id"] for r in self.rows if s<=r["lat"]<=n and w<=r["lon"]<=e}
                actual=self.spatial_results(bounds)
                self.assertEqual({r["id"] for r in actual},expected)
                self.assertEqual(len(actual),len(expected))
        self.assertEqual(cell(43,46),"07-20")
        self.assertEqual(cell(36,26),"01-01")

    def test_invalid_queries(self):
        for query in ("","a","a"*121,None):
            with self.assertRaises(ValueError):
                name_plan(self.root,query)
        for bounds in ((34,25,36,26),(35,25,44,46),(36,25,35,26),
                       (35,27,36,26),(float("nan"),25,36,26),(True,25,36,26)):
            with self.assertRaises(ValueError):
                bbox_plan(self.root,*bounds)

    def test_long_names_and_shared_range(self):
        rows=[dict(r,name="Sentetik "+"ğ"*490+str(i)) for i,r in enumerate(self.rows)]
        index,payload=v3.assemble(rows)
        root,files=assemble(index,payload)
        self.assertEqual(verify(root,files,index,payload),610)
        self.root,self.files=root,files
        self.assertEqual(len(self.name_results("ğ"*120)),610)
        self.assertTrue(all(len(raw)<=v3.MAX_PART for raw in files.values()))

    def test_tamper_and_release_change(self):
        path=next(iter(self.files))
        with self.assertRaisesRegex(ValueError,"discovery_mismatch"):
            verify(self.root,dict(self.files,**{path:b"{}"}),self.index,self.payload)
        with self.assertRaisesRegex(ValueError,"discovery_mismatch"):
            verify(self.root,dict(self.files,extra=b"{}"),self.index,self.payload)
        index,payload=v3.assemble(self.rows[:-1])
        with self.assertRaisesRegex(ValueError,"discovery_mismatch"):
            verify(self.root,self.files,index,payload)

    def test_empty(self):
        index,payload=v3.assemble([])
        root,files=assemble(index,payload)
        self.assertEqual(verify(root,files,index,payload),0)
        self.assertEqual(name_plan(root,"izmit")[1],None)
        self.assertEqual(bbox_plan(root,35,25,43,46),[])
        self.assertEqual(files,{})

    def test_segmented_directory_coverage_and_tamper(self):
        with patch("discovery_contract.DIRECTORY_LIMIT", 256), patch("discovery_contract.DIRECTORY_BLOCK_PAGES", 1):
            self.root,self.files=assemble(self.index,self.payload)
            self.assertEqual(verify(self.root,self.files,self.index,self.payload),610)
            self.assertTrue(any("/directories/" in p for p in self.files))
            self.assertEqual(len(self.name_results("izmit")),len([r for r in self.rows if name_key(r["name"]).startswith("izmit")]))
            self.assertEqual(len(self.spatial_results((35,25,43,46))),610)
            self.assertEqual(len({r["id"] for r in self.spatial_results((35,25,43,46))}),610)
            for d in list(self.root["names"].values())+list(self.root["cells"].values()):
                directory=v3.decode(self.files[d["path"]])
                self.assertEqual(sum(p["count"] for p in directory_pages(directory,self.files)),d["count"])
            path=next(p for p in self.files if "/directories/" in p)
            with self.assertRaisesRegex(ValueError,"discovery_mismatch"):
                verify(self.root,dict(self.files,**{path:b"{}"}),self.index,self.payload)
