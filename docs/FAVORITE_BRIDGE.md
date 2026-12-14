# V14 — Eski favorilerin güvenli geçişi

14 Aralık 2026. Yalnız sabit, sentetik V13 fixture için çevrimdışı sözleşme; gerçek tarayıcı migrasyonu, üretim veya tam lifecycle kabulü değildir.

## Kimlik kanıtı
- `scripts/place_migration.py` V1 release ve fixture SHA ile sabit eski satırları, sabit V13 ledger blob üzerinden kaynak alias'larıyla eşler. `scripts/identity_preview.py` aynı eşlemeden V2 release üretir.
- `scripts/favorite_bridge.py` bu iki kaynağı yeniden oluşturur. V14 ölçek jeneratörünün sıralı kimliklerini kullanmaz. V1/V2 eski snapshot'ı (id, type, province_code, name, district_name, release) birebir karşılaştırır.
- V3 hedefi bilinen eski kayıt ve registry kimliğinden üretilir. İki açık fixture-ilçe çevirisi kullanılır; demo kodları gerçek resmî ilçe kodu değildir. İlçesi belirsiz eski kayıt hedefe alınmaz ve eski listede kalır. Koordinat/ad benzerliği kimlik kanıtı değildir. Aynı koordinatlı iki şarj kaydı ayrıdır.
- Hedef index ve bütün payload baytları bağımsız yeniden üretim ile aynı olmalıdır. Kendi hash'lerini yeniden hesaplamış farklı veri veya aynı ID'li ölçek deneyi reddedilir.
- V1/V2 eski kayıt formatında koordinat yoktur; eski koordinat, sabit kaynak paketinden alınan doğrulanmış örnek değerdir, kullanıcının yerel kaydından geldiği iddia edilmez.
- En çok 500 kayıt, yinelenen/eski biçime aykırı batch reddi; bilinmeyen/eskimiş snapshot için retain; yalnız doğrulanmış hedef için review_required. Girdi listesi değiştirilmez. Geçiş motoru localStorage, dosya veya yayına yazmaz.

## Sıradaki kabul kapısı
1. Bu sözleşmenin regresyon testlerinin başarılı olduğunu doğrula.
2. İlçesi belirsiz kimliğin tam lifecycle kapsamını kaybetmeden desteklenmesi için V3 unknown-district sözleşmesi veya ayrı çözümlenmemiş kayıt gösterimi tasarla. Beş kayıtlık bu projection'ı tam ledger/lifecycle release olarak kullanma; yokluğu emeklilik/tombstone değildir.
3. Aynı kimlik evrenini koruyan bağımsız pinli, izole HTTP hedefi ve mapping; eski V1/V2 anahtarlarını okumak yalnız açık kullanıcı eylemiyle. Gerçek storage commit öncesi source+target CAS, Web Locks, tekrar doğrulama, duplicate target, kota, bozuk/eskimiş kaynak, sekme yarışı ve iptal testleri. Eski listeyi silme veya otomatik aktarım yok. Birden çok eski formatta aynı hedef varsa çakışma yönetimi.
4. V14 genel ölçek bundle ile doğrudan eşleme yok; yeni veri evreni veya değişen hedef release için yeni doğrulanmış eşleme gerekir. Gerçek kaynakların kullanımı V15/V16 izin kapılarından sonra.

Kod: [favorite_bridge.py](../scripts/favorite_bridge.py), [test_favorite_bridge.py](../tests/test_favorite_bridge.py).
Yerel komut (repo kökünden): `python3 -m unittest discover -s tests -p 'test_favorite_bridge.py' -v`.

## İzole tarayıcı kopyalama deneyi — ikinci adım
- CI49277754396/job151612321089: 208 Python ve ölçek, disk rollback, rota ve önizleme adımları success. Ayrı kümeler toplam 322; tekrarlar sayılmaz.
- `experiments/v14-favorite-bridge/fixture.py`: sabit registry'deki 6 aktif ID'nin 5 projected + 1 unresolved olarak eksiksiz ve ayrık kapsandığını kontrol eder. Çözümlenmemiş aktif kimlik açık coverage kaydında kalır, emeklilik/tombstone değildir; bu bir tam lifecycle sidecar değildir. Ledger ve alias'lar HTTP'ye çıkmaz.
- Build-time mapping SHA256 + hedef V3 release pinleri, 32KiB mapping ve 15sn timeout; doğrulanmış V3 resolver. Yalnız kullanıcı V1/V2 inceleme düğmesine basınca eski listeler okunur. Onaydan önce mapping ve hedef tekrar doğrulanır. V1 → V2 → ayrı hedef Web Locks sırası ve üç ham snapshot CAS; eski listeler ve bundle anahtarı yazılmaz/silinmez. Aynı doğrulanmış hedef tekrar eklenmez; çelişen hedef reddedilir. İptal, kota, bozuk/duplicate kaynak, başka sekme, aynı sekme CAS, değişen mapping testleri eklendi.
- Deney hedef anahtarı `turkiye-atlasi:synthetic-bridge-favorites:v1`; üretim veya ortak bundle favorileri değildir. Aynı origin ve işbirlikçi Web Locks güven varsayımı; üretim pin otoritesi ve tam lifecycle/gerçek kullanıcı kabuğu açık.
- [Yeni tarayıcı CI 49278443112](https://github.com/cisey/turkiye-atlasi/actions/runs/49278443112) sorguda in_progress; Chromium/WebKit test sonucu henüz kabul edilmedi. Kod [review.js](../experiments/v14-favorite-bridge/review.js), [review-browser.cjs](../experiments/v14-favorite-bridge/review-browser.cjs).

## Üçüncü adım — ek güvenlik kabulü
- İlk CI49278443112/job151614681605: Chromium ve WebKit FAVORITE BRIDGE HTTP PASS.
- review.js 399f19f6db02cf7f93bc7c7ff9cd5ee63619b192: mapping/entry exact alanları, bütün pinli hedeflerin çözülmesi ve mevcut target snapshot'ların seçilen kaynak listeden bağımsız doğrulanması. Meşgul Web Locks ifAvailable ile güvenli ret.
- fixture.py 900e0dda6f12953c987df0b58b4fdef123ec26b7: Python -O ile devre dışı kalmayan coverage require. review-browser.cjs 08e52e6b99ad43530e284a0205390f6831fed3b6: unrelated stale target ve held-lock regresyonları.
- CI49279028331/job151616681033 tüm adımlar success; Chromium/WebKit loglarında FAVORITE BRIDGE HTTP PASS, busy-lock ve unrelated-target dahil. Gerçek ortak kabuk, tam lifecycle ve üretim pin otoritesi açık. Kullanıcı Dot bağımsız denetimi önerdi; henüz rapor alınmadı.
