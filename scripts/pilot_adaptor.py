"""Yalnız elle yazılmış sentetik şema örnekleri. Üretim veri aktarımı değil."""
from scripts.veri_dogrula import validate
import re

# Deneme eşleme tablosu; resmi ilçe kodu veya sınır doğrulaması değildir.
PILOT_DISTRICTS = {
    ("Sakarya", "Adapazarı"): ("54", "demo-54-adapazari"),
    ("Kocaeli", "İzmit"): ("41", "demo-41-izmit"),
}

def _fixture(row, name_key):
    if not isinstance(row, dict) or row.get("_synthetic") is not True:
        raise ValueError("fixture_required")
    name = row.get(name_key)
    if not isinstance(name, str) or not name.startswith("Sentetik "):
        raise ValueError("fixture_name")

def _common(kind, sid, name, province, district, lat, lon):
    if not isinstance(sid, str) or not re.fullmatch(r"demo-[A-Za-z0-9._-]{1,80}", sid):
        raise ValueError("fixture_id")
    if not isinstance(province, str) or not isinstance(district, str):
        raise ValueError("district_mapping")
    mapping = PILOT_DISTRICTS.get((province, district))
    if mapping is None:
        raise ValueError("district_mapping")
    code, district_id = mapping
    source_id = kind + "-" + sid
    result = dict(id="synthetic:" + source_id, source="synthetic",
                  source_id=source_id, name=name, province_code=code,
                  district_id=district_id, district_name=district,
                  lat=lat, lon=lon, type=kind)
    errors = validate(result)
    if errors:
        raise ValueError(",".join(errors))
    return result

def gezi(row):
    _fixture(row, "name")
    # Kaynakta boolean değil, boş metin / "evet" kullanılıyor.
    # Bilinmeyen değerleri varsayılan kapsama dahil etme.
    if row.get("gizli") != "":
        raise ValueError("hidden_or_unknown")
    if row.get("onem") != "":
        raise ValueError("low_or_unknown_priority")
    return _common("gezi", row.get("id"), row.get("name"), row.get("city"),
                   row.get("district"), row.get("lat"), row.get("lon"))

def lezzet(document, row):
    if not isinstance(document, dict) or document.get("_synthetic") is not True or type(document.get("schema_version")) is not int or document["schema_version"] != 2:
        raise ValueError("schema_version_or_fixture")
    _fixture(row, "n")
    return _common("lezzet", row.get("id"), row.get("n"), document.get("il"),
                   row.get("c"), row.get("e"), row.get("b"))

def istasyon(row, kind, fixture_id):
    _fixture(row, "n")
    if kind not in ("akaryakit", "sarj"):
        raise ValueError("station_type")
    expected = "yakit" if kind == "akaryakit" else "sarj"
    if row.get("tur") != expected:
        raise ValueError("station_source_type")
    # Sentetik fixture kimliği dışarıdan gelir; ad/koordinattan türetilmez.
    # Gerçek istasyonların kalıcı eşleme tablosu henüz yok.
    return _common(kind, fixture_id, row.get("n"), row.get("il"),
                   row.get("ic"), row.get("e"), row.get("b"))
