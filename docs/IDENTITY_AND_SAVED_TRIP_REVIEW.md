# Claude V10 kimlik/favori incelemesi — V11
13 Aralık 2026. Statik bağımsız inceleme, test çalıştırılmadı; koşullu geçiş.

## Pilot düzeltmeleri
- Favori snapshot eşleşmesi: aynı ID, ad, tür, il, ilçe ve release. Farklı sürümde aynı ID bile otomatik bağlanmaz. Kullanıcı eski favoriyi çıkarıp doğrulanmış yeni kaydı açıkça ekler. Sentetik satır indeksi bağlaması hâlâ sabit fixture'a özgü, gerçek kalıcı kimlik değildir.
- Retry mevcut seçim/hedefi tutarak index'i ağdan yeniden doğrular. Kullanıcı kategori/il değiştirirse hedef temizlenir. Favori bulunamazsa kayıt saklanır. Geçerli aynı release ile retry odaklanır; yeni release için yeniden onay gerekir.
- Kısmi bozuk liste: şeması geçerli ve benzersiz öğeleri göster, yazmayı onarım öncesi durdur. Onaylı onarımda ham JSON ayrı :corrupt-backup anahtarına yazılır ve okunarak doğrulanır; önceki farklı yedek üzerine yazılmaz. Çift kayıt grupları karantinada. Depolama kotası/yedek hatasında onarım durur.
- Favori yazma işlemleri Web Locks destekleyen tarayıcıda aynı origin'de bu modülü kullanan sekmeler arasında sıralanır. API olmayan ortamda mevcut yerel işlem yalnız best effort; atomik çoklu sekme garantisi yok. Harici kod aynı kilidi kullanmazsa garanti yok. Yerel HTML farklı dosyalarında depolama paylaşımı tarayıcıya bağlı.
- Manifest her il/tür paketi için ID listesi içerir; istemci global tekilliği index doğrularken, paket ID kümesini paket doğrularken denetler. Quarantine groups/rows ham kimlik tekrarlarını sayar (reddedilenler dahil). Mevcut SHA256 release sözleşmesine dahil. Küçük fixture prototipi; 128 KiB index sınırı nedeniyle ülke geneli için ayrı bölümlenmiş kimlik dizini/kimlik kayıt defteri gerekli. SHA256 içerik bütünlüğüdür, kimlik doğruluğu veya izin kanıtı değil.
- Aynı sekmede doğrulanmış index sessionStorage ile korunur, embedded HTML bellek içi pin kullanır. Depolama engellenirse sayfalar arası pin garantisi yok. Ayrı sekmeler farklı sürüm kullanabilir; aynı sayfada refresh release değişirse yolculuk planı gizlenir, bellekte kalır. Kullanıcıya onaylı yenileme sunulur. Yolculuk verisi yüklenemezse önceki plan varsa bellekte tutulur; gösterilmez. Maksimum 10 ara durak (12 nokta toplam), iki ekleme yolu da sınırlandırıldı. Plan kaydı henüz yok.

## Gerçek veri ve kayıt için açık şartlar
1. Kategori/il/row_index bağımsız kalıcı, tekrar kullanılmayan kimlik; kayıt defteri, superseded_by ve tombstone, kaynak bağlaması ve kimlik değişimi denetimi. Mevcut demo fixture değiştirilirse otomatik kimlik devamlılığına güvenilmez.
2. Paylaşım ve saklama şeması: sürüm, ordered IDs, kısa kontrol bilgileri, 12 nokta sınırı, strict parser ve byte limiti; gerçek/sentetik namespace ayrı. Eksik/taşınmış/değişmiş kayıtlar sessizce silinmez veya değiştirilmez; yeniden doğrulama ve açık onay gerekir. Kullanıcı konumu paylaşılmaz.
3. Kapsam büyüdüğünde global ID dizini, paketlerin lazy-load davranışı, eşzamanlı yayın/çoklu sekme ve gerçek kimlik aktarımı ayrıca test edilmeli. Üretim izin kilidi kapalı.

Ana dal ve mevcut üç kaynak atlas değiştirilmedi.
