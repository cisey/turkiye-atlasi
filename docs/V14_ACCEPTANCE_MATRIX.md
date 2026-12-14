# V14 kabul matrisi — 14 Aralık 2026

Geliştirici değerlendirmesi; bağımsız denetim veya canlı yayın onayı değildir.
Taban: d95e33e55f88d6779d840e0a2b262e4e6a67af8a; ek HTTP testi
a7a24ee92eed24c9c2caa3717db6342359644c96 / 252344f7d4501139b096166ec87008129b8db100.
Yalnız sentetik veri. Ücretsiz statik mimari, main ve kaynak atlaslar korunur.

| Bulgu | Sentetik kapsamda durum | Doğrulanmış kanıt | Açık kabul koşulu |
|---|---|---|---|
| V14-001 CI kırılması | Geçti | 49267745280 / 49267753257 / 49267693515 / 49267685108 başarı | Yeni commitlerde regresyon yok |
| V14-002 V4 split view | Geçti | 49267753257, cold/warm/başka il cache durumları | Üretim okuyucusu seçimi |
| V14-003 şema/descriptor | Geçti | 49267753257, 10 Python ve Node | Gerçek adaptörler ayrı |
| V14-004 byte ve dizin sınırı | Kısmi | 49269821116, 200k UTF8/NFD ve 49269138125 parçalı arama | Toplam paket bütçesi, 200k sözleşmenin matematiksel üst sınırı veya overflow fallback; parçalı HTTP yeni gate |
| V14-005 favori devamlılığı | Kısmi | 49267745280 V1/V2 HTTP ve 49267693515 izole redirect onayı | V3 ile gerçek favori entegrasyonu, koordinat ve snapshot doğruluğu |
| V14-006 sürüm güveni | Kısmi | 49267753257 ve 49267693515 bağımsız test pinleri | Güvenilir üretim pin kaynağı, monotonic sürüm ve açık rollback politikası |
| V14-007 JSON | Geçti (V14 okuyucuları) | Dört CI49267745280/49267753257/49267693515/49267685108 | V1/V2 ayrı; sayı/Unicode canonicalization tüm dillerde eşdeğerlik iddiası yok |
| V14-008 Unicode | Geçti (tanımlı testler) | 49267745280 ve 49269821116 | Runtime Unicode sürümü ve normalization parity |
| V14-009 disk | Kısmi | 49259407244, 49259889400 ve 49269590185 | 200k+200k paired disk stress, toplam depolama, retention/GC, hostile FS ve güç kaybı garantisi yok |
| V14-010 ağ/cache | Kısmi | 49267745280 V3 timeout, dedup/LRU, abort | V4 timeout, farklı ağ ve cihaz; discovery CPU bütçesi |
| V14-011 sayfalama | Kısmi | 49269590159 Chromium/WebKit 500 byte-packed ve SVG | Üretim keşif ekranı, gerçek erişilebilir harita, cihaz |
| V14-012 genel arama/rota | Kısmi | 49266070455 ve 49269821116 | Prefix dışında token/substring; gerçek harita; 200k tam ranking, gerçek sürüş erişimi ve provider kalibrasyonu |
| V14-013 CI/depo | Kısmi | Son başarılı iş akışları, read-only sentetik CI | Branch protection, PR/main trigger kapsamı, otomasyon başarısızlıkları, artifact politikası |

Ölçümler: 49269821116/job151584922183 UTF8 200k, 512 codepoint,
483706591 B ana veri, 236503 B il dizini, 427089 B ilk açılış.
job151584921723 NFD 200k, 382995430 B ana veri, 376254 B ilk açılış;
arama dizini 835974 B -> 4304 B başlangıç + 15 block, 3572 name pages,
max259352 B, discovery toplam955901718 B, RSS2999932 KiB,
build61.299s/verify61.348s. Bu uç durum dağıtım onayı değildir.
299 Python = 198 data + 69 geo + 14 lifecycle + 10 V4 + 8 discovery,
ayrı koşular; aynı testin tekrarlarını toplam olarak sayma. Fiziksel telefon yok.

## Öncelikli kalan işler

1. Bütün ilişkili paketler için **tek toplam yayın bütçesi** ve fail-closed kontrol:
   data + discovery + lifecycle + güvenilir manifest + shell + saklanan sürümler.
   Şimdiki V3 disk 512 MiB/10000 dosya, paired disk 512 MiB/10000 dosya;
   discovery bu birleşik store'a bağlı değil. Unicode uç senaryosu 1.338 GB
   data+discovery ile bu sınırı aşar. Sessiz kayıt kaybı veya ad kısaltma yok.
2. V3 il dizini üst sınırını geçerli record schema ile kanıtla veya sürümlü
   fallback tasarla; identity lookup ve V4 descriptor uyumunu koru.
3. Güvenilir pin/rollback, append-only lifecycle ve favori entegrasyonu.
4. V4 ağ/cache ve CI/branch protection eksiklerini kapat; gerçek kullanıcı
   kabuğu için bütünleşik sentetik test.
5. Bağımsız tekrar denetim; C-003/C-004 için koşullu kararın yeniden incelenmesi.

V14: 5 bulgu sentetik kapsamda geçti, 8 kısmi. **Tam kabul yok.**
V15 izin/veri kalitesi çalışması için kaynak alanı kökeni ve koşulları ayrıca
doğrulanmalı; V16 gerçek pilot ve yayın kilidi değişmez.
