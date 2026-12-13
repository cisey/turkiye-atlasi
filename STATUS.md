# Durum kaydı — 2026-12-13

- [x] Modüler birleşim kararı ve başlangıç planı.
- [x] Yeni özel GitHub deposu ve yazma yetkisi doğrulandı.
- [x] Altı başlangıç dosyası depoda okunarak doğrulandı; yeniden yükleme gereksiz.
- [x] Aşama 0: kaynak envanteri tamamlandı; açık doğrulama ve yayın engelleri raporda.
- [x] Aşama 1: boş/sentetik mobil iskelet.
- [ ] Aşama 2–9: ROADMAP.md.

Denetim commit: 1c97d9af599fa8962a27ca442ef2115f4e5beee7.
Değişen dosyalar: docs/SOURCE_AUDIT.md ve STATUS.md.
Test: beş kaynak JSON dosyası ayrıştırıldı; kayıt sayısı, alanlar, id varlığı/tekrarı ve kaba koordinat kutusu ölçüldü. Rapor tekrar okunarak doğrulandı (blob 3aeed54d7235f5330727dfc7d7e07d00698d2489).
Engeller: Google kaynaklı alanların yeniden kullanım kısıtları, istasyonlarda kararlı id yokluğu; kaynak commit SHA, byte boyutları, tüm iller ve lisans/servis denetimi bekliyor. Kaynak depolara yazılmadı; kod, üretim veri aktarımı ve yayın yok. Dokümantasyon küçük değişiklik olduğu için main dalına kaydedildi.
İkinci alt adım commit: 9ec8926893a6c434b917bae40bfc00108924b943. Dört kaynak main SHA doğrulandı; LICENSE ve README köken beyanları kontrol edildi; alan bazlı ihtiyatlı yayın matrisi ve OSM/OSRM/Google politika bağlantıları rapora eklendi. Önceki blobların bu SHA'larla eşleşmesi henüz test edilmedi. Üretim verisi aktarılmadı.
Sıradaki tek iş: sabit commit üzerinden JSON byte/kayıt ölçümü, il sayımı ve istasyon kimlik/tekrar denetimi. Kullanıcıdan şimdilik işlem gerekmiyor.

Üçüncü alt adım commit: 0b6eda468facaceb9baca420f1bc6b1cae4873d6. Beş sabit ref/blob eşleşmesi ve UTF-8 boyutu doğrulandı; 37.994 kayıt, yakıtta 1 tam tekrar, gezi çapraz id çakışması 0. Kalıcı istasyon kimliği yaklaşımı belgelendi. 81 il bağımsız sayımı ve köken izinleri açık. Sonraki tek iş (önceki sıradaki işin yerine): özet üreten kaynak denetim betiği ile il sayımı ve köken kapılarını tamamla. Kaynaklara yazılmadı.

Dördüncü alt adım: 76415df14affdb050863154701c350079b6aacd3. scripts/audit_lezzet.py eklendi; yerel sentetik testler (geçerli veri, tekrar ve hatalı koordinat, bozuk JSON) 3/3 geçti. GitHub dosyası içerik eşitliği doğrulandı. Gerçek 81 il üzerinde çalıştırılmadı; il adlarının resmi listeyle eşleşmesi ayrıca gerekli. Kaynaklara yazılmadı. Sıradaki tek iş: sabit kaynak commit'i salt okunur checkout eden manuel Actions denetimi oluştur ve gerçek raporu al. Lisans kapısı açık; yayın yok.

Beşinci alt adım: 6584554faad81bcd0e45598f8f170df918787819. .github/workflows/source-audit.yml oluşturuldu ve tekrar okunarak içerik eşitliği doğrulandı. Manuel tetikleme, salt okunur contents izni, sabit Lezzet commit, sparse checkout, 10 dakika timeout, özet ve hata kodu. Workflow çalıştırma eylemi mevcut GitHub aracında yok; gerçek Actions testi henüz yapılmadı. Kullanıcı Actions > Kaynak veri denetimi > Run workflow (main) ile bir kez başlatmalı. Kaynak depo özel ise checkout erişimi ayrıca çözülmeli; sır eklenmedi. Sonraki tek iş: gerçek run sonucunu incele ve rapora kaydet. Kaynaklara yazılmadı, yayın yok.

Altıncı alt adım: b17077af70f5c77c86c82ca71c798a32eb5c6a41. Actions run 49116025867 logları doğrulandı: checkout başarılı, 81 il, 174276 kayıt, 90010199 byte, 7 tekrar, 6 koordinat sorunu, errors boş. Exit 1 kalite kapısı doğru çalıştı; gerçek veri testi temiz değil. Sonraki tek iş: tanı modunda dosya ve satır indekslerini raporla, resmi il listesi doğrula; kaynaklara yazma. Aşama 0 açık.

Yedinci alt adım: e6b874d426ab334793e896324d506750f8674d4f. Denetim betiği tekrarların ilk ve sonraki dosya/0 tabanlı I dizisi indeksini, koordinat sorunlarının dosya/indeksini raporlar. Kaynak içerik loglanmaz. Yeni sürüm gerçek Actions testi bekliyor; resmi il listesi kontrolü henüz eklenmedi. Kullanıcı yeni main üzerinden Run workflow başlatmalı (eski run rerun değil). Kaynaklar değişmedi.

Sekizinci alt adım: 42f06631cecbe03655ecafb6effc95b71e9d73c9. Run 49116866400 gerçek loglarından tanı modu doğrulandı; 7 tekrar Gaziantep/Kilis arasında, 6 koordinat sorunu Antalya, Bitlis, Gaziantep, Sakarya, Şanlıurfa, Van. Dosya/indeksler raporda. Exit 1 beklenen kalite sonucu; kaynaklara yazılmadı. Sonraki tek iş: resmi il etiketi karşılaştırması ve Aşama 0 kabul koşulları/izin kapılarının değerlendirilmesi. Tekrar çalıştırma gerekmiyor.

Dokuzuncu alt adım: 91e4c3db668c391e2432bd3a63758ed0f66c2464 (il etiketi kontrolü), 058f24cde5ddc0d4e55b578d0417f349fdfca599 (envanter kapanışı). Yeni il kontrolü gerçek koşuda denenmedi; resmi liste bağımsız doğrulanmadı. İzin ve doğruluk kapıları kapalı. Aşama 0 envanteri tamamlandı; Aşama 1 yalnız boş/sentetik veriyle başlayabilir. Sonraki tek iş: mobil HTML/CSS kabuğu ve test altyapısı. Kaynaklar değişmedi; yayın yok.

Aşama 1 ilk adım: asama-1-mobil dalında index.html, kesfet.html, yolculuk.html, favoriler.html, css/ortak.css, js/tema.js, tests/test_shell.py (e66153ed0bb699a78da9b992c257465252b1e464), .github/workflows/shell-test.yml (6e5d0e5a57baa14d177d0b5a4c9c89ffcec2df8d) oluşturuldu. Yedi kaynak dosya geri okunup içerik eşitliği doğrulandı. Actions test sonucu ve tarayıcı/mobil görünüm henüz doğrulanmadı. İlk toplu commit denemesi araç tree SHA vermediği için başarısız oldu; dosyalar ayrı commitlerle güvenli dala yazıldı. Gerçek veri, harita, filtre, rota ve favori motoru yok; önizleme etiketi var. Sıradaki tek iş: test sonucu ve ayrı tarayıcı önizlemesi, ardından main birleştirme. Kaynak depolar değişmedi.

Aşama 1 tasarım revizyonu: 4af8eef1f1580e23a976d234130c21532342b61e, 1715cd3b490be784c3af416defc2a91617cb4487. Ana sayfa ortak il/ilçe ve arama alanları (henüz pasif ve Yakında etiketli), rota çizimi, renkli SVG kategori ikonları, yakın/harita alanları, SVG alt menü. CSS ortak; diğer ekranların ikonları henüz eski. Gerçek veri ve konum isteği yok. Testler Actions üzerinden tetiklenir; sonuç ve tarayıcı görünümü henüz doğrulanmadı. Sıradaki tek iş: test sonucu ve tarayıcı önizlemesi, ortak ikon tutarlılığı. Kaynaklar değişmedi.

Aşama 1 ortak görünüm: 1ff08734af5a7b15111f5bb497ced8c0efc7fdda, 1c5ea4df47e4238027a4a82aef05fc20c3939a81, b60b7655252e7bb82e5b1c9e1984482aa85da9bd. Keşfet, Yolculuk ve Favoriler başlık ve SVG navigasyonu ana sayfayla eşitlendi; aktif sayfa ayrı işaretli. Önceki 082a860 commit için Actions sorgusu boş döndü; test başarısı doğrulanmadı. Sıradaki tek iş: gerçek test ve ayrı önizleme. Kaynaklar değişmedi, yayın yok.

13 Aralık 2026 — Aşama 1 kalite kontrolü: c9d2428194f7d044c8f23faf7593c6722ab127af. Testlere doğru aktif sayfa, benzersiz HTML id, tema düğmesi, önizleme etiketi ve dört navigasyon hedefi eklendi. c53812b Actions sorgusu boş; yeni testler henüz çalıştırılmadı. Sıradaki tek iş: gerçek test çalıştırma ve mobil tarayıcı önizlemesi. Aşama 1 açık; kaynaklar değişmedi.

13 Aralık 2026 — Aşama 1 test doğrulaması: ca2bef3c51566b6b33a0952a9a1647d0dfa1ddd9 commit, push event, Actions 49118437836, job 151093995837: success. Python unittest ve node --check adımları başarılı. Önceki boş sorguların nedeni varsayılan pull_request filtresiydi; push ile sonuç bulundu. Dört HTML dosyası ayrıca bağlantı, aktif sayfa, viewport, tema ve önizleme etiketi açısından kontrol edildi, hepsi geçti. Gerçek tarayıcı ve ayrı önizleme henüz yok; aşama 1 açık. Sıradaki tek iş: ayrı önizleme ve mobil tarayıcı testi. Kaynaklar değişmedi.

13 Aralık 2026 — Tarayıcı test altyapısı: 422836094e828bec9cb986cb9cbf6ccd6fafd889, 035ef60151a0be6062001f9e5f36bafc6d3aa7c4. Chromium ve WebKit, 360/390/430/768/1440 px, dört sayfa, yatay taşma, aktif menü, tema kalıcılığı, navigasyon ve JS hataları; izole yerel Pages alt yolu. Playwright 1.51.1 sabit sürüm yalnız CI test bağımlılığı; canlı siteye eklenmedi. Sonuç henüz doğrulanmadı. Ayrı kullanıcı önizlemesi ve fiziksel cihaz testi bekliyor. Sıradaki iş: Actions sonucunu kontrol et. Kaynaklar değişmedi.

13 Aralık 2026 — Actions 49118616306: normal Python/JS testleri başarılı; browser job 151094567455 kurulumda başarısız. Log: Playwright 1.51.1 Ubuntu 26.04 desteklemiyor; sayfa testleri çalışmadı. dcb7187c989718a81ce4f86abf4f74880686d68f ile iki job Ubuntu 24.04'e sabitlendi. Yeni koşu henüz doğrulanmadı. Checkout Node 20 uyarısı ayrıca bakım konusu. Sıradaki iş yeni koşuyu doğrulamak; kaynaklar değişmedi.

13 Aralık 2026 — Actions 49118897414, commit 3d16331479db2f8ee5980da4e968f1b66ff7e0fe: test ve browser job başarılı. Chromium/WebKit 5 genişlik x 4 sayfa = 40 kombinasyon geçti. Ubuntu 24.04 düzeltmesi doğrulandı. Fiziksel cihaz ve kullanıcı önizlemesi henüz yok; Node 20 bakım uyarısı sürüyor. Sıradaki iş: ayrı kullanıcı önizlemesi. Kaynaklar değişmedi.

13 Aralık 2026 — Önizleme paketi: b4ecff4dd7ad6af951cc1fc5f43948d45be4a7d0. Test ve browser job başarılı olursa yalnız dört HTML, CSS, JS ve commit sürüm bilgisi içeren 7 günlük Actions artifact üretilecek. Kamuya yayın veya repo görünürlüğü değişikliği yok; Pages yönetim aracı mevcut değil. Paket üretimi henüz doğrulanmadı. Sıradaki iş: artifact sonucunu doğrula ve kullanıcı önizlemesi. Kaynaklar değişmedi.

13 Aralık 2026 — Actions 49120394101: test, browser, preview başarılı. Artifact 16678194477, 6939 byte, SHA256 a012b310c8ec06602ff115ec7763bffef2e9f3d33b14d34ad8a437c46005e984, 20 Aralık'a kadar geçerli. Ayrı indirilebilir önizleme üretildi; fiziksel cihaz ve canlı Pages henüz doğrulanmadı. Aşama 1 teknik iskelet kabulü tamam; kullanıcı görsel kabulü açık. Aşama 2 yalnız sentetik veriyle başlayabilir. Kaynaklar değişmedi.

13 Aralık 2026 — Aşama 2 başladı: scripts/veri_dogrula.py ve tests/test_veri_dogrula.py. Sentetik kayıt doğrulaması, kaynak kimliği, tür, il kodu, kaba koordinat kutusu, puan/harita alanı engeli ve çift taraflı tekrar karantinası. Yedi unittest yöntemi eklendi; Actions sonucu henüz doğrulanmadı. İlçe gerçek eşleme, coğrafi sınır, adaptörler ve izinler açık. Kaynaklar değişmedi. Sıradaki iş: test ve üç adaptör.
