import unittest,matcher as m
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,json,subprocess,sys
def l(n="Örnek Test Oteli",p="Gaziantep",d="Nizip",k="Otel"):return {"Yer":n,"İl":p,"İlçe":d,"Tesis Türü":k}
def o(n="ÖRNEK TEST OTELİ",p="GAZİANTEP",d="NİZİP",k="Otel",s="3 Yıldızlı",no="111"):return {"TesisAdi":n,"Sehir":p,"Ilce":d,"TesisTur":k,"TesisSinif":s,"BelgeNo":no,"BelgeTuru":"Turizm İşletmesi Belgesi"}
class Test(unittest.TestCase):
 def check(self,ls,os,state):
  r=m.evaluate(ls,os)[0];self.assertEqual(r["match_status"],state);self.assertIsNone(r["verified_stars"]);self.assertFalse(r["publication_approved"]);return r
 def test_exact(self):self.assertEqual(self.check([l()],[o()],"exact_star_candidate")["candidates"][0]["candidate_stars"],3)
 def test_turkish(self):self.assertEqual(m.norm("IŞIK İNCI ŞIRNAK ÇAĞRI"),"isik inci sirnak cagri")
 def test_no_other_district(self):self.check([l()],[o(d="Şahinbey")],"unmatched")
 def test_no_other_province(self):self.check([l()],[o(p="Şanlıurfa")],"unmatched")
 def test_exclude_other(self):self.check([l(k="Diğer")],[o()],"excluded_category")
 def test_generic_category_review(self):self.check([l(k="Konaklama")],[o()],"unrecognized_type_review")
 def test_exclude_yurt(self):self.check([l(k="Yurt")],[o()],"excluded_category")
 def test_no_ambiguous_stars(self):self.check([l()],[o(s="4 Yıldızlı, 5 Yıldızlı")],"exact_no_single_star")
 def test_not_number_only(self):self.check([l()],[o(s="3")],"exact_no_single_star")
 def test_no_guessed_stars(self):self.check([l()],[o(n="ÖRNEK TEST HOTELİ")],"similar_name_review")
 def test_non_lodging(self):self.check([l()],[o(k="Lokanta")],"type_conflict")
 def test_conflicting_docs(self):self.check([l()],[o(),o(no="222",s="4 Yıldızlı")],"ambiguous_official")
 def test_duplicate_local(self):self.check([l(),l()],[o()],"duplicate_local")
 def test_missing_no(self):self.check([l()],[o(no="")],"missing_certificate")
 def test_unknown_class(self):self.check([l()],[o(s="YILDIZ YOK")],"exact_no_single_star")
 def test_inventory_cli_private_only(self):
  with TemporaryDirectory() as d:
   root=Path(d);folder=root/"nizip";folder.mkdir();path=folder/"test_places.json";path.write_text(json.dumps([l()]),encoding="utf-8")
   official=root/"test.csv"
   with official.open("w",encoding="utf-8",newline="") as out:
    writer=csv.DictWriter(out,fieldnames=list(o()));writer.writeheader();writer.writerow(o())
   inv=root/"inventory.json";inv.write_text(json.dumps({"format":"konaklama-completed-private-inventory-v1","publication_approved":False,"ready_file_count":1,"files":[{"province":"Gaziantep","district":"Nizip","file":str(path),"bytes":path.stat().st_size}]}),encoding="utf-8")
   log=root/"log.txt";log.write_text(f"[31.12 12:00:00] ━━ Nizip (Gaziantep) taraması başlıyor ━━\n[31.12 12:01:00] Nizip bitti: 1 yer\n[31.12 12:01:00] ✔ Konaklama yerel çıktısı: {folder}\n",encoding="utf-8")
   out=root/"review.json";cmd=[sys.executable,"-B",str(Path(m.__file__)),"--official",str(official),"--inventory",str(inv),"--output",str(out)]
   self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
   good=subprocess.run([*cmd,"--completion-log",str(log)],capture_output=True)
   self.assertEqual(good.returncode,0,good.stderr.decode(errors="replace"))
   report=json.loads(out.read_text(encoding="utf-8"));self.assertFalse(report["publication_approved"]);self.assertEqual(report["summary"]["exact_star_candidates"],1);self.assertIsNone(report["records"][0]["verified_stars"])
 def test_no_address(self):self.assertFalse(self.check([l()],[o()],"exact_star_candidate")["candidates"][0]["address_verified"])
if __name__=="__main__":unittest.main()
