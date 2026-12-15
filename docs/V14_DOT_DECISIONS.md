# Dot V14 bağımsız denetimi — karar ve iş listesi

14 Aralık 2026; kullanıcı tarafından iletilen bağımsız rapor. Denetlenen commit `d1f704c32ded3f5a07992d69d2831550e127295a`. Aşağıdaki özet ve kararlar geliştiriciye ait çalışma planıdır; orijinal raporun birebir kopyası değildir.

## Karar
V14 sentetik teknik kilometre taşı koşullu kapatılabilir; 5 scoped pass / 8 kısmi ürün kabulü değişmedi. V15 geliştirmesi başlayabilir. İlk birleştirme öncesinde tarihsel hassas artifact incelemesi ve aynı SHA için zorunlu PR kontrolü; gerçek pilot/yayın kilidi kapalı. V3 tek başlangıç veri okuyucusu; V4 deney olarak korunur, somut ölçümle gerekçe olmadan üretime alınmaz. 200k/Unicode/disk ağır koşuları ilgili sözleşme değişiklikleri ve kilometre taşlarında; hızlı PR kontrolü ve bütünleşik smoke öncelikli. Tek iş grubu, mümkünse tek commit; DEVIR güncel indeks, STATUS kronoloji, bu belge denetim kararları.

## Kanıt ve sınırlar (Dot raporundan)
322/322 bağımsız Python (208+69+10+14+8+13); altı Node betiği geçti. Bağımsız 200k aktif+200k pasif bundle 208742185 B/5557 dosya, saklanan216221918 B, derleme60.7s, yazma88.3s, küçük sürüme dönüş2.56s, RSS~1.85GiB. CI ile hash/bayt aynı, süre farklı. Tarayıcı logları incelendi; Dot kendi ortamında Playwright/fiziksel cihaz/CDN/gerçek veri izinleri/fatura veya artifact içeriğini doğrulamadı. Ürün tamamlanma tahmini %45 (40–50); test sayısı değil. 13/15 kaynak-kabuk, 21/25 sentetik altyapı, 4/25 izin-doğruluk, 6/20 kullanıcı/cihaz, 1/15 yayın/PWA.

## Bulgular ve kabul sırası
| ID | Öncelik | İş / kabul |
|---|---|---|
| D-01/C-010 | Yüksek/acil | Tarihsel üç özel pilot artifact'ini yetkili sahibi inceleyip kaldırmalı; dördüncü denetim paketinin kapsamı incelenmeli. Metadata sızıntı kanıtı değil. Bu işlem henüz yapılmadı; içerik public depoya taşınmaz. |
| D-06/C-011 | Yüksek/ilk merge öncesi | Tek hızlı zorunlu PR kontrolü; aynı SHA, gerçek PR başarısızlığında merge bloklanması, sınır/EPDK tetikleyici kapsamı. Dış servis tanısı kabulden ayrı. |
| D-03/C-005/007/008 | Yüksek/V15 | 13 kaynak, 148 pending/41 blocked/0 approved; gerçek bayt+SHA+alan kökeni/izin/expiry, kayıt muhasebesi ve karantina; HAKKARİ unknown_province, Lezzet ek, istasyon özellikleri; bilinmeyen uydurulmaz. |
| D-02/C-003/004 | Yüksek/ortak kabuk | Tek V3 okuyucu, sayfalı Keşfet, sınırlı Yolculuk; tüm kayıtları indirme yok, kaynak bağlantısı/favori aynı ekran. |
| D-04/C-009 | Yüksek/ortak kabuk | Eski V2 favorilerinde koordinat değişikliği matches true; tek hedef depo, eski snapshot yoksa bilinmeyen, kullanıcı onayı, eski anahtar korunur, dışa aktar/kurtar/rollback. |
| D-05 | Yüksek/yayın öncesi | Üretim pin zorunlu, korunan tekrarlanabilir ücretsiz build, immutable URL ve önceki iyi sürüm, karışık root/404. |
| D-07 | Orta/karar | V3/V4 güncel soğuk 4/sıcak 3 istek root hariç; V4 yaklaşık %26 ek ham veri. V3 seçildi, V4 arşiv deney. |
| D-08 | Orta/gerçek aday | 200k aktif/400k toplam sentetik; 1.339GB NFD uç reddi, gerçek şema ve ilçe sayısı değişirse byte/dizin/bellek ölçümü. |
| D-09 | Orta/yayın öncesi | 768MiB/20k dosya ve 128 geçmiş, dört benzer tam paket sığmaz. Aktif/önceki iyi saklama, stage temizleme, high-water ayrı, A→B→C test. |
| D-10 | Orta/V16+ | Prefix/sınırlı koridor; tam ranking ve gerçek sürüş erişimi değil. Kapsam etiketi, sağlayıcı doğrulanmazsa dış harita. |
| D-11 | Orta/ortak kabuk ve cihaz | Tek paylaşılan reader, küresel request concurrency sınırı, fiziksel Android/iOS ölçümü. |
| D-12 | Orta/yayın öncesi | V1/V2 sıkı JSON/Unicode eksikleri, aynı origin storage, gizlilik/atıf/sağlayıcı koşulları; Python/JS sayı gösterimi ayrı. |
| D-13 | Orta/çalışma biçimi | 16 workflow, 209 commit/57 docs; tekrar ağır test ve artifact azalt, ortak ekran, kanıtı koru. |
| D-14 | Orta/yayın öncesi | Standart public runner, artifact ve Pages limitleri, fatura/servis izinleri ayrı; ücretli servis yok. |

Carbon: C-001/002/006 sentetik kapalı; C-003/004 sentetik geçti ürün açık; C-005/007/008 açık; C-009/011/012/013/015/016/018/020 kısmi veya kapsam açık; C-010 yeni yükleme düzeldi tarihsel açık; C-014/019 teknik borç, C-017 gerçek erişim açık. Detaylı kaynak ve geçmiş kabul: [V14 matrisi](V14_ACCEPTANCE_MATRIX.md), [STATUS](../STATUS.md).

Sıradaki: D-01 yetkili artifact incelemesi (silme onayı/erişimi ayrı), eş zamanlı V15 izin/kalite geliştirmesi; ilk merge öncesi D-06. V16 tek izinli kaynak/kategori Kocaeli/Sakarya yayın dışı pilot. Kaynak atlaslar ve main kodu korunur. Bu belge yazılırken kod/test/yayın veya artifact silme yapılmadı.
