# Konaklama özel inceleme araçları

Bu klasörde yalnız kod ve sentetik test vardır; resmî veri dökümü, tarama mekânları, çıktı veya kişisel dosya yolu yoktur. Araçlar kaynak verilerini değiştirmez, yayın onayı vermez ve kesin yıldız/konum uydurmaz. Çıktılar Git depoları dışında yeni ayrı klasöre/dosyaya yönlendirilmelidir.

1. matcher.py --official TGA_CSV --places COMPLETED_DISTRICT_JSON... --output PRIVATE_REVIEW_JSON

   Resmî TGA ile normalize il/ilçe/ad, belge ve tür eşleşmesi; belirsiz/similar eşleşmeler inceleme adayıdır. Adres kanıtı yok; verified_stars null, publication_approved false. Çok sayıda dosya için --places yerine --inventory PRIVATE_INVENTORY_JSON --completion-log LOCAL_RADAR_LOG kullanılır.

2. collect_completed.py --completion-log LOCAL_RADAR_LOG --output-root COMPLETED_OUTPUT_ROOT --food-districts YEMEK_ILCE_LISTESI_JSON --output PRIVATE_INVENTORY_JSON

   Yalnız başarılı tamamlanma logu ve exact çıkış dizini, son geçerli ilçe ve tamamlanmış tek JSON adı/sayısı. Ham JSON içeriğini açmaz. Eksik, kısmi ve kapsam dışı ilçeler ayrıca raporlanır.

3. stage_converter.py --provinces KONAKLAMA_PROVINCES_JSON --food-districts YEMEK_ILCE_LISTESI_JSON --places COMPLETED_DISTRICT_JSON... --completion-log LOCAL_RADAR_LOG --official-review PRIVATE_REVIEW_JSON --output NEW_PRIVATE_DIRECTORY

   Çok sayıda dosya için --places yerine --inventory PRIVATE_INVENTORY_JSON kullanılır; aynı --completion-log zorunlu ve dosya/ilçe/byte sayısı tekrar doğrulanır. Tamamlandığı logda exact çıkış klasörüyle kanıtlanan kaynak dosyaları kabul edilir. Kısmi kayıtları, hem Yemek hem Konaklama ilçe listesi dışındaki kayıtları, diğer/yurt/izinsiz polisevi/çadırkent ve şüphelileri yayın listesine geçirmez. Kaynak kimlik tekrarları inceleme kuyruğuna alınır. Her satır muhasebeye girer. Özel tarihsel denemede --historical-pilot alternatifi vardır, bu asla güncel tamamlanma kanıtı sayılmaz.

4. İnceleme: review.json + il bazında staging JSON; unapproved, reuse_approved=false, kaynak izin/doğrulanmış konum/yıldız bekler. Bunları repoya koyma. Onaylı feed için ayrı [sözleşme](../../docs/KONAKLAMA_ATLAS_INTEGRATION.md), kaynak hakkı ve gerçek kimlik/pin/yıldız kanıtı gereklidir. Yayımlanabilir veri ancak kullanıcının açık onayı ve hakların teyidiyle ayrı iş akışında hazırlanır.

Test: bu klasörde python -B -m unittest discover -s . -p "test_*.py". Yalnız sentetik kayıtlarla çalışır. Harici istek veya ücret yok.
