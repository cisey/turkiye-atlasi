# Türkiye Atlası v0.1 mimarisi
Eski [mimari taslak](docs/archive/ARCHITECTURE-pre-v01.md) saklı. [Gerçek veri sözleşmesi](docs/contracts/atlas-data-v1.md) tek hedef; ilk gerçek okuyucu ve kart/favori bağlantısı uygulandı; güvenilir HTML pin ve onaylı paket henüz yok. Sentetik V1/V2/V3 ve deneyler eski önizleme.

- Kaynaklar salt okunur: Gezi QID/OSM tohumları, Wikidata CC0 alanları, OSM ODbL ayrı değerlendirme; EPDK/Overture izin kontrolü. Google kökenli alan aktarılmaz; eski üç siteye geçiş.
- İnceleme: yerel sürüm/hash bağlı adaylar; kurum kimliği, fiziksel pin ve yaya/araç girişi ayrı. Boş/uyuşmayan ilçe, P625 hassasiyeti inceleme/karantina; mevcut DistrictIndex/geo_validation/topografya kullanılır. Aday çıktı üretime karışmaz.
- Ürün: küçük release dizini, il/tür parçalı JSON, tek gerçek okuyucu ve favori anahtarı, kaynak bağımsız ID, açık alias; eski sentetik anahtar/registry değiştirilmez.
- GitHub Pages statik, göreli URL; istemci anahtarı yok. Dış kaynak manuel; hızlı CI, ağır deney manuel. İlk yayında aynı SHA CI, D-01/D-06, telefon/alt yol ve önceki release geri dönüşü. Yayın açılmadı.

Kişisel v0.1 ürün hattı `yerel-atlas.html`; yukarıdaki uzun vadeli üretim mimarisi dondurulmuştur, silinmez. [Kararlar](docs/V01_PRODUCT_AUDIT_DECISIONS.md).
