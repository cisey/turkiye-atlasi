# İdari bölge tablosu kabul planı — 2026-12-13

## Kaynaklar ve kapsam
- İçişleri Bakanlığı: https://www.icisleri.gov.tr/valilikler — arama indeksinde 81 valilik ve 922 kaymakamlık. Sayfanın tam içeriği bu kontrolde açılamadı; ilçe satırları/kodları henüz doğrulanmadı.
- TÜİK UAVT açıklaması: https://nip.tuik.gov.tr/Home/Uavt
- TÜİK ADNKS il/ilçe tablosu: https://veriportali.tuik.gov.tr/tr/databrowser/tuik/categories/11/11_1/11_1_1/TR%2CDF_ADNKS_T22%2C1.1 — UAVT yerleşim kodu tanımı. Tam veri, sürüm ve yeniden kullanım koşulu henüz alınmadı.
- Üçüncü taraf kapsam örneği: https://docs.turkiyeapi.dev/tr/v1/guide/districts — 973. https://root.packagist.org/packages/siberfx/turkiye-address — 922 + 51 Merkez. Bu sayım açıklaması tek başına resmi güncel tablo kanıtı değil.
- Sınır adayı: https://www.geoboundaries.org/api/current/gbOpen/TUR/ADM2/ — önceki STATUS kaydına göre 999 birim, 2021 referans yılı, ODbL. 973 ile farkın niteliği henüz bilinmiyor; hiçbir kayıt otomatik silinmeyecek. https://www.geoboundaries.org/api

## Kabul kapıları
1. Tarihli resmi il/ilçe listesini ve kod alanını al; 81 il ve merkez dahil kapsamı ayrı ölç. Kullanım izni ve kaynak URL, revizyon/tarih, byte SHA256 kaydet. Resmi kodlar yoksa iç kimlikler açıkça farklı namespace kullanır.
2. Her il/ilçe çiftini birebir karşılaştır. Eksik, fazla, yinelenen kod ve ilçe adı, merkez kapsamı, il değişikliği/isim değişikliği ayrı raporlanır. Sadece sayının tutması yeterli değildir.
3. Alias girdileri kaynak + il kodu + ilçe kimliği + gerekçe/kanıt kapsamlı olmalı. İlçe adı veya koordinata göre fuzzy otomatik kabul yok. İl aliası bu sürümde yok.
4. Eksik ilçe: geçerli il varsa missing_district; null ilçe kimliği korunur. İzinli sınırla ayrı doğrulama olmadan atanmaz. İsim eşleşmesi konum doğruluğu değildir.
5. Sınır lisansı, tarih, parent il eşlemesi, geçerli geometri, sınır üzeri/çakışan poligon politikası, kaynakla kullanım koşulu tamamlanmadan üretim kapısı kapalı.

## Teknik adım
scripts/district_index.py saf eşleme motoru, tests/test_district_index.py 7 sentetik test. Dış tablo kabulü, dosya yükleyici, gerçek adaptör bağlantısı, alias gerekçe manifesti, nokta-poligon ve yayın izni sonraki işler. Motor kendi başına kaynak güveni sağlamaz. Örnek ID'ler demo; resmi kod gibi sunulmaz.
