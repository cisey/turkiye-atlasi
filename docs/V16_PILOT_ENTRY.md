# V15 kapasite kabulü ve V16 gerçek müze pilotu — 14 Aralık 2026

## 1. V15 sentetik kabul, gerçek arama kalitesi açık

[CI49295644907](https://github.com/cisey/turkiye-atlasi/actions/runs/49295644907): test 151674216874, browser 151674216462, preview 151676586396 success. Chromium/WebKit ortak koridor PASS. Ölçüm kaynağı browser job logundaki üç CORRIDOR SCALE satırı (13:21:29, 13:21:53, 13:21:54 UTC). Süreler CI Linux/Node, telefon veya gerçek internet ölçümü değildir.

| Fixture | Kayıt | Sayfa | Ham metadata B | gzip B | Açma+hash ms |
|---|---:|---:|---:|---:|---:|
| Balanced | 200000 | 1296 | 85401 | 4955 | 14.96 |
| Skewed | 200000 | 1368 | 89563 | 5019 | 14.50 |
| Spatial | 10000 | 684 | 43834 | 6981 | 9.62 |

200k fixture'larda bütün koordinatlar aynı, kapasite testi gerçek konumsal dağılımı temsil etmez. 256KiB sidecar sınırı bu fixture'larda geçildi (sınır aşılmadı). Spatial fixture farklı koordinatlardan oluşur.

| Fixture / örnek çizgi | Bbox aday sayfası | Gerçek yakın sayfa | Gerçek yakın kayıt | Seçilen sayfa / kayıt | Seçilen gerçek yakın kayıt |
|---|---:|---:|---:|---:|---:|
| Balanced cross 5km |1296|1296|200000|4 / 617|617|
| Skewed cross 5km |1368|1368|200000|4 / 123|123|
| Spatial cross 5km |36|9|12|4 / 1000|0|
| Spatial away 5km |36|9|12|4 / 1000|0|
| Spatial diagonal charge 25km |97|48|428|4 / 7|0|

Bbox ön elemesinde fixture gerçek yakın sayfası kaybolmadı, fakat dört sayfalık seçim sınırı ve sıralama sonucu spatial senaryoların üçünde de gerçek yakın kayıt getirilemedi. Bu nedenle teknik kapasite PASS, gerçek koridor arama kalitesi FAIL/üretim engeli. Boş sonuç 'yüklenen parçalarda bulunamadı' anlamına gelir, yol boyunca yer yok demek değildir. 200k balanced diagonal 324 bbox aday/0 gerçek, skewed 880/0; geniş segment kutusu gereksiz aday üretir. Çözüm sırası: gerçek segment-kutu kesişim/mesafe ile ön eleme, coğrafi olarak yerel sayfa veya hücre dizini, bütçeli sayfa devamı ve rota boyunca adil seçim; gerçek pilot dağılımında ölç. Dört sayfalık toplam bellek sınırını yalnızca artırmak çözüm değil. 50 görünür sonuç ve düşük bellek hedefi korunmalı. Gerçek sürüş rotası ayrıca açık.

## 2. V16 iki müze: kimlik/ilçe kanıtı, konum onayı yok

Bu çalışma yayın değil, kaynak bağlantıları ve doğrulama kararları. Hiçbir kurum/Google/OSM koordinatı, görseli veya metni veri kartlarına kopyalanmadı. CC0 yapılandırılmış Wikidata verisi ile OSM ODbL ayrı köken. Önceki [V15 müze kararı](V15_MUSEUM_PILOT_DECISION.md) devamı.

### Q28197519 — Kocaeli Arkeoloji Müzesi, İzmit

- [Wikidata](https://www.wikidata.org/wiki/Q28197519): P31 müze (İngilizce Wikipedia referansı), P131 İzmit, P625 İngilizce Wikipedia'dan aktarım referansı; güncel HTML'de görüldü. Eski sabit revizyon 2578165491 için ham bytes doğrulanamadı.
- [Kültür ve Turizm Bakanlığı / Müze Müdürlüğü](https://kvmgm.ktb.gov.tr/TR-44115/kocaeli-muze-mudurlugu.html), [Müze.gov.tr](https://muze.gov.tr/muze-detay?DistId=MRK&SectionId=KOC02), [Kültür Portalı](https://www.kulturportali.gov.tr/turkiye/kocaeli/gezilecekyer/kocaeli-arkeoloji-ve-etnografya-muzesi-zmit): İzmit, Kozluk, eski gar kompleksi. Müdürlük 2020'de etnografya bölümünün Redif müzesine taşındığını ve adın Kocaeli Arkeoloji Müzesi olarak değiştiğini açıklıyor. [Ayrı Redif müzesi](https://turkishmuseums.kprod.kultur.gov.tr/museum/detail/2121-kocaeli-ataturk-redif-ve-etnografya-muzesi/2121/1) başka adreste. Eski ad alias olarak incelenebilir, iki mekân otomatik birleştirilmez. İsim güncelleme tarihi kaynaklar arasında farklı olabilir; müdürlük esas alınır, ham Wikidata etiketi ayrıca incelenir.
- Karar: kurum kimliği ve ilçe güçlü tanısal uyum; çok binalı yerleşke, doğru ziyaretçi girişi ayrı. Önceki 21,9m fark giriş onayı değildir. Türkçe label sabit revizyondan tekrar okunmalı. P625 referans zinciri bağımsız değil. Aday tutulur.

### Q6047922 — Deprem ve Kültür Müzesi, Adapazarı

- [Wikidata](https://www.wikidata.org/wiki/Q6047922): P31 müze, P131 Adapazarı, P625 referans yok; resmi website Kültür Portalı, OSM way ID 824625647. Güncel HTML, sabit revizyon 2578164945 değil.
- [Kültür Portalı](https://kulturportali.gov.tr/turkiye/sakarya/gezilecekyer/adapazari-deprem-ve-kultur-muzesi), [MEB okul dışı öğrenme](https://okuldisiogrenme.eba.gov.tr/mekan-detay/deprem-ve-kultur-muzesi-44), [Adapazarı Belediyesi](https://adapazari.bel.tr/haber/ogrencilere-afet-egitimi-verildi-499): Adapazarı Cumhuriyet Mahallesi/Kavaklar Caddesi; belediye müzesi. Kurum kimliği uyumlu.
- [OSM way 824625647](https://www.openstreetmap.org/way/824625647), gözlenen v4: building=yes, tourism=museum, wikidata=Q6047922. OSM ve Wikidata karşılıklı bağlı, bağımsız kaynak zinciri kanıtı değil. Bina poligonu ve giriş ölçümü yapılmadı; ODbL ayrı. Önceki 22,6m fark yeterli değil. Aday tutulur.

### Kabul durumu

Her iki QID için web EntityData revision URL ve oldid sayfası açılmadı; yerel curl DNS çözümleyemedi. Güncel HTML'yi sabit JSON, SHA256 veya Türkçe label doğrulaması diye kabul etme. İki adayın gerçek yayın onayı 0/2. Mevcut private+manual gerçek inceleme workflow güvenliği değiştirilmedi; eski artifact içerikleri indirilmedi. Gerekli sonraki somut iş: ücretsiz erişilebilen ortamda iki sabit CC0 JSON'u alıp hash/lastrevid/label/P31/P625 doğrula; kurum kimliği, ilçe, izinli bina/giriş konumu ayrı kapılar. Kaynak/alan izinleri ve global publication lock değişmez. D-01 sahip silme işlemi ve D-06 ilk merge PR kapısı açık. Main, üç kaynak atlas ve canlı site değişmedi.

## 3. Sabit revizyon erişimi — başarılı ek kanıt (14 Aralık 2026)

Web aracı EntityData JSON'larını yine açamadı. Wikidata'nın [veri erişimi belgesi](https://www.wikidata.org/wiki/Wikidata:Data_access) sabit revision parametresini destekliyor. Ayrı, yalnız iki açık CC0 revizyonunu okuyan [.github/workflows/v16-cc0-evidence.yml](../.github/workflows/v16-cc0-evidence.yml) eklendi (7e411cfef59da126209342f45d35fe21c1cf50b4). [CI49300459677](https://github.com/cisey/turkiye-atlasi/actions/runs/49300459677), job151691101155 success. İki sabit QID ve lastrevid tam eşleşti. Türkçe etiket mevcut, P31 Q33506 (müze), her ikisinde tek benzersiz Dünya koordinatı. Ham JSON/etiket/koordinatlar loglanmadı ve artifact üretilmedi. Önceki özel inceleme workflow'unun private/manual kapısı aynen korundu.

| QID | Revizyon | Ham bayt | SHA256 | P625 referans sayısı |
|---|---:|---:|---|---:|
| Q28197519 | 2578165491 | 9864 | `0298592fd1a0da842154a6156a5bc6a9d27f13bfa185af52acca732697772a88` | 1 |
| Q6047922 | 2578164945 | 5082 | `fed00f5aa82262d2ff50afdd41c422382b6c71378b4134af2c23a6c31f9075db` | 0 |

Bu ek kanıt önceki ham byte erişim engelini giderir; etiketin kurumun güncel adıyla tam metin eşleşmesi, P131/ilçe ve pinin fiziksel yer/giriş teyidi ayrı. Kaynak digest yalnız bu alınan yanıtı bağlar; aynı revision yeniden alınırken farklı serileştirme olursa incelemeden değişiklik kabul edilmez. Referans sayısı doğruluk veya bağımsızlık değildir. Her iki adayda location_verified=false, publication_approved=false. Sonraki: sabit byte kontrolüyle gerçek kurum adı/alias ve ilçe karşılaştırması, izinli mekân alanı/giriş kanıtı; genel yayın kilidini değiştirme.

## 4. İsim/ilçe ve mekân alanı karşılaştırması (14 Aralık 2026)

[CI49303880906](https://github.com/cisey/turkiye-atlasi/actions/runs/49303880906), job151703042803 success; workflow commit c99cc6af8e983cfc19a3068aa9053646094d730b. İki sabit JSON önceki SHA256 ile byte düzeyinde tekrar eşleşti. Türkçe etiket kontrollü kurum adı/alias listesiyle, P131 ise [İzmit Q129649](https://www.wikidata.org/wiki/Q129649) ve [Adapazarı Q1966518](https://www.wikidata.org/wiki/Q1966518) ile karşılaştırıldı. Bu, idari sınır geometrisi doğrulaması veya tüm etiketlerin güncel resmi ad olduğu anlamına gelmez.

| Aday | Etiket/ilçe eşleşmesi | OSM alan sonucu | Karar |
|---|---|---|---|
| Q28197519 | Etiket evet, alias hayır, P131 evet | Way 737391255 v4 tourism=museum, QID ve kontrollü ad eşleşmedi | Kimlik belirsiz; geometriye güvenilmez |
| Q6047922 | Etiket evet, alias evet, P131 evet | Way 824625647 v4 bina/müze/QID/ad eşleşti; Wikidata pin alan dışında yaklaşık 18,4m; sınır node'larında entrance=main/yes yok | Mekân kimliği destekleniyor; giriş doğrulanmadı |

Kocaeli OSM way adayı yalnız üçüncü taraf keşif ipucundan (https://muzegezgini.com.tr/en/museum/kocaeli-arkeoloji-ve-etnografya-muzesi); kurum kaynağı [Müze.gov.tr](https://muze.gov.tr/muze-detay?DistId=MRK&SectionId=KOC02) ve [Müze Müdürlüğü](https://kvmgm.ktb.gov.tr/TR-44115/kocaeli-muze-mudurlugu.html) eski gar kompleksini ve isim ayrımını destekliyor. Way yanlış kurum diye kesin karar verilmedi; kontrollü kimlik eşleşmediği için geometri ölçülmedi. Sakarya OSM raw response SHA256 8f57f0f056fb8030e59d314df569f3a6716e41fadbcf31c25be1b0a8671fe5cc. © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright); yalnız tanısal yaklaşık yerel düzlem mesafesi; polygon geçerliliği/bağımsız kaynak zinciri ve tüm girişler teyit edilmedi. OSM ham geometri veya koordinat yayımlanmadı, artifact yok. Sıfır işaretli giriş, fiziksel giriş yok demek değildir. Her ikisi location_verified=false, publication_approved=false. Sonraki: Kocaeli kompleks/ziyaretçi girişinin doğru açık kaynak kaydı, Sakarya için bağımsız giriş kanıtı; mekân merkezi ve yol erişim noktası ayrı tutulur.

## 5. İlerlemeli sentetik koridor kabulü

[CI49299556455](https://github.com/cisey/turkiye-atlasi/actions/runs/49299556455): test151690629828, browser151690629153, preview151692871556 tamamı success. Chromium/WebKit shared corridor PASS. 10k spatial cross/away/diagonal gerçek eşleşmeler 12/12/428, ilk 4 sayfa 2/3/1; tüm aday grupları 9/9/15 ile 12/12/428. Diagonal aday 97→57; 200k balanced/skewed yanlış diagonal adayları 324/880→0. 200k aynı koordinatlı cross tüm aday grupları 324/342 ile 200000/200000, bu pratik tarama maliyeti için kabul değildir. İlerlemeli arama sentetik doğruluk kapısı geçildi; gerçek dağılım, kullanıcı etkileşimi/ağ ve fiziksel cihaz performansı, gerçek sürüş rotası açık. Yeni sentetik özellik eklenmedi.

## 6. Mekân merkezi ve erişim noktası ayrı sözleşme

[scripts/location_access.py](../scripts/location_access.py) (7aaa765e32edcc1d7945ed0299fef726068d7089) inceleme-only sözleşmesi: place_id, map_point (lat/lon, ayrı alan kökeni ve HTTPS kanıtı), access_points (en çok16, ayrı id, walking/driving, entrance/exit/parking, koordinat, ayrı kaynak alanı/revizyon ve kanıt). Yaya giriş/çıkışı ile araç giriş/çıkış/otopark aynı rol sayılmaz. Harita merkezi girişe otomatik kopyalanmaz; aynı koordinat ancak ayrı kanıtlı aday olabilir. İzin sözleşmesine access_lat/access_lon/access_mode/access_role alanları eklendi (06ed920c576df75c3e647850976348123db1cb21). İzin değerlendirmesi beyanı kontrol eder, gerçek fiziksel erişimi doğrulamaz; navigation_approved, map_location_verified ve publication_approved her zaman false. Hiçbir rota isteği/yayın yazıcısı veya canlı UI bağlantısı yok. İleride yol yönü, bariyer, dönüş, ziyaretçi girişi ve giriş/çıkışın uygunluğu fiziksel kanıtla ayrıca değerlendirilecek.

[Data CI49304828843](https://github.com/cisey/turkiye-atlasi/actions/runs/49304828843), job151706381615 success: 249 Python (7 yeni access testi), 10k ve rota sözleşmesi PASS. Ayrı doğrulanmış toplam363 Python. [Gerçek CC0 review CI49304963719](https://github.com/cisey/turkiye-atlasi/actions/runs/49304963719), job151706852347 success, workflow8b7baac35af2b6dddcfa54950bf5e96b0cccf5ee: iki sabit digestli gerçek kayda yeni kapı uygulandı. Her ikisinde map lat/lon izinleri pending/unverified_revision (publication-v1.json Wikidata kaynağında henüz dosya pin/alan onayı yok), access_points boş, walking/driving entrance_unknown, navigation_approved=false, publication_lock=true. Ham koordinatlar/etiketler log veya artifact olarak yayımlanmadı. 0/2 yayın; yalnız kaynak digestinin bilinmesi politika/izin onayı değil. Sonraki: Wikidata iki dosyalık pinli alan kökeni sözleşmesi; kurum/OSM konum ve bağımsız ziyaretçi girişi kanıtı ayrıca, gerçek pilot kaydı üretmeden önce.

## 7. İki sabit CC0 kaynak dosyasının alan izinleri

[Wikidata Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing), [Copyright](https://www.wikidata.org/wiki/Wikidata:Copyright) ve [Data access](https://www.wikidata.org/wiki/Wikidata:Data_access) 14 Aralık 2026 yeniden kontrol edildi. CC0 yapılandırılmış veri için kaynak lisansı beyanıdır; fiziksel doğruluk, bağımsız köken veya canlı yayın onayı değildir. [publication-v16-pilot.json](contracts/publication-v16-pilot.json) (622037ad4ece490cb312668ea0b73994925fb55a): yalnız q28197519/q6047922 dosyaları, tam revision URL ve önceki SHA256 pinleri. Dosya başına beş ham alan: QID, Türkçe etiket, P31, P131, P625 (toplam10 CC0 izin beyanı). Normalize kategori/ilçe, diğer alanlar ve giriş noktaları onaylı değil. İnceleme tarih aralığı proje kuralı, CC0 lisans süresi değil. Atıf/köken kaydı proje kalite kuralı. Google, OSM, dış metin ve fotoğraf bu izne dahil değil.

İlk uygulama publication-v1.json değiştirince [CI49305853897](https://github.com/cisey/turkiye-atlasi/actions/runs/49305853897) legacy_baseline_changed (6 hata): sentetik V1 release policy byte hash'ine bağlı, V2/favori köprüsü de eski release'i bekliyor. Eski policy 7148ed5a81cef3f8a132ffb46535aa53bd15a164 ile birebir eski blob dedddbec1747b9a07106382f512cabd9509481a4 olarak geri getirildi; eski release veya ledger pinleri değiştirilmedi. Pilot policy ayrı, regression testi e8c583037c9715c6c3ae3bfe9277ef8c796b3409 hem eski onaysız policy hem tam10 pilot alanı kontrol eder. Data CI49306123797 son sorguda pending, regresyonun tam kapandığı henüz iddia edilmez.

[CI49306133479](https://github.com/cisey/turkiye-atlasi/actions/runs/49306133479) job151710967312 success, workflow ecd3099e27ad46b9c8f6e550ac20819f628b882f: iki gerçek sabit JSON hash ve policy file/reference eşleşmesi, QID ve Türkçe etiket doğrudan alanları ile P625 üzerinden harita lat/lon izin beyanı PASS 2/2. map_location_verified=false, provenance_verified=false, navigation_approved=false, publication_approved=false, publication_lock=true; erişim noktası0/2. Ham koordinatlar/etiket/artifact yok. Sonraki: sabit kaynaktan gerçek, ancak yayımlanmayan yerel pilot aday kaydı üretme; tam lineage, normalize ilçe/kategori dönüşümü, fiziksel konum ve giriş kanıtı. Eski kaynak atlaslar ve main korunur.

## 8. İlk gerçek, yayımlanmayan iki adayın dönüşümü

[scripts/v16_pilot_bundle.py](../scripts/v16_pilot_bundle.py) (7fc823e14df6c622737a092565d4071ba9e7eb0b) yalnız iki sabit Wikidata entity/revision ve ayrı pilot policy kabul eder; 2MiB kaynak sınırı, SHA256/reference, tek entity, QID, revision, Türkçe etiket, ranked P31/P131 ve tek Dünya noktası kontrolü. Bellek içi atlas-v16-private-review-v1 paketi; 10 alan/aday ve her alanın lineage'ı. Doğrudan source_id/name/lat/lon ham CC0 alan bağı; id/source/type/category/province_code/district_name için ayrıca adapter revision ve rule.adapter, bu kaynak izin politikası dışında olduğu için altı türetilmiş alan bilinçli unknown_source. QID'den oluşturulan id geçici aday kimliği, mevcut favori registry ile birleştirme değil; district_id üretilmedi, gerçek geometri/giriş teyidi yok. access_points boş. Gerçek verileri log/artifact/depoya yazmaz, üretim paketi formatını kullanmaz.

Workflow 0dd4788dd37191ef64b0049cc96e73010eb77d41 aynı iki indirimi yeniden kullanır. [CI49306899312](https://github.com/cisey/turkiye-atlasi/actions/runs/49306899312) job151713664225 success; 2 gerçek aday, her birinde 10/10 lineage, 4 doğrudan alan izin beyanı PASS, 6 türetilmiş alan blocked, map_location_verified=false/navigation_approved=false, published_records=0. Bellek içi paketin canonical SHA256 85bc99a6b615d0aae3056db24e1a8ba5b1c0cd0052bff662aada568ffb1dd885. Yalnız metadata loglandı; indirilebilir paket veya canlı kart yok. tests/test_v16_pilot_bundle.py 5a1ce5bf51fea1590194eae8ccdd7dd85b08be4c deterministik lineage/metadata, yanlış hash/eksik çift, yanlış P31/P131; [CI49306955934](https://github.com/cisey/turkiye-atlasi/actions/runs/49306955934) son sorguda pending. Önceki eski favori regresyon CI49306123797 de henüz doğrulanmış değil. Sonraki: data CI sonucu, sabit adapter kuralı ve ilçe referans zinciri, bağımsız fiziksel konum/giriş kanıtı; gerçek yayın kilidini açma.

## 9. Ayrı pilot kimliği, kategori ve sabit ilçe referansı

[scripts/v16_normalization.py](../scripts/v16_normalization.py) (34c2c98a905fc3577e2127f10ea2c9f51c9d6a38): iki QID için açıkça ayrılmış, ad/koordinat/kategori/sürümden bağımsız sabit pilot:place kimlikleri. Bunlar gerçek üretim registry kararı değildir, mevcut synthetic ledger ve favoriler değişmedi; kaynaklar arası otomatik birleştirme yok. P31 Q33506→gezi/müze; P131 Q129649/Q1966518 eşleşmesi, sabit TGA referansı SHA256 2279fb7da51f15a87af051a58641e9f4e6f1afd738b59ff182cdba5d76e296de üzerinden DistrictIndex tam eşleşme; district_id eklendi. TGA kodları yalnız aday referans, resmî kapsam/yeniden kullanım izni onaylı değil. Adaptör ve normalizer ayrı kod digest ile geçici inceleme izin bağlamına pending eklenir; TGA dört ham alanı da pending. Eski iki izin dosyası ve ledger byte'ları korunur. 4 doğrudan alan izin beyanı geçer, 7 türetilmiş alan açıkça pending; konum ve giriş onayı yok. 

[CI49307706115](https://github.com/cisey/turkiye-atlasi/actions/runs/49307706115) job151716538806 success, workflow3330475b76d8e486918b191e2ec90db965120821: iki gerçek aday 11/11 lineage, kategori/ilçe eşleşmesi ve ayrılmış kimlik 2/2, in-memory review v2 SHA256 ac8a088df412fff290a0c644fa29abb54b1e94f9334c12433399b3d7356b3c6a. Ham TGA/Wikidata alanları/koordinatlar/aday kimliği veya artifact yayımlanmadı. tests/test_v16_normalization.py c444a73e73cb0322c2dcfc9b3249338021d45fdd iki test; [CI49307809838](https://github.com/cisey/turkiye-atlasi/actions/runs/49307809838) son sorguda in_progress. Önceki CI49306955934 job151714471186 253 Python ve rota PASS, eski favori regresyonu güncel suite ile kapandı, toplam367 ayrı doğrulanmış Python. Sonraki: fiziksel mekân/erişim bağımsız kanıtı ve TGA kullanım kapsamı; gerçek üretim kimliği/izin kararı olmadan yayın yok.