# Atlas Tasarım Sistemi v1 (2026-12-26)

Türkiye Atlası, Gezi Atlası, Lezzet Atlası, Yakıt ve Şarj Atlası ve
Konaklama Atlası aynı görsel aileyi kullanır. Bu belge mevcut Türkiye
Atlası'nın sade ve kompakt Keşfet/Yolculuk tasarımını temel alır.
Her depo kendi CSS'ini kendi GitHub Pages alt yolunda barındırır:
çalışma zamanında başka bir depodan CSS, font, JS veya veri bağımlılığı
eklenmez. Ortak tasarım değişiklikleri ayrı PR ve iki tema kontrolüyle
uygulanır; kaynak/yayın izinleri ayrı kalır.

## Nötr renk değişkenleri

| Rol | Açık | Koyu |
|---|---|---|
| Zemin (`--bg`) | #f4f6f9 | #121722 |
| Yüzey (`--panel` / `--card`) | #ffffff | #1b2331 |
| İkincil yüzey (`--card2`) | #eef2f7 | #232e3e |
| Metin (`--ink` / `--text`) | #111827 | #f1f5f9 |
| İkincil metin (`--muted`) | #526071 | #a9b6c8 |
| Kenar (`--line`) | #cbd5e1 | #394557 |
| Genel vurgu | #0369a1 | #38bdf8 |
| Genel vurgu üzeri metin | #ffffff | #09131c |

Mevcut tema seçicisi ve yerel kaydetme anahtarları korunur
(`data-tema` veya `data-theme`). Uygun sayfalarda theme-color meta etiketi
zeminle aynı olur; harita katmanı/pin renkleri ile hata/uyarı ve rota
güvenliği anlamları değiştirilmez.

## Kategori renkleri

Kategori kartları zemini boyamak yerine renkli 3px kenar, kısa etiket
ve/veya mevcut ikonu kullanır. Yalnız renge bağlı bilgi verilmez.

| Kategori | Açık | Koyu |
|---|---|---|
| Gezi | #047857 | #34d399 |
| Yemek | #c2410c | #fb923c |
| Akaryakıt | #1d4ed8 | #60a5fa |
| Şarj (Türkiye Atlası mevcut camgöbeği) | #0e7490 | #22d3ee |
| Konaklama | #92400e | #fbbf24 |

Bağımsız haritalardaki anlamlı mevcut kategori/istasyon marker renkleri
(örn. mor şarj) korunabilir. Favori ve uyarı renkleri kategoriyle karışmaz.

## Tipografi, ölçü ve yerleşim

- Sistem fontu: `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif` (uzak font yok).
- Gövde 15px / 1.45, başlık 20px / 1.25 ve 700; dar ekranda 15–17px.
- Bölüm başlığı 16px / 1.35 ve 700, kart başlığı 15px / 1.32 ve 650.
- İkincil kart verisi 12px / 1.35, filtre etiketi 12px / 1.3 ve 600; giriş metni 14px.
- Kontrollerde 10px köşe, kartlarda 12px köşe; grup halinde mobil kartlar
  ortak kenarlık ve ince ayırıcıyla sıfır iç köşe kullanabilir.
- 8px temel boşluk, kartta 10–12px yatay dolgu, mobilde yaklaşık 12px dış
  boşluk, masaüstünde 16–18px veya mevcut geniş düzen; ağır gölge yok.
- Etkileşim hedefi mümkün olan yerde en az 44×44 CSS px; yapısal yerleşim
  ve native harita kontrolleri değiştirilmeden sıkı 360px ekran testi.
- Klavye odağı 3px vurgu çizgisi ve 2px aralık; yazılar taşmadan kırılır.
- Mobil (yaklaşık ≤600px): tek kart sütunu, 2 filtre sütunu
  `minmax(0,1fr)`, gerektiğinde uzun arama alanı tam satır.
- Masaüstü (yaklaşık ≥1050px): mevcut geniş çalışma alanı ve iki kart
  sütunu; harita varsa mevcut uygun iki panelli düzen/rota alanı.
  Ürünün kendi işlevsel layout eşiği ve manuel mobil/masaüstü seçimi
  korunur. 360/390/1366 CSS px iki tema zorunlu görsel kontrol örneğidir.
- Tasarım işinde veri şeması, filtre anlamı/sırası, favori depolaması,
  marker/rota uygunluğu, kaynak lisansı, PWA ve çevrimdışı sözleşme
  değiştirilmez. Dış ağ engellenmiş fixture ile JS hatası/yatay taşma
  kontrol edilir; gerçek cihaz ve canlı yayın ayrıca doğrulanır.

## Ortak sol menü (1 Ocak 2027)

- Başlık: **Diğer atlaslar**. Her bağlantı kompakt bir kart: en az 48 CSS px dokunma yüksekliği, 10px köşe yarıçapı, 4px sol kategori renk çizgisi, kartlar arası 8px. Sağda dekoratif haricî bağlantı simgesi (↗), erişilebilir ad olarak görünen atlas başlığı kullanılır. Yeni sekme bağlantıları `rel="noopener noreferrer"` ile açılır.
- Sabit sıra: [Türkiye Atlası](https://cisey.github.io/turkiye-atlasi/), [Gezi Atlası](https://cisey.github.io/gezi/), [Lezzet Atlası](https://cisey.github.io/yemek/), [Yakıt ve Şarj Atlası](https://cisey.github.io/akaryakit-sarj/), [Konaklama Atlası](https://cisey.github.io/konaklama/). Etkin atlasın kendi bağlantısı listelenmez; kalan dört bağlantı aynı sırada yer alır.
- Hakkında, paylaşma, kurulum, güncelleme vb. mevcut atlasa özgü işlevler ikinci grupta korunur. Menü, veri veya rota entegrasyonu anlamına gelmez.
- Açık/koyu temada ortak yüzey, metin ve kategori renk rolleri; uygun kontrast, görünür odak, klavye ile açma/kapatma ve odak geri dönüşü korunur. 360/390/1366 CSS px'de iki temada dört bağlantının görünürlüğü, sıralaması ve hedef URL'leri test edilir.
