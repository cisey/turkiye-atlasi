# Kaynak denetimi — Aşama 0 (ilk alt adım)
13 Aralık 2026. Kaynaklara yalnız okuma yapıldı. Beş JSON dosyası bütünüyle JSON.parse ile ayrıştırıldı. Aşağıdaki SHA değerleri dosya blob kimliğidir, commit SHA değildir. Boyut JS karakter birimidir, byte değildir.
| Kaynak/dosya | Blob SHA | Kayıt | Karakter |
|---|---|---:|---:|
| gezi-atlasi/data/yerler.json | 9cdb6cdf597c2f3fffef524e576d010a675c7555 | 8799 | 4164201 |
| gezi-atlasi/data/yerler_diger.json | 1f9ea9ed1a173b0d2d7288494266ba7f5a46b8ba | 6981 | 2492879 |
| lezzet-atlasi/data/iller/Ankara.json | a5d0b6bf4af7102e221b335eb890519e25ebd9ba | 5217 | 2693254 |
| yakit-sarj-atlasi/istasyonlar_yakit.json | 080d95441fc3d08ee7c63574b766b51d4dfd9404 | 8461 | 1129022 |
| yakit-sarj-atlasi/istasyonlar_sarj.json | b8160abd5d637b64cc82e817c693a5a8da7d71f5 | 8536 | 1642553 |

## Şema ve test
Gezi: dizi, id/name/city/district/lat/lon/tur/grup/kaynak; gizli, gizli_sebep, onem, ziyaret_dk, muzekart, wikipedia_tr, wikidata_id, image_url, kultur_portali_url; Google puan/oy/skor/place_id/cid isteğe bağlı. İki dosya ayrı ayrı eksiksiz ve benzersiz id içeriyor; çapraz çakışma henüz ölçülmedi. Gizli kayıtlar varsayılan yayın kapsamına alınmamalı.
Lezzet: Ankara şema v2, kök schema_version/il/slug/guncelleme/merkez/bbox/O/I/ek/rehberler. I mekan dizisi; id/n/p/y/u/s/t/a/f/m/c/l/e/b/w/A/S. id benzersiz, n isim, e/b koordinat, c ilçe; diğer alanların anlamı üretici kodundan doğrulanacak. Ankara dışında 80 il henüz ölçülmedi. Google kaynaklı veri yeniden kullanım izni bekliyor.
Yakıt ve şarj: dizi, tur/m/n/il/ic/e/b/f; şarj ek url/kw/tip. Her iki dosyada id alanı yok; kararlı kaynak kimliği için operatör kayıt kimliği veya kalıcı eşleme araştırılmalı. İsim/koordinat hash tek başına kalıcı kimlik sayılmamalı.
Beş dosyada sonlu koordinat ve kaba Türkiye kutusu (35–43 enlem, 25–46 boylam) kontrolünde 0 hata; bu gerçek mekan veya ilçe doğrulaması değildir. Gezi ve Ankara dosyalarında dosya içi id tekrarı 0. İstasyon tekrarları henüz ölçülmedi.

## Mimari
Ön incelemede Gezi app.js/style.css, yerel Leaflet, sw.js; Lezzet site_derle.py ve il bazlı JSON, Actions üretimi, boş SW fetch; Yakıt index.html içinde rota/konum, CDN Leaflet, ayrı lazy-load JSON ve scope kontrollü SW görüldü. Lezzet ve Yakıt tema anahtarı tema. Yeni uygulama ayrı cache ve depolama öneki kullanacak. Kaynaklara yazılmayacak.

## Lisans ve servis kapısı
Google Places politikası: https://developers.google.com/maps/documentation/places/web-service/policies — Google içeriğinin toplu saklanması/yeniden dağıtılması kısıtlı; place_id saklama istisnası var, ancak diğer kullanım koşulları devam eder. Puan, yorum sayısı, türetilmiş skor, Google kaynaklı ad/adres/koordinat ve bağlantı kökeni doğrulanmadan aktarılmayacak. Leaflet üzerinde Google Places sonuçlarını gösterme kısıtları ayrıca dikkate alınacak. Lezzet verisi için bağımsız izinli kaynak veya uygun lisanslı çözüm gerekir. Repo lisansı üçüncü taraf verisine izin vermez.
Nominatim: https://operations.osmfoundation.org/policies/nominatim/ — toplam uygulama trafiği en fazla 1 istek/sn, autocomplete yasak, atıf ve tanımlama gerekli; üretimde varsayılan servis olarak seçilmedi. OSRM demo, tile, ODbL ve kaynak lisansları henüz tam denetlenmedi.
## Bekleyen
Kaynak commit SHA, byte boyutu, 81 il sayımı, lisans/köken matrisi, istasyon kararlı kimlik ve tekrar denetimi, OSRM/tile koşulları. Aşama 0 açık; üretim aktarımı ve yayın yok.