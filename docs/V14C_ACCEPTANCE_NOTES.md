# V14C devam kabul notu

14 Aralık 2026 — sentetik deney; gerçek yayın veya kaynak atlas değişikliği yok.

## İlk mobil koşuda ölçülen kapsam
49235780895: 200k dengeli/dengesiz, Chromium/WebKit, 360/390/430 px.
Üç farklı ekran genişliği, aynı koşulda üç tekrar anlamına gelmez. Yerel
HTTP ölçümü fiziksel mobil ağ veya telefon hızı değildir. Sonuçlar tamamlanmadan
başarılı sayılamaz.

## Sonraki küçük adım: ağ, sayfalama ve arama
- Chromium CDP ile gecikme 150 ms, indirme 1.6 Mbit/s, yükleme 750 kbit/s,
  CPU 4x yavaşlatma; WebKit için aynı CPU emülasyonu iddia edilmez.
  Her motor/senaryo için 390 px'de üç bağımsız context ve soğuk cache;
  median ve en kötü sonuç, ayrıca ham JSON istek/bayt ölçümü.
- 250 kayıtlık veri sayfasında 50 kartlık alt sayfalar ek istek yapmaz.
  251. kayda geçiş bir yeni veri sayfası isteğidir. Geriye dönüş, son
  sayfa, filtre değişikliği ve gecikmiş/iptal edilen yanıt test edilir.
- Arama ilk adımda yalnız doğrulanmış yüklenmiş sayfa üzerinde yapılabilir;
  arayüz bunu açıkça "Bu veri sayfasında ara" diye etiketler. Tüm il veya
  Türkiye araması olarak sunulmaz. 250'den fazla sonucu kapsamak için
  ayrı sürümlü, parçalı metin dizini tasarlanıp ölçülmelidir.

## Kimlik çözümünde 4 → 3 istek seçeneği
Mevcut V3 soğuk kimlik çözümü root hariç dört JSON isteği kullanır.
İl dizini sayfa SHA256'sını doğruladığı için atlanamaz. Önerilen bir sonraki
sözleşmede kimlik girdisi, sayfa yolunun yanı sıra tam SHA256 ve kayıt
sayısını taşıyabilir. Root -> kova dizini -> kimlik parçası -> sayfa
zinciri doğrulamayı sağlar. Derleme, her tekrar edilen descriptor'ı il
dizinindeki descriptor ile birebir doğrulamalıdır; herhangi bir fark
paketi reddeder. Yeni şema açıkça sürümlenir, eski V3 sessizce değiştirilmez.
Önce boyut artışı, 200k en kötü dağılımı ve bozuk hedef hash testleri ölçülür.
Üç istek hedefi güvenlik kontrollerini gevşeterek karşılanmaz.

## Harita sınırı
Mevcut yük üretecinin koordinatları aynı (40,30). Bu veri, kimlik
tekilliğini ve liste yükünü sınar, gerçek mekânsal dağılımı sınamaz.
Harita aşamasında ayrı deterministik sentetik koordinat senaryosu,
görünür alan filtresi, en çok 250 ham işaretçi ve küme/sonuç sınırı
testleri gerekir. Gerçek dünya harita servisi kullanılmaz; fiziksel
telefon testi ve kaynak veri doğruluğu ayrı kabul kapılarıdır.
