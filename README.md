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
Geliştirme dalı `asama-1-mobil`: V12 temel sentetik kabuk, V13 kalıcı kimlik ve favori deneyi, V14 200.000 aktif mekân / 400.000 kimlik ölçeği, parçalı veri, ülke çapında prefix araması, coğrafi hücre/rota koridoru ve güvenli yerel sürüm deneyleri. V15'te V3 parçalı okuyucu Keşfet, Favoriler ve Yolculuk ekranlarında opt-in sentetik önizlemeye bağlandı (`?veri=v3`). Çok illi yolculuk, en fazla dört sayfa/1.000 kayıt ve 50 yakınlık sonucu; otomatik koridor geometrik düz çizgiye göre sınırlı aday seçer, gerçek sürüş rotası veya eksiksiz ülke araması değildir. Güncel test ve açık kabul kapıları DEVIR.md'dedir. Gerçek veri yayın kilidi kapalı; ana kabuktaki gerçek olmayan kayıtlar ve deney fixture'ları ayrı. Dot bağımsız denetimi sentetik V14 kilometre taşını koşullu kabul etti; V15 izin/kalite geliştirmesi başlayabilir, üretim kabulü açık. [Denetim kararları ve öncelikler](docs/V14_DOT_DECISIONS.md). `main` ve kaynak atlaslar korunur. Depo public, ücretli servis yok.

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

Sonraki kabul kapısı: tarihsel artifact incelemesi, ilk merge öncesi zorunlu PR kontrolü ve V15 izin/veri kalite hattı. V3 ana okuyucu, V4 deney; gerçek yayın kilidi kapalı.
