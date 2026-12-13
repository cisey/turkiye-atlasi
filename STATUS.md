# Durum kaydı — 2026-12-13

- [x] Modüler birleşim kararı ve başlangıç planı.
- [x] Yeni özel GitHub deposu ve yazma yetkisi doğrulandı.
- [x] Altı başlangıç dosyası depoda okunarak doğrulandı; yeniden yükleme gereksiz.
- [ ] Aşama 0: ilk alt adım tamamlandı, tam denetim sürüyor.
- [ ] Aşama 1–9: ROADMAP.md.

Denetim commit: 1c97d9af599fa8962a27ca442ef2115f4e5beee7.
Değişen dosyalar: docs/SOURCE_AUDIT.md ve STATUS.md.
Test: beş kaynak JSON dosyası ayrıştırıldı; kayıt sayısı, alanlar, id varlığı/tekrarı ve kaba koordinat kutusu ölçüldü. Rapor tekrar okunarak doğrulandı (blob 3aeed54d7235f5330727dfc7d7e07d00698d2489).
Engeller: Google kaynaklı alanların yeniden kullanım kısıtları, istasyonlarda kararlı id yokluğu; kaynak commit SHA, byte boyutları, tüm iller ve lisans/servis denetimi bekliyor. Kaynak depolara yazılmadı; kod, üretim veri aktarımı ve yayın yok. Dokümantasyon küçük değişiklik olduğu için main dalına kaydedildi.
İkinci alt adım commit: 9ec8926893a6c434b917bae40bfc00108924b943. Dört kaynak main SHA doğrulandı; LICENSE ve README köken beyanları kontrol edildi; alan bazlı ihtiyatlı yayın matrisi ve OSM/OSRM/Google politika bağlantıları rapora eklendi. Önceki blobların bu SHA'larla eşleşmesi henüz test edilmedi. Üretim verisi aktarılmadı.
Sıradaki tek iş: sabit commit üzerinden JSON byte/kayıt ölçümü, il sayımı ve istasyon kimlik/tekrar denetimi. Kullanıcıdan şimdilik işlem gerekmiyor.
