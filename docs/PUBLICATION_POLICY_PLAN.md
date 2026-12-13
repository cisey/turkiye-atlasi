# Alan bazlı izin kapısı — Aşama 2A

Bu prototip hukuki izin üretmez, kayıtların kökenini doğrulamaz, üretim verisi yazmaz. docs/contracts/publication-v1.json kaynak ve alan envanteridir; 13 kaynak, tüm alanlar pending veya blocked. Belirtilen URL'ler inceleme referansıdır, izin belgesi değildir. Google kökenli toplu statik aktarım blocked; mevcut üç atlas değiştirilmez.

- scripts/publication_policy.py, izin manifestini şema, çift JSON anahtarı, sabit SHA-256, alan, kanıt, inceleme kapsamı, geçerlilik tarihleri ve yükümlülükler bakımından denetler. Bilinmeyen her kaynak/alan reddedilir.
- Bir çıktı alanı bir veya daha fazla girdi kaynağına bağlıysa tüm bağımlılıkların izin beyanı geçmelidir. Eksik/kötü biçimli lineage geçersizdir. Sentetik onay testleri sadece deklaratif motoru sınar.
- publication_enabled yalnız false olabilir; assess her durumda publication_approved false döndürür. Gerçek veri adaptörleri, çıktı yazıcı ve Pages yayın işi henüz bu kapıya bağlı değildir. Bu yüzden mevcut bir üretim yayın işinin korunduğu iddia edilemez.
- SHA-256, gerçek dosya okuyucusu tarafından ham byte üzerinden hesaplanmalı; satır ve alan kökeni, türetilmiş değerler ve lisans/atıf yükümlülükleri güvenilir dönüştürücü tarafından oluşturulmalıdır. Ham kayıtların kendinden gelen izin/köken etiketine güvenilmez. Gelecekte field lineage çıktıya tam bağlanmalı, gerekli alan ve tüm kayıtlar denetlenmeli, izin beyanı yetkili incelemeci/kanıt ile doğrulanmalıdır. URL, reviewer metni veya tarih tek başına gerçek izin kanıtı değildir.
- Üretime geçmeden önce kaynak revizyonu/kanıt arşivi, kullanım kapsamı (saklama, türetme, dağıtma), atıf ve paylaşım şartlarının yerine getirilmesi, veri güvenliği, bağımsız denetim, karantina/atomik çıktı ve kullanıcı kabulü gerekir. Şu an gerçek yayın anahtarı yok.
- TGA hash önceki ölçümden; diğer adayların kaynak byte hash ve kapsamı tam doğrulanmadığından revision null. Sabit sürüm adı tek başına hash yerine geçmez.
- EPDK şarj erişimi başarılı olsa da yeniden kullanım açık; yakıt HTTP 401. Overture ve Topografya açık lisans adaylarıdır, alan/türev kullanım koşulu ayrı doğrulanmalı. Foursquare bağımsız erişim yok. 
- CLI: python3 -m scripts.publication_policy docs/contracts/publication-v1.json (yalnız toplu durum sayıları). Mevcut sentetik pilot doğrulayıcısı aynen kapalı gerçek veri kabulüyle kalır.

Sıradaki: güvenilir yerel kaynak yükleyici + hash kontrolü, alan kökeni taşıyan ayrı gerçek adaptör prototipi (sentetik golden fixtures), global duplicate/karantina ve atomik hazırlama. İzin belgesi tamamlanmadan gerçek çıktı ve yayın yok.
