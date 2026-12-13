# Aşama 3 — Sentetik statik veri paketi

Bu paket yalnızca sabit, depodaki sentetik test verisini kullanır. Gerçek müze inceleme kayıtları, Google puanı/yorum/CID/Place ID, gerçek kaynak bağlantıları veya üretim veri dizini içermez. Yayın kilidinin yerine geçmez.

## Çalıştırma

`python3 -m scripts.preview_package /tmp/preview-data`

Çıktı dizininin adı preview-data olmalıdır; data/ üretim dizinine yazılmaz. Dizin güvenilen yerel/CI çalışma alanında olmalıdır. Kaynak fixture Git blob özeti sabittir; fixture değişikliği kod incelemesi gerektirir.

## Yükleme sözleşmesi

- `preview-data/index.json`: format, synthetic=true, publication_approved=false, published_records=0, toplam kayıt, il/tür sayıları, içerik SHA256'ları ve release kimliği.
- `preview-data/releases/<release>/veri-surumleri.json`: fixture, politika, referans, bağlama ve kaynak snapshot SHA256 özetleri.
- `preview-data/releases/<release>/iller/<il-kodu>/<tur>.json`: yalnız mevcut il/tür kayıtları. Örn. 41/gezi.json. Boş türler count=0, path=null; başka kategorileri engellemez.
- İstemci önce index.json okur, tek release kimliğini oturumda tutar, seçilen il/tür dosyasını o release altında göreli yoldan ister. İçerik özeti doğrulaması sonraki ortak keşif arayüzünde yapılacaktır; henüz istemci yoktur.

## Güvenlik ve bütünlük

Mevcut sentetik ingestion kullanılır; reddedilen ve global tekrar kimliği taşıyan tüm adaylar hariç tutulur. Çıktı açık alan allowlist'i ve sentetik iç kimlik taşır. Paketlerin içerik özeti release kimliğine bağlanır. Geçici release tamamlanır, kontrol edilir, rename ile değişmez release dizinine alınır; index.json son olarak os.replace ile değiştirilir. Hata halinde önceki index korunur. Eski release'ler korunur, otomatik temizlik yoktur.

Bu tek-yazarlı yerel/CI prototipidir. Eşzamanlı yayıncı, dizin fsync/güç kaybı, güvenilmeyen üst dizin, CDN/cache invalidation, gerçek izinli çok kaynaklı üretim, gerçek dosya kökeni ve yayın işlemi kapsam dışıdır. Var olan bozuk release tekrar kullanılmaz; bu, önceden bozulmuş aktif release'i onarmaz. Üretimde tüm izin ve doğruluk kapıları ayrı sağlanmalıdır.

## Beklenen örnek kapsam

Kocaeli: 1 gezi, 1 akaryakıt. Sakarya: 1 gezi, 1 lezzet, 2 şarj. 6 sentetik kayıt, 5 il/tür dosyası, 3 boş il/tür kombinasyonu. 5 ham kayıt reddedilir; gerçek yayın 0. CI başarı sonrası yalnız sentetik paket özel artifact olarak 7 gün tutulur.
