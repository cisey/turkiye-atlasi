import unittest
from scripts.wikidata_pilot import read_entity

def claim(value, rank="normal"):
    return {"rank":rank,"mainsnak":{"snaktype":"value","datavalue":{"value":value}}}

def coord(lat=40.7,lon=30.1):
    return {"latitude":lat,"longitude":lon,"globe":"http://www.wikidata.org/entity/Q2"}

def entity():
    return {"id":"Q1","type":"item","lastrevid":123,"labels":{"tr":{"language":"tr","value":"Sentetik müze"}},
            "claims":{"P625":[claim(coord())],"P31":[claim({"id":"Q33506"})]}}

class WikidataPilotTests(unittest.TestCase):
    def test_entity_fields(self):
        self.assertEqual(read_entity("Q1",entity()),{"id":"Q1","revision":123,"name":"Sentetik müze","lat":40.7,"lon":30.1,"instance_of":["Q33506"]})

    def test_preferred_rank(self):
        e=entity()
        e["claims"]["P625"].append(claim(coord(40.8),"preferred"))
        self.assertEqual(read_entity("Q1",e)["lat"],40.8)

    def test_conflicting_coords(self):
        e=entity()
        e["claims"]["P625"].append(claim(coord(40.8)))
        with self.assertRaisesRegex(ValueError,"coordinate_conflict"):
            read_entity("Q1",e)

    def test_missing_coordinates(self):
        e=entity()
        e["claims"]["P625"]=[]
        with self.assertRaisesRegex(ValueError,"coordinate_missing"):
            read_entity("Q1",e)

    def test_redirect_rejected(self):
        with self.assertRaisesRegex(ValueError,"entity_missing_or_redirect"):
            read_entity("Q2",entity())

    def test_no_turkish_label(self):
        e=entity()
        e["labels"]={}
        with self.assertRaisesRegex(ValueError,"turkish_label_missing"):
            read_entity("Q1",e)

    def test_non_earth(self):
        e=entity()
        e["claims"]["P625"]=[claim(dict(coord(),globe="http://www.wikidata.org/entity/Q111"))]
        with self.assertRaisesRegex(ValueError,"coordinate_globe"):
            read_entity("Q1",e)

    def test_invalid_revision(self):
        e=entity()
        e["lastrevid"]=True
        with self.assertRaisesRegex(ValueError,"entity_revision"):
            read_entity("Q1",e)
