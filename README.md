# Türkiye Atlası

Mobil öncelikli, statik, modüler Türkiye keşif ve yolculuk platformu. Mevcut üç uygulamayı değiştirmeden ortak bir harita, arama ve rota arayüzünde birleştirmek hedeflenir.

## 📚 Proje hafızası ve devir rehberi

**[Kaldığın yerden devam et — DEVIR.md](DEVIR.md)** · **[Güncel ilerleme — STATUS.md](STATUS.md)** · **[Tam geçmiş arşivi](docs/archive/STATUS-v0-v17.md)**

Başlangıçtan bugüne yapılan işler, commit ve test kanıtları, kararlar, hatalar, çözüm yolları ve sıradaki görevler burada. Her çalışma grubunda kullanıcı hatırlatmadan güncellenir. Kota dolarsa veya model değişirse önce bu iki belgeyi oku.

## Kaynak depolar
- https://github.com/cisey/gezi-atlasi — gezi, kültür, Müzekart
- https://github.com/cisey/lezzet-atlasi — restoranlar, il bazlı veri
- https://github.com/cisey/yakit-sarj-atlasi — akaryakıt ve şarj
- https://github.com/cisey/local-radar — lezzet veri üreticisi; mevcut işleyiş korunacak.

## Güncel durum — 14 Aralık 2026
Geliştirme dalı `asama-1-mobil`: v0.1 gerçek ürün hedefi. V17 24 aday (21 inceleme, 3 kategori karantinası), 0 doğrulanmış pin/yayın. [Dot ve Carbon kararları](docs/V01_CARBON_DECISIONS.md), [tek gerçek veri sözleşmesi](docs/contracts/atlas-data-v1.md). Eski sentetik deneyler korunur, üretim okuyucusu ve gerçek kart/favori yolu eklendi; onaylı gerçek paket/pin henüz yok. Main ve üç kaynak atlas korunur, ücretli servis yok.

Son doğrulanmış kabul durumu: [V14 kabul matrisi](docs/V14_ACCEPTANCE_MATRIX.md).
Büyük paketlerin toplam boyutunu, kimlik geçmişini ve geri alma işlemini
birlikte kontrol eden yerel deney `experiments/v14-bundle/` altındadır;
bu dizin veya üretilen ledger hiçbir zaman canlı yayın paketi değildir.

## Dosyalar
- `AGENTS.md`: sonraki kodlama modelinin çalışma kuralları
- `ROADMAP.md`: aşamalar ve kabul koşulları
- `ARCHITECTURE.md`: teknik tasarım ve veri sözleşmesi taslağı
- `STATUS.md`: ilerleme kaydı
- `DEVIR.md`: kullanıcı ve sonraki model için başlangıç talimatı

Güncel görev ve test kanıtı DEVIR.md / STATUS.md'dedir.

## Kişisel mevcut veri görüntüleyicisi
[yerel-atlas.html](yerel-atlas.html) dosyasını indirip yerel tarayıcıda aç. Mevcut üç atlasın sabit kaynak dosyalarını il ve tür seçimine göre okur; yeni public paket değildir. Google Haritalar bağlantısı kaynak konumunu incelemek içindir. [Kaynak sayımları](docs/contracts/existing-sources-v1.json). GitHub Pages özel erişim değildir; canlı yayın kilidi kapalı.

Yerel ekran favorileri kaynak referansı olarak saklar, JSON yedeği alabilir; kayıtlar aynı sabit kaynak sürümünde açılır. Konum şeması yalnız mevcut sayfadaki aday noktaları gösterir; yol tarifi değildir.

Tümü seçeneği ile seçili ilde dört tür birlikte okunur; GPX iz veya GeoJSON çizgisiyle 1–20 km yaklaşık koridor filtresi vardır. Rota çizgisi yerelde kalır, sürüş mesafesi değildir; çok il ve otomatik rota üretimi sonraki satırlarda açıklanmıştır.

Yerel ekranda en fazla 8 il seçilebilir; elle belirlenen koordinatla başlangıç/varış belirlenip yalnız düğmeye basıldığında OSRM demo servisinden araç rotası istenir. Servis ücretsiz, makul kişisel kullanımla sınırlı ve garantisizdir; GPX/GeoJSON alternatifi korunur. Koridor mesafesi sürüş sapması değildir.

Rota sonuçları başlangıçtan yaklaşık geçiş sırasına veya rotaya yakınlığa göre sıralanır. Topografya/OSM il sınırları ile yaklaşık il önerisi (1 km örnekleme, sekiz il sınırı); rota şeması ve tür renkleri. Kısa geçişler ve komşu il koridoru eksik olabilir.

Mobil hızlı geçişler, rota filtresinden bağımsız favoriler ve Google Maps'e ayrı araç rotası bağlantısı eklendi. [Kısa bağımsız ürün denetimi görev metni](docs/V01_PERSONAL_PRODUCT_AUDIT.md).

[Dot/Claude denetim kararları](docs/V01_PRODUCT_AUDIT_DECISIONS.md): kişisel v0.1 için tek aktif ürün `yerel-atlas.html`; eski deneyler donduruldu. Düşük öncelikli Gezi kayıtları varsayılan gizli, ilçe belirsiz filtresi, oturum belleği ve dış harita bağlantısı. Telefon ve özel paylaşım henüz doğrulanmadı.

Telefon denemesi: [HTML dosyasını indir](https://github.com/cisey/turkiye-atlasi/raw/refs/heads/asama-1-mobil/yerel-atlas.html), yerel tarayıcıda aç. Android content: protokolü kabul edilir ancak cihazda henüz doğrulanmadı. Ağ yoksa seçilen illerin/türlerin kendi JSON dosyalarını orijinal adlarıyla birlikte açabilirsin; eksikler belirtilir, yerel dosya favorisi kapalıdır. Yayın açılmadı.

Android Chrome content: ile açılış ekranı kullanıcı tarafından gösterildi; yeni sürümde tek satırlı başlık ve footer Hakkında bağlantısı vardır. Veri yükleme ve favoriler gerçek telefonda henüz doğrulanmadı.

Mobil keşfet ekranında tek Favoriler düğmesi, arama önde, sade kart ve açılır kaynak bilgisi; ağsız JSON araçları alt bölümde. Yayın açılmadı.

Yolculuk ekranında isteğe bağlı OpenFreeMap/MapLibre sokak haritası: elle başlangıç/varış, OSRM/GPX çizgisi. Kaynak mekân noktaları karma köken nedeniyle Google dış bağlantısıyla incelenir. Harita internet/WebGL gerektirir; canlı telefon doğrulaması bekliyor. Footer Uygulamayı paylaş bağlantısı yalnız HTML indirme sayfasını paylaşır; özel site erişimi değildir.

Kompakt mekân listesi: kaynak açıklamaları Hakkında sayfasında; kartta ad, kısa konum/kategori ve harita/favori ikonları. Kullanıcı Android'de Sakarya Gezi kayıtlarının açıldığını gösterdi.

Harita simgesi Gezi Atlası'ndaki mevcut Google CID/Place ID ve Lezzet Atlası'ndaki hazır Google Maps bağlantısını öncelikli kullanır. Kimlik/bağlantı yoksa kaynak koordinatı açılır ve kartta belirtilir. Kaynaklar değiştirilmez.
