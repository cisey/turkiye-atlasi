# V14 bağımsız teknik denetim paketi — Carbon / Claude

14 Aralık 2026. İnceleme tabanı: `asama-1-mobil`, kod commit
`1b53b073b581b8f163d39e60f7c613aef690c598` (sonraki STATUS ve bu dosya
yalnız belge). Repo: https://github.com/cisey/turkiye-atlasi .
Bu belge geliştiricinin kanıt listesi ve denetim isteğidir, bağımsız denetim
sonucu veya yayın onayı değildir. Son V4 HTTP koşusu henüz kesinleşmemiştir.

## Değişmez sınırlar

- Sadece sentetik veri. published_records=0, publication_approved=false.
- main, Gezi Atlası, Lezzet Atlası, Yakıt ve Şarj Atlası ve LocalRadar
  değiştirilmez. Public repo üçüncü taraf verisi için yayın izni değildir.
- Ücretli servis, sunucu, API, kart gerektiren deneme veya ücret aşımı yok.
- Denetmen salt okunur çalışır; commit, push, deploy, harici toplu istek yok.
- V3/V4 deneyleri gerçek kullanıcı keşif ekranına geçirilmemiştir.

## Kanıt ve dosya haritası

| Konu | Dosyalar / commit | CI |
|---|---|---|
| V3 paketleme | scripts/scale_preview.py; tests/test_scale_preview.py | [49234195185](https://github.com/cisey/turkiye-atlasi/actions/runs/49234195185) |
| V3 disk geçişi ve kurtarma | scripts/scale_release.py; tests/test_scale_release.py; scripts/scale_benchmark.py | [49234768013](https://github.com/cisey/turkiye-atlasi/actions/runs/49234768013) |
| V3 istemci | js/scale-reader.js; tests/scale-reader.cjs | [49235331847](https://github.com/cisey/turkiye-atlasi/actions/runs/49235331847) |
| V3 liste deneyi | experiments/v14/scale-demo.html; scale-demo.js; scale-browser.cjs; scale-network.cjs | [49235780895](https://github.com/cisey/turkiye-atlasi/actions/runs/49235780895), [49242432330](https://github.com/cisey/turkiye-atlasi/actions/runs/49242432330) |
| V3 sentetik arama/koordinat kümesi | experiments/v14-next/scale-view.cjs; scale-demo.html/js; spatial_fixture.py; scale-view-browser.cjs | [49243046594](https://github.com/cisey/turkiye-atlasi/actions/runs/49243046594) |
| V4 descriptor | experiments/v14-identity/descriptor_contract.py; test_descriptor_contract.py | [49243617738](https://github.com/cisey/turkiye-atlasi/actions/runs/49243617738) |
| V4 istemci | experiments/v14-identity/scale-reader-v4.js; reader_fixture.py; reader-test.cjs | [49243974458](https://github.com/cisey/turkiye-atlasi/actions/runs/49243974458) |
| V4 HTTP | experiments/v14-identity/reader-http.cjs; .github/workflows/scale-identity-test.yml | [49244281575](https://github.com/cisey/turkiye-atlasi/actions/runs/49244281575) — beklemede |

Kabul dayanakları: docs/V14_SCALE_PLAN.md ve docs/V14C_ACCEPTANCE_NOTES.md.
Tüm koşuların sonuçları log üzerinden yeniden doğrulanmalıdır; başarılı
iş akışının varlığı tek başına her iddianın test edildiği anlamına gelmez.

## Doğrulanmış sonuçlar

- V3 188 Python testi ve ayrı V4 6 Python testi başarılı (tek bir 194 test
  koşusu değil). 10k, 200k dengeli/dengesiz paketlerde tam sentetik kapsama.
- V3 200k dengeli root 42700 B, max part 39510 B, total 76411781 B;
  dengesiz root 42622 B, max part 96783 B, total 75443715 B.
  Worst first view 80898 / 193707 B. Tekrarlı release hash'leri eşit.
- V3 tek yazarlı Linux disk deneyi: 10k -> 200k, pointer replace hatası
  sonrası eski index korunur, yeniden deneme doğrulanır, bozuk aday restore
  reddedilir. 200k aktif doğrulama 2.162s, 10k restore 0.244s.
- V3 12 tarayıcı örneği: Chromium/WebKit, 360/390/430px, ilk görünüm
  3 istek, 80118/193707 B, en fazla 50 kart. İlk görünüm medyanları
  Chromium 58/57ms, WebKit 85/102ms (yerel HTTP).
- V3 390px üç tekrar: Chromium 150ms latency, 1.6Mbps down, 0.75Mbps up,
  CPU 4x, cache off: 1745/2247ms median, 1747/2248ms worst.
  WebKit yerel HTTP, throttle yok: 87/89ms median, 89/101ms worst.
  Sayfalama her iki motorda geçti: ilk 250 alt sayfalar ek fetch yok;
  251. kayıt bir yeni fetch; geri ve il değişimi denetlendi.
- V3 ayrı 10k mekânsal sentetik fixture: 250 ham kayıt, 64 küme,
  seçili alt alanda 25 kayıt, Türkçe toleranslı sayfa araması, ek fetch yok.
- V4 200k dengeli root42700 B/max64010 B/total96011781 B,
  dengesiz root42622 B/max96783 B/total95023715 B.
  İl ve veri sayfaları V3 ile byte eşit. Toplamda yaklaşık %26 artış.
  6 test: yanlış hash/count, geçerli descriptor ile yanlış hedef,
  bozuk veri, yanlış format, V3 izolasyonu.
- V4 Node VM 10k: 3 first-view, 3 warm ve 3 cold identity (root hariç),
  bozuk hedef reddi. V4 200k gerçek HTTP sonucunu son CI'dan al.

## Denetim soruları (kanıt, yeniden üretim ve önem derecesi iste)

1. C-003/C-004 gerçekten hangi kapsamda kapanabilir? V3 ve V4'ü ayrı
   değerlendir; demo başarılarını üretim entegrasyonu sayma.
2. Root hash zinciri bütünlük sağlar; root'un güvenilirliği kendiliğinden
   kanıtlanmaz. Tamamen yeniden hash'lenmiş kötü niyetli paket ve
   yanlış deploy/sürüm için hangi güven sınırı gerekli?
3. V4 projection doğrulayıcısı descriptor path/hash/count, format, scope,
   global coverage ve ID tekilliğini eksiksiz koruyor mu? Bozuk şema,
   duplicate JSON key, derin JSON ve hatalı türler kontrollü reddediliyor mu?
4. Soğuk V4 lookup il dizinini okumuyor. Build doğrulaması, doğrudan
   descriptor ve dönen ID kontrolü yeterli mi? Cache varsa tutarsızlık
   reddi; cache yoksa yanlış root/shard güven modeli açık mı?
5. 200k için part/root bütçeleri, aşırı uzun adlar, dengesiz grup dizini,
   çok sayıda sayfa, bellek ve büyük release boyutu. Fail-closed yeterli
   mi, ek parçalama hangi noktada gerekir?
6. JS fetch body byte limiti, path allowlist, redirect, timeout/abort,
   stale response, hızlı filtre değişimi, HTTP hata, Unicode ve JSON
   canonicalization. Test edilmemiş edge case'leri somut yaz.
7. V3 disk pointer commit noktası, fsync, aynı anda yazan süreçler,
   symlink/TOCTOU, kısmi release ve kurtarma. V4 fixture yazıcısı atomik
   store değildir; ayrı üretim uyarlaması gerekliliğini değerlendir.
8. V1/V2 favori ve kayıt defteri entegrasyonu (redirect/tombstone,
   migrasyon, source alias, eski ID, sürüm pinleme) V3/V4'te yok.
   Veri kaybı riski ve geçiş kabul testi öner.
9. Arama yalnız bir veri sayfasını kapsıyor; SVG görünümü yalnız sentetik
   koordinat kümesi. Gerçek harita, spatial index, ülke/il arama,
   rota koridoru ve viewport veri istek bütçesi henüz yok.
10. 50 kart/250 ham kayıt sınırları hangi katmanda zorlanıyor?
    Sayfa sırası, kısa ara sayfa, son sayfa, boş grup ve aynı koordinatta
    ayrı ID davranışını denetle.
11. Performans sonuçları CI yerel HTTP/emülasyon; fiziksel telefon değil.
    Parse/render ayrı ölçülmedi. V4 kimlik bayt maliyeti ve gecikme
    3 istek kazanımını dengeliyor mu? Gerçek Pages/CDN koşulları açık.
12. CI read-only, dependency pin, artifact kapsamı, branch protection,
    public veri sızıntısı ve ücretli servis yokluğu. Geliştirme dalı
    koruması ve tetikleyici yarışları.
13. Carbon önceki C-001/C-002/C-006/C-009 ve diğer C-001–C-020 bulgularının
    yeniden açılmasına neden olan regresyon var mı? V12/V13 kanıtlarını
    STATUS ve ilgili dosyalardan kontrol et.

## İstenen bağımsız rapor biçimi

- İncelenen kesin commit, koşu ID ve job logları; yapılmayan testleri ayır.
- Her bulgu için önem (kritik/yüksek/orta/düşük), dosya:satır,
  yeniden üretim, beklenen/gerçek davranış, etkisi, en küçük düzeltme ve
  kabul testi; önceki Carbon ID'si ile ilişkilendir.
- C-003/C-004 için ayrı durum: geçti / koşullu / kaldı.
- V14 sentetik prototip geçişi ve V15'e başlama için ayrı karar.
- Gerçek veri / canlı yayın için kesinlikle ayrı karar; henüz izin yok.
- Önceliklendirilmiş en fazla 5 sonraki iş; ücretsiz ve statik mimariyi koru.

Sonuç beklenmeden V14 tam kapatılmış sayılmaz. V15 yayın izni/veri kalite
kapıları, V16 Kocaeli/Sakarya izinli pilot, fiziksel telefon ve gerçek
Pages ölçümleri ayrı aşamalardır.
