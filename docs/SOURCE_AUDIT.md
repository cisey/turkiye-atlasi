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

## İkinci alt adım — kaynak sürümleri ve lisans matrisi
13 Aralık 2026 tarihinde main uçları GitHub commit API ile doğrulandı:
- gezi-atlasi: d90b364b24e48ebd95fa5eae4718d1604f92a2c4
- lezzet-atlasi: a629c9246a48df354c86900022d386e0ae09292c
- yakit-sarj-atlasi: c55d6785cf69e244ede102bfd54510e965788d51
- local-radar: 9e1060acb63f55b2192964ff9ca3899102e90881
Bunlar bugünkü dal uçlarıdır; önceki blob ölçümlerinin bu commitlerle aynı olduğu henüz sabit ref üzerinden doğrulanmadı.

| Kaynak/alan | Köken | Yayın kararı |
|---|---|---|
| Gezi ad/koordinat/kategori | Karma ana kaynak, OSM, diğer kaynaklar | Kayıt bazlı köken doğrulanana kadar beklet |
| Gezi Google puan/oy/skor | Google | Statik yeniden yayın yok; uygun lisanslı yöntem araştır |
| Gezi Google place_id | Google | Saklama istisnası var; kullanım ve eşleşme doğrulaması gerekli |
| Gezi görsel/Müzekart/Kültür Portalı | Çeşitli | Görsel ve alan bazlı izin bekliyor |
| Lezzet mekan verisi | Local Radar README açıkça Google Maps scraping belirtiyor | Toplu aktarım kapalı; bağımsız izinli veri veya uygun API çözümü |
| İlçe sınırları | geoBoundaries, README CC BY 4.0 belirtiyor | Sürüm ve atıf doğrulamasıyla aday |
| Yakıt/şarj ad, koordinat, özellik | Operatör/veri kökeni tam belgelenmemiş | İzin ve köken doğrulanana kadar beklet |
| OSM verisi | ODbL | Atıf ve türetilmiş veri yükümlülükleriyle aday |

LICENSE dosyası Gezi ve Lezzet kökünde 404; başka lisans dosyası bulunmadığı anlamına gelmez. Yakıt ve Local Radar kök LICENSE MIT; yazılım lisansı üçüncü taraf verisine otomatik izin sağlamaz.
Resmi kaynaklar kontrol edildi: https://cloud.google.com/maps-platform/terms ; https://www.openstreetmap.org/copyright ; https://operations.osmfoundation.org/policies/tiles/ ; https://github.com/Project-OSRM/osrm-backend/wiki/Api-usage-policy .
OSM tile: görünür atıf, referer, HTTP cache kuralları; toplu indirme ve çevrimdışı tile paketi yok. PWA yalnız kabuk ve izinli mekan verisini saklayacak. OSRM wiki mevcut demo için FOSSGIS koşullarına yönlendiriyor; eski kurallar güncel kota garantisi değil. Üretim rota sağlayıcısı seçilmedi.
Sonraki alt adım: sabit commit üzerinden JSON ölçümü, il sayımı ve istasyon kimlik/tekrar denetimi. Aşama 0 henüz açık.

## Üçüncü alt adım — sabit sürüm ve tekrar testi
Önceki bölümdeki sabit commit ref'leri üzerinden beş dosya yeniden okundu. Beş blob SHA da önceki ölçümle birebir eşleşti. UTF-8 byte ölçümü ve JSON ayrıştırma başarılı.
| Dosya | Kayıt | UTF-8 byte | Tam tekrar |
|---|---:|---:|---:|
| yerler.json | 8799 | 4210725 | 0 |
| yerler_diger.json | 6981 | 2536663 | 0 |
| Ankara.json | 5217 | 2725385 | 0 |
| istasyonlar_yakit.json | 8461 | 1166930 | 1 |
| istasyonlar_sarj.json | 8536 | 1673169 | 0 |
Gezi iki dosya arasında ortak id: 0. İstasyonlarda marka/ad/il/ilçe/enlem/boylam bileşik anahtarıyla tekrar: yakıt 1, şarj 0. Bu test yakın koordinatlı farklı yazımları yakalamaz. Kaynak dosya değiştirilmedi.
Kimlik tasarımı: önce operatörün kalıcı kayıt kimliğini araştır; yoksa Türkiye Atlası içinde kalıcı eşleme tablosu ve değişmez üretilmiş kimlik kullan. Bileşik anahtar yalnız ilk eşleme adayı; isim veya koordinat değişince otomatik yeni kimlik üretme. Belirsiz eşleşmeleri incelemeye ayır; aynı koordinatta farklı operatörleri birleştirme. Tam tekrarları yalnız türetilmiş izinli çıktıda tekilleştir ve raporla.
81 il dosyasının tamamı henüz sayılmadı; mevcut araçta doğrudan dizin listeleme eylemi bulunamadı. README 81 il bildiriyor, bağımsız doğrulama değil. Sonraki iş: kaynak dizinini güvenilir biçimde sayan ve yalnız özet üreten denetim betiği, kaynak kökeni ve izin kapıları. Aşama 0 açık.

## Gerçek Actions denetimi
Run https://github.com/cisey/turkiye-atlasi/actions/runs/49116025867 ; sabit Lezzet SHA a629c9246a48df354c86900022d386e0ae09292c checkout başarılı. 81 dosya, 81 farklı il etiketi, 174276 kayıt, 90010199 byte, errors=[], duplicate_ids=7 (fazladan kimlik tekrarları), bad_coordinates=6 (kaba kutu/sonluluk). Exit 1 beklenen kalite kapısı; kaynaklar değiştirilmedi. Tekrar ve koordinat kümelerinin örtüşmesi bilinmiyor. Resmi il listesi eşleşmesi ve kayıt bazlı tanı henüz yok. Sonraki iş: yalnız il/dosya ve satır indeksiyle sorunları raporlayan tanı modu; kaynak düzeltmesi yapılmayacak. Lisans kapısı açık.


## İkinci gerçek denetim — 13 Aralık 2026
Run https://github.com/cisey/turkiye-atlasi/actions/runs/49116866400. 174276 kayıt, 81 il, 7 kimlik tekrarı, 6 koordinat sorunu, errors boş. Tanı modu başarılı; kalite kapısı exit 1. Sabit kaynak SHA a629c9246a48df354c86900022d386e0ae09292c. Aşağıdaki indeksler I dizisinde sıfır tabanlıdır.
Gaziantep/Kilis tekrar çiftleri: 1969/25, 2454/26, 3200/27, 2455/30, 2456/34, 1848/35, 2457/36. Koordinat: Antalya 7367, Bitlis 250, Gaziantep 4397, Sakarya 1927, Sanliurfa 3074, Van 899. Tüm tekrarlar iller arası; hangi kaydın doğru olduğu doğrulanmadı. Sınır yakınlığı yalnız hipotez. Kaynak dosyalar değişmedi. Gerçek aktarımda iki tarafı da incelemeye ayır; doğru ilçe/kimlik ve kullanım izni doğrulanmadan yayımlama. Sonraki iş: il etiketlerini resmi listeyle karşılaştırma ve kaynak denetimi kabul koşullarını kapatma; izin belirsizlikleri yayın engeli olarak korunur.


## Aşama 0 kapanış değerlendirmesi
Kaynak sürümleri, dosya boyutları, şemalar, kayıt sayıları, mimari ve tekrar/koordinat bulguları belgelendi. Lezzet için 81 farklı il etiketi gerçek koşuda doğrulandı. İl isimlerinin kanonik 81 il listesiyle karşılaştırılması 91e4c3db668c391e2432bd3a63758ed0f66c2464 commitinde eklendi; yeni sürümün gerçek veri testi bekliyor. Liste kod içinde tanımlı, resmi kaynakla bağımsız doğrulaması yapılmadı. Kaynak izinleri, operatör kimlikleri, tam coğrafi doğruluk, üretim rota sağlayıcısı açık. Bu bilinmeyenler veri yayınına engeldir, sentetik/boş arayüz iskeletine değil. Aşama 0 envanteri tamamlandı; gerçek veri aktarım onayı verilmedi. Aşama 1 yalnız boş veya açıkça sentetik veriyle, ayrı önizleme olarak başlayabilir. Gerçek veri yayınlama kapısı kapalı kalır.


## Gezi görünürlük sözleşmesi — 13 Aralık 2026
Dot uyarısı sabit d90b364b24e48ebd95fa5eae4718d1604f92a2c4 ref'inde doğrulandı. yerler.json: 8799 kaydın tamamında gizli="" ve onem="". yerler_diger.json: gizli="evet"/onem="" 1227; gizli=""/onem="dusuk" 5502; gizli="evet"/onem="dusuk" 252. app.js 279–290 isDefaultHidden fonksiyonu gizli ve düşük öncelik filtrelerini ayrı uygular; onem undefined ise eski höyük/tepe kuralı da var. Yeni sentetik adaptör, gözlemlenen varsayılan kapsamla uyumlu olarak iki alanın da boş metin olmasını şart koşar; eksik/bilinmeyen/boolean değerleri incelemeye ayırır (kaynak eski fallback'inden daha sıkı, bilinçli). Bu yalnız görünürlük adaylığı, izin/konum doğruluğu veya yayın onayı değildir. Gezi kaynak dosyaları değiştirilmedi. Gerçek veri aktarımından önce tüm kaynaklar için alan tipi/değer dağılımı ve kaynak uygulama filtreleri sabit SHA üzerinden kontrol edilmeli; yeni bilinmeyen değerlerde aktarım durmalı.


## Lezzet ve istasyon alan profili — 13 Aralık 2026
Sabit Lezzet SHA a629c9246a48df354c86900022d386e0ae09292c: Ankara 5217, Sakarya 3146, Kocaeli 3586; toplam 11949, üç belge schema_version=2. Tüm id değerleri 0x...:0x... biçiminde metin, n/c dolu metin, p metin, y/s sayı, l metin. e/b sayısal, Sakarya'da bir kaydın ikisi null. t boş metin sayıları 205/244/137; kategori zorunlu varsayılmamalı. Diğer 78 ilin alan profili bu turda ölçülmedi. il.htm filtreleri bu okumada ayrıntılı doğrulanamadı; Google alanları aktarılmayacak.
Sabit istasyon SHA c55d6785cf69e244ede102bfd54510e965788d51: 8461 yakıt kaydında tur="yakit", 8536 şarj kaydında tur="sarj"; her ikisinde id yok, n/m/il/ic dolu metin, e/b sayı, f dizi. Şarj kw 5392 sayı/3144 eksik, tip 6864 metin/1672 eksik, url 8230 metin/306 eksik. index.html 219–231 ve 250–251 tür ayrımını doğruluyor; 223'te görüntüleme için x.kw||0 kullanılıyor, ortak veri bilinmeyen gücü sıfır saymamalı. Pilot adaptör kaynak türünü doğrulayarak yakit -> akaryakit eşler, çapraz türü ve bilinmeyen türü reddeder. İsteğe bağlı şarj alanları henüz ortak kayda eklenmedi. Gerçek istasyon kimliği ve sınır/izin kapıları açık; hiçbir kaynak kayıt kopyalanmadı veya değiştirilmedi.


## 81 il alan profili ve kaynak sözleşmesi — 13 Aralık 2026
Actions 49132265633, job 151137892778: 81 dosya/il, 174276 kayıt, 90010199 byte, errors=[], malformed_rows=0, 7 tekrar, 6 koordinat sorunu (hepsi çift null), eksik/fazla il yok. Exit 1 bilinen kalite kapısı. Her Lezzet satırı aynı 17 anahtar: A,S,a,b,c,e,f,id,l,m,n,p,s,t,u,w,y. y/u/w int, s float, e/b float veya null, diğerleri string. Boş a=22169, f=174275, t=12129. Gezi sabit kaynak tekrar ölçümü: ana district boş 2381, diğer 48; ana sayısal metin ID 5452/8799, diğer 5789/6981. Sayısal olmayan ID'ler arasında OSM ve kültür prefiksleri var; tüm Gezi ID'lerini sayısal varsaymayın. Ana kaynak etiketi dağılımı ana=5452, osm=980, kultur_portali=2324, ek_yer=32, muzekart=11; diğer ana=5789, osm=1191, muzekart=1. Gezi dönem alanları ana dosyada 2324 kayıtta eksik. Gezi kultur_portali_url dizi (metin elemanları). docs/contracts/source-v1.json sabit kaynak şekil sözleşmesi, scripts/source_contract.py yalnız özet üretir; dosya/satır sayısı, zorunlu/isteğe bağlı anahtar, tip, seçili enum ve biçim denetimi, bilinmeyen alan reddi. Lezzet kök ek alanları yalnız anahtar olarak izinli, içerikleri henüz denetlenmiyor. Gezi diğer havuz kombinasyon ilişkisi, semantik alan doğruluğu, gerçek sınır ve lisans ayrıca açık. Sözleşme başarısı yayın onayı değildir; 6 null koordinat şema açısından beklenen ancak kalite açısından hatalı. Sabit kaynak sayıları gelecekteki revizyon için değişiklik incelemesi gerektirir. Tam beş veri kümesi CI sonucu henüz doğrulanmadı.
