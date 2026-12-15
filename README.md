# Türkiye Atlası

Türkiye'yi keşfetmek ve otomobille yolculuk planlamak için mobil öncelikli, ücretsiz web uygulaması. Gezi, yemek, akaryakıt ve şarj kayıtlarını tek arayüzde birleştirir; kaynak atlaslar bağımsız kalır.

**[Türkiye Atlası'nı aç](https://cisey.github.io/turkiye-atlasi/)** · [Diğer projeler](https://cisey.github.io/)

## Özellikler

- **Keşfet:** il ve atlas seçimi, yüklenen kayıtlarda arama, ilçe/kategori/marka filtreleri, kaynak puan ve yorum sayıları, Müzekart ve uygun sıralama seçenekleri.
- **Yolculuk:** başlangıç ve varış seçimi, OSRM rota alternatifleri, güzergâha yakın mekânlar, il ve ilçe kapsamı, renkli harita işaretçileri, durak sıralama ve yeniden rota hesabı.
- **Duraklarım:** ziyaret ve mola süreleri, tahmini toplam süre, kaynak mekân bağlantısı ve Google Haritalar rota bağlantıları.
- **Akaryakıt ve şarj:** marka/ağ, istasyon özellikleri, yaklaşık araç erişimi, kaynak AC/DC ve güç filtreleri.
- **Favoriler:** tarayıcıda saklanan kaynak referansları, JSON yedekleme ve kesin eşleşme ile sürüm taşıma.
- **Mobil kullanım:** açık/koyu tema, PWA kurulum ve güncelleme, soldan açılan menü, diğer atlaslara bağlantılar, sade kaynak footer'ı.

## Diğer atlaslar

| Uygulama | Kaynak depo |
|---|---|
| [Gezi Atlası](https://cisey.github.io/gezi-atlasi/) | [gezi-atlasi](https://github.com/cisey/gezi-atlasi) |
| [Lezzet Atlası](https://cisey.github.io/lezzet-atlasi/) | [lezzet-atlasi](https://github.com/cisey/lezzet-atlasi) |
| [Yakıt ve Şarj Atlası](https://cisey.github.io/yakit-sarj-atlasi/) | [yakit-sarj-atlasi](https://github.com/cisey/yakit-sarj-atlasi) |

Lezzet veri üreticisi: [Local Radar](https://github.com/cisey/local-radar). Kaynak depolar salt okunur kullanılır; ücretli servis yoktur.

## Veri kaynakları ve kullanım sınırları

Google Maps puanları ve yorum sayıları mevcut Gezi ve Lezzet Atlası verilerinden okunur; doğrudan Google sorgusu yapılmaz. İl/ilçe sınırları [Topografya](https://github.com/topografya/veri) v2026.10.0, © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright) (ODbL). Rota: [OSRM](https://project-osrm.org/); harita kitaplığı: Leaflet 1.9.4 ([BSD lisansı](vendor/LEAFLET-LICENSE.txt)).

Rota yakınlığı kuş uçuşu tahminidir; istasyon erişimi, kaynak konumu ve işletme girişleri bağımsız doğrulanmış değildir. Şarj gücü tahmini olabilir; soket standardı kaynakta yoktur. Favoriler yerel depolamada, yolculuk planı oturum belleğinde tutulur. Çevrimdışı PWA yalnız uygulama kabuğunu kapsar. [Kaynak envanteri](docs/contracts/existing-sources-v1.json).

## Güncel durum — 15 Aralık 2026

Aktif bakım ve GitHub Pages yayın dalı: **main**. Ana uygulama: [yerel-atlas.html](yerel-atlas.html). Main birleştirmesi c263383d için Pages, veri/Python, coğrafi sınır ve mobil iskelet testleri başarılı. Sonraki değişiklikler ve doğrulama durumu DEVIR.md'de kayıtlıdır; fiziksel Android kontrolleri kullanım sırasında yapılır.

`asama-1-mobil` ve `denetim-paketi-b9e8b94` geçmişleri main'e dahil edilmiştir. Kullanıcı kararıyla iki dal şimdilik korunur; geliştirmeler main üzerinden sürer.

## Proje hafızası ve devir rehberi

**[DEVIR.md — kaldığın yerden devam et](DEVIR.md)** · [STATUS.md — ilerleme](STATUS.md) · [Tam geçmiş arşivi](docs/archive/STATUS-v0-v17.md)

- [AGENTS.md](AGENTS.md): çalışma kuralları.
- [ROADMAP.md](ROADMAP.md): tarihsel aşamalar ve kabul koşulları.
- [ARCHITECTURE.md](ARCHITECTURE.md): teknik tasarım ve veri sözleşmesi.

Yeni oturumda önce DEVIR.md okunur; Aşama 0'a yeniden başlanmaz. Kullanıcı hatırlatmadan önemli değişiklikler kaydedilir. Yeni özellik yerine gerçek kullanımda karşılaşılan hatalar önceliklidir.
