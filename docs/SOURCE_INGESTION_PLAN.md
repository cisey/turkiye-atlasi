# Ortak veri dönüştürme prototipi — 13 Aralık 2026

scripts/source_ingestion.py kaynak şemalarını taklit eden sentetik örnekleri yalnız bellekte inceleme adaylarına dönüştürür. Çıktı yayını yok. Eski pilot_adaptor.py ve kaynak atlaslar değiştirilmedi.

## Akış
- read_snapshot: beklenen SHA-256, 16 MiB sınır, UTF-8 JSON, tekrar anahtar ve NaN/Infinity kontrolü; hash bütünlük kontrolüdür, imza veya kaynak doğrulaması değildir. Beklenen hash bağımsız güvenilir manifestten gelmelidir.
- Gezi ana/diğer: ortak gezi_atlasi ad alanı; yalnız gizli ve onem boş, id metin, kategori tur. İlçesi boş/None olan geçerli ilde district_id/name null; bilinmeyen ilçe incelemeye ayrılır.
- Lezzet: schema_version 2, kök il ve I dizisi; hex kaynak kimliği sayısal olarak kanonik (önceki casefold denetimiyle farkı gerçek veri örnekleminde incelenecek); n/c/e/b/t. Google puan/oy aktarılmaz; Google kökenli diğer alanlar izin politikası nedeniyle de kapalı.
- Yakıt/şarj: tur, n, m, il, ic, e/b. Sentetik yan dosya tam kaynak hash ve satır indeksine göre açık demo-station UUID eşlemesi taşır; konum/marka üzerinden eşleme yok. Yeni snapshot eşlemeleri yeniden incelenir. Yan dosya mevcut SQLite siciline otomatik bağlanmış değildir ve kanıt doğrulamaz.
- Ortak alanlar ve normalleştirilmiş izin bağımlılıkları, ham alan eşleme açıklaması, dataset/hash/satır indeksi, ilçe durumu, izin sonucu. Türetilen idari alanlar referans bağımlılığı; istasyon kimlikleri yan dosya bağımlılığı. İzin politikası her aday için çalışır, yayın her zaman false.
- Bölge referansı sentetik DistrictIndex; tga_district etiketi politikaya deneme bağlantısıdır, gerçek TGA veya resmî kod değil. Sentetik ad işareti güvenlik veya köken kanıtı değildir.

## Açık kapılar
Gerçek veri kaynak manifesti, güvenilir loader orchestration ve alan seviyesinde tam izlenebilirlik (ham seçim alanları, türetilmiş değerler, dosya yolu ve referans satırı), gerçek sicil bağlantısı, politika sürümü, kanıt yetkisi ve lisans uygulaması, gerçek veri izinleri, ilçe/sınır doğrulama bağlantısı, kaynak şema kapsamı ve kimlik semantiği. Global tekrar karantinası (Gezi ana/diğer, farklı illerde Lezzet, aynı sicil kimliği) ve atomik çıktı henüz yok. 16 MiB dosya limiti pilot tasarım kararı, gerçek kapsamda ölçülmeli. Adaylar yayın için uygun değildir.

Test fixture tests/fixtures/ingestion-v1.json: beş kaynak biçimi, toplam 11 satır; beklenen 6 inceleme adayı, 5 ret, 6 izin engeli. 12 regresyon testi. Kaynak değişiklikleri ve üretim çıktısı yok.
