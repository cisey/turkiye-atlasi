# 🗺️ Türkiye Atlası · Keşif ve Yolculuk Rehberi

Türkiye'nin **81 ili** için gezi, yeme-içme, akaryakıt ve elektrikli araç şarj istasyonlarını ortak bir mobil arayüzde buluşturan ücretsiz keşif ve otomobil yolculuğu planlayıcısı.

Üç bağımsız atlasın mevcut verilerini yeniden kullanır. Ayrı bir veri tarama motoru veya ücretli harita API'si gerektirmez; GitHub Pages üzerinde statik olarak çalışır.

👉 **Canlı site:** [https://cisey.github.io/turkiye-atlasi/](https://cisey.github.io/turkiye-atlasi/)

## 📊 Veri Kapsamı

14 Aralık 2026 tarihli sabit kaynak envanteri:

| Kaynak | Kayıt |
|---|---:|
| 🏛️ Gezi Atlası (gizli kayıtlar hariç) | 14.301 |
| 🍴 Lezzet Atlası | 174.310 |
| ⛽ Akaryakıt istasyonları | 8.461 |
| ⚡ Şarj istasyonları | 8.536 |
| **Toplam kaynak kaydı** | **205.608** |

Sayılar [kaynak envanterindeki](docs/contracts/existing-sources-v1.json) ham sayımlardan gelir; Gezi'deki 1.479 gizli kayıt toplamın dışındadır. Bunlar benzersiz, fiziksel olarak doğrulanmış veya her filtrede gösterilen mekân sayıları değildir. Kayıtlar okunurken tekrarlar ve geçersiz alanlar ayıklanabilir.

## ✨ Özellikler

- 📱 **Mobil öncelikli arayüz:** Açık/koyu tema, kompakt mekân kartları, soldan açılan menü, diğer atlaslara hızlı erişim.
- 🔎 **Keşfet:** İl ve atlas seçimi; yüklenen kayıtlarda mekân, kategori, ilçe veya marka araması. İlçe, puan, yorum sayısı ve türe göre filtreleme. Arama tüm Türkiye'yi aynı anda taramaz.
- 🏛️ **Gezi:** Kültürel ve turistik yerler, Müzekart filtresi, kaynakta bulunan ziyaret süresi önerileri. Düşük öncelikli kayıtlar isteğe bağlı gösterilir.
- 🍴 **Yemek:** Lezzet Atlası ana kategori grupları, Yolculuk ekranında ayrıca Dinlenme Tesisi filtresi; Güvenilir Skor, En İyi 10, puan ve yorum sayısına göre sıralama; uygun durumlarda yakınlık ve lezzet molası seçenekleri.
- 🛣️ **Yolculuk:** Başlangıç ve varış seçimi, OSRM araç rotaları, alternatif güzergâhlar, geçilen il ve ilçeler, güzergâha yakın mekânlar. Gezi/Yemek/Yakıt/Şarj türleri arasında geçiş.
- ⛽ **Akaryakıt:** Marka ve kaynakta mevcut istasyon özelliklerine göre filtreleme; tek istasyon için isteğe bağlı araç erişimi tahmini.
- ⚡ **Şarj:** Şarj ağı, AC/DC, minimum güç filtreleri; kaynakta bilinmeyen güç veya tip tahmin edilmez.
- 📍 **Harita:** Yerel Leaflet kitaplığı ve OpenStreetMap altlığı; rotanın ve sonuçların renkli işaretçilerle gösterilmesi.
- ❤️ **Favoriler:** Kaynak kayıt referansı olarak yerel depolama, JSON yedekleme ve kaynak sürümü değiştiğinde kontrollü eşleştirme.
- 📲 **PWA:** Uyumlu tarayıcılarda ana ekrana kurulum, uygulama kabuğunun çevrimdışı açılması ve güncelleme kontrolü.

## ⭐ Güvenilir Skor ve En İyi 10 Nasıl Çalışıyor?

Lezzet Atlası'nın mevcut Bayesçi ağırlıklı puanlama yaklaşımı kullanılır. Az yorumlu yüksek puanların sıralamaya orantısız etkisini azaltmak için:

```text
Güvenilir Skor = (n × R + W × 4) / (n + W)
R = Google Maps puanı
n = yorum sayısı
W = ağırlık parametresi
```

- Kategori seçiliyken W, kaynak il/kategori ve seçili ilçe kapsamındaki en yüksek yorum sayısının %5'idir (yuvarlanmış, en az 50).
- Tüm kategoriler sıralamasında W, filtrelenmiş kümenin en yüksek yorum sayısının %5'idir (yuvarlanmış, en az 250).
- **En İyi 10** seçiminde puanı en az 4,3 ve yorum sayısı en az 10 olan yemek kayıtları değerlendirilir. Önce kaynak kategori grubundan en fazla üç kayıt seçilir; 10'a ulaşılamazsa kalan uygun kayıtlarla tamamlanabilir.
- Puanı olmayan kayıtlar için sahte puan oluşturulmaz. Akaryakıt ve şarj kayıtları yemek puanlama algoritmasına tabi değildir.

Kaynak yaklaşım: [Lezzet Atlası](https://github.com/cisey/lezzet-atlasi). Türkiye Atlası'ndaki sonuçlar seçili kapsam ve filtreye göre farklılaşabilir.

## 🧭 Güzergâh ve Durak Planlama

1. Başlangıç ve varış seçilir; OSRM'den araç rotası, mesafe ve tahmini sürüş süresi alınır.
2. Rota geometrisi Topografya il/ilçe poligonlarıyla karşılaştırılır. Geçilen iller tek satırda özetlenir; 3 km altındaki kısa ara geçişler özet görünümünde gizlenebilir. Asıl filtre verisi korunur.
3. Kaynak mekânlar rota çizgisine olan yaklaşık geometrik uzaklıklarına göre süzülür; ilçe kapsamı ve tür filtreleri uygulanır.
4. **+** düğmesiyle 9 duraklık sınır olmadan durak eklenebilir. Duraklar sıralanabilir, kaldırılabilir ve mola süreleri düzenlenebilir.
5. Duraklarla rota yeniden hesaplandığında OSRM mesafe ve süre bilgileri güncellenir. Bilinen mola süreleri sürüş süresine eklenir; belirsiz süreler ayrıca belirtilir.
6. Google Haritalar bağlantıları ile güzergâh veya kaynak mekân açılabilir. Mekân kimliği bulunan kaynak bağlantıları önceliklidir.

**Yol üstü lezzet molası:** Lezzet Atlası'nın uygunluk ve çeşitlilik kurallarını temel alan, 3 km koridorlu özel seçimdir. Rota yakınlığı gerçek araç sapması değildir. İstasyonlarda isteğe bağlı yerel OSRM erişim hesabı yapılabilir; giriş veya yolun doğru tarafı garantisi vermez.

## 🛠️ Mimari ve Veri Akışı

Uygulama üç kaynak depoyu kendi verilerinin doğruluk kaynağı olarak kullanır. Türkiye Atlası'nda bütün mekân verilerinin ikinci bir kalıcı kopyası tutulmaz.

| Kaynak depo | Okunan veri |
|---|---|
| [Gezi Atlası](https://github.com/cisey/gezi-atlasi) | `data/yerler.json`, `data/yerler_diger.json` |
| [Lezzet Atlası](https://github.com/cisey/lezzet-atlasi) | `data/iller/<Il>.json` (Şema v2) |
| [Yakıt ve Şarj Atlası](https://github.com/cisey/yakit-sarj-atlasi) | `istasyonlar_yakit.json`, `istasyonlar_sarj.json` |

- **Kaynak sürümleri:** Git commit kimlikleriyle sabitlenir. [Kaynak güncelleme aracı](scripts/check_source_updates.py) yeni sürümleri inceleme ve kontrollü güncelleme amacıyla kullanılır.
- **Veri okuma:** Tarayıcı, seçilen atlas/il kapsamına gerekli JSON dosyalarını GitHub üzerinden okur. Lezzet il bazında, Gezi ve istasyon kaynakları ülke dosyaları olarak okunup il bazında süzülür. Oturum içi bellek tekrar okumaları azaltır.
- **Normalizasyon ve filtreleme:** Farklı kaynak şemaları ortak kart alanlarına dönüştürülür; özgün kimlikler ve kaynak harita bağlantıları korunur.
- **Favori güvenliği:** Tür, il, kaynak commit'i ve kayıt kimliğinden oluşan referanslar saklanır. Eski sürümden yeniye yalnız benzersiz ve kesin kimlik eşleşmesi önerilir; belirsiz favoriler korunur.
- **Rota ve harita:** OSRM rota geometrisi, mekânsal grid ve sınır poligonlarıyla yakınlık hesabı; Leaflet harita üzerinde gösterim. Keşfet/Favoriler geçişlerinde ve sayfa yenilemelerinde yolculuk planı korunur. Yolculuklarım bölümünden isimli plan kaydedilir. Tek OSRM isteği için 100 nokta güvenlik sınırı uygulanır; daha uzun planın durakları silinmez.

### Ana dosyalar

| Dosya | Görevi |
|---|---|
| [index.html](index.html) | Site giriş noktası |
| [yerel-atlas.html](yerel-atlas.html) | Aktif uygulama, arayüz ve istemci mantığı |
| [vendor/](vendor/) | Yerel Leaflet dosyaları |
| [atlas-sw.js](atlas-sw.js) | PWA service worker ve önbellek |
| [manifest.webmanifest](manifest.webmanifest) | Kurulum manifesti |
| [docs/contracts/existing-sources-v1.json](docs/contracts/existing-sources-v1.json) | Kaynak sürümleri, il dizini ve envanter |
| [scripts/check_source_updates.py](scripts/check_source_updates.py) | Kaynak sürüm kontrolü |

## 🚀 GitHub Pages ve Testler

Aktif bakım ve yayın dalı **main**, yayın klasörü depo köküdür. GitHub Pages statik uygulamayı yayımlar; ayrıca sunucu kurulumu veya derleme zorunluluğu yoktur.

GitHub Actions veri/Python, coğrafi sınır ve mobil iskelet kontrollerini yürütür. Mobil testler Chromium/WebKit üzerinde yerel fixture senaryolarını kapsar; fiziksel Android cihaz testi yerine geçmez. [Actions](https://github.com/cisey/turkiye-atlasi/actions) üzerinden güncel sonuçlar görülebilir.

PWA, ağ öncelikli uygulama kabuğu ve yerel statik varlık önbelleği kullanır. Kaynak JSON, harita döşemeleri ve OSRM yanıtları service worker tarafından kalıcı önbelleğe alınmaz. Yeni rota ve veri yüklemeleri internet gerektirir.

## 🗺️ Veri Kaynakları ve Lisanslar

- **Mekânlar, puanlar ve yorum sayıları:** Mevcut üç kaynak atlas. Google Maps puan ve yorum sayıları Gezi/Lezzet Atlası üzerinden okunur; doğrudan Google sorgusu yapılmaz.
- **Harita altlığı:** © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright) (ODbL).
- **İl ve ilçe sınırları:** [Topografya](https://github.com/topografya/veri), [v2026.10.0](https://github.com/topografya/veri/tree/v2026.10.0); yaklaşık sınırlar, resmî sınır değildir.
- **Rota hesaplama:** [OSRM](https://project-osrm.org/), ücretsiz kamu demo hizmeti; canlı trafik veya kesintisiz hizmet garantisi yoktur.
- **Harita kitaplığı:** [Leaflet](https://leafletjs.com/), BSD lisansı; yerel dağıtım dosyaları vendor klasöründedir.

Kaynak verilerin erişilebilir olması yeniden dağıtım izni anlamına gelmez. Uygulama mevcut kaynakları okur; bağımsız doğrulanmış yeni veri paketi yayımladığı iddiasında bulunmaz.

## 🤝 İlgili Projeler

| Atlas | Canlı site | Depo |
|---|---|---|
| 🏛️ Gezi Atlası | [Aç](https://cisey.github.io/gezi-atlasi/) | [GitHub](https://github.com/cisey/gezi-atlasi) |
| 🍴 Lezzet Atlası | [Aç](https://cisey.github.io/lezzet-atlasi/) | [GitHub](https://github.com/cisey/lezzet-atlasi) |
| ⛽ Yakıt ve Şarj Atlası | [Aç](https://cisey.github.io/yakit-sarj-atlasi/) | [GitHub](https://github.com/cisey/yakit-sarj-atlasi) |

Diğer çalışmalar: **[cisey.github.io](https://cisey.github.io/)** · Lezzet veri üreticisi: [Local Radar](https://github.com/cisey/local-radar).

## ⚠️ Uyarı ve Gizlilik

Puanlar, çalışma durumları, istasyon özellikleri ve şarj güçleri değişebilir. Kaynak koordinatları işletme girişi olarak doğrulanmış değildir. Gitmeden önce güncel bilgileri kontrol edin. Uygulamanın Google ile resmî bağlantısı yoktur.

Konum izni isteğe bağlıdır. Rota oluştururken başlangıç, varış ve durak koordinatları OSRM'ye gönderilir; harita döşemeleri OSM, kaynak dosyalar GitHub üzerinden alınır. Favoriler, tema ve yolculuk planı cihazda yerel olarak saklanır. Planlar GPS başlangıcı, durak koordinatları ve rota geometrisini içerebilir. Yolculuklar JSON olarak yedeklenebilir; yedek hassas konum içerebilir. Çoklu sekmede isimli kayıtlar Web Locks ile sıraya alınır; aktif plan çakışmasında kullanıcı seçimi gerekir. Konum geçmişi favori deposuna yazılmaz.

## 📚 Proje Hafızası ve Geliştirme

- **[DEVIR.md](DEVIR.md):** Güncel durum, kararlar ve kaldığın yerden devam etme rehberi.
- [STATUS.md](STATUS.md) · [Geçmiş arşivi](docs/archive/STATUS-v0-v17.md): Çalışmalar ve test kanıtları.
- [AGENTS.md](AGENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md): Geliştirme kuralları ve teknik geçmiş.

Güncel geliştirme main üzerinden sürer. Önceki `asama-1-mobil` ve `denetim-paketi-b9e8b94` geçmişleri main'e dahil edilmiş olup kullanıcı kararıyla dallar şimdilik korunmaktadır. Yeni oturumda önce DEVIR okunur; geçmiş yeniden başlatılmaz. Ücretli servis kullanılmaz.

---

Türkiye'yi keşfetmeyi ve yolculuk planlamayı kolaylaştırmak için geliştirildi.
