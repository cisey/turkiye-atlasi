# Türkiye Atlası — bağımsız denetim G03–G15

Taban: main `2c9bdb9bd660489230bd12521e5838df490601b9`. Bu dal, 26 Aralık 2026 bağımsız raporunun kalan teknik bulgularını giderir. G01/G02 rotaları ve G11 mobil kart/çok sekmeli favori güvenliği tabanda zaten düzeltilmiş ve yayınlanmıştır. Mevcut kaynak revizyonları, veriler, kayıt kimlikleri, favori v1 biçimi, checkpoint benimseme/geri alma korumaları, CSS tasarım standardı ve üretim yayın kilidi korunur.

| Bulgu | Durum ve doğrulama |
|---|---|
| 01 · P1 | Önceden düzeltilmiş. 390/1366 px dosya A→B, uçlar, nav, GPS ve yeniden hesaplama testi tekrar geçti. Önceden yanlış uçlarla hesaplanıp dosya kökeni silinmiş eski plan tahmin edilmez. |
| 02 · P1 | Önceden düzeltilmiş. Kesintili, ters sıra ve sıfır uzunluklu GPX/GeoJSON reddi, küçük dikiş ve ters yön, eski bozuk yedek testi tekrar geçti. |
| 03 · P2 | Yakıt için `tur=yakit`, şarj için `tur=sarj` zorunlu. Eksik/uyumsuz satır ayrı sayaç, hiçbir otomatik kategori değişimi yok; favori taşıma da aynı kural. Sentetik üç satır testinde yalnız geçerli üçüncü satır ve özgün `row:2` korundu. |
| 04 · P2 | Yerel dosya içeriği SHA-256, kategori, il ve satır kimliğiyle ayrı durak anahtarında. Yerel `ref=null`; favoriler kapalı. İki aynı isimli dosyada aynı kaynak id fakat farklı yer seçimi eski durağı kaldırmadı; aynı dosya tekrar açıldığında doğru eşleşti. Eski kayıtta aynı anahtar farklı koordinat varsa yeni kayıt ayrı kalır. |
| 05 · P2 | Yedekten gelen `near/along` çizgi üzerinde yeniden hesaplanır. Uzak durak uyarıyla korunur, eski sürüş hesabı geçersiz, AI yakıt seçimine yakınlık dışı durak girmez. Navigasyon açıkça dışarıda kalan seçimi de içerdiği uyarısını gösterir. |
| 06 · P2 | OSRM waypoint gerçek `location` ile seçilen uç ve durak yakınlığı; geometri başlangıç/varış ve sırayla geçiş kontrolü. Yanlış uç ve yanlış sıra sentetik cevapları reddedildi, önceki rota korunur. İstasyon erişimi gerçek lokasyon bağımsız kontrolü alır. |
| 07 · P2 | Etkin kapsam tek fonksiyondan; ilçe verisi yokken dışa aktarım yalnız mesafe ve elle seçilen iller bilgisini verir, devre dışı sıkı seçenek metne girmez. |
| 08 · P2 | İl sınırı yanıtı yok veya sonuç boşsa görünür yeniden deneme ve elle en fazla sekiz il seçimi. Seçilen iller kullanıcı onayıyla yüklenir, ilçe sınırı doğrulanmış sayılmaz. |
| 09 · P2 | “Rotayı ve konumları temizle” aktif rota uçları, adlar, duraklar, geometri, GPS/dosya bekleyen durumunu temizler. Otomatik kayıt boş koordinatlarla güncellenir; isimli kayıt byte-identical. Diğer sekme çakışmasında mevcut güvenli durma davranışı korunur. |
| 10 · P2 | Kök sayfada ve kayıtlı rotanın başlangıçta yerel geri yüklemesinde dış ağ isteği yok. Varsayılan Gaziantep/Yemek korunur; Kayıtları göster veya atlas/il seçimi yüklemeyi başlatır. Yolculuk/harita açıkça seçilince döşemeler alınabilir; ilgili gizlilik metni güncellendi. |
| 11 · P2 | Tabanda düzeltilmiş. Chromium 360/390/430/1280 karşılaştırma, mobil kısa kart ≤84px ve 44px hedefler, masaüstü harita yerleşimi, dar ekran ve tema testleri tekrar geçti. |
| 12 · P3 | Tek UTF-8 600.000 bayt sınırı; kimlik/500 referans ve v1 yapısı aynı. Eski 500 uzun kimlikli, 150 KB üstü JSON gerçek dosya girişiyle kabul edildi; yeni profilde kendi dışa aktarımı 500/500 aynı. Checkpoint çok sekme/bozuk veri/64 yarış çift testi tekrar geçti. |
| 13 · P3 | Leaflet otomatik görünüm/zoom animasyonları kaldırıldı; gerçek masaüstü harita açıkken hızlı kategori → favori geçişinde sayfa hatası yok. |
| 14 · P3 | Kaynak sözleşmesi ana ve ek satırları aynı şemayla ölçer, aynı dosyada birleşik ID çakışmalarını kontrol eder. Depodaki sabitlenmiş Yerel Git Yemek commit'i `a629c9246a48df354c86900022d386e0ae09292c`: 81 il, 174.276 ana + 34 ek = 174.310; şema/ID hatası yok. Sayı tabanı ayrı. Yayın izni çıkarımı yok. |
| 15 · P3 | Kaynak ve sınır, ilçe listesi, OSRM ve Valhalla cevaplarında içerik uzunluğu ön kontrolü, bayt akışı, erken iptal ve zaman aşımı. Sentetik 40 baytlık akış 100 bayt sınırında üçüncü dilimde iptal edildi; kalan dilimler okunmadı. UTF-8 ayrıştırma sınandı. |

Kaynak dosyası yeniden üretilmedi veya değiştirilmedi. Gerçek Google/OSRM/Valhalla çağrısı yapılmadı. Gerçek giriş, şerit/işletme erişimi ve kaynak yeniden kullanım hakkı doğrulanmadı. Bütün ağ yanıtları sentetik ve dış ağ engelli. Gerçek telefon/Safari fiziksel cihaz testi ayrı; GitHub CI WebKit sonucu yayın öncesi kontrol edilir.

Testler:
- `tests/audit-followup-browser.cjs`: G03–G10, G12, G13, G15; yerel Chromium, kaynak/OSRM/boundary taklitleri.
- `tests/route-import-browser.cjs`: önceki P1/GPS 390/1366 ve boş/kopuk plan 3 senaryo.
- `tests/favorite-checkpoint-browser.cjs`: önceki çoklu sekme, eski kopya, 64 eşzamanlı çift, iptal ve bozuk veri koruması.
- `tests/live-shell-browser.cjs`: mevcut ortak arayüz testi, ilk açık eylemle veri yükleme; Chromium 360/390/430/1280 geçti.
- `tests/test_source_contract.py` (8), `tests/test_shell.py` (2). GitHub Actions otomatik testleri; yayın ayrı onay.

Sonraki adım: kesin CI sonuçları ve birleşim onayı. İlk açılış davranışı bilinçli gizlilik değişikliği; kullanıcı atlas/il seçerek veya Kayıtları göster ile yüklemeyi başlatabilir.
