# Türkiye Atlası — proje hafızası ve kaldığın yerden devam rehberi

> Güncel çalışma dalı: `asama-1-mobil`. Bu belge, sohbet geçmişine veya belirli bir yapay zekâ modeline ihtiyaç duymadan projeyi devralmak için ilk okunacak dosyadır. Son durum: 14 Aralık 2026. Ayrıntılı ve kronolojik tek kayıt: [STATUS.md](STATUS.md). Her geliştirme oturumu bu iki belgeyi günceller.

## 1. En önemli bağlantılar

- [Bütün ayrıntılı çalışma geçmişi — STATUS.md](STATUS.md): ilk karardan bugüne commit SHA'ları, test/run/job numaraları, hatalar, düzeltmeler, engeller ve sonraki adımlar. Eski kayıtlar silinmez; son eklenen kayıt güncel durumu belirtir.
- [Geliştirme kuralları — AGENTS.md](AGENTS.md): kullanıcı kararları ve zorunlu çalışma disiplini.
- [Yol haritası — ROADMAP.md](ROADMAP.md), [mimari — ARCHITECTURE.md](ARCHITECTURE.md), [güncel kabul matrisi — V14](docs/V14_ACCEPTANCE_MATRIX.md).
- [Geliştirme dalı](https://github.com/cisey/turkiye-atlasi/tree/asama-1-mobil), [commit geçmişi](https://github.com/cisey/turkiye-atlasi/commits/asama-1-mobil/), [Actions testleri](https://github.com/cisey/turkiye-atlasi/actions), [tüm teknik belgeler](docs/).

Ana dalın eski kod/durum belgeleri aktif geliştirme dalının yerine geçmez. Bu rehber ve STATUS.md aktif daldan okunmalıdır. Repo zaten oluşturuldu ve public; yeniden oluşturma, ZIP yükleme veya Aşama 0'a sıfırlama gerekmiyor.

## 2. Proje amacı ve değişmez kararlar

Gezi Atlası, Lezzet Atlası ve Yakıt ve Şarj Atlası'nı mevcut siteleri ve veri üreticilerini bozmadan, mobil öncelikli tek bir statik Türkiye Atlası arayüzünde birleştirmek. Ortak keşif, harita, kategori/il/ilçe filtreleri, yakın yerler, güzergâh üzerindeki duraklar, favoriler, ileride paylaşım ve PWA. Kaynaklar kendi bağımsız depolarında kalır.

| Kaynak | Depo | Canlı site |
|---|---|---|
| Gezi | [gezi-atlasi](https://github.com/cisey/gezi-atlasi) | [Gezi Atlası](https://cisey.github.io/gezi-atlasi/) |
| Lezzet | [lezzet-atlasi](https://github.com/cisey/lezzet-atlasi) | [Lezzet Atlası](https://cisey.github.io/lezzet-atlasi/) |
| Yakıt ve şarj | [yakit-sarj-atlasi](https://github.com/cisey/yakit-sarj-atlasi) | [Yakıt ve Şarj Atlası](https://cisey.github.io/yakit-sarj-atlasi/) |
| Veri üreticisi | [local-radar](https://github.com/cisey/local-radar) | Ayrı işleyiş korunur |

- Sıfır ücret: ücretli API/sunucu, ödeme bilgisi isteyen deneme ve ücret aşımı riski yok. Ücretsiz hizmetlerin izinleri ve kotaları kontrol edilir. Gerekirse özellik kapalı kalır.
- Konum ve mekân kimliği doğruluğu görsel tasarımdan önceliklidir. Puan, yorum, koordinat veya kimlik uydurulmaz. Google puanı/yorum sayısı/Place ID ve diğer alanlar yalnız açıkça izinli ise kullanılabilir. Repo public olması kaynak verisinin yayın izni değildir.
- Kaynaklar salt okunur; izinli alanlar sabit kaynak commit'inden dönüştürülür. Şimdilik üretim yayın kilidi kapalı. Gerçek kayıtlar/özel pilot çıktıları ve gizli ledger public artifact veya canlı site yapılmaz.
- Statik HTML/CSS/JS, Python dönüştürücüler, GitHub Actions; Pages alt yolu ve mobil/erişilebilir tasarım gözetilir. Sunucu veya ücretli bağımlılık eklenmez.

## 3. Başlangıçtan bugüne yapılan işler (ayrıntılar STATUS.md'de)

| Dönem | Yapılanlar ve sınırlar |
|---|---|
| Aşama 0 | Kaynak envanteri, sabit SHA/blob ve lisans profili. Lezzet 81 il, 174.276 kayıt, 7 tekrar, 6 çift-null koordinat; şema testi başarılı, kalite/yayın kapısı değil. Gezi görünürlük kuralları ve istasyon şemaları incelendi. |
| Aşama 1 | Dört sayfalı mobil kabuk, ortak alt menü, tema, önizleme; Chromium/WebKit, 5 genişlik ve iki tema. Fiziksel cihaz kabulü açık. |
| Aşama 2A | Sentetik adaptörler, doğrulama, karantina, kaynak sözleşmesi, il/ilçe eşleme, sınır/geometri kontrolleri, istasyon sicili, alan bazlı yayın politikası, ortak dönüştürme/inceleme raporu. Gemini/Claude/Dot denetim bulguları ve koşullu kararlar kaydedildi. |
| Aşama 2B | Sınırlı Wikidata/müze adayları ve kurum/konum karşılaştırması, açık POI, EPDK ve sınır kaynakları araştırması; gerçek veri izni/kalitesi ve yayın onayı açık. Özel pilot genel veri aktarımı değildir. |
| V3–V6 | Sentetik statik paket, ortak keşif/harita ve kategori filtreleri. Tam gerçek harita veya gerçek mekân gösterimi değil. |
| V7–V10 | Yerel favoriler, yolculuk planı, rota sağlayıcı sözleşmesi, yönlü kurgusal yol ağı ve bağımsız rota denetimi düzeltmeleri. Gerçek sürüş sapması kanıtlanmadı. |
| V11–V12 | Carbon bağımsız denetimi, C-001/002/006/010/011 düzeltmeleri ve tarayıcı regresyonları. Üretim kabulü yok. |
| V13 | Kalıcı kimlik sicili, detach/redirect/tombstone, izole V1→V2 kimlik migrasyonu ve yedekli favori geçişi, cache ve geri dönüş testleri. V2 opt-in; V14'e gerçek geçiş ayrı. |
| V14A/B/C | 10k/200k sentetik veri, 81 il, SHA256, küçük dizin/parçalı paket, V3 ve V4 okuyucular, ağ/önbellek/kimlik sınırları, byte-sayfalama, mobil deneyler. |
| V14 ekleri | 400k kimlik (200k aktif + 200k pasif), lifecycle ve paired release; ülke çapı prefix arama, hücre/koridor, sıralama, segmented directory, katı JSON/Unicode stres, toplam bundle bütçesi, atomik pointer/CAS ve rollback. |
| V14 bütünleşik | İzole HTTP preview'da iki sabit sürüm, arama → doğrulanmış favori → yeni sürüm; koordinat değişimi/redirect için açık onay, kaldırılanlar korunur, karışık root ve sekme çakışması reddedilir. Ledger dışarı verilmez. |
| Son CI düzenlemesi | Dört V14 workflow için main PR ve ilgili main push kapsamı; sadece geliştirme push'ları otomatik iptal edilir. Dört yeni push koşusu, 12 görev başarılı. Gerçek PR ve zorunlu dal koruması açık. |

Bu tablo bir indeks ve özet; bütün işlem ayrıntıları, eski başarısız denemeler, test logları ve commit numaraları [STATUS.md](STATUS.md) dosyasında korunur. Yeni tarihli doğrulama eski "bekliyor" kaydından üstündür. Sohbetin tam dökümü veya depo dışındaki erişilemeyen raporların tamamı olduğu iddia edilmez.

## 4. Teknik dosya rehberi

| Konu | Dosyalar |
|---|---|
| Kaynak incelemesi | [SOURCE_AUDIT](docs/SOURCE_AUDIT.md), [source sözleşmesi](docs/contracts/source-v1.json), [ingestion planı](docs/SOURCE_INGESTION_PLAN.md), [scripts](scripts/) |
| İdari sınır ve konum | [ilçe planı](docs/DISTRICT_REFERENCE_PLAN.md), [geo_tests](geo_tests/), [müze konum incelemesi](docs/MUSEUM_LOCATION_REVIEW.md) |
| Veri izni ve kalite | [publication planı](docs/PUBLICATION_POLICY_PLAN.md), [publication sözleşmesi](docs/contracts/publication-v1.json), [inceleme planı](docs/REVIEW_BATCH_PLAN.md) |
| Kimlik | [station registry](docs/STATION_REGISTRY_PLAN.md), [place_registry.py](scripts/place_registry.py), [place_migration.py](scripts/place_migration.py), [kimlik/yolculuk denetimi](docs/IDENTITY_AND_SAVED_TRIP_REVIEW.md) |
| Arayüz ve rota | [index.html](index.html), [kesfet.html](kesfet.html), [yolculuk.html](yolculuk.html), [favoriler.html](favoriler.html), [js](js/), [css](css/), [rota sağlayıcı incelemesi](docs/ROUTE_PROVIDER_REVIEW.md) |
| Paket | [static preview](docs/STATIC_PREVIEW_PACKAGE.md), [scale_preview.py](scripts/scale_preview.py), [scale_release.py](scripts/scale_release.py), [scale-reader.js](js/scale-reader.js) |
| V14 deneyleri | [scale planı](docs/V14_SCALE_PLAN.md), [V14C notları](docs/V14C_ACCEPTANCE_NOTES.md), [V4 kimlik](experiments/v14-identity/), [lifecycle](experiments/v14-lifecycle/), [discovery](experiments/v14-discovery/), [bundle](experiments/v14-bundle/) |
| Bağımsız denetimler | [Gemini kararları](docs/GEMINI_AUDIT_DECISIONS.md), [takip](docs/INDEPENDENT_AUDIT_FOLLOWUP.md), [Carbon denetim görevi](docs/CARBON_DENETIM_GOREVI.txt), [V14 bağımsız inceleme](docs/V14_INDEPENDENT_REVIEW.md), [kabul matrisi](docs/V14_ACCEPTANCE_MATRIX.md) |
| Testler | [tests](tests/), [geo_tests](geo_tests/), [CI workflow dosyaları](.github/workflows/) |

## 5. Son doğrulanmış kontrol noktası

14 Aralık 2026: 312 Python testi ayrı kümelerde (198 data + 69 geo + 14 lifecycle + 10 V4 + 8 discovery + 13 bundle; tekrarlar sayılmaz). Bu tek koşu veya 312 kullanıcı mesajı değildir. [Bütünleşik koşu 49274669562](https://github.com/cisey/turkiye-atlasi/actions/runs/49274669562) üç görev başarılı; Chromium/WebKit HTTP testi geçti; 200.000 aktif + 200.000 pasif kimlik, 208.742.185 B paket, 5.557 dosya, iki saklanan sürüm 216.221.918 B, rollback 1,293 sn (CI bilgisayarı, fiziksel telefon değil).

Son CI kapsam düzeltmeleri:
- [Bundle 49276197929](https://github.com/cisey/turkiye-atlasi/actions/runs/49276197929): 3/3 başarılı.
- [Identity 49276206451](https://github.com/cisey/turkiye-atlasi/actions/runs/49276206451): 2/2 başarılı.
- [Discovery 49276215765](https://github.com/cisey/turkiye-atlasi/actions/runs/49276215765): 4/4 başarılı.
- [Lifecycle 49276222537](https://github.com/cisey/turkiye-atlasi/actions/runs/49276222537): 3/3 başarılı.

V14 13 bulgulu kabul matrisinde 5 sentetik kapsamda geçti, 8 kısmi; Dot bağımsız raporuna göre sentetik kilometre taşı koşullu kapanabilir, üretim açık. 512 MiB/10.000 dosya aday ve 768 MiB/20.000 dosya saklanan yerel paket sınırı var. Aşırı NFD Unicode 200k primary+discovery yaklaşık 1,34 GB olduğundan dağıtım için reddedilir; kayıt/ad sessizce kısaltılmaz. Yerel/HTTP testleri yayın veya gerçek veri performans garantisi değildir.

Yeni kontrol noktası: [V14 eski favori köprüsü](docs/FAVORITE_BRIDGE.md); **322 doğrulanmış Python testi** (208 data + 69 geo + 14 lifecycle + 10 V4 + 8 discovery + 13 bundle). [CI49278443112](https://github.com/cisey/turkiye-atlasi/actions/runs/49278443112) ve [CI49279028331](https://github.com/cisey/turkiye-atlasi/actions/runs/49279028331) Chromium/WebKit PASS, son koşuda busy-lock ve unrelated-target dahil. 6 aktif kimlik 5 projected + 1 unresolved; eski listeler ve bundle anahtarı korunur. [Bağımsız tekrar denetim paketi](docs/V14_INDEPENDENT_REVIEW.md) güncellendi. Dot raporu geldi: [denetim kararları](docs/V14_DOT_DECISIONS.md). V15 geliştirmesine geçilebilir; ürün tamamlanma tahmini %45. Gerçek favori taşıma/yayın yok.

## 6. Kaldığımız yer ve sıradaki işler

V14 sentetik kilometre taşı kullanıcı onayıyla koşullu kapatıldı; **V15 başladı**, gerçek yayın/ortak ekran kabulü açık. [Dot denetim kararları](docs/V14_DOT_DECISIONS.md).

- D-01 acil: [run 49150954318](https://github.com/cisey/turkiye-atlasi/actions/runs/49150954318), [49151745949](https://github.com/cisey/turkiye-atlasi/actions/runs/49151745949), [49152138103](https://github.com/cisey/turkiye-atlasi/actions/runs/49152138103) sayfalarında private-museum-review artifact'leri hâlâ expired:false; yetkili sahip kaldırmalı. Dördüncü denetim paketinin kapsamı incelenmeli. Silme aracı yok, içerik indirilmedi.
- V15 ilk kod: Yakıt/Şarj Atlası 19+14 HAKKARİ kaynak etiketi için kaynak özel 30/Hakkâri reference eşleme ve iki regresyon. [Data CI49281716866](https://github.com/cisey/turkiye-atlasi/actions/runs/49281716866) ilk iptal, yeniden çalıştırma job151626383875 success; 210 Python, 10k, rota başarılı; ağır koşular/artifact skipped. Toplam 324 ayrı doğrulanmış Python. Ağır 200k/rollback ve sentetik artifact'ler data workflow'da manuel opsiyon, 10k/Python/Node otomatik. [EPDK parser CI49281725531](https://github.com/cisey/turkiye-atlasi/actions/runs/49281725531) başarılı; harici probe manuel ve kabul değil.
- V15 ikinci kod: Lezzet `ek` gerçekte array (7 il örnek, İstanbul1/Gaziantep2); I+ek satır muhasebesi ve kaynak bağı, istasyon `f` özellikleri ayrı izin alanı, geçersiz kayıt karantina. 8461 yakıt/8536 şarj kaynak satırı incelendi. [Data CI49282647201](https://github.com/cisey/turkiye-atlasi/actions/runs/49282647201) job151629165321: 215 Python, 10k ve rota başarı; toplam 329 ayrı doğrulanmış Python. Diğer kümeler yeniden çalıştırılmadı. Gerçek kayıt ve yayın yok.
- V15 üçüncü kod: [kaynak pin/izin ön kontrolü](scripts/source_provenance.py), 11 regresyon; [CI49284178044](https://github.com/cisey/turkiye-atlasi/actions/runs/49284178044) 226 Python, 10k ve rota PASS; toplam 340 ayrı doğrulanmış Python. Tam commit/path/blob/digest ve dosya bazlı izin ön kontrolü; tam köken/koordinat/gerçek yayın izni değil.
- V15 dördüncü kod: [81 il Lezzet envanteri](scripts/lezzet_inventory.py), [CI49284587127](https://github.com/cisey/turkiye-atlasi/actions/runs/49284587127) tanı adımı success, eski kalite adımı beklenen failure. 174276 I + 34 ek =174310 satır, 81 dosya/90010199 B, 14 tekrardan etkilenen/7 fazla, 6 koordinat sorunu, geçersiz id/eksik ve bilinmeyen alan/malformed sıfır. Dosya SHA256/blob manifesti logda; izin veya konum onayı değil. [CI49284579441](https://github.com/cisey/turkiye-atlasi/actions/runs/49284579441) 231 Python, 10k/rota başarılı; toplam 345 ayrı doğrulanmış Python.
- V15 beşinci kod: [pinli inceleme](scripts/pinned_review.py) ortak Git okuyucu + alan bazlı izin ve karantina; [CI49286348497](https://github.com/cisey/turkiye-atlasi/actions/runs/49286348497) 238 Python, 10k/rota PASS; toplam352 ayrı doğrulanmış Python. Sentetik adaptör kilidi, tam izin/konum güveni açık.
- V15 gerçek pilot ön incelemesi: [kalıcı Lezzet pin manifesti](docs/contracts/lezzet-snapshot-v1.json) 81 dosya, Kocaeli3586/Sakarya3146, toplam6732; iki il içinde/arası tekrar0, Sakarya1 kaba koordinat hatası, boş ad/ilçe0. Lezzet 26 blocked/0 approved, yayın yok. Manifest CI ölçümüdür, izin kanıtı değil.
- V15 müze pilot kararı: [kanıt ve aday seçimi](docs/V15_MUSEUM_PILOT_DECISION.md). Dört zor aday konum/giriş belirsizliği nedeniyle bekler. İki yakın aday Q28197519/Q6047922 sonraki inceleme (21,9/22,6 m); sabit ham byte erişimi bu oturumda doğrulanamadı. CC0 yapılandırılmış veri kapsamı, 0 gerçek yayın.
- V15 D-02 ortak Keşfet: `kesfet.html?veri=v3` opt-in parçalı okuyucu, 50 kart/harita ve 250 üst sınır veri sayfası, sayfa içi arama, önceki ekrana dönüş; mevcut favorilere yazmaz. [CI49288221318](https://github.com/cisey/turkiye-atlasi/actions/runs/49288221318) test job geçti, browser fixture hazırlığı 500 geçersiz CLI nedeniyle failed, preview skipped; düzeltildi. 352 Python son doğrulanmış toplam.
- V15 D-02 ortak Yolculuk: `yolculuk.html?veri=v3` tek seçili veri sayfası (≤250 kayıt), ≤10 ara durak, ≤50 yakınlık sonucu; eski favorilere yazmaz, kuş uçuşu ve sınırlı kapsam. 500 sentetik fixture düzeltildi; [CI49289078141](https://github.com/cisey/turkiye-atlasi/actions/runs/49289078141) test job geçti, browser 'shown is not defined' hatası; düzeltildi.
- V15 V3 favori: ayrı release-bağlı anahtar, Web Locks, Keşfet kayıt/resolve ve Yolculuk sayfa içi filtre; eski V1/V2/bridge listeleri değişmez, otomatik migrasyon yok. JS syntax PASS; [CI49291534131](https://github.com/cisey/turkiye-atlasi/actions/runs/49291534131) Chromium/WebKit shared V3 smoke ve 20 responsive PASS; tam job yeni push ile cancelled, preview yok. Data CI49291534064 238 Python/10k/rota success.
- V15 çok illi manuel sayfa ekleme: max4 sayfa/1000 kayıt, mevcut duraklar korunur, 50 sonuç, duplicate ve release kontrolü. [CI49291955023](https://github.com/cisey/turkiye-atlasi/actions/runs/49291955023) test/browser/preview success, Chromium/WebKit ortak ekran smoke dahil.
- V15 otomatik koridor altyapısı: scripts/corridor_index.py + js/corridor.js, V3 release bağlı bbox metadata 256KiB, bağımsız SHA pin, kategori/radius ve sayfa bütçesi. CI49293456268 242 Python/10k/rota PASS, toplam356; [CI49293545508](https://github.com/cisey/turkiye-atlasi/actions/runs/49293545508) CORRIDOR INDEX PASS, test/browser/preview success. 200k sidecar ölçülmedi.
- V15 otomatik koridor UI: build-time release/SHA pin, 256KiB/15sn, max4 toplam sayfa/1000 kayıt, batch doğrulama, plan/filtre değişiminde ret, atlanan adaylar açık. [CI49295154842](https://github.com/cisey/turkiye-atlasi/actions/runs/49295154842) Chromium/WebKit shared corridor smoke PASS; tüm job yeni push ile cancelled, preview yok. Sentetik düz çizgi, gerçek sürüş değil.
- V15 ölçek ölçümü: tests/corridor-scale.cjs mevcut 200k dengeli/dengesiz ve 10k spatial fixture üzerinde raw/gzip metadata, gerçek geometrik eşleşmeler, aday/atlanan/indirilen sayfa ve kayıtlar, süre/bayt. [CI49295644907](https://github.com/cisey/turkiye-atlasi/actions/runs/49295644907) test/browser/preview success. 200k balanced/skewed metadata 85.4/89.6KB, gzip ~5KB; 10k spatial üç rotada 12/12/428 gerçek yakın kaydın 0'ı getirildi. Kapasite PASS, koridor kalite FAIL/üretim engeli. README güncel.
- [V16 pilot giriş ve kapasite raporu](docs/V16_PILOT_ENTRY.md): Q28197519/Q6047922 kurum kimliği/ilçe uyumu, Kocaeli 2020 isim/kurum ayrımı ve Sakarya OSM way824625647 v4. Sabit revizyon ham byte erişimi artık CI49300459677 success ile doğrulandı (rapor bölüm3, iki SHA256, Türkçe label mevcut, P31 müze ve tek Dünya noktası); giriş doğrulanmadı, 0/2 yayın. 
- V15 koridor kalite düzeltmesi: gerçek segment-kutu minimum uzaklığı, küçük kutu/uzaklık sıralaması, 4 sayfalık devam API. Yerel izole 10k hesaplama ilk4 2/12,3/12,1/428; tüm adaylar tarandığında 12/12,12/12,428/428. Diagonal aday97→57. [CI49298781445](https://github.com/cisey/turkiye-atlasi/actions/runs/49298781445) test/CORRIDOR INDEX PASS, browser in_progress. Devam UI henüz bağlı değil, üretim kabulü açık.
- V15 devam UI: 4 sayfa/1000 kayıt/işlem, 50 kart sayfalama, taranan/kalan ve toplam eşleşme, ayrı geçici grup (önceki birikmez), seçilen dış ara duraklar max10, pin/release/query değişiminde iptal, hata önceki grubu korur. CI49298781445 Chromium/WebKit smoke ve balanced200k ölçümü PASS (diagonal324→0, cross tam200k aday taraması); job yeni push ile cancelled. [CI49299556455](https://github.com/cisey/turkiye-atlasi/actions/runs/49299556455) test/browser/preview success; data49299556332 success (242 Python). Chromium/WebKit ve 10k spatial tüm aday taraması 12/12/428 PASS. Gerçek performans/rota açık.
- V16 sabit tekrar kanıtı [CI49303880906](https://github.com/cisey/turkiye-atlasi/actions/runs/49303880906) success: SHA256/etiket/P131 2/2. Kocaeli OSM way737391255 v4 kimlik eşleşmedi; Sakarya way824625647 v4 ad/QID/bina uyumu, pin alan dışında ~18.4m, işaretli giriş0. Tanı, 0/2 konum/yayın; [rapor bölüm4–5](docs/V16_PILOT_ENTRY.md).
- V16 merkez/erişim ayrımı: scripts/location_access.py + ayrı access_lat/lon/mode/role izin alanları, en çok16 aday, walking/driving giriş/çıkış/otopark, hiçbir otomatik giriş veya onay. [CI49304828843](https://github.com/cisey/turkiye-atlasi/actions/runs/49304828843) 249 Python/10k/rota PASS, toplam363. [CI49304963719](https://github.com/cisey/turkiye-atlasi/actions/runs/49304963719) iki gerçek pinli müze review success, lat/lon pending/unverified_revision, iki mod giriş bilinmiyor, 0/2 yayın/navigasyon. [Rapor bölüm6](docs/V16_PILOT_ENTRY.md).
- V16 dosya izinleri: docs/contracts/publication-v16-pilot.json yalnız iki pinli Wikidata dosyası, 5 ham CC0 alanı/dosya (10); eski policy byte değişimi legacy_baseline_changed 6 hata verdi, publication-v1.json birebir restore (blob dedddbec1747b9a07106382f512cabd9509481a4), eski release/ledger sabit. [CI49306123797](https://github.com/cisey/turkiye-atlasi/actions/runs/49306123797) pending (job henüz başlamadı). [CI49306133479](https://github.com/cisey/turkiye-atlasi/actions/runs/49306133479) gerçek iki hash/file pin, QID/etiket ve map lat/lon izin beyanı PASS; konum/erişim/yayın false. [Rapor bölüm7](docs/V16_PILOT_ENTRY.md).
- V16 gerçek aday dönüşümü: scripts/v16_pilot_bundle.py, [CI49306899312](https://github.com/cisey/turkiye-atlasi/actions/runs/49306899312) success 2 gerçek in-memory aday, her biri10/10 lineage, 4 doğrudan izin beyanı PASS/6 türetilmiş alan unknown_source. SHA256 85bc99a6b615d0aae3056db24e1a8ba5b1c0cd0052bff662aada568ffb1dd885, 0 yayın/navigasyon, ham veri/artifact yok. [Rapor bölüm8](docs/V16_PILOT_ENTRY.md). Data CI durumları 49306123797: pending/no job | 49306955934: 151714471186 completed success 2026-12-14T14:18:18.0913270Z Ran 253 tests in 5.339s; 2026-12-14T14:18:18.9210630Z ROUTE CONTRACT PASS: context, same endpoints, ordered insertion, leg geometry, null responses, loop ambiguity, signed difference.
- V16 normalizasyon: scripts/v16_normalization.py, iki rezerv pilot:place ID (üretim/favori registry değil), P31 gezi/müze, sabit TGA referansından exact district_id. [CI49307706115](https://github.com/cisey/turkiye-atlasi/actions/runs/49307706115) success, 2/2 gerçek aday 11/11 lineage, 4 doğrudan izin PASS/7 türetilmiş pending; SHA256 ac8a088df412fff290a0c644fa29abb54b1e94f9334c12433399b3d7356b3c6a. [CI49307809838](https://github.com/cisey/turkiye-atlasi/actions/runs/49307809838) 151716900925 completed success 2026-12-14T14:21:39.7752320Z Ran 255 tests in 5.004s; 2026-12-14T14:21:40.3919767Z ROUTE CONTRACT PASS: context, same endpoints, ordered insertion, leg geometry, null responses, loop ambiguity, signed difference. Önceki CI49306955934 253 Python/rota PASS, eski favori regresyonu kapandı; toplam367 önceki doğrulanmış. [Rapor bölüm9](docs/V16_PILOT_ENTRY.md).
- V17: [Dot kararları](docs/V17_DOT_DECISIONS.md), toplu commit 78f9f665bf328580e3e3efd3c8e1dbf636747674. [İlk batch](https://github.com/cisey/turkiye-atlasi/actions/runs/49319177288) başarılı: 24 gerçek aday, 21 inceleme adayı/3 kategori karantinası, 20 koordinat adayı (hiçbiri doğrulanmış pin değil), 0 yayın. [Metadata manifesti](docs/contracts/v17-museum-batch-2026-12-14.json) QID/revision/hash ve muhasebe, ham veri yok; mevcut API snapshot yeniden alınırsa hash değişebilir, kalıcı raw snapshot değil. Veri CI49319177087 257 Python/rota PASS. Diğer CI: 49319176811: test success, browser in_progress; 49319177015: browser in_progress; 49319177005: geo success; 49319177087: python success. Sıradaki: 24 adayın insan kurum/konum incelemesi, alt tür eşleme, iki gerçek alias ve tek gerçek kart/favori yolu; Carbon ikinci görüş. D-01/D-06 açık, üretim kilidi kapalı.

## 7. Kota dolarsa / yeni sohbet veya model açılırsa

GitHub'da depo ana sayfasındaki README → **Proje hafızası ve devir rehberi** bağlantısını aç. Kodlama aracı GitHub erişimine sahipse yeni sohbete aşağıdaki metni ver. Erişim yoksa GitHub'ı bağla veya ilgili dalın dosyalarını paylaş; yeni repo açma. Kendin incelemek için dal seçicisinden asama-1-mobil'i, sonra Actions'ı aç; yeşil/kırmızı sonuçları STATUS ile karşılaştır. GitHub Actions'ta manuel çalıştırma veya ayar değişikliği yalnız gerçekten gerekiyorsa yapılır; gerekmedikçe main'e merge/publish yapılmaz.

```
Türkiye Atlası projesini kaldığı yerden devam ettir.
Depo: https://github.com/cisey/turkiye-atlasi
Aktif dal: asama-1-mobil
İlk olarak DEVIR.md, STATUS.md (tam tarihçe ve son kayıt), AGENTS.md,
README.md, ROADMAP.md, ARCHITECTURE.md ve V14 kabul matrisini oku.
Güncel commit ve CI durumunu GitHub'dan doğrula. Eski adımları tekrarlama.
DEVIR/STATUS'taki sıradaki işi yap; ilgili işleri toplu, test edilebilir
adımlarla ilerlet. Ücretli servis kullanma, kaynak atlasları değiştirme,
gerçek yayın kilidini açma. Veri/kimlik/konum doğruluğunu koru.
Her anlamlı çalışma sonunda STATUS.md'ye ayrıntıları ekle, DEVIR.md'nin
güncel kontrol noktası ve sıradaki işlerini güncelle. Bunu hatırlatmamı
bekleme. Commit ve test kanıtlarını, hataları, bekleyenleri açıkça yaz.
Test edilmemiş işi tamamlandı sayma. Türkçe ve sade anlat.
```

## 8. Sürekli kayıt tutma protokolü (zorunlu)

Bu dosya ve STATUS.md kullanıcıya ait kalıcı proje hafızasıdır. Her anlamlı çalışma grubunda, kullanıcı yeniden istemeden:
- STATUS.md sonuna tarih/saat (biliniyorsa), hedef, karar ve gerekçesi, değişen dosyalar ve commit/PR, test komutu ve doğrulanmış sonuç/CI bağlantısı, hata ve düzeltme, ölçümler, açık engel ve sıradaki iş eklenir. Başarısız/iptal/çalışıyor testler ayrı gösterilir. Eski geçmiş silinmez, yanlış kayıt yeni düzeltme ile açıklanır.
- DEVIR.md bölüm 5–6 güncel durum ve sıradaki işi yansıtır; önemli yeni mimari karar ve dosya yolu bölümler 2–4'e eklenir. Kabul matrisi ve README gerekiyorsa eş zamanlı güncellenir.
- Kod değişikliği yapılamadıysa veya kota/yetki nedeniyle kesildiyse son doğrulanmış checkpoint ve yapılmayan işler kaydedilir. İş başka sohbete taşınabilmeli; kullanıcıdan geçmişi yeniden anlatması beklenmez.
- Public depoya token, özel bilgi, ham üçüncü taraf veri, private ledger veya izinsiz rapor konulmaz. Teknik kayıt ve izinli bağlantılar yeterlidir.
- Kayıt dosyaları mümkünse aynı PR/çalışma grubunda, son testler geldikten sonra tamamlanır. Geri okuma ile doğrula. Bu bir arka plan otomasyonu değildir; her gelecekteki çalışma oturumunun bitiş kuralıdır.
