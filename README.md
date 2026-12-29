# Türkiye Atlası

**Kod lisansı:** [MIT](LICENSE), yalnızca `cisey` tarafından yazılan özgün kodu kapsar. Kaynak atlas kayıtları, harita ve sınır verileri ile üçüncü taraf bileşenler kendi koşullarına tabidir.

**Gezilecek yerleri, yemek molalarını, akaryakıt ve şarj duraklarını tek haritada bul.**

Türkiye Atlası, üç ayrı atlasın verilerini bir araya getiren ücretsiz bir keşif ve otomobil yolculuğu planlayıcısı. Telefonda ve masaüstünde tarayıcıdan çalışır; hesap veya API anahtarı gerekmez.

🌐 **Canlı site:** [https://cisey.github.io/turkiye-atlasi/](https://cisey.github.io/turkiye-atlasi/)

## Nereden başlamalı?

- **Keşfet:** İlini seç, gezi, yemek, yakıt veya şarj sonuçlarına bak. Mekân adı, ilçe, kategori veya markaya göre ara. Arama, yüklenen kayıtları tarar.
- **Yolculuk:** Başlangıç ve varışı seçip rotayı oluştur. Yol boyunca nerede durabileceğini liste ve sokak haritasında gör. **Geçilen iller ve km aralıkları** bölümünde bir ili açınca yalnız o ilin geçilen ilçeleri görünür.
- **Favoriler:** Sık kullandığın yerleri kaydet. **Yolculuklarım** bölümünde ise planlarını ayrı ayrı adlandırıp saklayabilirsin.

## Yolculuğu planla ve paylaş

1. **Rotanı karşılaştır.** Önerilen araç rotasını OSRM hesaplar. **Otoyoldan kaçın** düğmesine basarsan Valhalla ayrı bir rota arar. Doğrulanabilir sonuç gelmezse mevcut rota korunur.
2. **Duraklarını seç.** Mekân kartındaki **+** düğmesiyle durak ekle, sıralarını ve mola sürelerini düzenle. Önerilen rota için duraklarla yeniden hesaplama yapılabilir. Otoyoldan kaçınma seçiliyken duraklar korunur, ancak duraklı rota ve istasyon sapması yeniden hesaplanmaz.
3. **Yapay zekâya sor.** Sonuçlardan filtrelenmiş adayları veya Duraklarım bölümünden seçtiğin durakları hazır bir soruyla birlikte kopyala. Dört seçenek var: mantıklı duraklar, çocukla mola, karşılaştırma ve yakıt planı. İstersen ek istek yaz veya Markdown indir. Atlas veriyi yapay zekâya otomatik göndermez.
4. **Yakıt duraklarını planla.** Marka, depo ve menzil alanları boş başlar. Belirli bir marka yazabilir veya **Marka fark etmez** seçebilirsin. Marka ya da plan için gerekli menzil bilgileri boşsa, kopyalanan metin yapay zekâdan önce bunları sormasını ister. Örneğin tam dolu 600 km ve 120 km pay, 480 km tahmini üst sınır verir. İstasyonun açık olduğunu ve doğru yol yönünden erişimi doğrula.
5. **Duraklarımı paylaş** seçtiğin durakları sırayla ve harita bağlantılarıyla, yapay zekâ sorusu olmadan hazırlar.

Masaüstünde Yolculuk haritası otomatik açılır ve kartlar geniş ekranda altında iki sütunda dizilir. Mobil görünümde haritayı ihtiyaç olduğunda açabilirsin.

## Kayıtlarını başka cihaza taşı

Yolculuklar ve favoriler tarayıcıda saklanır; aynı Chrome veya Google hesabıyla otomatik eşitlenmez.

- **Yolculuklar:** Planı adlandırıp kaydet. **Yolculuklarım → Yolculukları yedekle (JSON)** ile dosyayı al. Diğer cihazda **Yedekten ekle** ile aç.
- **Favoriler:** Favoriler ekranındaki yedekleme ve geri yükleme seçeneklerini kullan.

## Kaynaklar ve önemli sınırlar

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

## Geliştirme

Uygulama GitHub Pages üzerinde statik olarak, `main` dalından yayımlanır. [`index.html`](index.html) giriş noktasıdır; aktif arayüz [`yerel-atlas.html`](yerel-atlas.html) dosyasındadır.

**[Bağımsız denetim düzeltmeleri](docs/AUDIT_FOLLOWUP_20261226.md)** · **[Güncel devir notları](DEVIR.md)** · [Çalışma geçmişi](STATUS.md) · [Geliştirme kuralları](AGENTS.md) · [Mimari](ARCHITECTURE.md) · [Yol haritası](ROADMAP.md) · [GitHub Actions](https://github.com/cisey/turkiye-atlasi/actions)

- [Atlas ailesi tasarım sistemi v1](docs/ATLAS_DESIGN_SYSTEM.md) — ortak tema, tipografi ve bileşen ölçüleri.
