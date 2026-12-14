# V15 — Wikidata müze pilotu kabul kararı (14 Aralık 2026)

## Lisans ve sınır

Wikidata ana ad alanındaki yapılandırılmış veriler CC0-1.0: https://www.wikidata.org/wiki/Wikidata:Licensing ve https://www.wikidata.org/wiki/Wikidata:Data_access (14 Aralık 2026 kontrolü). QID, Türkçe etiket, P31, P625 bu kapsamda incelenebilir. Commons fotoğrafları, Wikipedia metinleri, Google/kurum harita pinleri otomatik olarak bu kapsama girmez. İl/ilçe ve türetilmiş alanların kökeni ayrı. CC0 lisansı mekân/giriş konumu doğruluğu kanıtı değildir. Mevcut publication-v1.json ve sentetik adaptör kilidi değişmez.

## Sabit geçmiş kanıt

[İlk Wikidata run](https://github.com/cisey/turkiye-atlasi/actions/runs/49149908246) job 151194183230 ve [konum karşılaştırma run](https://github.com/cisey/turkiye-atlasi/actions/runs/49152138103) job 151201275280 logları yeniden okundu. İkisinde API yanıt SHA256 758c6a09b7ac3599db266e972813ac530e6693a8a772249d46e334ff5af2a916 aynı; 6 kurum karşılaştırmasında spatial_match. Ham yanıt yeniden elde edilmedi; tarihsel kayıt ve güncel bağımsız pin doğrulaması farklıdır. Dört eski revision EntityData ve oldid URL'si bu oturum web erişiminde açılmadı. Eski artifact içerikleri indirilmedi. Aşağıda yalnız kamuya açık QID, tarihsel sürüm, toplu ölçüm ve karar yer alır; koordinat kopyası yok.

| QID / geçmiş revision | Önceki bulgu | Yeni karar |
|---|---|---|
| Q6009286 / 2350386607 | Av Köşkü; Wikidata pin bina içinde/sınırında; kurum pini yok | Giriş noktası belirsiz; rota için tut |
| Q27890315 / 2564776604 | SEKA; kurum-Wikidata 217,4 m; wiki bina dışında 81,7 m | Pin çatışması; karantina |
| Q28136525 / 2578165464 | Sakarya Müzesi; kurum-Wikidata 127,1 m; ikinci kurum-Wikidata 103,7 m | Pin çatışması; karantina |
| Q20476230 / 2578165302 | Ali Fuat Paşa; 62,6 m; kurum çevre tarifi | Giriş ve doğru pin belirsiz; karantina |

Dört zor adayın hiçbirini yayın için onaylama. Kapsamı gereksizce genişletmeden, önceki altılı çalışmanın iki daha yakın adayını **sonraki** küçük pilotun ilk sırasına al: Q28197519 / 2578165491 (Kocaeli Arkeoloji, 21,9 m) ve Q6047922 / 2578164945 (Deprem ve Kültür, 22,6 m). Yakınlık yalnız tanısal; giriş ve bağımsız kaynak zinciri halen doğrulanmadı. 0 gerçek yayın.

## Sonraki kabul

İki adayın sabit entity revision ve ham byte digest'i, Türkçe etiket/P31/P625 kanıtı, kurum kimliği, ilçe ve izinli konum/giriş kanıtı ayrı doğrulanır. Kurum/Google pinleri ortak veri paketine kopyalanmaz. Kaynak/alan/derivation policy ancak gerçek kanıtla güncellenir; sabit revision erişimi başarısızsa aday bekler. Ortak V3 okuyucu ve kullanıcı arayüzü entegrasyonu (D-02) izin araştırmasıyla paralel ilerleyebilir; sentetik veriyle, mevcut favorileri koruyarak. D-01 eski artifact sahibi işlemi ve D-06 ilk merge kapısı açıktır. Ücretli servis yok; main ve mevcut üç atlas değişmez.
