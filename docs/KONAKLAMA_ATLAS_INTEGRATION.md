# Konaklama Atlası – Türkiye Atlası entegrasyonu (taslak)

**Yayın kapalı.** Yeni kaynak taraması ve kalite incelemesi henüz bitmedi. Yeni sekme yalnız aşağıdaki iki aşama tamamlanıp sabit kaynak sürümü açıkça yapılandırıldığında görünür.

## Veriden yayın paketine

- Mevcut Konaklama Atlası JSON kaynakları ve scripts/atlas_bridge.py ile üretilen konaklama-atlas-integration-candidates-v2 ayrı inceleme girdisidir. Bu aday köprüde publication_approved=false, konum ve rota erişimi doğrulanmamıştır. Doğrudan yayına/okuyucuya bağlanmaz.
- Yeni Local Radar sonuçları tamamlanırken ham/kısmi ve kaynak geçmişi olduğu gibi korunur. Yalnız tamamlanmış sonuçlar, Yemek Atlası ilçe listesi, kaynak tekrar kullanım/yayın hakkı, yinelenen ve yanlış işletmeler, yurt, deprem/çadırkent, özel konut, kapalı tesis ve tür incelemesinden geçirilir. Diğer ve yurt yayın türü değildir. Başka kategoriye taşımak gerçek konaklama türü doğrulanırsa mümkündür. Öğretmenevleri dahil; polisevleri ancak ayrıca doğrulanmış kamuya/sivile açık erişim kanıtı varsa dahil edilebilir. Şüpheli kayıtlar ayrı inceleme listesinde kalır.
- İnceleme sonucu kabul edilen kayıtlar il il **JSON** olarak düzenlenir; HTML sayfalarından veri çekilmez. Kaynak repo cisey/konaklama. Veri Türkiye Atlası'na kopyalanmaz. Kimlikler kaynakta sabit kalır.
- Bakanlık yıldızı: [TGA resmî Kültür ve Turizm Bakanlığı belgeli konaklama tesisleri](https://tga.gov.tr/kultur-ve-turizm-bakanligi-belgeli-konaklama-tesisleri) veya KTB resmî kaynağı. Aynı il/ilçe ve normalize tam ad; tekil belge numarası; adres/konum gibi bağımsız kimlik kanıtı gerekir. Benzer ad, yalnız ad/il/ilçe eşleşmesi, birden çok resmî kayıt veya OSM yıldızı yeterli değildir. Kaynak yıldızı belirsizse alan null. Kamuya dağıtım hakkı ayrıca doğrulanır; yerel TGA inceleme CSV'si repoya konulmaz. Küçük yerel ön denemede bulunan 13 tam ad/il/ilçe yıldız adayı doğrulanmış yıldız değildir: adres kanıtı gelene dek incelemede kalır.
- verified_pin: bağımsız doğrulanmış nokta, Keşfet haritasında işaretlenebilir. verified_access: ayrıca doğrulanmış araç erişim noktası; Yolculuk'a uygun. unknown: lat/lon zorunlu null; yalnız adla harita arama sunulur, sahte işaret ve navigasyon iddiası yoktur. Kaynak noktası tek başına bu durumları sağlamaz.

## İl dosyası sözleşmesi

Dosya yolu: data/atlas-feed/konaklama-41.json (tamamen sentetik şema örneği):

    {
      "format": "konaklama-atlas-approved-province-v1",
      "publication_approved": true,
      "source_revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "province_code": "41",
      "province": "Kocaeli",
      "records": [{
        "source_id": "fixture:1",
        "name": "Örnek Otel",
        "province": "Kocaeli",
        "district": "İzmit",
        "type": "otel",
        "review_status": "approved",
        "reuse_approved": true,
        "source_url": "https://www.openstreetmap.org/node/1",
        "source_license": "ODbL-1.0",
        "location_status": "unknown",
        "lat": null, "lon": null,
        "official_stars": null
      }]
    }

Geçerli türler: otel, motel, apart, butik, tatil_koyu, pansiyon, hostel, ogretmenevi, polisevi, misafirhane, sosyal_tesis, bungalov, dag_evi, kamp, karavan. Polisevi için civilian_access="public" ve ayrıca doğrulanmış civilian_access_evidence_url (HTTPS) zorunludur. Diğer/yurt kabul edilmez. İzin, gerçek tür, yanlış tesis ve erişim denetimi bütün türler için geçerlidir.

Yayımlanabilecek doğrulanmış yıldız eşleşmesinde official_stars nesnesi şu zorunlu alanları içerir: provider="kultur-turizm-bakanligi", reuse_approved=true, value=1..5, record_id (tekil resmî belge kaydı), matched_name, matched_province, matched_district, matched_address, source_url (KTB veya TGA resmî HTTPS), identity_evidence_url (ayrı adres/kimlik kanıtı, HTTPS), verified_on (YYYY-MM-DD), match_key. Satırda da aynı kanonik address bulunur; normalize ad/il/ilçe/adres dörtlüsü eşit olmalıdır. match_key bu dörtlünün Türkçe küçük harf, aksan/ı katlama, noktalama ve boşluk normalizasyonundan sonraki kompakt JSON dizisidir. Adres kartta gösterilmez. Bakanlık yıldızı Google puanı değildir.

## Sabit yayın ve Atlas bağlama

1. İnceleme sonrasında tam il paketi ve yayımlanabilir kaynak hakları ayrıca onaylanır. Konaklama repo yayın alanında il dosyaları ayrı commit'e alınır. Bu adım bu PR kapsamında yapılmadı.
2. İzinli feed dosyalarının SHA-256 özetleri ve tam commit kimliği ile şu manifest oluşturulur:

    {
      "format": "konaklama-atlas-release-v1",
      "publication_approved": true,
      "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "source_revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "parts": {
        "Kocaeli": {"code":"41","sha256":"<tam 64 haneli SHA-256>"},
        "Sakarya": {"code":"54","sha256":"<tam 64 haneli SHA-256>"}
      }
    }

revision yayın dosyalarının gerçek tam Git commit'i, source_revision inceleme girdisinin önceki tam commit'idir; commit kendi hash'ini içermez. Yukarıdakiler sentetiktir, etkinleşme için kullanılmaz.
3. yerel-atlas.html içindeki KONAKLAMA_RELEASE varsayılan null; URL/localStorage/query ile açılamaz. Onaylı sabit commit ve il hash'i karşılaştırılarak yalnız ilgili JSON okunur. Gezi/Yemek/Akaryakıt/Şarj davranışı, favori ve yolculuk yedekleri korunur. Eski konaklama favorileri silinmez veya otomatik taşınmaz; kesin eşleme ayrı inceleme ister. Onaylı il bulunmadığında yanlış boş veri gösterilmez.
4. İzinli il paketiyle gerçek nokta/kategori/ilçe/link/yıldız örneklemesi; mobil ve masaüstü kabul; rota erişim kanıtı; kullanıcı onayı ve ayrı küçük PR ile yayın. Fiziksel telefon, gerçek konaklama yayını ve tam tarama verisi henüz test edilmedi.

## Doğrulama

Testler yalnız sentetik kayıtlarla çalışır. Canlı veya ham veri, gerçek Google/TGA sorgusu ve ücretli hizmet kullanılmaz. Yayın kapalı/açık senaryosu, SHA bozulması, liste/il/kategori/arama, tema/görünüm, harita, favori geri yükleme ve yalnız onaylı araç erişimi olan yolculuk durakları; yurt/Diğer, izinsiz polisevi, izin veya yıldız kimliği hataları reddedilir.
