# Türkiye Atlası

**Dil / Language:** [Türkçe](#tr) | [English](#en)

---

<a id="tr"></a>

## Türkçe

**Kod lisansı:** [MIT](LICENSE), yalnızca `cisey` tarafından yazılan özgün kodu kapsar. Kaynak atlas kayıtları, harita ve sınır verileri ile üçüncü taraf bileşenler kendi koşullarına tabidir.

**Gezilecek yerleri, yemek molalarını, akaryakıt ve şarj duraklarını tek haritada bul.**

Türkiye Atlası, üç ayrı atlasın verilerini bir araya getiren ücretsiz bir keşif ve otomobil yolculuğu planlayıcısı. Telefonda ve masaüstünde tarayıcıdan çalışır; hesap veya API anahtarı gerekmez.

🌐 **Canlı site:** [https://cisey.github.io/turkiye-atlasi/](https://cisey.github.io/turkiye-atlasi/)

### Nereden başlamalı?

- **Keşfet:** İlini seç, gezi, yemek, yakıt veya şarj sonuçlarına bak. Mekân adı, ilçe, kategori veya markaya göre ara. Arama, yüklenen kayıtları tarar.
- **Yolculuk:** Başlangıç ve varışı seçip rotayı oluştur. Yol boyunca nerede durabileceğini liste ve sokak haritasında gör. **Geçilen iller ve km aralıkları** bölümünde bir ili açınca yalnız o ilin geçilen ilçeleri görünür.
- **Favoriler:** Sık kullandığın yerleri kaydet. **Yolculuklarım** bölümünde ise planlarını ayrı ayrı adlandırıp saklayabilirsin.

### Yolculuğu planla ve paylaş

1. **Rotanı karşılaştır.** Önerilen araç rotasını OSRM hesaplar. **Otoyoldan kaçın** düğmesine basarsan Valhalla ayrı bir rota arar. Doğrulanabilir sonuç gelmezse mevcut rota korunur.
2. **Duraklarını seç.** Mekân kartındaki **+** düğmesiyle durak ekle, sıralarını ve mola sürelerini düzenle. Önerilen rota için duraklarla yeniden hesaplama yapılabilir. Otoyoldan kaçınma seçiliyken duraklar korunur, ancak duraklı rota ve istasyon sapması yeniden hesaplanmaz.
3. **Yapay zekâya sor.** Sonuçlardan filtrelenmiş adayları veya Duraklarım bölümünden seçtiğin durakları hazır bir soruyla birlikte kopyala. Dört seçenek var: mantıklı duraklar, çocukla mola, karşılaştırma ve yakıt planı. İstersen ek istek yaz veya Markdown indir. Atlas veriyi yapay zekâya otomatik göndermez.
4. **Yakıt duraklarını planla.** Marka, depo ve menzil alanları boş başlar. Belirli bir marka yazabilir veya **Marka fark etmez** seçebilirsin. Marka ya da plan için gerekli menzil bilgileri boşsa, kopyalanan metin yapay zekâdan önce bunları sormasını ister. Örneğin tam dolu 600 km ve 120 km pay, 480 km tahmini üst sınır verir. İstasyonun açık olduğunu ve doğru yol yönünden erişimi doğrula.
5. **Duraklarımı paylaş** seçtiğin durakları sırayla ve harita bağlantılarıyla, yapay zekâ sorusu olmadan hazırlar.

Masaüstünde Yolculuk haritası otomatik açılır ve kartlar geniş ekranda altında iki sütunda dizilir. Mobil görünümde haritayı ihtiyaç olduğunda açabilirsin.

### Kayıtlarını başka cihaza taşı

Yolculuklar ve favoriler tarayıcıda saklanır; aynı Chrome veya Google hesabıyla otomatik eşitlenmez.

- **Yolculuklar:** Planı adlandırıp kaydet. **Yolculuklarım → Yolculukları yedekle (JSON)** ile dosyayı al. Diğer cihazda **Yedekten ekle** ile aç.
- **Favoriler:** Favoriler ekranındaki yedekleme ve geri yükleme seçeneklerini kullan.

### Kaynaklar ve önemli sınırlar

| Kaynak atlas | İçerik |
| --- | --- |
| [Gezi Atlası](https://cisey.github.io/gezi/) | Gezi, kültür ve Müzekart bilgileri |
| [Lezzet Atlası](https://cisey.github.io/yemek/) | Yemek mekânları, kaynakta varsa puan ve yorum sayısı |
| [Yakıt ve Şarj Atlası](https://cisey.github.io/akaryakit-sarj/) | Akaryakıt markaları, şarj ağları ve istasyon bilgileri |

- **Rota yakınlığı kuş uçuşudur.** Yolun karşı tarafındaki bir istasyon haritada yakın görünse de araçla sapma daha uzun olabilir. Kaynak koordinatları doğrulanmış giriş noktası değildir; özellikle gitmeden önce giriş, çalışma saati ve şarj bilgilerini kontrol et.
- Rota süreleri tahmindir; canlı trafik içermez. İl ve ilçe geçişleri [Topografya sınır verisi](https://github.com/topografya/veri/tree/v2026.10.0) üzerinden yaklaşık olarak hesaplanır.
- Rota isteğinde seçilen noktalar [OSRM](https://project-osrm.org/) veya, yalnız ilgili düğmeye basıldığında, [Valhalla’nın FOSSGIS demo servisine](https://valhalla.github.io/valhalla/#demo-server) gider. [Valhalla servis bildirimi](https://github.com/valhalla/valhalla/discussions/6624). GPS isteğe bağlıdır; yedekler hassas konum içerebilir.
- Harita © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright), [Leaflet](vendor/LEAFLET-LICENSE.txt) ile gösterilir. İlk açılışta yalnız seçili il ve atlasın sürümü sabitlenmiş kaynak verileri okunur; diğer atlaslar seçilince yüklenir. Harita/rota servisleri kendiliğinden açılmaz; bir kaydın görünmesi benzersiz veya fiziksel olarak doğrulanmış olduğu anlamına gelmez. [Kaynak sürümleri ve ham envanter](docs/contracts/existing-sources-v1.json).
- Uyumlu tarayıcılarda ana ekrana kurulabilir. Uygulama kabuğu çevrimdışı açılabilir; yeni rota, harita döşemeleri ve yeni veri yüklemeleri internet gerektirir.

### Geliştirme

Uygulama GitHub Pages üzerinde statik olarak, `main` dalından yayımlanır. [`index.html`](index.html) giriş noktasıdır; aktif arayüz [`yerel-atlas.html`](yerel-atlas.html) dosyasındadır.

**[Bağımsız denetim düzeltmeleri](docs/AUDIT_FOLLOWUP_20261226.md)** · **[Güncel devir notları](DEVIR.md)** · [Çalışma geçmişi](STATUS.md) · [Geliştirme kuralları](AGENTS.md) · [Mimari](ARCHITECTURE.md) · [Yol haritası](ROADMAP.md) · [GitHub Actions](https://github.com/cisey/turkiye-atlasi/actions)

- [Atlas ailesi tasarım sistemi v1](docs/ATLAS_DESIGN_SYSTEM.md) — ortak tema, tipografi ve bileşen ölçüleri.

---

<a id="en"></a>

## English

**Code license:** [MIT](LICENSE), covering only original code written by `cisey`. Source atlas records, map and boundary data, and third-party components are subject to their own terms.

**Find places to visit, food stops, fuel and charging stops on one map.**

Türkiye Atlası is a free discovery and car journey planner that brings together data from three separate atlases. It runs in the browser on phones and desktops; no account or API key is required.

🌐 **Live site:** [https://cisey.github.io/turkiye-atlasi/](https://cisey.github.io/turkiye-atlasi/)

### Where to start?

- **Discover:** Choose a province and browse sightseeing, food, fuel or charging results. Search by place name, district, category or brand. Search covers the loaded records.
- **Journey:** Choose your start and destination and create the route. See possible stops along the way on the list and street map. In **Provinces passed through and kilometre ranges**, opening a province shows only that province's districts that the route passes through.
- **Favorites:** Save frequently used places. In **My journeys**, you can name and save your plans separately.

### Plan and share your journey

1. **Compare your route.** OSRM calculates the recommended car route. If you press **Avoid motorways**, Valhalla searches for a separate route. If no verifiable result is returned, the existing route is retained.
2. **Choose your stops.** Use the **+** button on the place card to add a stop; edit their order and break durations. The recommended route can be recalculated with stops. When avoiding motorways is selected, stops are retained, but the route with stops and the station detour are not recalculated.
3. **Ask AI.** Copy filtered candidates from results or selected stops from My stops together with a ready-made question. There are four options: sensible stops, a break with children, comparison, and fuel planning. Add an extra request if desired, or download Markdown. The atlas does not automatically send data to AI.
4. **Plan fuel stops.** Brand, tank and range fields start empty. Enter a particular brand or select **Any brand**. If a brand or the range information required for the plan is missing, the copied text asks AI to request that information first. For example, a 600 km full-tank range and a 120 km reserve give an estimated upper limit of 480 km. Verify that the station is open and accessible from the correct direction of travel.
5. **Share my stops** prepares your selected stops in order with map links, without an AI question.

On desktop, the Journey map opens automatically and the cards are arranged below it in two columns on wide screens. On mobile, open the map when you need it.

### Move your records to another device

Journeys and favorites are stored in the browser; they do not automatically sync with the same Chrome or Google account.

- **Journeys:** Name and save the plan. Use **My journeys → Back up journeys (JSON)** to obtain the file. On the other device, open it using **Add from backup**.
- **Favorites:** Use the backup and restore options on the Favorites screen.

### Sources and important limitations

| Source atlas | Content |
| --- | --- |
| [Travel Atlas](https://cisey.github.io/gezi/) | Sightseeing, culture and Müzekart information |
| [Food Atlas](https://cisey.github.io/yemek/) | Food venues, rating and review count if available in the source |
| [Fuel and Charging Atlas](https://cisey.github.io/akaryakit-sarj/) | Fuel brands, charging networks and station information |

- **Route proximity is straight-line distance.** A station across the road may look close on the map but require a longer detour by car. Source coordinates are not verified entrance locations; check the entrance, opening hours and charging information before visiting.
- Route times are estimates and do not include live traffic. Province and district crossings are calculated approximately using [Topografya boundary data](https://github.com/topografya/veri/tree/v2026.10.0).
- Selected points in a route request go to [OSRM](https://project-osrm.org/) or, only when the relevant button is pressed, [Valhalla's FOSSGIS demo service](https://valhalla.github.io/valhalla/#demo-server). [Valhalla service announcement](https://github.com/valhalla/valhalla/discussions/6624). GPS is optional; backups may contain sensitive location data.
- Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), displayed with [Leaflet](vendor/LEAFLET-LICENSE.txt). Initially, only the selected province and atlas's version-pinned source data are read; other atlases load when selected. Map/route services do not open by themselves; a visible record does not mean it is unique or physically verified. [Source versions and raw inventory](docs/contracts/existing-sources-v1.json).
- Can be installed on the home screen in compatible browsers. The application shell can open offline; new routes, map tiles and new data loads require an internet connection.

### Development

The application is statically published from the `main` branch on GitHub Pages. [`index.html`](index.html) is the entry point; the active interface is in [`yerel-atlas.html`](yerel-atlas.html).

**[Independent audit fixes](docs/AUDIT_FOLLOWUP_20261226.md)** · **[Current handover notes](DEVIR.md)** · [Work history](STATUS.md) · [Development rules](AGENTS.md) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [GitHub Actions](https://github.com/cisey/turkiye-atlasi/actions)

- [Atlas family design system v1](docs/ATLAS_DESIGN_SYSTEM.md) — shared theme, typography and component dimensions.
