# Yol haritası

Her aşama kabul koşulları sağlanmadan bir sonrakine geçilmez. İlk prototipte gerçek veri yerine açıkça etiketlenmiş örnek veri kullanılabilir.

| Aşama | İş | Kabul koşulu |
|---|---|---|
| 0 | Kaynak denetimi | Her deponun commit SHA, JSON örneği/şeması, boyutu, kayıt sayısı, lisans ve alan bazlı yeniden kullanım durumu; rota, tema, konum, SW, build yolları belgelenmiş; bilinmeyenler işaretlenmiş. |
| 1 | Yeni depo ve temel iskelet | Ayrı turkiye-atlasi deposu, mobil kabuk, göreli yollar, test altyapısı, ayrı önizleme; mevcut siteler değişmemiş. |
| 2 | Veri dönüştürücüler | Üç kaynak için adaptörler; küçük izinli örnek veri, kararlı kaynak kimlikleri, koordinat ve alan doğrulama, il/ilçe eşleme, tekrar raporu; testler geçiyor. |
| 3 | Veri paketleme | İl ve tür bazlı JSON, küçük dizin, kaynak sürüm bilgisi; bozuk veri yayınlanmaz, eksik kategori diğerlerini engellemez. |
| 4 | Ortak keşif | Harita/liste, kategori filtreleri, il/ilçe, ad araması, mesafe, kartlar, doğru orijinal mekan bağlantıları. Mobil 360–430 px ve masaüstü testleri. |
| 5 | Yolculuk | Yakıt projesindeki rota kodu denetlenip modüler uyarlanır; başlangıç/varış, koridor filtresi, rota boyunca sıralama; kuş uçuşu sapma gerçek sürüş sapması diye sunulmaz; karşı şerit tahmini açıkça belirtilir. |
| 6 | Favoriler ve paylaşım | Yerel kaydetme, sürümlü depolama, paylaşılabilir URL, veri kaybı/bozuk URL testleri. |
| 7 | Otomatik güncelleme | Actions ile sabit SHA üzerinden aktarım, doğrulama, başarısızlıkta son iyi yayın korunur; manuel çalıştırma ve güncellik etiketi. |
| 8 | PWA | Yeni depoya özel scope/cache, shell çevrimdışı, isteğe bağlı veri saklama, kota ve sürüm temizliği; eski sitelerin cache'lerine dokunulmaz. |
| 9 | Yayın denetimi | Gerçek Pages alt yolunda 404/link/test, telefon performansı, erişilebilirlik, veri lisansı, gizlilik, rota servisi limitleri; kullanıcı kabulü ve geri dönüş prosedürü. |

## MVP sınırı
Ortak keşif ve yolculuk: gezi, yemek, akaryakıt, şarj. Önce 1–2 il pilot; ardından doğrulanmış izinli verilerle Türkiye kapsamı. Hava, yol kapanması, ücret, kamp, hesap sistemi ve native Android sonraki sürümlere bırakılır. Doğrulanmamış canlı bilgi sunulmaz.

## Carbon denetimi sonrası öncelikler (14 Aralık 2026)
Kullanıcı kararı: public depo, sıfır ücretli servis. Üretim kilidi açık değildir. Sentetik başarı gerçek üretim kabulü değildir.

| Paket | Hedef |
|---|---|
| V12 | C-001/C-002/C-006/C-010/C-011 düzeltmeleri ve regresyonlar |
| V13 | C-009 kalıcı kategori ve kaynak bağımsız kimlik; detach/redirect/tombstone ve kayıt defteri entegrasyonu |
| V14 | C-003/C-004 küçük manifest, parçalı kimlik ve veri dizinleri, 10k/200k sentetik yük testi |
| V15 | C-005/C-007/C-008 zorunlu yayın izni ve veri kalite kapıları; kaynak alan kaybı ve alias düzeltmesi |
| V16 | Kocaeli/Sakarya izinli gerçek pilot; doğru mekan ve giriş noktası teyidi |
| V17 | Yayın dışı 20–30 müze batch, gerçek kimlik/alias ve kayıt muhasebesi; kurum/konum/giriş ayrı, iki zor vaka paralel |
| V18 | İlk gerçek kartlar, tek Keşfet/Favoriler yolu, il/ilçe/ad filtresi ve doğrulanmış pin; iki sürüm ve geri dönüş |
| V19 | 100–300 aday, ardından izinli üç atlas dilimleri; izin yoksa kaynak bağlantısı |
| V20 | Ücretsiz izinli gerçek rota ve erişim, yolculuk saklama/paylaşım; yoksa açık etiketli harita bağlantısı |
| V21 | Fiziksel cihaz, CI/PR, Pages, geri dönüş, güvenli yayın ve PWA; ilk dar yayın için zorunlu kapılar erkene alınır |

Ücretli API, VPS veya ücret aşımı riski olan hizmet kurulmaz. Ücretsiz hizmetin koşulları, kotaları ve veri izinleri doğrulanamazsa özellik ertelenir. Yayın izni olan alanlar dahi kimlik ve konum doğrulamasından geçmeden yayımlanmaz.

V16 bağımsız denetim kararı: [V17 kararları](docs/V17_DOT_DECISIONS.md). Aday aktarımı için tüm girişlerin doğrulanması gerekmez; yalnız güvenilir ve izinli kart alanları gösterilir. Pin ve navigasyon ayrı kabul. İlk dar yayın, V21'e kadar beklemek zorunda değildir; zorunlu yayın kapıları önce kapanır.
