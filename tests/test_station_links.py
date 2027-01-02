import subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class StationLinks(unittest.TestCase):
    def test_source_maps_and_flagged_station_contract(self):
        html=(ROOT/'yerel-atlas.html').read_text(encoding='utf-8')
        start=html.index('const FUEL_BRANDS=')
        end=html.index('function sourceRating',start)
        code="const assert=require('node:assert/strict');\n"+html[start:end]+"""
const shell={m:'SH',n:'25 ARALIK',il:'GAZİANTEP',ic:'ŞAHİNBEY'};
const poi=sourceMapTarget(shell,'fuel',37.039089,37.379242);
assert.equal(poi.kind,'place');
assert.equal(new URL(poi.url).searchParams.get('destination_place_id'),'ChIJrVirwprhMRUReAKt_Jit47o');
assert.equal(sourceMapTarget({...shell,n:'changed'},'fuel',37.039089,37.379242).kind,'coordinate');
assert.equal(sourceMapTarget(shell,'fuel',37.061245,37.35935),null);
const normal=sourceMapTarget({m:'PO',n:'Elsewhere'},'fuel',37.1,37.3);
assert.equal(normal.kind,'coordinate');assert.equal(new URL(normal.url).searchParams.get('destination'),'37.1,37.3');
const lumicle={m:'LUMİCLE',n:'27-ŞEHİTKAMİL-MÜCAHİTLER-DORU',il:'GAZİANTEP',ic:'ŞEHİTKAMİL'};
assert.equal(sourceMapTarget(lumicle,'charge',37.080601,37.364172),null);
const wat={m:'WAT',n:'41 Burda AVM',il:'KOCAELİ',ic:'İZMİT'};
const vol={m:'VOLTRUN',n:'41 BURDA AVM',il:'KOCAELİ',ic:'İZMİT'};
assert.equal(sourceMapTarget(wat,'charge',40.748607,29.947478),null);
assert.equal(sourceMapTarget(vol,'charge',40.765441,29.940809),null);
for(const [m,n] of [['zes','Emex Otel'],['e-POwer','Petrol Ofisi - Kocaeli Üniversitesi'],['MEHMETÇİK ENERJİ GRUBU','ÇILEK AKARYAKIT İZMİT SANAYİ']]){
 assert.equal(sourceMapTarget({...vol,m,n},'charge',40.765441,29.940809).kind,'coordinate');
}
for(const field of ['m','n','il','ic'])assert.equal(sourceMapTarget({...wat,[field]:wat[field]+'x'},'charge',40.748607,29.947478).kind,'coordinate');
assert.equal(sourceMapTarget(wat,'charge',40.748608,29.947478).kind,'coordinate');
assert.equal(sourceMapTarget(wat,'fuel',40.748607,29.947478).kind,'coordinate');
assert.equal(STATION_REVIEW_ROWS.size,2);
assert.equal(STATION_REVIEW_POINTS.size,58);assert.equal(STATION_PLACE_IDS.size,4);
assert.equal(sourceMapTarget({google_cid:'12345'},'gezi',37,37).url,'https://www.google.com/maps?cid=12345');
assert.equal(sourceMapTarget({l:'https://www.google.com/maps?cid=12345'},'lezzet',37,37).kind,'source');
"""
        result=subprocess.run(['node','-e',code],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("stationReview,lat:point?lat:null,lon:point?lon:null",html)
        self.assertIn("point=!stationReview&&Number.isFinite(lat)",html)
if __name__=='__main__':unittest.main()
