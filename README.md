# Türkiye Atlası

Mobil öncelikli, statik, modüler Türkiye keşif ve yolculuk platformu. Mevcut üç uygulamayı değiştirmeden ortak bir harita, arama ve rota arayüzünde birleştirmek hedeflenir.

## 📚 Proje hafızası ve devir rehberi

**[Kaldığın yerden devam et — DEVIR.md](DEVIR.md)** · **[Tüm ayrıntılı çalışma geçmişi — STATUS.md](STATUS.md)**

Başlangıçtan bugüne yapılan işler, commit ve test kanıtları, kararlar, hatalar, çözüm yolları ve sıradaki görevler burada. Her çalışma grubunda kullanıcı hatırlatmadan güncellenir. Kota dolarsa veya model değişirse önce bu iki belgeyi oku.

## Kaynak depolar
- https://github.com/cisey/gezi-atlasi — gezi, kültür, Müzekart
- https://github.com/cisey/lezzet-atlasi — restoranlar, il bazlı veri
- https://github.com/cisey/yakit-sarj-atlasi — akaryakıt ve şarj
- https://github.com/cisey/local-radar — lezzet veri üreticisi; mevcut işleyiş korunacak.

## Güncel durum — 14 Aralık 2026
Geliştirme dalı `asama-1-mobil`: V15 sentetik altyapısı kapatıldı; V16 iki gerçek müze inceleme hattı doğrulandı, fiziksel konum/giriş 0/2. V17 ilk yayın dışı 24 müze adayını işledi (21 inceleme adayı, 3 kategori karantinası, 0 doğrulanmış pin/yayın). [Bağımsız V16 denetim kararları](docs/V17_DOT_DECISIONS.md). V3 ana okuyucu, V4 deney; `main` ve kaynak atlaslar korunur, üretim veri kilidi kapalı ve ücretli servis yok.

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
