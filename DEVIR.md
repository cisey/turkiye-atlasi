# Türkiye Atlası — güncel devir

## 31 Aralık 2026 — Konaklama entegrasyon hazırlığı (yayın kapalı)

Konaklama Atlası için Keşfet/Yolculuk/Favoriler/harita bağlantıları, tür ve ilçe filtresi, sabit revizyon + il SHA-256 denetimi hazır. KONAKLAMA_RELEASE varsayılan null; aday/ham veri okunmaz. Diğer/yurt, doğrulanmamış polisevi sivil erişimi ve doğrulanmamış Bakanlık yıldızları kabul edilmez. [JSON sözleşmesi ve yayın kapıları](docs/KONAKLAMA_ATLAS_INTEGRATION.md). Sentetik Windows Chromium 360/390/1280 kabul ve mevcut 360/390/430/1280 kabuk testleri, Python kabuk 2/2 geçti. Ayrı dal feature/konaklama-kesfet-staging, 9fba15f0 tabanı. Özel hazırlık araçları tools/konaklama-staging: başarılı çıktı envanteri, aday dönüştürücü ve TGA eşleştirme; 40 test, özel çıktı Git dışında. Sıradaki: tarama bitişi, veri kalite ve kaynak hakkı incelemesi, ayrı onaylı il feed commit'i ve gerçek telefon/kaynak kabulü. Canlı yayın yapılmadı.

## 30 Aralık 2026 — Yolculuk konum seçimi

Canlı OSRM (Geyve–İzmit 70,6 km / 51 dk) ve favori ekle–yenile–çıkar testi geçti. Yer adı yazıp öneriyi seçmeden Rota oluştur dendiğinde eski hata mesajı sayı/koordinat istiyordu. Yolculuk şimdi hangi alan için yer seçileceğini açıklıyor; gelişmiş koordinat ve dosyadan içe aktarılmış uçlar değişmedi. Mevcut 390px kabuk testine regresyon eklendi; ayrı dal, CI ve yayın bekleniyor. Kabuk önbelleği v5.

## 30 Aralık 2026 — Atlas ailesi tema tercihi

Türkiye Atlası'nın canlı ve eski geliştirme sayfaları, Gezi/Yemek/Akaryakıt-Şarj'ın mevcut tema anahtarını (tema) kullanır. Önce ortak tercih, yoksa eski Türkiye tercihleri okunur; geri dönüş ve sekmeler arası değişim yansıtılır. Veri, favori ve rota kayıtları değişmez. Yerel kabuk önbelleği v4. Yayın/CI ayrıca doğrulanır.

## 29 Aralık 2026 — Elle Google puanı / yorum eşiği

Keşfet ve Yolculuk'taki puan/yorum eşikleri hazır seçeneklerle sınırlı değildir: 0–5 puan (virgül veya nokta) ve negatif olmayan tam yorum sayısı girilir. Boş eşik uygulanmaz; geçersiz giriş açıklanır ve son geçerli değer korunur. Etiketler ve sıfırlama, kategori ve geçmiş yolculuk filtrelerinin okunması aynı işlevlere bağlı. Chromium/WebKit 360/390/430/1280 px odaklı kabul testi eklendi; CI/yayın ayrıca doğrulanır.

## 29 Aralık 2026 — Seçili filtreler

Mevcut Keşfet etiketleri arama, erişilebilir kaldırma düğmeleri ve toplu sıfırlama ile tamamlandı; il/atlas seçimi, veriler, harita, favoriler ve Yolculuk davranışı korunur. Hedefli canlı kabuk CI testi eklendi; PR/yayın durumu ayrıca doğrulanır.

## 26 Aralık 2026 — Denetimde kalan teknik bulgular (taslak)

- [G01–G15 durum matrisi](docs/AUDIT_FOLLOWUP_20261226.md). Önceki P1 ve çoklu sekme favori/görünüm yamaları `2c9bdb9` tabanında yayında, korunuyor.
- Kalan tür/yerel anahtar/rota-bekçi, ilçe kapsam/elle il, aktif konum temizliği, ilk açılış gizliliği, UTF-8 favori, harita geçişleri, ek yemek şeması ve akış sınırları. Pinned Yemek 174.276 + 34 = 174.310; kaynak sürümü değişmedi.
- Windows Chromium odaklı denetim, P1/GPS, 64 favori yarış çifti ve 360/390/430/1280 kabuk kontrolleri geçti. Dal `audit-followup-20261227`, yayın yok; CI ve kullanıcı onayı beklenir.

## 26 Aralık 2026 — Atlas ailesi tasarım sistemi v1 (taslak)

- [Ortak tasarım sistemi](docs/ATLAS_DESIGN_SYSTEM.md) beş Atlas için
  renk, font, ölçü ve yerel CSS sözleşmesini tanımlar.
- `yerel-atlas.html`, `css/ortak.css`, `manifest.webmanifest`: ortak
  nötr yüzeyler, mevcut kategori vurguları, 15px kart başlığı, 12px meta,
  44px mobil kontroller; Keşfet/Yolculuk/Favoriler, tema ve veri işlevleri korunur.
- Doğrulama: 360/390/1366 px Chromium açık/koyu, sentetik Keşfet ve
  Yolculuk 12/12 görünüm, 0 yatay taşma / JS sayfa hatası; kabuk 2/2.
  Dış ağ kapalı, fiziksel cihaz/canlı yayın doğrulanmadı; kaynak veriler
  değişmedi. Dal: `atlas-theme-v1`; taban `d5dbda5`. Yayın bekliyor.

## 24 Aralık 2026 · Yakıt planı önceliği ve paylaşım özeti

`yerel-atlas.html`: Yakıt sorusu menüde ilk sırada, yakıt adaylarıyla açılışta öncelikli; yakıt dışı adaylarda ve seçili duraklarda genel öneri korunur. Yakıt modu açıldığında tüm adaylar seçilir. Hazır soru en az molalı planı, anlamlıysa daha dengeli yedekli alternatifi, WhatsApp özeti ve her ana/yedek kombinasyonunun menzil/litre tablosunu ister; doğrulanmayan şerit, sapma ve erişim bilgileri kesinleştirilmez. Kaynak veriler ve menzil/güvenlik/tolerans hesapları değişmedi. Odaklı Node sözdizimi ve arayüz durum/çıktı kontrolleri geçti; Chromium çalıştırıcısında tarayıcı ikilisi bulunmadığı için gerçek tarayıcı ve fiziksel cihaz doğrulanmadı. Dal: `yakit-plani-paylasim`. Yayın onayı bekleniyor.

## 21 Aralık 2026 · Yakıt sorusunda yedek durak ve tolerans

“Yapay zekâya sor → Yakıt duraklarını planla” ekranına gelişmiş marka, hedef ve tolerans seçenekleri eklendi. Hariç markalar aday listesinden çıkarılır; ana/yedek geçişleri ve varış kontrolü, tahmini kalan km ve veri varsa litre dışa aktarılan soruda istenir. Tolerans güvenlik payını düşürmez. Atlas yakıt rotası hesaplamaz veya dışarıya otomatik istek göndermez. 360 ve 1067 px Chromium’da örnek adaylarla form ve çıktı test edildi.

## 21 Aralık 2026 · İlçe seçimi

Keşfet ve Yolculuk aynı normalize ilçe anahtarını kullanır: Nizip/NİZİP gibi yazımlar tek seçenekte toplanır. İlçe belirsiz listenin sonunda; Merkez kaynaktaki ayrı gruptur. Kaynak dosyalar değişmedi. Eski yolculuk filtreleri eski yazımla da okunur. Gaziantep örnek verisiyle 360 ve 1067 px Chromium kontrolleri geçti; fiziksel iPad denenmedi.

## 21 Aralık 2026 · Yapay zekâ düğmesi görünürlüğü

Rota için aday veya seçili durak varsa yıldızlı “Yapay zekâya sor” düğmesi Yolculuk ekranının üstünde görünür. 360 ve 1280 px Chromium’da yeri, aday/durak ve yakıt menüsü, rota sıfırlama kontrol edildi. `yolculuk-yapay-zeka-dugmesi` dalı yayın onayını bekliyor.

## 21 Aralık 2026 · Yakıt sorusunda esnek tercihler

Marka, depo ve menzil varsayılanları kaldırıldı. Marka boşsa yapay zekâ önce tercihi sorar; “Marka fark etmez” ile bu soru atlanır. Başlangıç/tam depo menzili veya pay eksikse plan öncesi sorulur. 40 L / 600 km yalnız örnektir. Tüm betik sözdizimi ve odaklı marka, değişken menzil ve pay kontrolleri geçti.

## 21 Aralık 2026 · Yolculuğa hazır yapay zekâ soruları

- `yolculuk-yapay-zeka-sorulari` dalında `yerel-atlas.html` ve kullanım belgeleri güncellendi; yayın ve ana dal değişmedi. Hazır soru ve ek istek, filtreli adaylar ya da seçilen duraklarla panoya alınır. Durak paylaşımı ayrı kalır.
- Yakıt hazır sorusu; marka, depo, tam/başlangıç menzili ve payı kullanır. Opet/40 L/600 km örneğinde 120 km pay ile tam dolu başlangıç için 480 km, 250 km gösterge için 130 km tahmini üst sınır. Eşleşme yoksa/menzil bilinmiyorsa durum belirtilir. Harici yapay zekâ çağrısı yok.
- 360 ve 1280 px Chromium’da örnek rota ile soru seçimi, ek istek, pano, Markdown, ayrı paylaşım ve Opet/menzil senaryoları geçti. Fiziksel telefon ve gerçek istasyon erişimi denenmedi. Sıradaki adım: yayın onayı.

## 18 Aralık 2026 · Kod lisansı

Sahibinin isteğiyle özgün uygulama koduna [MIT lisansı](LICENSE) eklendi. Üçüncü taraf içeriklerin koşulları değişmedi. Değişiklik belge ve lisans dosyalarıyla sınırlı; uygulama ve veri dosyaları değişmedi.

## 18 Aralık 2026 · Kaynak depoların taşınması

Etkin kaynaklar: `cisey/gezi`, `cisey/yemek`, `cisey/akaryakit-sarj`. Uygulama ile elle çalıştırılan kaynak kontrolünün adresleri güncellendi. Veri dosyaları ve favori/yolculuk kayıt biçimi değişmedi. Önceki denetim belgelerindeki adresler tarihsel referanstır.

## 18 Aralık 2026 · Aktif uygulama


- 18 Aralık 2026 · README’de canlı site adresi URL olarak görünür ve tıklanabilir hâle getirildi. Uygulama ve veri dosyaları değişmedi.

- Canlı uygulama [Türkiye Atlası](https://cisey.github.io/turkiye-atlasi/), yayın dalı `main`, aktif dosya [yerel-atlas.html](yerel-atlas.html). [README](README.md) güncel kullanım rehberidir.
- Normal araç rotası OSRM ile çalışır. Yalnız açık kullanıcı seçimiyle FOSSGIS Valhalla otoyoldan kaçınma için kullanılır; duraklı yeniden hesaplama ve istasyon sapması bu modda yapılmaz. [Servis bildirimi](https://github.com/valhalla/valhalla/discussions/6624).
- Paylaşım ve aday dışa aktarma canlıdır. Geçilen ilçeler ilgili ilin altında açılır ([9ba7dc0](https://github.com/cisey/turkiye-atlasi/commit/9ba7dc080fd5fcff85a8c43ccfb6335eaf57ef23)). iPad Chrome’un otomatik adres algılamasına karşı [aee3af4](https://github.com/cisey/turkiye-atlasi/commit/aee3af44512c78057bc8a6372cd375c21859ec92) yayımlandı; cihaz sahibi düzeldiğini doğruladı.
- Kayıtlar cihazda yereldir; telefon/tablet arasında JSON yedeğiyle aktarılır. Kaynak atlaslar değiştirilmez; üretim veri paketi yayın kilidi ve üçüncü taraf kullanım sınırları korunur.

## Önceki kontrol noktaları

- Otoyoldan kaçınma dalı: OSRM önerilen rota değişmedi. FOSSGIS Valhalla yalnız açık “Otoyoldan kaçın” seçiminde baş/son koordinatları alır. Otoyolsuz rota verisine güvenilemezse eski rota korunur. Bu seçenekte duraklı yeniden rota ve istasyon sapması hesaplanmaz; durak listesi kalır.

- Yolculuk yenilikleri önizleme (yerel dal): önerilen/otoyolsuz kartları, tek sokak haritası, aday dışa aktarımı ve seçili durak paylaşımı. Demo OSRM otoyol dışlamayı reddediyor; kullanıcıya açıkça gösteriliyor. Yayın yok.
Ana dal main konsolidasyonu; hedef v0.1 bakım, üretim veri kilidi kapalı. Pages yayın dalı ayrıca doğrulanmalı.
Önce [AGENTS](AGENTS.md), [ROADMAP](ROADMAP.md), [STATUS](STATUS.md), [ARCHITECTURE](ARCHITECTURE.md). Eski [DEVIR arşivi](docs/archive/DEVIR-v0-v17.md), [STATUS arşivi](docs/archive/STATUS-v0-v17.md); [Dot](docs/V17_DOT_DECISIONS.md), [Carbon kararları](docs/V01_CARBON_DECISIONS.md).
- Önceki 24 aday: 21 inceleme/3 kategori karantinası, 20 aday koordinat, 0 fiziksel pin/yayın. [Manifest](docs/contracts/v17-museum-batch-2026-12-14.json), [CI49319177288](https://github.com/cisey/turkiye-atlasi/actions/runs/49319177288).
- v0.1 grup1: eski geçmiş birebir arşiv; [gerçek sözleşme](docs/contracts/atlas-data-v1.md); deneyler manuel, yerel inceleme çıkışı. Commit f24cf600, data 258 ve geo 69 test PASS; 49333577539: python success; 49333577427: geo success; 49333577271: browser in_progress, test success. Grup1 tarayıcı CI49333577271 success. Grup2 ilk üretim okuyucusu js/atlas-reader.js ve gerçek kart/favori yolu js/atlas-app.js eklendi; HTML trusted pin yok, canlı veri yok. f1e67f11; data CI49335050360 PASS, shell CI49335050609 Node gerçek sözleşme PASS, browser success; gerçek UI tarayıcı fixture ve gerçek paket açık.
- Gerçek [CI49336572189](https://github.com/cisey/turkiye-atlasi/actions/runs/49336572189) success: 24/24 eski entity rev/hash ve snapshot SHA256 aynı; 24 geçici inceleme satırı, 21 poligon uyumlu, 2 sınır yakın, 1 koordinatsız. Kategori 21/3 ayrı; 0 kurum/pin/giriş/yayın, P131 ilçe eşlemesi açık. [Metadata](docs/contracts/v17-museum-spatial-review-2026-12-14.json); ham/HTML artifact yok, kullanıcıya dosya teslim edilmedi. Workflow manuel-only.
- Gezi salt okunur iki dosya: 119 kayıt / 119 QID; 23/24 eski kaynak eşleşmesi. [Tohumlar](docs/contracts/gezi-seeds-kocaeli-sakarya-v1.json). [Kurum incelemesi](docs/contracts/institution-review-2026-12-14.json): 10 gerçek isim/tür resmi kaynakla desteklendi; 0 pin/giriş/yayın. Eski alias yalnız aday, kullanıcıya 10 kartlı yerel HTML hazırlandı; HTML/JS temel kontrolleri PASS, canlı veya üretim okuyucusu testi değil.
- Sıradaki: üretim derleyicisi ve alias sicili, gerçek favorite A→B→geri, harita/ilçe filtresi. P31 alt tür, P131 ve Topografya sınır/P625 hassasiyet açık; Kocaeli Redif ayrımı, Sakarya iki eski Gezi alias. Gerçek registry/favori henüz yok.
- D-01 tarihsel artifact ve D-06 main zorunlu PR sahip işlemi, ilk dış yayın öncesi. Ücretli servis yok, üç atlas ve main değişmez.

- Yerel `scripts/atlas-compiler.cjs` eklendi; `atlas-identity-v1` eklemeli sicil, SHA bağlı ayrı onay, ortak reader doğrulayıcı ve bütün paket kontrolü. Shell CI bekliyor. Gerçek 10 kart için sicil/onay/paket yok; D-01/D-06 ve yayın kapısı açık değil. Sıradaki CI, gerçek alan onayı ve kimlik sicili, sonra gerçek paket ve favori geçişi.

- Derleyici commit 2d73c299: shell test ve data job success, browser in_progress. Yerel büyük girdinin 256 KiB tarayıcı sınırına takılması düzeltildi; 300 kayıt regresyonu yeni SHA CI bekliyor. Üretim onayı/pin yok.

- İlk gerçek [sicil](docs/contracts/atlas-identity-v1.json): 10 kurum UUID, 7 Wikidata alias (doğrudan öğe kontrolü), 3 bekleyen QID, 0 eski Gezi alias/pin/giriş/yayın. Derleyici düzeltmesi a6fc71f7 data CI success, shell in_progress. Yeni test katmanı yok; sonraki gerçek alan onayları ve çok kategorili adaylar.

- [Müze dışı inceleme](docs/contracts/place-review-kocaeli-sakarya-2026-12-14.json): 16 aday, 7 yeni kimlik ve 9 bekletme/dışlama. Toplam 17 UUID/14 Wikidata alias/0 Gezi alias; fiziksel pin/giriş/yayın 0. Önceki CI: Veri ve Python testleri 49342931111 completed/success; Mobil iskelet testi 49342931096 completed/success. Yeni test yok. Sıradaki gerçek tier1 alan provenance ve yerel ürün kartı, ardından doğrulanmış konumlar ve diğer atlas tohumları.

- Yerel ürün önizleme: `node scripts/atlas-review-preview.cjs <repo dışı yeni HTML>`; 17 gerçek yer, aynı kart motoru, il/kategori/ad filtresi ve geçici favoriler. Yayın/pin/kalıcı favori yok. Tarayıcı/telefon doğrulanmadı. Sıradaki fiziksel konum ve alan izinleri, ardından gerçek paket.

- İlk [koordinat incelemesi](docs/contracts/coordinate-review-kocaeli-sakarya-2026-12-14.json): 5 CC0 aday, Justinianus UNESCO ve Wikidata 426 m fark. Yerel kartta etiketli inceleme bağlantıları var; üretim koordinatı/giriş/rota onayı 0. Selim Sırrı Paşa revizyonu eski. Yeni test yok. Sıradaki bağımsız fiziksel kanıt ve diğer atlas kaynak envanteri.

- Kullanıcı mevcut üç atlas verisini kullanmaya izin verdi: öncelik eski veriyi toplu kullanma, tekrar araştırma değil. Gezi build_data.py Google konumuyla bazı lat/lon alanlarını değiştirebiliyor; Google kimlik kontrolü ayrı. Kaynak dosyalar erişilebilir, tüm kayıt kökeni henüz ayrılmadı. İzinli alanlar aktarılır, Google kökenli/belirsiz alanlar yeni public pakete kopyalanmaz; dış bağlantılar, ücretsiz çalışma, main/üç atlas korunur. Sıradaki toplu köken ayrımı.

- Kişisel kullanım kararı: [yerel kaynak görüntüleyici](yerel-atlas.html), [207.087 kaynak satırı manifesti](docs/contracts/existing-sources-v1.json). 81 il, dört tür, mevcut kaynak JSON'larını sadece local file: modunda isteğe bağlı okuma ve harita inceleme; public veri kopyası yok. Telefon/CORS doğrulaması bekliyor. Main/üç atlas/yayın korunur. Sıradaki kişisel kullanım ve gerçek ortak kimlik/favori.

- Yerel favoriler: tür/il/sabit SHA/kayıt referansı, yedek içe/dışa aktar, eski sürüm ayrı. İstasyon satır numarası yalnız sabit SHA için; elle yüklenen JSON favorilenmez. Sayfa başına 40 aday koordinat şeması, gerçek harita/rota değil. JS syntax PASS, telefon/kalıcı depo denenmedi. Sıradaki çok tür ortak görünüm ve güzergâh yakınlığı.

- Ortak yerel ekran: Tümü (tek il, dört tür), ortak filtre, eksik kaynak uyarısı. GPX/GeoJSON izini bellekte aç, 1–20 km kuş uçuşu rota koridoru; sürüş sapması/rota üretimi değil. JS syntax ve üç nokta hesap kontrolü PASS; telefon/CORS/gerçek GPX bekliyor. Sıradaki gerçek tarayıcı ve kolay rota seçimi/çok il. Main/üç atlas/yayın korunur.

- Çok il (en fazla 8), karttan başlangıç/varış veya elle koordinat; kullanıcı isteğiyle ücretsiz OSRM demo araç rotası (atıf, timeout, GPX alternatif), rota yakınındaki kayıtlar seçili illerde. JS syntax/uç sırası PASS, canlı OSRM/CORS/telefon bekliyor. Sıradaki gerçek kullanım doğrulaması ve rota boyunca sıralama/şema. Main/üç atlas/yayın korunur.

- Rota sırası/şema: yaklaşık birikimli km, yakınlık sıralaması, B/V çizgisi ve tür renkleri. Topografya sabit 81 il sınırı SHA256 ile, 1 km örneklemeden öneri; <=8 otomatik seçim, uzun rotada manuel grup. JS syntax/sıra kontrolü PASS; gerçek tarayıcı/telefon/OSRM bekliyor. Yeni test yok. Sıradaki gerçek kullanım ve sokak haritası.

- Mobil hızlı geçiş, eski rota temizliği, rota dışı favoriler ve ayrı Google Maps araç rotası bağlantısı. JS syntax PASS; gerçek telefon/ağ yok. [Kısa bağımsız ürün denetimi](docs/V01_PERSONAL_PRODUCT_AUDIT.md) hazır; dış denetçiye gönderilmedi. Sıradaki yalnız gerçek kullanım bloklayıcıları.

- Dot/Claude denetimi sonrası [kararlar](docs/V01_PRODUCT_AUDIT_DECISIONS.md): tek ürün yerel-atlas, eski deneyler donduruldu. Oturum cache, özgün düşük öncelik, ilçe belirsiz, kanıtlı müze çifti ve favori alias, karttan doğrulanmamış rota ucu kaldırıldı. JS ve gerçek kaynak dönüşümü PASS. Yeni Android/iOS ve paylaşım kararı açık; üretim kilidi kapalı.

- Yerel JSON seçimi artık Tümü/çok il için dosya adına göre çalışır, eksik kaynak uyarısı; yükleme iptali, arama gecikmesi, Android content: protokolü kabul. Yerel dosya favori kapalı, HTTP/HTTPS kapalı. JS/eşleme kontrolü PASS; raw DNS yok, gerçek telefon testi bekliyor. Sıradaki tek telefon denemesi ve özel dağıtım.

- Kullanıcı Android Chrome content: açılış ekranını gösterdi. Üst alan tek satır Türkiye Atlası, uzun açıklama footer Hakkında görünümüne taşındı (tek dosya, geri dönüş, durum korunur). Veri yükleme/favori ve yeni görünüm telefon doğrulaması bekliyor.

- Mobil keşfet sade: tek Favoriler düğmesi/sayı, arama önde, şema sonuç yanında, kaynak ayrıntıları açılır, kartta kalp ve harita bağlantısı. Hata uyarıları korunur; ağsız araçlar footer öncesinde. JS/DOM kimliği PASS, yeni Android doğrulanmadı. Sıradaki gerçek mobil yükleme/favori ve paylaşım.

- Rota için isteğe bağlı OpenFreeMap/MapLibre sandbox sokak haritası; elle uç seçimi, OSRM/GPX çizgisi, atıf, şema alternatifi. Karma kaynak pinleri aktarılmaz. Footer uygulama bağlantısı paylaşımı, özel hosting değil. JS/DOM kontrolü PASS; canlı CDN/WebGL/Android denenmedi. Sıradaki telefon harita/rota/favori kontrolü.

- Kullanıcı Android'de Sakarya Gezi 75/81 yükleme ekranını gösterdi. Kompakt kart: isim + kısa metadata + sağda harita/kalp ikonları, Kaynak bilgisi ve rozet yok. Kaynaklar Hakkında altında. JS syntax PASS; yeni görünüm/telefon favorisi ve rota henüz doğrulanmadı.

- Kritik kullanıcı geri bildirimi: Gezi 304 İslam Bilim Tarihi Müzesi koordinat araması açıyordu. Eski Gezi CID/Place ID ve Lezzet l bağlantısı artık öncelikli, kimlik yoksa Yalnız koordinat. Kaynak koordinat değişmedi. İki gerçek Gezi dosyası/Sakarya lezzet ile bağlantı kontrolü PASS; Android Maps doğrulaması bekliyor.

- Lezzet bağlantı kontrolü ortamdan bağımsız hale getirildi; gerçek Sakarya kaynağında 3146 URL aynen korundu. Önceki 0 sayımı kontrol ortamı URL globali eksikliğiydi.


## 14 Aralık 2026 — Ürün kurtarma: puan, yorum ve Lezzet sıralaması
Kullanıcı önceliği: kişisel birleşik ekran; şarj tipi/gücü en sona. `yerel-atlas.html`: Gezi google_puan/google_oy, Lezzet p/y/u/S çalışma belleğinde; kompakt kartta kaynak yıldızı ve yorum sayısı; varsayılan Lezzet Güvenilir Skor kaynak templates/rehber.html sk/WKyenile (K=max(50,round(kategori max yorum × .05)), il/ilçe kapsamı), ayrıca puan/yorum/alfabetik/kaynak sırası. Birleşik düz liste kaynak kategori bölümleri/En İyi kutusunun tam eşdeğeri değildir. Rota sırası ve mevcut link/favoriler korunur. Yeni veri, ücretli API, kalıcı veri kopyası, yayın veya kaynak depo değişikliği yok. Yapısal değişiklik ankrajları kontrol edildi; JS/tarayıcı/Android testi henüz yapılmadı. Sıradaki: kaynak gerçek kayıtlarıyla sıralama karşılaştırması, mobil doğrulama, ardından Meşhurluk ve Yakın ve İyi. Üretim kilidi korunur.


## 14 Aralık 2026 — Meşhurluk sıralaması
Kişisel yerel ekrana Lezzet rehber_uret.py populer_html_uret ve ortak.py zincir kuralından Meşhurluk Skoru eklendi: 9 kategori, puan tabanı 4/3.8, ortalama, M 20–250, log yorum, zincirler sonra; uygun olmayanlar listenin sonunda. Neler Yenir özel seçki kotaları henüz taşınmadı; düz sıralama. Lezzet dışı türlerde bu seçenek ve Güvenilir Skor devre dışı. JS syntax PASS; gerçek Sakarya 3146 kayıt, Geyve Döner & Kebap kaynak Güvenilir Skor karşılaştırması birebir PASS (16 kayıt); Meşhurluk kayıt kaybı yok. Fiziksel Android ve tam kaynak Neler Yenir seçki karşılaştırması bekliyor. Sıradaki: konuma dayalı Yakın ve İyi ve mevcut yakınlık davranışı. Şarj ayrıntıları ertelendi; kaynaklar ve üretim kilidi korunur.


## 14 Aralık 2026 — En Yakın ve Yakın ve İyi
`yerel-atlas.html`: seçili illerde cihaz konumu ile En Yakın (tüm türler) ve Lezzet Yakın ve İyi; kaynak yakinimda.html Haversine, 10 km havuz / 20 kayıt eşiği, p75 K=5–250, log mesafe cezası ve yorum eşitliği. Konum yalnız izinle oturum belleğinde, kartta kuş uçuşu mesafe; izin reddinde varsayılan sıra. Rota sırası korunur. Kaynak sayfanın otomatik komşu bölge indirme, çap/puan/yorum gevşetme ve ayrı önerileri henüz yok; mevcut seçili illerle sınırlı. JS syntax PASS; gerçek Sakarya 3146 satır, 2877 puanlı konumlu kayıt, Geyve örnek koordinatında ilk 20 skor eşdeğerliği ve tüm yakınlık sırası PASS. Android konum izni henüz doğrulanmadı. Sıradaki: mevcut Lezzet puan/yorum filtreleri ve Gezi Müzekart. Şarj ayrıntısı ertelendi, kaynaklar/üretim kilidi korunur.


## 14 Aralık 2026 — Puan, yorum ve Müzekart filtreleri
Yerel ekranda Gezi/Lezzet minimum Google puanı ve yorum sayısı seçimleri, Gezi kaynak muzekart===evet filtresi ve kompakt kartta Müzekart etiketi. Eşik seçilince puansız/uygunsuz kayıtlar elenir; Tümü içinde filtre yalnız uygun atlas türlerini bırakır; tür değişince filtre sıfırlanır. Rota, favori, mevcut kaynak bağlantıları korunur. JS syntax PASS. Sakarya gerçek Lezzet 3146 kayıt: 4.5+ ve 100+ yorum kaynak karşılaştırması 188/188 PASS; Gezi ana dosyası Sakarya 76 görünür kaynak satırı, Müzekart 1/1 PASS (düşük öncelik filtresi hariç ham görünür kaynak karşılaştırması). Android görünümü henüz doğrulanmadı. Sıradaki: akaryakıt kaynak özellikleri ve bağlantıları, ardından yol üstü mola. Şarj tipi/gücü ertelendi. Kaynaklar ve üretim kilidi korunur.


## 14 Aralık 2026 — Android geri bildirimi ve kompakt kart
Kullanıcının 22:52 Android ekran görüntülerinde Müzekart seçiliyken Sakarya Müzesi 1/81; seçili değilken 75/81, Google puanı/yorum sayısı, azalan yorum sıralaması ve filtre kontrolleri görünür. Kullanıcı koordinat-only kaynak sorunlarını Gezi Atlası'nda giderecek; Türkiye Atlası'nda ayrıca veri düzeltme/tarama yapılmayacak, mevcut linkler ve dürüst Yalnız koordinat etiketi korunacak. Kartta puan ve yorum `★ 4,5 (2.027)` biçiminde bölünmeyen kısa grup; tek il seçiliyken tekrar il adı kaldırıldı, çok ilde korunur. JS syntax PASS; yeni kompakt görünüm Android'de henüz görülmedi. Sıradaki: akaryakıt özellikleri ve yol üstü mola; şarj ayrıntıları ertelendi.


## 14 Aralık 2026 — Akaryakıt özellikleri
Android 22:56 ekranında kısa puan/yorum grubu ve tek ilde tekrar il adının kaldırılması doğrulandı. Yerel ekranda kaynak Yakıt ve Şarj Atlası BR/KOD marka adları (10 marka), f alanından LPG/market/yıkama/şarj var özellikleri ve kaynak AND filtre kuralı; kartta yalnız mevcut özellikler, açılır filtre. Yakıt/şarj koordinat eylemi kaynak index.html gibi Google Maps yol tarifi URL'si; doğrulanmış işletme kimliği olarak sunulmaz. Derince özel Google profil pilotu ve şarj operatör bağlantısı bu adımda aktarılmadı. JS syntax PASS; gerçek 8461 yakıt kaydında marka eşlemesi tam, LPG+market 2281/2281 uyumlu. Android yeni filtre doğrulaması bekliyor. Sıradaki: Yol Üstü Lezzet Molası. Şarj tipi/gücü ve Gezi koordinat düzeltmeleri kapsam dışı; kaynaklar/üretim kilidi korunur.


## 14 Aralık 2026 — Yol Üstü Lezzet Molası
Android 23:00 ekranında Sakarya Akaryakıt 146 kayıt, Geyve/Petrol Ofisi 3 sonuç; marka/ilçe ve açılır özellik menüsü görünür. Kullanıcı açılır istasyon özelliklerini kabul etti. Yerel rota sıralamasına Yol Üstü Lezzet Molası eklendi: kaynak yol_uret.py/ortak.py 4.3+ / 100+, yemek kategorisi, zincir/alkol/yemek dışı dışlaması, K=250, 3 km koridor, uzun rotalarda uçlardan 15 km, 40 km dilimde farklı markalardan en fazla 3, güzergâh sırası. Mevcut rota grid kullanılır; ülke ortalaması yerine yüklenen il havuzu, kaynak hazır OSRM mesafesine birebir eşit değil. Kullanıcı Lezzet/Tümü ve ilgili illeri yüklemeli. JS syntax PASS; gerçek Sakarya 3146 kayıt, 328 uygun aday; örnek düz koridor geometrisinde 3 seçilen, dilim/marka/kalite/mesafe/sıra PASS. Canlı OSRM ve Android rota testi yapılmadı. Sıradaki: rota uçlarını kolay seçme ve gerçek Android yolculuk/favori deneyimi. Şarj ayrıntıları ve Gezi koordinat düzeltmeleri kapsam dışı.


## 14 Aralık 2026 — Kullanıcı geri bildirimi: ana ekran ve yolculuk sadeleştirme
Ana ekranda Diğer iller, rota planlama, JSON dosya araçları ve boş konum şeması kaldırıldı/gizlendi; JSON araçları Hakkında bölümünde korunur. Yolculuk düğmesi ayrı görünümü açar; başlangıç/varış için mevcut Lezzet data/ilce_listesi.json merkezleriyle isim arama ve seçim, GPS başlangıcı, harita seçimi, gelişmiş koordinat ve GPX seçenekleri. Rota oluşturulunca mevcut il sınırı önerisi çağrılır; önerileri onaylayınca Tümü yüklenir. İl/ilçe merkezi yaklaşık, adres değil. Önceki harita WebGL/sandbox veya ağ kısıtına bağlı olabilir; kesin Android neden belirlenmedi, isim seçimi haritaya bağımlı değil. JS syntax PASS; kaynak indeksinde Geyve/İzmit mevcut. Canlı Android, GPS ve OSRM henüz doğrulanmadı. Sıradaki: gerçek cihazda rota oluşturma ve harita açılma sorununun çözümü; kaynak depolar, ücretli servis yasağı ve şarj ayrıntısı ertelemesi korunur.


## 14 Aralık 2026 — Lezzet sıralama menüsü sadeleştirildi
Kullanıcı talebiyle Lezzet bölümünden Varsayılan, Alfabetik ve Kaynak sırası kaldırıldı. Altı seçenek: Güvenilir Skor (ilk ve otomatik seçilen), Meşhurluk Skoru, Yakın ve İyi, En yakın, En yüksek puan, En çok yorum. Diğer atlas türlerinin sıralamaları korunur; Tümü içinde Lezzet seçildiğinde aynı altı seçenek gelir. Konum izni alınamazsa Lezzet için Güvenilir Skor'a dönülür. JS syntax ve seçenek listesi kontrolü PASS; Android doğrulaması bekleniyor. Sıradaki: Yolculuk ekranı/harita gerçek cihaz doğrulaması.


## 14 Aralık 2026 — Varsayılan il
Kullanıcı talebiyle yerel uygulamanın başlangıç ili Sakarya yerine Gaziantep oldu. Diğer seçimler ve algoritmalar değişmedi. JS syntax PASS; Android doğrulaması bekleniyor.

- Tema: Lezzet Atlası koyu renk değişkenleri aktarıldı; açık mod kullanıcı talebiyle krem (#f8f3e8), kaynak açık tema aslında gri. Başlıkta güneş/ay düğmesi, localStorage destekleniyorsa tercih saklanır. JS syntax PASS; Android görsel kontrolü bekleniyor.

- Kullanıcı onayıyla AGENTS.md kota tasarrufu kuralları güncellendi; küçük UI değişiklikleri için tam belge taraması ve tekrarlı denetim yok. Sıradaki: Yolculuk haritası ve rota akışı.

- Android geri bildirimi: Adapazarı–Nizip 1046,9 km OSRM ve 13 il önerisi başarılı; 8 il sınırı listeyi engelledi. Yolculukta rota mevcutken il sınırı kaldırıldı, önerilen iller otomatik yüklenir (sıralı işler), sonuç türü ve temel filtreler yolculuk görünümünde erişilebilir. Rota metinleri kısaltıldı. JS syntax PASS; 13 il canlı yükleme/Android henüz doğrulanmadı. Harita sorunu açık.

- Yolculuk: il listesi artık ilk temas tekil sırası değil, yaklaşık km aralıklarıyla ardışık geçişleri (tekrar giriş dahil) gösterir; veri yükleme için tekil il listesi korunur. OSRM alternatifleri varsa ayrı seçim; seçilen rotaya göre il ve kayıtlar yeniden yüklenir. JS syntax ve A-B-A geçiş kontrolü PASS; canlı OSRM alternatifleri ve Adapazarı–Nizip gerçek geometrisi henüz doğrulanmadı. Harita/GPS açık.

- Sokak haritası: MapLibre/WebGL yerine kaynak Yakıt ve Şarj Atlası'ndaki Leaflet 1.9.4 + OSM raster harita yöntemi, mevcut sandbox korunarak uygulandı. Başlangıç/varış işaretleri ve rota çizgisi korunur; harita hazır sinyali ilk görsel yüklenince. JS syntax PASS; Android content:// harita ve GPS henüz doğrulanmadı. HTTPS/yayın kilidi değiştirilmedi.

- Yolculuk başlangıç/varış aramasında açılır seçim yerine doğrudan tıklanabilir il/ilçe önerileri; JS syntax PASS, Android kontrolü bekleniyor.

- Android ekranında Leaflet haritası ve rota çizgisi doğrulandı. Rota sonuçları için Topografya v2026.10.0 sade 973 ilçe sınırı kullanılarak geçilen ilçeler belirlenir; mevcut km koridoruna ek olarak kaynak il/ilçe eşleşmesi aranır. İlçe dosyası açılamazsa açık uyarıyla eski koridor kullanılır. Kaynak il dosyaları hâlâ yüklenir. Varsayılan minimum puan 3,5 ve yorum 50; yakıt/şarj puan filtresinden muaf. JS syntax ve filtre kontrolü PASS; gerçek rota ilçe sonuçları Android'de henüz doğrulanmadı.

- Yolculuk sadeleştirildi: GPX/GeoJSON ve koordinat araçları Hakkında bölümüne taşındı; oradan rota açma/oluşturma korunur. Teknik rota kaynakları Hakkında, harita atfı haritada; otomatik il bulma düğmesi gizli, rota kaldır yalnız rota varken. JS syntax PASS; Android kontrolü bekleniyor.

- 15 Aralık 2026: Rota yakınlığına 200 metre (0,2 km) seçeneği eklendi; varsayılan 2 km korundu. JS sözdizimi kontrolü başarılı, Android doğrulaması bekleniyor.

- 15 Aralık 2026: Kullanıcı 200 m seçeneğini Android'de doğruladı. GPS hata mesajları güvenli bağlam, izin reddi, konum bulunamaması ve zaman aşımına göre ayrıldı; konum isteğinde düğme geçici devre dışı ve geçersiz koordinat kontrolü var. Yerel kullanım/yayın kilidi korunuyor. JS syntax PASS; gerçek GPS doğrulaması ve HTTPS erişim yöntemi bekliyor.

- 15 Aralık 2026: Kullanıcı GitHub Pages üzerinden kullanım istedi. Aktif dal index.html mevcut çalışan yerel-atlas.html sayfasına yönlendirir; HTTPS yalnız cisey.github.io/turkiye-atlasi/ altında etkin, yerel kullanım korunur. noindex eklendi (erişim kontrolü değildir). Kaynak veriler kopyalanmadı; mevcut oturum içi okuma devam eder. JS syntax PASS. Pages depo ayarı kapalı; mevcut GitHub araçlarında yönetim yetkisi yok, kullanıcı Settings > Pages üzerinden asama-1-mobil / root seçmeli. GPS canlı doğrulaması bekliyor.

- 15 Aralık 2026: Kullanıcı GitHub Pages HTTPS açılışını ve GPS konumunu Android Chrome'da doğruladı. Favoriler: mevcut localStorage referans yapısı korundu, boş depoda yazma erişimi kontrolü, tüm favorileri tek listede açma (yalnız ilgili kaynak/iller), favori görünümünde varsayılan puan/yorum eşiği uygulanmaması, yedek indirme bağlantısı iyileştirmesi. JS syntax PASS; Android kalıcılık/yedek testi bekliyor. Eski kaynak sürümlerinin otomatik eşleştirilmesi yapılmadı.

- 15 Aralık 2026: Görünür atlas etiketi Lezzet → Yemek, rota mola etiketi de Yemek oldu; iç kaynak anahtarları ve favoriler değişmedi. Tüm sonuç kartlarında tür bazlı 5 px sol renk şeridi: Gezi yeşil, Yemek turuncu, Akaryakıt mavi, Şarj mor; açık/koyu tema uyumlu. JS syntax PASS; Android görünümü bekliyor.

- 15 Aralık 2026: Android renk şeritleri görüldü. Akaryakıt kartlarında marka ana başlık, istasyon adı küçük alt satır; marka meta satırında tekrarlanmaz. JS syntax PASS; Android kontrolü bekleniyor.

- 15 Aralık 2026: Yolculuk ekranına mevcut ilçe ve kategori/marka filtreleri taşındı. Seçenekler rota yakınındaki ve seçilen atlas türündeki kayıtlardan türetilir; ilçe değişince kategori daralır, tür değişince kategori sıfırlanır, puan/yorum tercihleri korunur. JS syntax PASS; Android kontrolü bekliyor.

- 15 Aralık 2026: Yolculuk Leaflet haritasına filtrelenmiş mevcut liste sayfasındaki en fazla 40 konumlu mekân, Gezi yeşil/Yemek turuncu/Akaryakıt mavi/Şarj mor işaretçilerle eklendi. Dokununca ad ve tür/ilçe, Listede göster eylemi; filtre ve sayfa değişince pinler yenilenir, rota/uçlar korunur. Harita tüm binlerce kaydı değil açık sayfayı gösterir (mobil performans). Kaynak konumları aynen kullanılır, yeni veri isteği yok. Ana ve harita JS syntax PASS; canlı Android doğrulaması bekliyor.

- 15 Aralık 2026: PWA manifesti, pusula SVG simgesi, Chrome yükleme düğmesi ve yalnız uygulama HTML kabuğunu saklayan network-first service worker eklendi. Harici kaynak verileri, rota ve harita önbelleğe alınmaz; internet gerektirir. Favori anahtarı değişmedi. JS syntax PASS; Android kurulum ve canlı yayın doğrulaması bekliyor.

- 15 Aralık 2026: Mobil yolculuk ekranında uzun il geçiş listesi açılır ayrıntıya alındı; sonuçlara git düğmesi, rota yokken gereksiz durum kutusu/boş sonuç metni gizleme. Mevcut rota ve filtre işlevleri korunuyor. JS syntax PASS; Android görünümü ve canlı yayın doğrulaması bekliyor.

- 15 Aralık 2026: Kullanım akışı kod kontrolünde eski rota sonuçlarının rota kaldırma/uç değiştirmede kalması, Keşfet aramasının Yolculuk sonuçlarını gizlice filtrelemesi, favori ilçe/kategori seçeneklerinin kaydedilmemiş kayıtlardan oluşması tespit edildi ve düzeltildi. Tek sayfada sayfalama gizlenir; 1 km altındaki rota uzaklıkları metreyle gösterilir. JS syntax PASS; gerçek Android uç değişimi, favori ve rota testi henüz yapılmadı.

- 15 Aralık 2026: Yolculuk kartlarına durak ekle/çıkar, ayrı Duraklarım listesi (9 sınırı), elle sıra değişimi ve güzergâha göre sıralama, Google Maps ara durak bağlantısı eklendi. Duraklar yalnız oturumda, favorilerden bağımsız; rota/uç/alternatif değişince temizlenir. Ana OSRM rotası duraklara göre yeniden hesaplanmaz. Mobil Maps bazı ortamlarda 3 durakla sınırlı olabilir. JS syntax PASS; Android ve gerçek navigasyon doğrulanmadı.

- 15 Aralık 2026: Bağımsız denetim H2 düzeltmesi: Keşfet/Favoriler ile Yolculuk görünümünün oturum içi kayıt, il, filtre ve sayfa durumları ayrıldı. Görünüm geçişi aktif rota, alternatifler ve Duraklarım'ı silmez; tamamlanmış sonuçlar ağ isteği olmadan geri açılır. Devam eden istek geçişte iptal edilir, eksik yolculuk verisi dönüşte yeniden yüklenir. Rota filtreleri Keşfet'e uygulanmaz. Açık yolculuk varken dönüş düğmesi belirgin. JS syntax PASS; canlı Android ve tarayıcı davranış testi henüz yapılmadı.

- 15 Aralık 2026: Denetim sıralama düzeltmesi: Yemek Güvenilir Skor tüm kategorilerde ortak K=max(250, round(en çok yorum×0,05)); tek kategori mevcut kaynak K kuralını korur. Ayrı En İyi 10 seçkisi kaynak enIyiKutusu mantığıyla p≥4,3, y≥10, puansız hariç, tür başına 3 ve gerekirse kalanlardan tamamlama; kullanıcı filtrelerine göre hesaplanır. Genel Güvenilir Skor tüm kayıtları korur, seçki ayrı seçenektir. Ham puan eşitliğinde yorum sayısı bağlayıcı. JS syntax ve sentetik seçki testi PASS; gerçek Kocaeli karşılaştırması/Android testi bekliyor.

- 15 Aralık 2026: Denetim H1: rota yakınlığı kart ve özetinde kuş uçuşu olarak belirtildi. Yakıt/şarj kartında yol tarafı/giriş doğrulanmadı uyarısı ve isteğe bağlı tek istasyon OSRM araç erişim kontrolü: rotanın yaklaşık 5 km önce/sonra noktaları üzerinden ara duraklı yerel sürüş mesafe/süre ve yaklaşık ek yol; 100 m snap sınırı, 20 sn zaman aşımı, tek eşzamanlı istek ve 3 sn aralık. Kaynak Yakıt Atlası yön algoritması (GPS/bearing) yalnız ileri yön tahmini, gerçek şerit erişimi kanıtı olmadığı için erişim doğrulaması olarak taşınmadı. Otomatik toplu sorgu yok; rota/konum ve işletme linki değiştirilmedi. JS syntax ve sentetik anchor testi PASS; gerçek OSRM istasyon erişimi ve Android doğrulaması bekliyor. Sonuç kesin giriş/şerit doğrulaması değildir.

- 15 Aralık 2026: Denetim H3: Duraklarım için tek istekte sıralı ara duraklarla OSRM yeniden hesaplama eklendi; başarıda ana çizgi/km/süre/il-ilçe sonuçları güncellenir, önceki doğrudan rota kıyası gösterilir. Hata/iptalde eski rota ve duraklar korunur, durak değişiminde önceki çizgi uyarısı, alternatif değişiminde duraklar korunup yeniden hesaplama istenir. GPX uçları geometri üzerinden alınabilir; Google Maps 3'ten çok ara durakta bölümlere ayrılır. Duraklar oturum içi ve koordinat temelli, giriş doğrulaması yok. JS syntax PASS; gerçek OSRM/Android davranış testi bekliyor.

- 15 Aralık 2026: Denetim H4 ilk aşama: üç main HEAD sorgulandı, mevcut pinlerle aynı; veri sürümleri değiştirilmedi. scripts/check_source_updates.py salt okunur karşılaştırma ve açıkça incelenmiş üç SHA ile yerel --apply (değişen kaynakların JSON biçim kontrolü, iki manifest senkronu, otomatik commit yok). Eski favoriler için kullanıcı onaylı taşıma düğmesi: eski/yeni kaynağı okuyup tekil kesin kimlik/ad/ilçe/koordinat eşleşmesi, istasyonda marka+ad+ilçe+koordinat (satır no yeni kimlik değil); belirsiz/eski kayıtlar korunur. JS syntax ve üç sentetik eşleşme testi PASS. Gerçek sürüm değişimi yok, Python aracının uçtan uca ve Android taşıma testi yapılmadı; otomatik zamanlanmış pin güncellemesi yok.

- 15 Aralık 2026: Denetim M1: Yolculuk ilçe kapsamı varsayılan yalnız geçilen ilçeler; alternatif yakın ilçeler ve ilçesi belirsiz kayıtlar, mevcut yüklenen illerde geometrik koridoru esas alır. Gizlenen/dahil edilen yakın kayıt sayısı, kartta ilçe kapsam etiketi, sınır verisi yoksa açık mesafe filtresi uyarısı. Kaynak ilçe bilgisi değiştirilmez, komşu geçilmeyen iller otomatik yüklenmez. JS syntax ve dört sentetik sınıflandırma testi PASS; Android/gerçek güzergâh testi bekliyor. İlçe sınırı digest ve tam geometrik kesişim bu adımda eklenmedi.

- 15 Aralık 2026: Harita denetimi M5/M2: Gezi Atlası'nın d90b364b sürümündeki Leaflet 1.9.4 JS/CSS dosyaları değişmeden vendor/ altına alındı, upstream BSD lisansı eklendi. HTTPS uygulamada unpkg yerine kendi GitHub Pages dosyaları; yerel HTML için aynı Pages vendor adresi. Sandbox korunur, OSM karoları için origin referrer politikası, renk paleti eşitlendi; karo gelmese de çizgi ve işaretçi katmanları başlatılır. Harita 40 kart sınırı korunur. JS syntax PASS; gerçek karo HTTP Referer ve Android/PWA ağ testi yapılmadı. Karo ve rota için internet gerekir; çevrimdışı harita indirme yok. CSS'nin varsayılan pin/layer görselleri kullanılmayan kontrol ve marker türlerine ait; dairesel işaretçiler kullanılıyor.

- 15 Aralık 2026: Gezi kaynak ziyaret_dk alanı geçerli sayısal dakika olarak okunur, kartta yaklaşık süre gösterilir. Duraklarım kaynak gezi süresiyle başlar; kullanıcı her durak için dakika (0–1440) belirleyebilir, diğer kategoriler varsayılan belirsiz. Bilinen durak süreleri ve güncel duraklı OSRM sürüş süresi toplanır; eksik sürelerde asgari toplam etiketi, eski rotada yeniden hesaplama uyarısı. Veri kaynağına yazılmaz, oturumluk. JS syntax ve örnek süre testi PASS; gerçek Android/OSRM doğrulaması bekliyor.

- 15 Aralık 2026: PWA v2: network-first kabuk kapsamı kök/index/yerel-atlas (query dahil), 404/5xx veya ağ hatasında son iyi kabuk; yalnız aynı scope içindeki sabit Leaflet/manifest/icon dosyaları isteğe bağlı cache, kaynak JSON/OSRM/OSM karoları cache dışı. Güncelleme kontrolü ve yeni sürüm açma düğmesi, kayıt hatası bildirimi; açık rota varken yenileme onayı, favori localStorage anahtarı değişmedi. JS syntax PASS; Android kurulum, worker yaşam döngüsü ve offline gerçek test henüz yapılmadı.

- 15 Aralık 2026: CI denetimi M4: son Pages yayını başarılı, eski Mobil iskelet ve Veri/Python koşularında test hataları görüldü. tests/test_shell.py gerçek index yönlendirmesi ve yerel-atlas girişini ayrı doğrular, eski üç prototip sayfasının kontrollerini korur; tests/browser.cjs eski prototipleri index yönlendirmesinden ayrı tutar. Yeni live-shell-browser.cjs HTTPS yayın adresini yerel dosyalarla intercept ederek 360/430 px Chromium/WebKit tema, giriş ve sentetik rota/durak korunmasını sınar; gerçek OSRM/Android testi değildir. Workflow'a yeni test ve worker/icon tetikleyicileri eklendi. JS syntax PASS; GitHub CI sonucu henüz doğrulanmadı.

- 15 Aralık 2026: Dot düzeltme sonrası bağımsız denetimi 77213ae: gerçek kısa rota, duraklı OSRM, görünüm geçişi, yerel Leaflet, CI başarılı; kalan başlıca kusurlar için Python config regex tek kaçışa düzeltildi, Duraklarım kaynak mapTarget ile doğrudan Mekânı aç bağlantısı korur (çoklu OSRM/Maps rota koordinatlı kalır), ziyaret etiketi ayrı ve değişken süre boş; aralık kaynak etiketi/plan tahmini gösterilir. İstasyon erişimi yaklaşık araç rotası ve geometrik referans farkı olarak etiketlendi. JS syntax, gerçek HTML config eşleşmesi ve iki sentetik süre örneği PASS. Python gerçek ağ komutu/--apply ve Android tekrar testi henüz doğrulanmadı. Kaynak pinleri değişmedi.

- 15 Aralık 2026: Şarj son aşaması: sabit Yakıt ve Şarj Atlası c55d6785 istasyonlar_sarj.json gerçek 8.536 kayıt incelendi; 5.392 sayısal kw, 6.864 tip, f üzerinden AC 3.804/DC 3.875 (örtüşmeli). Soket standardı/konnektör alanı yok; CCS/Type2/CHAdeMO tahmin edilmedi. Kartlarda kaynak AC/DC ve yaklaşık kW, eksikse belirsiz; şarj türü seçiliyken AC/DC/ikisi ve minimum güç filtresi, mevcut şarj ağı filtresi korunur. AC/DC ile kW istasyon düzeyindedir, soket bazında güç garantisi değil. Kaynaklar değişmedi. JS syntax ve beş sentetik filtre testi PASS; gerçek tarayıcı/Android testi bekliyor.

- 15 Aralık 2026: Android ekran geri bildirimi: Yolculukta renkli Tümü/Gezi/Yemek/Yakıt/Şarj seçimi, yalnız seçilen türe uygun kategori/marka/ağ listesi, diğer filtreler katlanır; karışık türde akaryakıt özellikleri ve Müzekart gizlenir. Grid min-width taşma düzeltmesi. Geçilen iller ilk geçiş sırasıyla tek satır; ayrı km aralıkları aynı ilde korunur. JS syntax ve örnek il gruplaması PASS; Android yeniden doğrulama gerekli.

- 15 Aralık 2026: Kullanıcı isteğiyle il geçiş özeti 3 km eşiğiyle sadeleştirildi: kısa ara il geçişleri gizlenebilir, yakın tekrar aralıkları birleştirilir; başlangıç/varış ve arka plandaki gerçek il/ilçe verisi korunur. Açıklama geçiş listesinin altına eklendi. JS syntax ve örnek Düzce/Bolu/Ankara/Konya geçiş testi başarılı; canlı Android doğrulaması bekliyor.

- 15 Aralık 2026: Kullanıcı isteğiyle yoğun footer kaldırıldı; sol üst menü düğmesi ve soldan açılan modal drawer eklendi. Hakkında, paylaş, kurulum ve güncelleme mevcut ID/işlevleriyle menüye taşındı. Keşfet/Yolculuk/Favoriler ve tema ana ekranda kaldı. Kapatma düğmesi, dış alan, Escape, odak ve arka plan kaydırma kontrolü. JS syntax başarılı; gerçek Android doğrulaması bekliyor.

- 15 Aralık 2026: Kullanıcı isteğiyle sade footer eklendi: Google Maps puan/yorum, OSRM, Topografya sabit sınır sürümü, OSM/ODbL kaynakları, kaynak/lisans ve gizlilik bağlantıları, GitHub ve cisey.github.io. Büyük atlas başlığı ve üç atlas ismi footer'a eklenmedi; kurulum/paylaşım/güncelleme sol menüde kaldı. Hakkında içinde kaynak ve gizlilik açıklamaları ve ilgili ankrajlar eklendi. JS syntax başarılı; canlı Android görünümü henüz doğrulanmadı.

- 15 Aralık 2026: Footer Topografya bağlantısı kullanıcı isteğiyle ana GitHub deposuna yönlendirildi. Hakkında sürüm referansı ve kullanılan sınır verisi değişmedi.

- 15 Aralık 2026: Footer Google Maps puan/yorum sayısı ve OSRM rota hesabı açıklamaları ayrıldı. Kaynaklar bölümünde Google verilerinin Gezi ve Lezzet Atlası üzerinden okunduğu netleştirildi. JS syntax başarılı; canlı yayın henüz doğrulanmadı.

- 15 Aralık 2026: Keşfet araması yüklenen il/atlas kayıtlarını filtreler; veri yüklenmeden yazıldığında açıklama gösterilir, Enter ilk yüklemeyi başlatır, yazılan sorgu korunur. Her tuşta ağ sorgusu yok. Footer son satırı Projeler: Cisey.github.io. JS syntax başarılı; Android doğrulaması yapılmadı.

- 15 Aralık 2026: Kullanıcı onayıyla main konsolidasyonu: main'deki 3 ayrı commit yalnız AGENTS/README/DEVIR yönlendirme ve proje hafızası kuralları; güncel dal bunları içerik olarak daha kapsamlı koruyor. Main ve geliştirme dalı geçmişleri birleştirme commit'inde korunur; eski denetim dalının tek ek audit-export workflow'u etkinleştirilmeden docs/archive/audit-export.yml altında arşivlenir ve üçüncü parent ile geçmişi korunur. Uygulama ağacı d21b3c76 ile aynı, yalnız belgeler/arşiv değişir. Pages kaynağı ve dal silme erişimi ayrı engel; yayın doğrulanmadan dallar silinmez.

- 15 Aralık 2026: main Pages yayını 49527239977 success; veri/Python 49526571929, coğrafi sınır 49526571867, mobil iskelet 49526572013 success (c263383d). Kullanıcı Pages dalını main olarak değiştirdi. Sol menüye Diğer atlaslar altında üç mevcut canlı atlas bağlantısı eklendi; yeni sekmede açılır, yolculuk oturumu korunur. JS syntax başarılı. Dal silme işlemi bağlayıcıda mevcut değil; kullanıcı GitHub arayüzünden yapabilir. Yeni commit yayını henüz doğrulanmadı.

- 15 Aralık 2026: README güncel canlı ürün, işlevler, kaynaklar, lisanslar, kullanım sınırları ve main yayın dalına göre yenilendi. Kullanıcı kararıyla asama-1-mobil ve denetim-paketi-b9e8b94 şimdilik korunur; silme yapılmaz. Yalnız belge değişikliği; uygulama kodu değişmedi.

- 15 Aralık 2026: Kullanıcı isteğiyle sol menüde Diğer atlaslar grubu en üste taşındı; ayraç alta alındı. JS syntax başarılı; canlı yayın henüz doğrulanmadı.

- 15 Aralık 2026: LocalRadar README örnek alınarak Türkiye Atlası README kapsamlı yeniden yazıldı. Sabit envanter sayıları, gerçek puan formülü ve En İyi 10 geri doldurma kuralı, rota/9 durak, kaynak dosyaları, mimari, PWA, CI, lisans ve gizlilik açıklandı. Kod ve kaynak veriler değişmedi; dallar korunuyor.

- 15 Aralık 2026: 9 durak ekleme sınırı kaldırıldı; tek OSRM isteği için 100 nokta güvenlik sınırı, daha fazla durak korunur, otomatik bölümlü OSRM henüz yok. Aktif plan, rota geometrisi, alternatifler, duraklar/süreler, filtreler localStorage; isimli Yolculuklarım kaydet/aç/sil. Ham kaynak listeleri saklanmaz; kaynak sonuçları yeniden yüklenir. PWA yenileme uyarısı güncellendi. JS syntax başarılı; gerçek tarayıcı/Android testi bekliyor.

- 15 Aralık 2026: Kullanıcı Chrome kapat/aç sonrası rota ve durakların korunduğunu doğruladı. Mobil üst arayüz işlevsel renklerle yenilendi: Keşfet yeşil, Yolculuk mavi, Favoriler/Yolculuklarım mor, silme kırmızı; üç üst sekmeye CSS ikonları, başlangıç/varış ayrımı ve atlas filtrelerine kendi renkleri. Açık/koyu paletler ayrı, mevcut işlev ve ID'ler değişmedi. JS syntax kontrolü başarılı; yeni görünüm gerçek cihazda henüz doğrulanmadı.

- 15 Aralık 2026: Keşfet ve Yolculuk Yemek filtreleri Lezzet Atlası S kategori gruplarına indirildi, diğer kayıtlar Diğer yemek kategorileri altında korunur; Dinlenme Tesisi yalnız Yolculukta ayrı filtre. Kartın özgün kategorisi değişmez. Eski kayıtlı kategori yalnız benzersiz eşleşmede yeni gruba çevrilir. JS syntax ve dört hedefli filtre örneği başarılı; canlı Android testi bekliyor.

- 15 Aralık 2026: Dot f42875b denetimi H1/H2/H3, M1/M2/M3 için düzeltme: isimli kayıt yazımı Web Locks + güncel disk listesi, storage olayında yenileme, aktif kayıt çakışmasında otomatik yazımı durdurma ve açık seçim, bozuk satırların ayrılması/ham yedek, JSON dışa/içe aktar (isim çakışmasında yeni ad), eski kategori uyarısı, kelime sırası bağımsız arama, gizlilik açıklaması. Web Locks olmayan tarayıcıda isimli yazım güvenlik nedeniyle engellenir. JS syntax başarılı; tarayıcı/çoklu sekme ve CI regresyonu henüz doğrulanmadı. Kaynaklar/dallar değişmedi.

- 15 Aralık 2026: Dot M4 için mevcut live-shell-browser.cjs Chromium 360 fixture genişletildi: rota/durak/mola reload, iki sekme isimli kayıt, aktif plan çakışması, bozuk satır ayrımı, yeni kayıt, JSON indirme ve çakışmasız içe aktarım. Dış servis isteği yok; yeni test katmanı yok. Test JS syntax başarılı, GitHub Actions gerçek sonucu henüz alınmadı.

- 15 Aralık 2026: Mobil tasarım önizleme dalı: nötr başlık/sekme, yalnız aktif sekme vurgusu, kırık beyaz/kömür tema, okunaklı kart ve kategori etiketi, 44 px kart düğmeleri; Akaryakıt sıralaması En yakın/Alfabetik, varsayılan Alfabetik (GPS izni zorunlu değil). Diğer sıralamalar ve rota/kayıt/filtre mantığı değişmedi. Önizleme testi 360/390/430 açık/koyu ve 390 önce/sonra ekran görüntüsü. Main henüz değişmedi.

- 15 Aralık 2026: Mobil sade tasarım önizleme a6faf75b, CI 49545928158 başarılı (360/390/430, açık/koyu, Keşfet/Yolculuk, akaryakıt seçenekleri). Main 617d24db önceki yolculuk regresyonu CI 49543687952, browser 65. satırda ikinci sekme çakışma beklerken zaman aşımı. Açılışta/cihazdaki planı açmada geri yükleme sırasında aktif kaydı tekrar yazma kaldırıldı (744452fa); mevcut test ikinci sekmenin ham kaydı değiştirmediğini ve ilk sekmenin yazabildiğini doğrulayacak şekilde güçlendirildi (92a7b505); önizleme CI mevcut Chromium/WebKit regresyonunu da çalıştırıyor (745c9d0f). Yeni CI sonucu ve Android doğrulaması bekleniyor. Main ve üç kaynak atlas değiştirilmedi; CI başarılı olmadan main'e birleştirme yapılmayacak.

- 15 Aralık 2026: Kullanıcı isteğiyle Keşfet başlangıç atlası Gezi yerine Yemek (lezzet) yapıldı; il, diğer atlas seçenekleri, kayıtlı yolculuklar ve favoriler değişmedi. Kod commit 4b66a408. Önizleme dalında; yayın ve yeni CI sonucu bekleniyor.

- 15 Aralık 2026: Mobil sade tasarım ve varsayılan Yemek tercihi PR #1 ile main'e birleştirildi (9780488). Son önizleme CI 49551074561, ana dal mobil iskelet CI 49556630701 ve Pages yayın CI 49556627183 başarılı. Üç kaynak atlas ve yerel depolama anahtarları değişmedi. Canlı HTML bu oturumdaki web aracından okunamadı; yayın kanıtı GitHub Actions. Kalan: gerçek Android açık/koyu görünüm, GPS ile akaryakıt sıralaması ve kayıtlı planların son sürümde açılması için kısa kullanıcı kontrolü. Yeni özellik talebi olmadıkça ek deney/test katmanı yok.

- 15 Aralık 2026: Kullanıcı isteğiyle Claude renk önerisi uygulandı (d31adc20). Açık/koyu temel palet ve eski CSS override çakışması düzeltildi; kategori etiketleri, kenarları, rota tür sekmeleri, şematik harita ve durak renkleri aynı tema değişkenlerini kullanır. Açık OSM harita zemininde koyu kategori tonları kullanılır. Tarayıcı tema rengi de eşitlendi. Hesaplanan ana yazı kontrastı koyu 14,47:1, açık 12,99:1; kategori/panel kontrastı açık 4,69–6,53:1, koyu opak panel referansında 5,63–6,06:1. Yerleşim, varsayılan Yemek, depolama ve kaynaklar korunur. Kod geri okuma başarılı; Actions/Pages ve gerçek Android görünümü henüz doğrulanmadı.

- 15 Aralık 2026: Dot çoklu sekme Favoriler veri kaybı bulgusu doğrulandı: eski oturum dizisi tüm localStorage kaydının üzerine yazılıyordu. Web Locks ile güncel disk üzerinden ekleme/çıkarma, grup kaldırma, içe aktarım ve kaynak sürümü taşıma; storage olayında iki sekme UI senkronu, bozuk kayıt ve yazma hatasında eski veriyi koruma, güncel JSON yedekleme. Eski anahtar/format korunur; Web Locks yoksa yazım engellenir. Mevcut Chromium regresyonuna iki sekme, eşzamanlı ekle/sil, içe aktarım, yeniden açma ve bozuk kayıt testi eklendi. Önizleme PR/CI bekleniyor; eski açık sekmeler yeni sürüme yenilenmeli.

- 15 Aralık 2026: Kullanıcının açık onayıyla Favoriler koruması PR #2 üzerinden main'e birleştirildi (d25aaee6), tarayıcı regresyonu tamamlanmadan. PR veri/Python CI 49563796905 başarılı; mobil iskelet temel test başarılı, browser CI 49563796773 sürüyor. Main CI 49564124404 sürüyor; Pages CI 49564121361 build başarılı, deploy sürüyor. Kalan yalnız sonuç kontrolü ve eski sekmeleri yenileme; kaynak atlaslar değişmedi.

- 15 Aralık 2026: Kullanıcının TURKIYE_ATLASI_TASARIM_REHBERI.md talimatları için kompakt keşif, otomatik yükleme (Gaziantep/Yemek), kategori çipleri, açılır filtre ve aktif etiketler, bilgi rozeti ve kaynak bağlantısı ayrımı, bağımsız Favoriler, tek tema paleti (açık AA seçenekleri), doğrudan DOM Leaflet ve keşif şemasında rota ayrımı geliştirildi. Kaynaklar ve kayıt formatları korunur. Önizleme dalında; CI, gerçek 390px kart sayısı ve canlı OSM karo erişimi doğrulanmalı.

- 15 Aralık 2026: Kompakt tasarım PR #3 main'e birleştirildi (730368af); PR 49567927055, main 49568713739 ve Pages 49568710603 başarılı. Gerçek OSM karo durumu doğrulanmadı. Kullanıcı mobil ekran incelemesi sonrası Keşfet sıralamalarını sadeleştirdi: Gezi alfabetik/kaynak kaldırıldı; Şarj yalnız Alfabetik (varsayılan) ve En yakın; Yemek En İyi 10/Meşhurluk/Yakın ve İyi kaldırıldı, Güvenilir Skor varsayılan. Akaryakıt/Tümü ve Yolculuk sıralamaları korundu. Varsayılan, GPS hata ve filtre temizleme aynı yardımcıyı kullanır; mevcut tarayıcı testine seçenek ve varsayılan kontrolü eklendi.

- 15 Aralık 2026: Kullanıcı isteğiyle sayfa yenileme/açılış her zaman Keşfet (Gaziantep/Yemek). Aktif yolculuk bellekte geri yüklenir fakat Yolculuk sekmesine otomatik geçilmez; rota il sorguları Yolculuk açılınca çalışır. Açılışta kayıt üzerine yazılmaz; adlandırılmış plan açma ve cihazdaki planı seçme davranışları korunur. Mevcut tarayıcı testinde Keşfet başlangıcı ve kayıtlı duraklara elle geçiş doğrulanır. CI/yayın bekleniyor.

- 16 Aralık 2026: Masaüstü görünümü (1024px otomatik, footer Mobil/Masaüstü, yerel tercih, kompakt çok sütunlu kartlar ve geniş ekranda liste yanında harita). Mevcut mobil, veri ve kayıt formatı korunur. Yerel-atlas.html + mevcut live-shell-browser.cjs; CI/Pages doğrulaması bekleniyor. [STATUS](STATUS.md).

- 16 Aralık 2026 — Masaüstü değişikliği `314e6168` doğrulaması: [shell CI 49829607671](https://github.com/cisey/turkiye-atlasi/actions/runs/49829607671) test ve browser işleri başarılı; 360/390/430 mobil ve 1280 masaüstü Chromium/WebKit fixture kontrolleri geçti (otomatik görünüm, çok sütun, harita yan yana, manuel tercih ve yenileme, dar ekranda taşmama). [Pages 49829601733](https://github.com/cisey/turkiye-atlasi/actions/runs/49829601733) build ve deploy başarılı. Testler kontrollü fixture ile; gerçek kullanıcı ekranı ve canlı harita karoları elle incelenmedi. Sonraki: kullanıcının masaüstü geri bildirimi.

- 16 Aralık 2026: Kullanıcının iki telefon ekran görüntüsüyle bildirdiği mobil kart yüksekliği düzeltildi. Mobil 44+44px dikey eylemler yerine 32px harita ve 36px favori/durak, küçük simgeler, dar ekranda iki görünüm aynı kart yoğunluğunda; 760px üstü masaüstü geniş yerleşimi korunur. Mevcut tarayıcı testinde kısa kart ≤84px, dokunma alanı ≥36px, dar masaüstü/mobil yükseklik farkı ≤1px. CI ve yayın bekleniyor; gerçek cihaz kontrolü kullanıcıda.

- 17 Aralık 2026 — Kullanıcı Goodreads örneğindeki ayrı mobil/masaüstü yaklaşımını istedi; Türkiye Atlası kendi tasarımıyla yeniden düzenlendi. Mobilde alt navigasyon, tek sütunlu kenardan kenara kayıt listesi, satır içi puan/yorum, harita eylem simgesi, açılır filtre paneli ve tam ekran harita; masaüstünde geniş çalışma alanı, yatay navigasyon, sürekli açık sol filtreler, çok sütunlu kartlar ve geniş ekranda liste yanında harita. Telefonda manuel masaüstü seçimi 1200px görünüm alanı kullanır. Mevcut veri, rota, favori, kaynak bağlantıları ve depolama anahtarları korunur. `yerel-atlas.html`; kullanıcı açıkça test çalıştırılmamasını istedi, elle/otomatik test yapılmadı ve canlı cihaz görünümü doğrulanmadı. Sonraki: kullanıcının canlı sayfayı inceleyip tasarım geri bildirimi vermesi.

- 17 Aralık 2026 — Kullanıcı masaüstü Yolculuk ekranında rota panelinin tüm genişliği kaplaması ve sonuçları aşağı itmesinden memnun kalmadı. Masaüstünde 300 px sol rota planı (kaydırılabilir), sağda kategori/filtre ve çok sütunlu sonuçlar; harita sağ alanda, 1440 px üstünde liste yanında. Mobil Yolculuk boş satırları ve GPS alanı sıkıştırıldı; sonuçlara git işlemi rota panelini kapatır. Rota, konum, kayıtlar ve kaynak işlevleri aynı. Önceki açık kullanıcı isteğine göre test çalıştırılmadı; gerçek cihaz görünümü ve yayın henüz doğrulanmadı. Sonraki: kullanıcı ekran incelemesi.

- 17 Aralık 2026 — Kullanıcı onayıyla Keşfet başlığındaki seçili il, mobil ve masaüstünde nötr açık/koyu zemin, belirgin gri çerçeve, kalın yazı ve konum simgesiyle vurgulandı; kategori renkleri ve mevcut il seçimi mantığı değişmedi. `yerel-atlas.html`; önceki isteğe göre test çalıştırılmadı, gerçek cihaz/yayın henüz doğrulanmadı.

- 17 Aralık 2026: Keşfet masaüstü haritası kullanıcı geri bildirimiyle genişletildi ve ekran yüksekliğine göre sabitlendi; filtre ve sonuç sütunları korundu. Kullanıcı isteğiyle test çalıştırılmadı, canlı cihaz görünümü doğrulanmadı.

- 17 Aralık 2026: Kullanıcı isteğiyle masaüstü Keşfet haritası şema gibi sonuç listesinin üstüne taşındı, filtreler solda, kartlar altta geniş alanda. Otomatik test yapılmadı, canlı görünüm kontrolü bekleniyor.

### 29.12.2026 – İlk açılışta hazır ilçe ve kategori

- Varsayılan Gaziantep/Yemek verisi Keşfet açıldığında otomatik okunur; diğer atlaslar seçilmeden okunmaz. İlçe/kategori seçenekleri yükleme sırasında devre dışıdır; hata veya iptal sonrasında mevcut yeniden yükleme düğmesi gösterilir. Yolculuk ve favori kaydı, kaynak sabitlemesi ve manuel puan/yorum eşikleri değişmedi.
