# Mimari kararlar (taslak)

## Bağımsız kaynaklar, yeni ortak platform
Kaynak depolar kendi doğruluk kaynağı ve yayın akışlarıyla devam eder. Yeni depo salt okunur kaynaklardan, izinli alanları derleme zamanında sabit commit üzerinden dönüştürür. GitHub Pages statik yayın; HTML/CSS/ES modules, Python standart kütüphane ağırlıklı dönüştürücüler; Leaflet ve kümeleme, lisans/servis koşulları doğrulanmış harita sağlayıcısı. Ücretli sunucu veya framework başlangıçta yok. Gerektiğinde tekrar değerlendir.

Ön inceleme: gezi README 15.780 toplam havuz (8.799 varsayılan), lezzet 172.000+ ve yakıt/şarj 16.997 bildiriyor; bunlar benzersiz birleşik kayıt sayısı veya güncel ölçüm değildir. Gezi `data/yerler.json`, `data/yerler_diger.json`; lezzet `data/iller/*.json` (v2); yakıt `istasyonlar_yakit.json`, `istasyonlar_sarj.json`. Gerçek şema henüz doğrulanmadı. Lezzet SW boş fetch dinleyicisi, gezi ve yakıt ayrı cache stratejileri. Yakıt ana HTML'de Nominatim ve OSRM demo servisi kullanımı görüldü; üretim politikası incelenmeli.

## Önerilen dizin
```
index.html
kesfet.html
yolculuk.html
favoriler.html
assets/
css/ortak.css
js/{harita,konum,arama,guzergah,veri-yukleyici,favoriler}.js
scripts/{gezi_aktar,lezzet_aktar,istasyon_aktar,veri_dogrula,paketle}.py
tests/
data/index.json
data/iller/<il-kodu>/<tur>.json
data/veri-surumleri.json
manifest.webmanifest
sw.js
.github/workflows/{test,guncelle,deploy}.yml
```

## Ortak veri sözleşmesi v1 (kaynak şemaları incelendikten sonra kesinleşecek)
- `id`: kaynak ad alanı + kararlı kaynak kimliği, rastgele veya isim bazlı değil.
- `source`, `source_id`, `source_url`, `source_commit`, `updated_at`: köken ve veri tarihi; bilinmeyen tarih null.
- `name`, `province_code`, `district_id`, `district_name`, `lat`, `lon`, `type`: ortak alanlar; tür gezi/lezzet/akaryakit/sarj. İl ve ilçe eşleme tablosu sürümlü.
- `category`, `attributes`: tür özel alanlar (Müzekart, marka, LPG, DC/AC, kW vb.). Bilinmeyen null; false ile karıştırma.
- `maps_url` ve gerekirse `place_id`: yalnızca doğrulanmış/izinli alan; sabit mekan kimliği yoksa koordinat bağlantısı açıkça belirtilir.
- `rating`, `review_count`: ancak yeniden yayın ve saklama koşulları izin veriyorsa, kaynak ve tarih ile; eksik alanı sıfır kabul etme.
- Koordinat sonlu ve geçerli aralıkta olmalı; Türkiye sınırı/ilçe uyumsuzlukları karantinaya alınmalı. Kaynak içinde aynı kimlik tekrarı hata; kaynaklar arası otomatik birleştirme yalnız güvenilir kimlik ve uygun lisansla. Çakışan kayıtları raporla.

## Performans ve güvenlik
İlk açılışta yalnız kabuk ve küçük dizin. İstenen il/tür paketini yükle; bütün 200 bin kaydı telefona indirme. Türkiye çapı ad araması için ayrı küçük indeks veya il seçimi; rota için koridorun kesiştiği illeri yükle. Büyük veri için web worker ancak ölçüm gerek gösterirse. Harita işaretçilerini kümele/sınırla. Önerilen başlangıç hedefleri: kabuk < 500 KB sıkıştırılmış (harita tile hariç), küçük dizin < 100 KB, 360 px ekranda yatay taşma yok; gerçek cihaz/ağ ölçümüyle revize et. Hata verilerini HTML olarak enjekte etme; metinleri güvenli işle. Konum izni açık eylemle; rota/geocoding üçüncü tarafına giden koordinatlar gizlilik metninde açıklanır.

## Güncelleme ve yayın
Kaynak commit SHA + dosya hash + dönüştürücü sürümü kaydedilir. Geçici alanda derle, şema/link/örnek doğruluk testleri geçerse yayınla; başarısızlıkta mevcut yayın kalır. Başlangıçta manuel Actions çalıştırma, daha sonra günlük kontrol (ölçüme göre). GitHub Actions izinleri en az yetki, dış bağımlılıklar sabit sürüm; sır yoksa public kaynak okuma. Pages site boyutu ve kota sınırları yayın öncesi doğrulanır. PWA scope yalnız `/turkiye-atlasi/`, cache öneki benzersiz, HTML fallback yalnız navigation için; JSON hatasında HTML dönülmez. localStorage anahtarları `turkiye-atlasi:` önekli; tema için bilinçli uyumluluk kararı verilir.

## Veri ve servis koşulları
Öncelikle kaynak lisanslarını ve her alanın kökenini doğrula. Repo MIT lisansı üçüncü taraf mekan verisine otomatik uygulanmaz. Google Maps içerik depolama, yeniden yayınlama, harita üzerinde gösterme ve atıf koşullarını resmi belgelerden kontrol et; uyumsuz alanı çıkar veya alternatif kaynak kullan. OSM/ODbL atıf ve türetilmiş veri yükümlülükleri, tile/geocoding/OSRM servis kullanım kuralları ayrı değerlendirilir. Bu kontroller yapılmadan toplu veri aktarımı veya canlı yayın yok.
