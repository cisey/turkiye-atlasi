# V14 ölçeklendirme tasarımı ve kabul planı (taslak)

14 Aralık 2026. V13 son tarayıcı koşusu kesinleşmeden uygulama başlamaz.
Carbon C-003/C-004. Sadece sentetik veri; yayın onayı yok. Mevcut atlaslara,
gerçek veri dosyalarına, ücretli servislere ve dış API'lere dokunulmaz.

## Sorun ve hedef

V1/V2 manifest bütün ID'leri içerir; istemci manifesti 128 KiB ile sınırlar.
200.000 adet 48 karakterlik ID yalnızca JSON dizisi olarak yaklaşık 10 MB
tutar (diğer metadata hariç). Yolculuk prototipi de bütün pilot kayıtlarını
okur. Bu yapıyı limit artırarak büyütmek yerine veri ve kimlik dizinlerini
parçalamak gerekir. 200.000 kayıt yük hedefidir, ölçülmüş gerçek kayıt sayısı değildir.

## Önerilen V3 paket sözleşmesi

- Küçük kök manifest: format, release, synthetic=true,
  publication_approved=false, published_records=0, toplam sayılar,
  il dizinleri ve kimlik dizini köklerinin path/hash/count bilgisi.
  Kök içinde tekil mekan ID'leri veya tüm sayfa yolları bulunmaz.
- İl başına dizin: il kodu, türler, ilçe ve kayıt sayıları, sayfa dizini
  tanımları. İstemci yalnız seçilen il/tür/ilçenin gereken sayfalarını okur.
- Veri sayfaları: deterministik sıralama, en fazla 250 kayıt ve en fazla
  256 KiB ham JSON. İri tek kayıt sessiz atılmaz; build hata verir.
  Gerekirse il/tür/ilçe dizini ek düzeyde parçalanır; liste ve arama
  için yalnız gereken sayfalar getirilir. Harita görünür bölgeye göre
  sınırlanır; bütün il tek seferde çizilmez.
- Kimlik dizini: SHA-256(id) ilk iki hex karakteriyle 256 kovaya ayrılır.
  Kova içinde id → il/tür/sayfa konumu; dolu kovalar boyut limitinde
  ek parçaya bölünür. Aynı koordinattaki farklı kimlikler ayrıdır.
  Kök, her kovanın küçük alt dizinine hash ile bağlanır.
- Global tekillik ve bütünlük, derleme sırasında tüm kayıtlar ve tüm
  kovalar arasında doğrulanır. Eksik hedef, tekrar, yanlış konum,
  yanlış kova, yanlış tür, sayı/hash uyuşmazlığı build'i durdurur.
  Tarayıcı yalnız yüklediği parçaları ve hash zincirini doğrular;
  bütün 200.000 kaydı indirmeden küresel benzersizliği bağımsız
  doğruladığı iddia edilmez.
- Kalıcı kimlik, kategori ve konumdan bağımsız kalır. Favori çözümleme
  tek ilgili kimlik kovasıyla yapılır; açık yönlendirme ve tombstone
  kayıp/yanlış eşleşme olarak gösterilmez. V2 migrasyon haritası
  yeni sözleşmeden ayrı, sürümlü ve hash bağlı tutulur.
- Kök release hash'i, release alanı hariç canonical JSON üzerinden
  hesaplanır. Alt dosyaların içeriği release hash'ine döngüsel bağımlı
  olmaz. Immutable release dizini tamamlanmadan index değişmez.
  Göreli yollar allowlist ile doğrulanır; traversal, mutlak URL,
  symlink, yanlış hash, yarım release reddedilir.
- V3 çıktısı ayrı geçici test dizininde üretilir; V1/V2 varsayılan
  önizlemesini değiştirmez. 10k/200k sentetik paketler public artifact
  olarak yüklenmez. Yalnız sayısal test özeti ve küçük örnekler tutulur.
  Yolculuk için koridor dizini ayrıca tasarlanır; C-006 rota
  doğrulamalarına dokunulmaz.

## Ölçülebilir kabul hedefleri (öneri, henüz ölçülmedi)

| Ölçüt | Hedef |
|---|---|
| Sentetik yükler | 10.000 ve 200.000; 81 il, dört tür, ayrıca dengesiz dağılım |
| Kök manifest | en çok 100 KiB ham JSON; 128 KiB istemci sınırı aşılmaz |
| Veri/kimlik alt dosyası | en çok 256 KiB ham JSON; gerekirse alt parçalama |
| Açılış | bütün ülke verisini indirmez; ilk görünüm yalnız kök + gereken il dizini + ilk sayfa |
| İlk görünüm veri istekleri | hedef en çok 4 JSON isteği, toplam en çok 512 KiB ham veri (kabuk/tile hariç) |
| Favori kimlik çözümü | kök hariç hedef en çok 3 JSON isteği (kova dizini, parça, veri sayfası) |
| Liste ve harita | aynı anda en çok 50 liste kartı, görünüm başına en çok 250 ham işaretçi; üstü sayfalama/küme |
| Veri kaybı | 0; tüm geçerli kayıtlar bir kez sayfalarda ve kimlik dizininde |
| Bozuk paket | önceki doğrulanmış release korunur; yanlış kayıt gösterilmez |
| Tekrarlanabilirlik | aynı seed/girdi aynı hash'leri üretir |

Bunlar tasarım kabul hedefleri, gerçek cihaz hız garantisi değildir. İlk
performans ölçümlerinde build süresi, peak RSS, ham/gzip boyutları, istek
sayıları, tarayıcıda parse/render süresi ve ilk kart görünümü raporlanır.
CI makinesi ve ağ koşulları belirtilir; üç tekrar medyanı ve en kötü ölçüm
yazılır. 360/390/430 px Chromium/WebKit ve kısıtlı ağ/CPU emülasyonu
kullanılır; fiziksel telefon ölçümü V19–20 öncesi ayrıca yapılır.

## İş sırası

1. V13 son CI kabulü. V14A: deterministik sentetik üretici, paketleyici,
   10k yük ve bozuk veri testleri. Kök/il/kova/parça bütçelerini ölç.
2. V14B: 200k ve dengesiz yük; tekrar, kimlik çakışması, eksik hedef,
   hash bozulması, atomik geçiş ve önceki release kurtarma.
3. V14C: tarayıcıda tembel yükleme, sayfalama, harita sınırı, kimlik
   çözümleme, istek/bayt ve render ölçümü; eski önizleme regresyonları.
4. Carbon/Claude bağımsız denetimi için commit, test logları,
   karşılanmayan hedefler ve ölçüm koşulları. V15 öncesi kabul kaydı.

V13 ve V14 sentetik başarıları gerçek veri yayın izni değildir.
