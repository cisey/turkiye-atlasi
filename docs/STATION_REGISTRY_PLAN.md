# Kalıcı istasyon sicili — 13 Aralık 2026

## Prototip
scripts/station_registry.py yalnız sentetik yerel SQLite prototipi. Kullanıcı arayüzüne SQLite gönderilmez; ileride izinli statik çıktı üretilecek. İç ID demo-station-UUID, bir kez atanır; isim/marka/konumdan türetilmez. Kaynak + kimlik şeması + dış ID kesin eşleme anahtarı (büyük/küçük harf duyarlı). Aynı koordinat otomatik birleştirilmez. Sadece station ve operator_station şeması kabul edilir; işletmeci veya lisans numarası tek başına fiziksel istasyon kanıtı değildir. Açık karar ve gerekçe olmadan ekleme/bağlama/değişiklik yapılmaz. SQLite işlemleri atomik; kapanışta bağlar saklanır, açık yeniden etkinleştirme kararı gerekir. Prototipte silme veya yeniden atama API'si yok.

## Üretim öncesi açık kapılar
- EPDK sarjIstasyonuNo benzersizlik kapsamı, zaman içinde değişim/yeniden kullanım, operatör değişimi; yakıt servisi HTTP 401. Kaynak ve alan bazlı kullanım izinleri.
- Yetkili incelemeci, kanıt referansı ve kaynak revizyonu, karar tarihi, gözden geçirme ve yanlış bağ düzeltme/ayırma politikası. Prototip gerekçe metni gerçek kanıtı veya yetkiyi doğrulamaz.
- Gerçek kayıt adaptörü, ilk aktarımda belirsizlik karantinası, benzersizlik, yakınlık yalnız öneri, değişmeyen dış ID doğrulaması. Mevcut istasyon verisindeki 29 farklı markalı eş konum grubu otomatik birleştirilmez.
- Kalıcı üretim veritabanının yedekleme, eşzamanlı yazıcı ve sürüm/migrasyon politikası; idempotent batch, snapshot ve atomik statik çıktı, kullanıcı favorisi migrasyonu. SQLite dosyası Pages'e veya kaynak depolara konulmaz.
- Eksik snapshot kapanış anlamına gelmez. Kapanış ve yeniden açılış açık kanıt ister. Aynı fiziksel tesiste farklı şarj hizmetleri ayrı kimlikler olabilir; tesis/işletmeci/cihaz/lisans ayrımı doğrulanacak.
- Sentetik etiketler güvenli kaynak izni değildir. Gerçek veri bağlanmadı, yayın izni yok. Main ve üç kaynak atlas bağımsız.

## Kabul
12 sentetik regresyon: aynı konum, yeniden açılan DB, değişen marka/koordinat, mükerrer dış anahtar, ek bağ ve idempotans, bağ çatışması, tür çatışması, kapanış, izin verilmeyen şema, hatalı girdi, no-op, tanınmayan DB, iki bağlantıda mükerrer anahtar. Eşzamanlı yarış testi ve gerçek kayıt testleri sonraki aşamada.
