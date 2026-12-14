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
