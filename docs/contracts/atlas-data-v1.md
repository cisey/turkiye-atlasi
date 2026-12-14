# atlas-data-v1 — hedef üretim sözleşmesi
Durum: gerçek okuyucu ve Keşfet/Favoriler bağlantısı eklendi; yerel derleyici eklendi; gerçek paket ve yayın anahtarı henüz yok, yayın kilidi kapalı. Eski sentetik formatlardan sessiz geçiş yok.

## Paket
Kök: format="atlas-data-v1", release (64 küçük hex), generated_on (ISO tarih), publication_approved=true yalnız yetkili kapı sonrası, parts[] (province_code, type, relative path, sha256, count, bytes). Same-origin sabit path allowlist; parça release aynı, records[] sayısı eşit. Shell beklenen release pinini doğrular; hash doğrulanmadan veri kabul edilmez. Kayıt ID parçalarda benzersiz. Küçük pilotta ilk görünüm <100 KB ham hedef; gerçek ölçümle revize. Karantina/ham kaynak/özel inceleme yayın dizinine girmez.

| Alan | Biçim |
|---|---|
| id | place:<32 küçük hex>, sicilde bir kez ayrılır, ad/koordinat/kategori/sürümden bağımsız |
| name | doğrulanmış gösterim adı |
| type, category | gezi/lezzet/akaryakit/sarj, açık sürümlü taksonomi; bilinmeyen karantina |
| province_code, district_id, district_name | 01..81, izinli doğrulanmış ilçe veya null; merkez uydurma yok |
| location_tier | 1 kurum/il doğrulanmış; 2 ayrıca gösterim noktası; 3 ayrıca doğrulanmış erişim |
| lat, lon | tier1 ikisi null; tier2/3 sonlu WGS84 doğrulanmış fiziksel nokta |
| access_points | ayrı id, mode walking/driving, role entrance/exit/parking, lat/lon, evidence; tier1/2 boş; tier3 en az bir uygun doğrulanmış hedef |
| attributes | izinli tür alanları brand/muzekart/charge_kw/charge_type/station_features; bilinmeyen null, puan/yorum yok |
| links | source_url zorunlu HTTPS, official_url nullable HTTPS; maps_url yalnız doğru fiziksel hedefe, tier1 null |
| provenance | gösterilen alan bazında source/source_id, sabit revision/hash, lisans/atıf, verified_on, kanıt; adapter rule_version + Git commit |
| aliases | açık onaylı source/source_id eşlemesi; eski ID yeniden atanmaz; belirsiz karantina |

Tier1 kurum bağlantısı; tier2 "Konumu haritada gör", rota değil; tier3 yalnız ilgili doğrulanmış mod/rol için yol tarifi, çıkış giriş değildir. İzin, dönüşüm ve fiziksel güven ayrı. Koordinat hassasiyeti ve OSM yakınlığı tanısal. Tek yeni gerçek favori deposu ID bazlı; eski sentetik veri silinmez; A→B→geri ve belirsiz alias korunur. Uygulama/test grup2.

## Uygulama ayrıntısı
Güvenilir HTML `atlas-data-pin` meta değeri `release:manifest_sha256` (iki 64 hex). Pin yokken eski sentetik önizleme; pin var ama hatalıysa gerçek ekran fail-closed. Kök `data/index.json`, parçalar `data/releases/<release>/iller/<il>/<type>/<0000>.json`, parça alanları format/release/publication_approved/province_code/type/records. v0.1 sınırları: manifest 100 KiB, parça 256 KiB/250 kayıt, en çok 5000 kayıt ve 324 parça; genişleme ölçümle. Provenance `{fields,rule_version,adapter_commit}`; fields gösterilen dolu alanlar, identity ve tier için ayrı dependency listeleri; links/attributes alt alanları ayrı; dependency `{source,source_id,revision,license,attribution,verified_on,evidence_url}`. Reader izin kanıtını kendisi doğrulamaz; bağımsız paket onayına güvenir. Tier2/3 konum bağlantısı güvenilir koordinatlardan oluşturulur, kaynak URL otomatik rota olmaz. Gerçek favoriler ayrı `turkiye-atlasi:favorites:v1` anahtarında Web Locks ile ID ve son parça yolu; kayıt başka parçaya taşındığında otomatik çözüm henüz yok, favori kaybolmaz ve eski konum gösterilmez. Tam paket üretim validator ve çapraz parça kimlik/alias, gerçek A→B→geri, gerçek harita ve ilçe filtresi sonraki işler.

## Yerel derleyici ve gerçek kimlik sicili
`scripts/atlas-compiler.cjs` tek okuyucunun record validator'ını kullanır; tüm parçalar arası ID/alias çakışması, kayıt/manifest boyutu, kaynak sicili ve byte SHA bağlı açık onay kontrol edilir. `atlas-identity-v1` olayları allocate/attach/retire; UUID bağımsızdır, eski alias emekli kimlikten bile başka kimliğe atanamaz. Önceki sicil verilirse append-only geçmiş doğrulanır; ilk gerçek sicil 10 ayrılmış kimlikle oluşturuldu; 7 Wikidata alias bağlı, 3 bekliyor. `atlas-approved-records-v1` ve `atlas-release-approval-v1` ayrı girdilerdir, kurum adayları doğrudan kabul edilmez. Onay belgesi yetki veya fiziksel doğruluk kanıtının yerine geçmez; D-01/D-06 ve gerçek alan incelemesi dış kapıdır. CLI yeni yerel dizine yazar, pin/HTML/main/yayın değiştirmez. Gerçek onay girdisi olmadan çalıştırılmayacak. İlk sürüm için önceki sicil yok, sonraki sürümlerde önceki sicil karşılaştırması zorunlu işletim kuralıdır.

Yerel derleyici girdi/sicil üst sınırı 32 MiB, onay belgesi 16 KiB; tarayıcıdaki 256 KiB parça ve 100 KiB manifest sınırları değişmez.
