# Gemini veri ve coğrafi denetim kararları — 13 Aralık 2026

Denetim tabanı d082a79; kullanıcı dört bölümlü Gemini raporunu paylaştı. Claude yeni bağımsız denetimi kota nedeniyle henüz yapılamadı. Rapor öneridir; hukuki veya teknik garanti değildir.

## Kararlar
- GEO-01: 0–500 m isteğe bağlı yaklaşık yerel AEQD mesafe teşhisi, varsayılan 0. Yalnız hiçbir poligonun kapsamadığı nokta için beyan edilen bilinen bölgeye mesafe; yanlış komşu bölge, sınır/çakışma, doğrulanmamış parent ve geçersiz koordinat otomatik kabul edilmez. Kıyı çizgisi ayrı veri olmadan kıyı tespit edilmez. Sonuç near_boundary_review, publication_approved false; tüm eşleşmelerde mekan kimliği ayrı kanıt gerektirir. 300–500 m otomatik buffer kabulü reddedildi. Mesafe yaklaşık ve uzun poligon kenarlarında projeksiyon/densifikasyon etkisi olabilir; yalnız triage.
- GEO-02: --details-out yerel isteğe bağlı tanı dosyası, varsayılan CI sadece özet. Çıktı sürüm hashlerini ve şekil kimliklerini içerir; lisans çözülmeden commit/yayın/artifact yok. İl alias tablosu ve 64 eski sınır eşleşmesini elle tamamlama ertelendi; hazır parent ilişkisi taşıyan sınır adayı öncelikli. İl kodu kaynağı kanıtlanmadan sabit tablo oluşturulmaz.
- GEO-03: ilçe/alias ve sınır satırlarında tip/zorunlu alan denetimi; hatalı alias kodu/id tipi kontrollü ValueError.
- GEO-04: TGA kodları tga: ad alanında yalnız referans; gerçek resmi kodları olduğu iddia edilmez. TÜİK/NVİ kod kapsamı ve kullanım hakkı ayrıca doğrulanacak. TGA kodlarının portal içi kimlik olduğu da kanıtlanmadı.
- geoBoundaries: ADM1 metadata CC BY-SA 2.0 ve ADM2 ODbL, 2021 referansı; 999 metadata vs 973 dosya farkı açık. Overture divisions ODbL, https://docs.overturemaps.org/attribution/ ; veri sürümü ve satır kaynağı kontrol edilir. OSM admin relation parent alanı evrensel garanti değil. Topografya/Overture gerçek kapsamı ölçülmeden geçiş yapılmaz.
- ODbL türetilmiş veri ve kolektif veri ayrımı kullanım şekline göre incelenir; yalnız build aşamasında kullanımın her durumda yükümlülük yaratmadığı varsayılmaz. https://osmfoundation.org/wiki/Licence/Community_Guidelines
- Google: statik Google kökenli içerik üretim aktarımı kapalı; sadece rating kaldırmak yeterli değil. Maps URLs bağımsız kaynak verisiyle arama/yönlendirme, site içi puan göstermez. Places API ücret/atıf/saklama/harita şartları ayrı karar. https://developers.google.com/maps/documentation/places/web-service/policies ve https://developers.google.com/maps/documentation/urls/get-started
- Foursquare ve Overture açık POI adayları, gerçek Türkiye kapsamı/lisans/sürüm/satır kökeni henüz doğrulanmadı. Mevcut Lezzet Atlası değiştirilmeyecek; çok kaynaklı eşleşme bağımsız kanıt ve manuel örneklem gerektirir.
- EPDK/operatör kimliği önce; lisans numarası fiziksel tesisin değişmez kimliği olarak doğrulanmadan kullanılmaz. Marka+75 m yakınlığı yalnız inceleme adayı, kalıcı ID değil. İç değişmez ID, sürümlü eşleme, kapanış/tombstone. 10 aynı koordinat kuralı kesin yanlış mekan kanıtı değil; alışveriş merkezi/çoklu operatör örnekleri.
- Kocaeli/Sakarya önerilen pilot; gerçek veri izin kapısı, kullanıcı kabulü ve Aşama 2A kapanış denetimi korunur. Main merge yok.

## Yeni öncelik
1. Güvenli girdi ve sınır yakınlığı düzeltmeleri + test.
2. Hazır üst il bilgili sınır adayını küçük kapsamda ölç (Topografya/Overture), 64 eski sınır için yeni manuel çalışma yapma.
3. Açık POI ve EPDK kaynaklarına ilişkin erişim, sürüm, lisans ve kimlik kanıtı; önce örneklem.
4. İzin manifesti, kalıcı sicil ve ayrı gerçek adaptörler, karantina/atomik çıktı.
5. 2A kapanış ve izinli 2B pilot; mobil keşfet/filtre/harita, sonra yaygınlaştırma.

Mevcut üç atlas bağımsız, kaynaklara yazılmayacak. ROADMAP ana aşamalarının kabul kapıları korunur.