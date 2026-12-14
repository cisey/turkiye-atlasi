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
