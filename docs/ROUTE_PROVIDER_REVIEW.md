# Rota sağlayıcısı denetimi — 13 Aralık 2026

Salt okunur kaynak: cisey/yakit-sarj-atlasi commit c55d6785cf69e244ede102bfd54510e965788d51, index.html blob 28ce1927b3736340a1f8c29c395166352574c0c9, satır 398–492.

- 400–403: Nominatim tek sonucu otomatik seçiyor; açık kullanıcı seçimi ve belirsizlik yönetimi gerekli.
- 405–427: başlangıç/varış, OSRM GeoJSON; HTTP durum/şema/snap/timeout ve eski isteği iptal etme açık. Başarısız istekte önceki R.pts temizlenmiyor; eski sonuç yeni rota olarak sunulmamalı.
- 421–423: çizgi uzunluğu ile sağlayıcı süre bilgisi karışıyor; provider distance ayrı tutulmalı.
- 429–455: segment yakınlığı, bbox ön eleme, along sıralama faydalı; off geometrik, side çapraz çarpım tahmini. Yol erişimi/karşı şerit/çıkış ve dönüş kanıtı değil.
- 456–460: en yakın verteks ile ilerleme tahmini, seyrek/çakışan rotada sapabilir.
- 471–488: ortalama hız ve boşluk uyarıları tahmini; kapsam eksikliği nedeniyle gerçek istasyonsuz mesafe garantisi verilmez.

## Yeni prototip

js/rota-sozlesmesi.js: 2–12 sıralı nokta, 100 m snap sınırı, lon/lat, tek OSRM rota, leg toplamları, geometri uçları/sıralı snap, uzunluk uyumu. Güzergâh yakınlığı ve sağlayıcı mesafe farkı ayrı. 5 m/5% toleranslar muhafazakâr prototip değerleri, gerçek sağlayıcı örnekleriyle henüz kalibre edilmedi. Karşılaştırma imzalı farktır; alternatif rota yeniden seçilmiş olabilir. Erişim doğrulaması yoktur. Dönüş geometrisi waypoint verteksini içermiyorsa geçerli rota da reddedilebilir. Host/HTTP timeout, hata yönetimi, rate limit, gerçek rota çağrısı eklenmedi.

js/ornek-yol-agi.js: kurgusal yönlü 6 düğüm/6 kenar; en kısa yol Dijkstra. Örnek istasyon çizgiye yaklaşık55 m, doğrudan 9 km, istasyondan geçen 24.9 km, fark15.9 km; B->A erişilemez. Gerçek coğrafya/istasyon/karayolu verisi değil. UI ayrı örnek olarak gösterir. Mevcut V8 kuş uçuşu planı değişmez.

## Sağlayıcı kararı

https://project-osrm.org/docs/v26.6.1/http ; https://routing.openstreetmap.de/about.html: atıf, harita düzeltme bağlantısı, geçerli UA/referrer, 1 istek/saniye, yoğun kullanım/scraping yok; sorgu sunucuda loglanır. Tam FOSSGIS koşul sayfası https://www.fossgis.de/arbeitsgruppen/osm-server/nutzungsbedingungen/ erişim engelli. Demo sunucusuna otomatik istek/gerçek kullanıcı konumu gönderilmedi; üretim sağlayıcı seçimi/izinleri, açık rıza ve limitler, timeout/iptal, nokta eşleştirme, gerçek rota ve yönlü istasyon erişimi ayrıca test edilmeli. Önce kontrollü/self-host veya uygun kullanım sözleşmesiyle küçük pilot; toplu detour isteği yok. Mevcut kaynak depo/ana dal ve yayın kilidi değişmedi.

## Claude V9 bağımsız incelemesi sonrası düzeltmeler (13 Aralık 2026)

Kapsam: iki JS modülünün statik incelemesi, test çalıştırılmamış; koşullu geçiş. Üretim sağlayıcısına geçiş onayı değildir.

1. P1: compare artık yalnız parse tarafından oluşturulmuş nesnelerin özel WeakMap kopyalarını kullanır; sağlayıcı/profil/dataset/options metadata birebir, istenen ortak noktalar <=1 m, snap <=5 m, tam bir yeni ara durak eklenmesi ve kalan noktaların sırası eşleşmeli. Metadata çağıran beyanıdır, sağlayıcı kimliği veya veri sürümü kriptografik kanıtı değildir; gerçek istemcide güvenilir bağlama zorunlu. Büyük negatif fark review_required, otomatik ret değil: OSRM hız/ağırlık optimizasyonu nedeniyle kısa ama yavaş rota olabilir. Süre farkı da işaretlenir.
2. P1: her bacak için 50 m + %1, toplam 50 m + %0,5 geometri toleransı, kümülatif uzunluk ve sıralı snap verteksleri. Başlangıç ve son nokta geometri uçlarına bağlanır. Gerçek kayıtlarla kalibrasyon yok; tekrar eden waypoint için ilk sıralı eşleşme geçerli yanıtı da reddedebilir. Bu pilot doğrulama, erişim kanıtı değildir.
3. P2: yerel projeksiyon aynı küresel yarıçapı kullanır, <=max(150 m, min+25 m) farklı segment yerel minimumları, 1 m along birleştirme, 500 m üzeri ayrımda ambiguous, max64 dönen aday ve truncation bilgisi. Heuristik; şerit/yol girişini kanıtlamaz. road_detour_m=null ve access_verified=false korunur. Yoğun veya karmaşık çizgilerde gerçek rotayla kalibrasyon gerekir.
4. P2: null route/waypoint/leg için kodlu hata. Gerçek HTTP istemcisi/timeout henüz yok.
5. P2: sentetik ağ kenar ağırlıkları artık aynı metres() ile koordinatlardan türetilir; fixture(stops) taban ve via yanıtlarını üretir. Önceki 9/24,9/15,9 km değerleri eski soyut ağırlık örneğine aittir; V10 sayıları değişir. Ağ yine tamamen kurgusaldır, gerçek yol bilgisi değildir.

Kalan kapılar: gerçek izinli sağlayıcı kayıtlarıyla snap, döngü, waypoint geometri eşleşmesi, NoRoute, profil/veri sürümü ve erişim testi; gerçek sağlayıcıya bağlanmadan önce. Ana dal ve mevcut atlaslar değiştirilmez.
