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
| V14-004 byte ve dizin sınırı | Kısmi | 49269821116, 200k UTF8/NFD ve 49269138125 parçalı arama | 49272785338 contract: toplam yerel paket bütçesi ve matematiksel il dizini üst sınırı; 49270576504 parçalı HTTP geçti. Birleşik HTTP/export ve gerçek şema ayrı |
| V14-005 favori devamlılığı | Kısmi | 49274669562 ortak bundle; 49278443112 ve 49279028331 legacy bridge iki motor PASS | Tam lifecycle, gerçek ortak kabuk geçişi ve üretim güveni ayrı |
| V14-006 sürüm güveni | Kısmi | 49267753257 ve 49267693515 bağımsız test pinleri | Yerel bundle CAS + history + ledger high-water 49272785338 contract geçti; güvenilir üretim pin kaynağı ve dağıtım ayrı |
| V14-007 JSON | Geçti (V14 okuyucuları) | Dört CI49267745280/49267753257/49267693515/49267685108 | V1/V2 ayrı; sayı/Unicode canonicalization tüm dillerde eşdeğerlik iddiası yok |
| V14-008 Unicode | Geçti (tanımlı testler) | 49267745280 ve 49269821116 | Runtime Unicode sürümü ve normalization parity |
| V14-009 disk | Kısmi | 49259407244, 49259889400 ve 49269590185 | Yerel bundle 512MiB/768MiB toplam ve eski sürüm koruma testleri geçti; 200k+200k disk-scale geçti; retention/GC, hostile FS ve güç kaybı açık |
| V14-010 ağ/cache | Kısmi | 49267745280 V3 timeout, dedup/LRU, abort | V4 timeout/LRU/abort Node geçti, CI49273074451 browser geçti; farklı ağ ve cihaz; discovery CPU bütçesi |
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

1. Bütün ilişkili paketler için **tek toplam yerel bundle bütçesi** ve fail-closed kontrol:
   data + discovery + lifecycle + güvenilir manifest + shell + saklanan sürümler.
   Şimdiki V3 disk 512 MiB/10000 dosya, paired disk 512 MiB/10000 dosya;
   Yeni bundle 512 MiB/10000 dosya, saklanan toplam 768 MiB/20000 dosya,
   discovery/lifecycle/data/shell/ledger ortak doğrulama. Unicode uç senaryosu
   1.338 GB data+discovery reddedilir. Sessiz kayıt kaybı veya ad kısaltma yok.
   HTTP export kodlandı: bağımsız aday pin + verified bundle allowlist, salt yeni release dizini, private ledger ve yerel manifest/pointer dışarıda. CI geçici HTTP; gerçek yayın yok.
2. V3 il dizini: mevcut record sözleşmesinde 2278 B azami satır, tam sayfada
   en az 114 kayıt, 16 grup ve 200k kayıtla en çok 1786 sayfa, muhafazakâr
   245913 B dizin <262144 B. 49272785338 contract geçti. Gerçek şema değişirse
   hesap yeniden yapılmalı; V4 descriptor uyumu korunmalı.
3. Yerel pin/CAS ve rollback high-water hazır; ortak HTTP shell pinleri build-time verified bundle'dan, private ledger dışarı çıkmadan export ve sentetik favori akışı kodlandı. Yeni test sonuçları ve mevcut V1/V2 geçişi açık.
4. V4 ağ/cache CI sonucunu doğrula; CI/branch protection eksiklerini kapat;
   gerçek kullanıcı kabuğu için bütünleşik sentetik test.
5. Bağımsız tekrar denetim; C-003/C-004 için koşullu kararın yeniden incelenmesi.

V14: 5 bulgu sentetik kapsamda geçti, 8 kısmi. **Tam kabul yok.**
V15 izin/veri kalitesi çalışması için kaynak alanı kökeni ve koşulları ayrıca
doğrulanmalı; V16 gerçek pilot ve yayın kilidi değişmez.

## 14 Aralık ek kabul kanıtı

- 49270576504 tüm işler başarı; SEGMENTED DISCOVERY HTTP PASS Chromium/WebKit.
- 49272785338 contract/job151595069210: 10 test başarılı; yeni local bundle,
  bütçe, bağımsız aday pin, expected pointer CAS, rollback only history,
  ledger geçmişi geri almayla kısalmaz, dosya/işlem hatası. Büyük disk işi/job151595154149 başarı; 208742185 B, 5557 dosya; iki sürüm 216221918 B; build32.18s, publish53.07s, active16.237s, rollback1.837s, RSS1954292 KiB.
- 49273074451: V4 ağ/önbellek descriptor/job151596068579 geçti, browser geçti.
- 309 Python (önceki 299 + 10 ayrı bundle testi), tek koşu değil.

## Ortak sentetik önizleme

- `experiments/v14-bundle/preview_export.py`: tam doğrulanmış bundle'dan izinli shell ve üç veri dizini; ledger/local manifest/pointer dışarıda, yeni immutable release yoluna staged rename; no deploy.
- `bundle-demo.html/js`: aynı pinned data release üzerinden arama adayı + lifecycle active doğrulaması; koordinat, ad, tür, il/ilçe ve release snapshot; ayrı localStorage anahtarı; explicit redirect/metadata review, CAS + Web Locks; retired/unknown korunur. Eski V1/V2 anahtarlarına dokunulmaz.
- `preview_fixture.py`, `test_preview_export.py`, `preview-browser.cjs`: iki sürümle arama→favori→yeni sürüm, değişen koordinat, redirect, tombstone, mixed root, cross-tab, no ledger HTTP. CI sonuçları STATUS'ta.
- Bu, bağımsız güven kaynağı olan production deployment veya eski gerçek favorilerin migration'ı değildir; same-origin shell güven varsayımı, rollback policy for browser, gerçek cihaz ve V15 izin kapısı ayrı.

## 14 Aralık — bütünleşik sonuç ve CI kapsamı

- 49274669562: contract 151601615154 (13 Python, OK), integrated-browser 151601738297 (Chromium/WebKit PASS), disk-scale 151601738471 (200.000 aktif + 200.000 pasif, 208742185 B, 5557 dosya, saklanan 216221918 B, rollback 1.293 s) doğrulandı. Ayrı test kümeleri toplam 312; tekrar koşular dahil değil. V14-005/006 için izole sentetik entegrasyon geçti, eski uygulama geçişi ve üretim güveni açık.
- Dört V14 workflow artık `main` hedefli PR ve ilgili `main` push değişikliklerini kapsar; otomatik iptal yalnız geliştirme dalı push için. 505540b, d4a75ce, 8242ed4, a0ae3cb. Yeni push CI 49276197929, 49276206451, 49276215765, 49276222537 başladı; sonuç ve gerçek PR tetiklemesi henüz doğrulanmadı. Branch protection kurulmadı.
- **Favori geçişi kimlik kapısı:** V14 `scale_preview.generate` sıralı sentetik ID üretir. V2 ile aynı `synthetic:place:` biçimi, aynı kimlik evreni veya aynı mekân kanıtı değildir. V1/V2 localStorage ve ayrı lifecycle deneyi korunur. Açık, doğrulanmış kaynak release + kimlik evreni + hedef release + kimlik eşleme kanıtı olmadan otomatik aktarım yasaktır. Ad, koordinat yakınlığı veya ID biçimi tek başına eşleme kanıtı değildir. Eski V1 release-bound eşleme ve V2 kayıt defteri ilişkileri doğrulanmalı; eşleşmeyenler eski listede kalmalı, değişen hedef için açık inceleme, tüm kaynak ve hedef snapshot'ları için CAS/sekme kilidi, kota ve çakışma testleri gerekir. V14 fixture'ları mevcut favori evrenini temsil etmez. Gerçek geçiş kodu bu adımda eklenmedi.

## CI kapsamı takip sonucu — 14 Aralık 2026
49276197929 (3/3), 49276206451 (2/2), 49276215765 (4/4), 49276222537 (3/3): bütün 12 görev success. Bu push regresyonudur; gerçek PR/main tetiklemesi veya zorunlu dal koruması kabulü değildir. 312 ayrı Python testi sayısına tekrar koşuları eklenmez.

## Favori geçişi — çevrimdışı köprü (14 Aralık)
[sabit fixture köprüsü](FAVORITE_BRIDGE.md) eklendi: V1/V2 exact snapshot + V13 ledger alias, bağımsız yeniden üretilen V3 hedefi, 5 review + 1 retain. Sıralı ID evreni ve rehashed foreign target reddi. CI49277754396 Python adımı ve 10k/200k baseline başarılı; bütün koşu ve test sayısı logu bekliyor. V14-005 kısmi: gerçek storage migrasyonu, unknown-district/lifecycle kapsamı, browser ve CAS/kota/çakışma testleri açık.

## Favori köprüsü ikinci adım
49277754396 tam success, job151612321089 log 208 Python OK; toplam322 ayrı Python. İzole browser review ve explicit coverage (6 aktif=5 projected+1 unresolved) kodlandı; eski kaynak/target CAS, Web Locks, ayrı key, tekrar doğrulama, duplicate/iptal/kota testleri. CI49278443112 in_progress. Gerçek eski uygulama entegrasyonu, tam lifecycle ve production pin hâlâ açık, V14-005 kısmi.

## Favori köprüsü üçüncü adım — doğrulandı
49278443112/job151614681605 ve 49279028331/job151616681033 tamamı success, her iki motor loglarında FAVORITE BRIDGE HTTP PASS; son koşuda busy-lock ve unrelated-target dahil. 322 doğrulanmış Python değişmedi. V14-005 kısmi; 5 geçti/8 kısmi değerlendirmesi korunur. Kullanıcı Dot bağımsız denetimini önerdi; yeni denetim raporu henüz yok. V15 geçişi bağımsız değerlendirmeye tabi.

## V15 geçiş kararı — kullanıcı onayı
V14 sentetik kilometre taşı koşullu kapatıldı, ürün/yayın kabulü değil. 5 scoped pass / 8 kısmi açık; [Dot kararları](V14_DOT_DECISIONS.md). V15 izin/kalite geliştirmesi başladı. D-01 tarihsel artifact ve D-06 ilk merge kontrolü açık. Kaynak atlaslar ve yayın kilidi korunur.
