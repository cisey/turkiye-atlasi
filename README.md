# Türkiye Atlası

Mobil öncelikli, statik, modüler Türkiye keşif ve yolculuk platformu. Mevcut üç uygulamayı değiştirmeden ortak bir harita, arama ve rota arayüzünde birleştirmek hedeflenir.

## Kaynak depolar
- https://github.com/cisey/gezi-atlasi — gezi, kültür, Müzekart
- https://github.com/cisey/lezzet-atlasi — restoranlar, il bazlı veri
- https://github.com/cisey/yakit-sarj-atlasi — akaryakıt ve şarj
- https://github.com/cisey/local-radar — lezzet veri üreticisi; mevcut işleyiş korunacak.

## Güncel durum — 14 Aralık 2026
`asama-1-mobil` geliştirme dalında V12 sentetik keşif, harita, favori, yolculuk ve rota sözleşmesi prototipi bulunur. Gerçek veri yayını kapalıdır; iki ilde 6 sentetik kayıt vardır. Carbon'un bağımsız denetimi V11 için koşullu prototip geçişi, gerçek üretim için kaldı kararı vermiştir. V12 düzeltmeleri sürüm kurtarma, favori onarım yedekleri, rota doğrulaması ve CI kapsamını hedefler. `main` ve mevcut atlaslar değiştirilmemiştir. Depo public; ücretli servis kullanılmaz.

## Dosyalar
- `AGENTS.md`: sonraki kodlama modelinin çalışma kuralları
- `ROADMAP.md`: aşamalar ve kabul koşulları
- `ARCHITECTURE.md`: teknik tasarım ve veri sözleşmesi taslağı
- `STATUS.md`: ilerleme kaydı
- `DEVIR.md`: kullanıcı ve sonraki model için başlangıç talimatı

Sonraki iş: kalıcı kimlik kayıt defteri ve ölçeklenebilir paketleme tasarımı. Kaynak depolara yazma veya izinsiz veri kopyalama yok.
