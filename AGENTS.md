# Geliştirme kuralları

Kullanıcı kodlama bilmiyor; Türkçe, sade ve somut adımlarla iletişim kur. Kullanıcıdan kod yazmasını isteme. Erişimin varsa dosyaları kendin düzenle; yoksa tam olarak hangi düğmeye basacağını veya tek komutu açıkla. Araç yetkisi ve tamamlanan işleri uydurma. Arka planda çalışma sözü verme.

Yeni oturumda DEVIR.md ile güncel durumu öğren; README.md, ARCHITECTURE.md, ROADMAP.md ve STATUS.md yalnız ilgili kapsam gerektiğinde okunur. Son commit ve ilgili dosyaları kontrol et. Tek aşama veya küçük, test edilebilir alt iş seç. Mevcut üç canlı siteyi ve Local Radar veri üreticisini değiştirme. Önemli veya riskli değişikliklerde ayrı dal/PR kullan; yıkıcı işlem, ücretli API, sır veya kaynak veri değişikliği için kullanıcı onayı al. Basit değişiklikler için gereksiz tam depo taraması yapma. Her değişiklikten sonra uygun testleri çalıştır; çalıştırılamayanları açıkça belirt. Başarıyı yalnız commit SHA veya doğrulanmış yayın sonucu varsa bildir. Önemli geliştirmelerde STATUS.md güncelle: tarih, commit/PR, değişen dosyalar, testler, engeller, sıradaki iş. Kaynak verileri ve gizli anahtarları sohbet veya loglara dökme. GitHub Pages alt yoluna uy, göreli URL kullan. Türkçe karakterleri koru, erişilebilir mobil arayüz geliştir. Yeni bağımlılık ancak gerekçesi varsa ekle.

Veri doğruluğu görünümden önce gelir. Koordinat, mekan kimliği ve kaynak ilişkisini koru; eksik puan uydurma. Kaynak lisansı/yeniden dağıtım izni doğrulanmayan veriyi yayımlama. Google puan/yorum sayısı/Place ID için ayrı alan bazlı koşulları incele. API anahtarını istemciye koyma. Kamuya açık rota/geocoding/tile servislerini sınırsız varsayma. Hata durumunda son doğrulanmış veriyle çalış; kullanıcıya güncellik tarihini göster.

## Kullanıcı kararı — 14 Aralık 2026
Türkiye Atlası deposu kullanıcının kararıyla public kalır. Hiçbir ücretli servis, ücretli API, ücretli sunucu, ödeme bilgisi gerektiren deneme veya ücret aşımı riski olan entegrasyon kullanılamaz. Ücretsiz açık kaynak ve kullanım şartlarına uygun ücretsiz servisler tercih edilir; kota/izin yoksa özellik devre dışı veya dış harita bağlantısı olarak kalır. Ücretsiz servis sınırsız kabul edilmez. Kamuya açık depo, üçüncü taraf veri için yayın izni değildir; özel inceleme çıktıları public artifact yapılmaz. Üretim veri kilidi kapalı kalır.

## Zorunlu proje hafızası — kullanıcı kararı, 14 Aralık 2026
Yeni oturumda ana dal `main` üzerindeki [DEVIR.md](https://github.com/cisey/turkiye-atlasi/blob/main/DEVIR.md) dosyasını oku; [STATUS.md](https://github.com/cisey/turkiye-atlasi/blob/main/STATUS.md) yalnız gerektiğinde okunur. Kullanıcı hatırlatmadan her anlamlı çalışma grubunun sonunda STATUS.md'ye tarih, gerekçe, dosya, commit/PR, test kanıtı, hata, çözüm, ölçüm, açık engel ve sonraki işi ekle; geçmişi silme; eski ayrıntılar arşivde birebir korunur, STATUS güncel kısa kontrol noktasıdır. DEVIR.md güncel kontrol noktası, sıradaki iş, önemli kararlar ve teknik indeksini aynı çalışma grubunda güncelle. Testi bekleyen/iptal/başarısız işleri tamamlandı sayma. Kota/erişim kesintisinde son doğrulanmış durumu kaydet; yeni sohbet veya model Aşama 0'a dönmeden devam edebilmeli. Bu bir arka plan görevi değil, her çalışma oturumunun zorunlu kapanış adımıdır. Önemli belge değişikliklerini gerektiğinde geri okuyarak doğrula. Public depoya sır veya izinsiz veri ekleme.

## V17 çalışma yöntemi (Dot V16 denetimi sonrası)
Bir kullanıcı çıktısı başına kod, ilgili test ve checkpoint; mümkünse tek toplu commit. V15/V16 deneylerini yeni alt sürümlerle genişletme. Ağır ölçek/rollback yalnız ilgili değişiklik veya kilometre taşı, varsayılan hızlı CI; artifact isteğe bağlı. Ham kaynak izni, dönüşüm doğruluğu ve kurum/konum/erişim güveni ayrı. İlk yayın dışı 20–30 adayda kayıt muhasebesi ve karantina; giriş bilinmiyorsa navigasyon yok, pin bilinmiyorsa harita işaretçisi yok. DEVIR kısa güncel karar, STATUS ayrıntılı geçmiş, README kısa durum. Mevcut üç atlas ve üretim veri kilidi korunur; aktif bakım dalı main.

## v0.1 işletimi
[ROADMAP](ROADMAP.md) beş teslimat grubu; [atlas-data-v1](docs/contracts/atlas-data-v1.md) tek ürün hedefi. Eski deneyler dondurulur, manuel testler korunur. Kod/test/belge toplu commit; kısa checkpoint ve arşiv. Dış veri manuel ve yerel; özel inceleme yayın dışı. Yeni sentetik katman yok. D-01/D-06 ayrı sahip/merge kapısı.

## Kullanıcı kararı — test kapsamı
14 Aralık 2026: Testleri abartma. Yeni sentetik katman/tekrarlı denetim yerine gerçek kayıt, koordinat ve kullanılabilir ürün ilerlemesi; sadece değişikliğin riskine uygun mevcut hedefli test veya basit veri kontrolü. Kritik güvenlik ve yayın kapıları korunur.

## Kullanıcı kararı — mevcut atlas verilerini yeniden kullan (14 Aralık 2026)
Kullanıcı mevcut üç atlas deposundaki konum verilerini, Google'dan toplanmış olanlar dahil, Türkiye Atlası çalışmasında kullanmaya izin verdi. Eski kayıtlar öncelikli başlangıç noktasıdır; her mekânı baştan araştırma. Depolar salt okunur kalır. Kullanıcı izni kendi verisi ve depo erişimi içindir; üçüncü tarafın lisans/kullanım koşulları yerine geçmez. Kaynağı ve yeniden dağıtım izni açık olan koordinatları toplu aktar; Google kaynaklı veya belirsiz koordinatları onaylı üretim paketine kopyalama, yeni API çağrısı yapma. Gerekirse mevcut kaynak atlasın sayfasına ya da Google Haritalar'ın izinli dış bağlantısına yönlendir. Kimlik ve koordinat kökeni ayrı; Google ile eşleşmiş bir kayıt otomatik olarak Google koordinatı taşımaz. Öncelik mevcut dosyalardan toplu alan-kökeni ayrımı, sadece şüpheli kayıtları ayrıca inceleme. Üretim kilidi, ücretsiz çalışma ve üç mevcut sitenin korunması sürer.

## Kullanıcı kararı — kişisel kullanım (14 Aralık 2026)
Kullanıcı hedef kitlenin kendisi ve arkadaşları olduğunu, mevcut Google konumları dahil eski atlasları yeniden kullanmak istediğini belirtti. Mevcut public depoların görünürlüğü değişmedi; GitHub Pages URL'si tek başına özel erişim sağlamaz. Yerel görüntüleyici kullanıcının mevcut sabit kaynak dosyalarını talep üzerine okur; hiçbir kaynak satırı yeni public depoya veya kalıcı tarayıcı deposuna kopyalanmaz, yeni Google veri isteği yapılmaz. Google Haritalar harici inceleme bağlantısı var. Kullanım şartları ve üretim yayın onayı ayrı kalır. Ücretsiz çalışma ve kaynak depoları koruma sürer.

## Dot/Claude v0.1 kararı (14 Aralık 2026)
Kişisel v0.1 için tek aktif ürün yerel-atlas.html. Eski üretim/deney/kimlik hattını silmeden dondur; yeni deney veya test mimarisi açma. Gerçek mobil kullanım bloklayıcıları öncelikli. Yayın ve kaynak izinleri korunur; açık Pages özel paylaşım değildir.

## Mobil tasarım tercihi (14 Aralık 2026)
Kullanıcı üstte gereksiz açıklama ve çok satırlı tanıtım istemiyor. Tek satır Türkiye Atlası başlığı; uzun kullanım/kaynak açıklamaları footer Hakkında görünümünde. Ana ekranda kısa, işlevsel içerik; mobil ekran alanını koru.

- Mobil mekân listesinde gereksiz satır ve tekrarlı rozet kullanma; ad, kısa konum/kategori, harita ve favori işlemleri öncelikli. Uzun kaynak açıklamaları Hakkında altında kalır.

## Kritik kullanıcı tercihi — Google mekân bağlantıları
Mevcut Gezi Atlası CID/Place ID ve Lezzet Atlası hazır Google Maps URL alanını çalışma anında koru; koordinat aramasına indirgeme. Kimliği yoksa uydurma, yalnız koordinat olduğunu açık göster. Eski kaynakları değiştirme, yeni toplu Google isteği veya veri kopyası yapma. Mekân bağlantısının korunması görsel değişikliklerden önceliklidir.

## Kota tasarrufu ve tasarım aşaması — kullanıcı kararı (14 Aralık 2026)
Bu bölüm önceki genel belge/test kurallarına göre önceliklidir. Küçük renk, yazı, buton, sıralama menüsü ve varsayılan il değişikliklerinde yalnız ilgili kodu oku ve düzenle; tam depo taraması, tekrarlı analiz ve bağımsız denetim yapma. DEVIR kısa ve toplu güncellenir, STATUS yalnız önemli işlerde, mimari belgeler yalnız mimari değişirse. Yalnız değişen işlevin riskine uygun hedefli kontrol yap; gereksiz yeni test paketi oluşturma. Mevcut güvenlik/yayın kapıları korunur. Gerçek mobil kullanım sonucunu önceliklendir; yapılmayan testi açıkça belirt. Şarj tipi/gücü en son; kaynak Gezi koordinat sorunları kendi deposunda giderilecek. Öncelik Yolculuk ekranı, harita ve rota kullanım kolaylığıdır.
