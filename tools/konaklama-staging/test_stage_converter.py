import unittest,stage_converter as s
from pathlib import Path
from tempfile import TemporaryDirectory
import matcher
P={"gaziantep":("27","Gaziantep",{"nizip":"Nizip","sahinbey":"Şahinbey"})}
F={("gaziantep","nizip")}
def row(**kw):
 a={"Yer":"Örnek Otel","İl":"Gaziantep","İlçe":"Nizip","Tesis Türü":"Otel","Enlem":37,"Boylam":37.8,"Harita Linki":"https://www.google.com/maps/place/Example/data=!1s0x11:0x22!2m1?authuser=0"};a.update(kw);return a
class Test(unittest.TestCase):
 def conv(self,rs):return s.convert(rs,P,F)
 def test_private(self):
  g,q,stats=self.conv([row()]);r=g["27"][0];self.assertIsNone(r["lat"]);self.assertIsNone(r["lon"]);self.assertIsNone(r["official_stars"]);self.assertFalse(r["reuse_approved"]);self.assertIsNotNone(r["review"]["candidate_point"])
 def test_id(self):self.assertEqual(self.conv([row()])[0]["27"][0]["source_id"],"gmap:0x11:0x22")
 def test_trim_query(self):self.assertNotIn("authuser",self.conv([row()])[0]["27"][0]["source_url"])
 def test_dedup(self):self.assertEqual(self.conv([row(),row()])[2]["duplicate_source_identity"],2)
 def test_other(self):self.assertEqual(self.conv([row(**{"Tesis Türü":"Diğer"})])[2]["excluded_category"],1)
 def test_yurt(self):self.assertEqual(self.conv([row(**{"Tesis Türü":"Yurt"})])[2]["excluded_category"],1)
 def test_polisevi(self):self.assertEqual(self.conv([row(**{"Tesis Türü":"Polisevi"})])[2]["excluded_category"],1)
 def test_tatil_evi(self):self.assertEqual(self.conv([row(**{"Tesis Türü":"Tatil evi"})])[2]["unknown_type_review"],1)
 def test_food_scope(self):self.assertEqual(self.conv([row(**{"İlçe":"Şahinbey"})])[2]["outside_food_atlas_scope"],1)
 def test_suspicious(self):self.assertEqual(self.conv([row(Yer="Örnek Lahmacun")])[2]["name_requires_review"],1)
 def test_teacher(self):self.assertEqual(self.conv([row(**{"Tesis Türü":"Öğretmenevi"})])[0]["27"][0]["type"],"ogretmenevi")
 def test_coords(self):self.assertIsNone(s.coord(0,0));self.assertIsNone(s.coord(float("nan"),30))
 def test_mixed_lodging(self):
  g,q,stats=self.conv([row(),row(**{"İl":"İstanbul"})]);self.assertEqual(stats["missing_or_unknown_location"],1)
 def test_official_pending(self):
  g,_,_=s.convert([row()],P,F,{("gaziantep","nizip","ornek otel"):{"match_status":"exact_star_candidate","candidates":[{"candidate_stars":3}]}});r=g["27"][0];self.assertIsNone(r["official_stars"]);self.assertEqual(r["review"]["official_star_candidates"][0]["candidate_stars"],3)
 def test_completion_log(self):
  lines=["[31.12 12:00:00] ━━ Nizip (Gaziantep) taraması başlıyor ━━","[31.12 12:01:00] Nizip bitti: 2 yer","[31.12 12:01:00] ✔ Konaklama yerel çıktısı: C:\\temp\\Nizip"]
  self.assertEqual(len(s.completion_paths(lines)),1)
 def test_inventory_requires_log_and_unchanged_unique_file(self):
  with TemporaryDirectory() as d:
   root=Path(d);path=root/"test_places.json";path.write_bytes(b"[]")
   completed={s.exact_path(root):("Gaziantep","Nizip")}
   entry={"province":"Gaziantep","district":"Nizip","file":str(path),"bytes":2}
   inv={"format":"konaklama-completed-private-inventory-v1","publication_approved":False,"ready_file_count":1,"files":[entry]}
   self.assertEqual(s.inventory_places(inv,completed),[path.resolve()])
   with self.assertRaises(SystemExit):s.inventory_places(inv,{})
   with self.assertRaises(SystemExit):s.inventory_places(dict(inv,publication_approved=True),completed)
   with self.assertRaises(SystemExit):s.inventory_places(dict(inv,files=[dict(entry,bytes=3)]),completed)
   with self.assertRaises(SystemExit):s.inventory_places(dict(inv,files=[dict(entry,district="Şahinbey")]),completed)
   path.write_bytes(b"[ ]")
   with self.assertRaises(SystemExit):s.inventory_places(inv,completed)
 def test_private_output_guard(self):
  with TemporaryDirectory() as d:
   root=Path(d)
   self.assertEqual(s.private_output(root/"output"),root.resolve()/"output")
   (root/".git").mkdir()
   with self.assertRaises(SystemExit):s.private_output(root/"private")
   with self.assertRaises(SystemExit):matcher.private_output(root/"review.json")
 def test_partial_log(self):
  lines=["[31.12 12:00:00] ━━ Nizip (Gaziantep) taraması başlıyor ━━","[31.12 12:01:00] Nizip: KISMİ çıktı","[31.12 12:01:00] ✔ Konaklama yerel çıktısı: C:\\temp\\Nizip"]
  self.assertEqual(s.completion_paths(lines),{})
if __name__=="__main__":unittest.main()
