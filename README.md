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

## Güncel durum — 15 Aralık 2026

**[Canlı Türkiye Atlası](https://cisey.github.io/turkiye-atlasi/)** · Ana uygulama: [yerel-atlas.html](yerel-atlas.html).

Keşfet, Yolculuk ve Favoriler; mevcut üç kaynak atlasın sabit sürümlerini kullanır. OSRM rota ve durak planı, Leaflet harita, şarj türü/güç filtresi ve PWA kabuğu mevcuttur. Ücretli servis yok; kaynak depolar salt okunur. Gerçek Android kullanımında karşılaşılan sorunlar hedefli biçimde düzeltilir. Main birleştirmesi hazırlanmıştır; Pages yayın dalı değişikliği ve eski dalların kaldırılması ayrıca doğrulanmalıdır. Önceki geliştirme ve denetim kayıtları DEVIR ve STATUS arşivinde korunur.

## Dosyalar
- `AGENTS.md`: sonraki kodlama modelinin çalışma kuralları
- `ROADMAP.md`: aşamalar ve kabul koşulları
- `ARCHITECTURE.md`: teknik tasarım ve veri sözleşmesi taslağı
- `STATUS.md`: ilerleme kaydı
- `DEVIR.md`: kullanıcı ve sonraki model için başlangıç talimatı

Güncel görev ve test kanıtı DEVIR.md / STATUS.md'dedir.

## Kullanım ve kaynaklar

Uygulama mevcut kaynak dosyalarından okur; Google puanları ve yorum sayıları kaynak atlaslardan gelir. Harita bağlantıları kaynak kimliğini öncelikli kullanır; koordinat veya yol erişimi doğrulanmış giriş anlamına gelmez. Favoriler tarayıcıda saklanır, yolculuk oturumluk. OSRM ve OSM çevrimiçi hizmetlerdir; çevrimdışı PWA yalnız kabuğu kapsar. [Kaynak envanteri](docs/contracts/existing-sources-v1.json) · [DEVIR](DEVIR.md).
