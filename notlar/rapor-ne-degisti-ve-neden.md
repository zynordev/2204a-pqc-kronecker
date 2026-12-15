# Raporda ne değişti ve neden (12 Aralık)

Bu liste, `08-proje-raporu-2204a.md` içinde yaptığım değişiklikleri gösteriyor. Eklediğim
cümleler kısa ve düz tutuldu. Amaç, her maddeyi anlayıp **kendi cümlelerinle** yazman.
Hiçbir yeni sayı uydurulmadı; sayıların hepsi E8 ham çıktılarından (`experiments/08-derin-guvenlik/cikti_e8*.txt`).

Not: Raporda ayrı bir "iddia tablosu" yok. İddialar Özet, Amaç, H1–H4, Katkılar ve Sonuç'ta
duruyor. Değişiklikleri bu yerlerin hepsine yansıttım. (Öğrenme rehberindeki iddia tablosunu 17 Aralık'ta
sen dolduracaksın; aşağıdaki maddeler oraya da girmeli.)

## 1. Güvenlik iddiasını daraltma

| Bölüm | Önce | Sonra | Neden |
|---|---|---|---|
| 1. Amaç, ilk cümle | "hangi koşullarda **doğru**, **hızlı** ve **güvenli** yapılabildiğini" | "doğru ve hızlı" + "genişlik yetersizse hata gizli anahtara bağlı mı". Ek cümle: güvenlik iddiamız yalnızca "genişlik yeter, taşma olmaz"; sabit zamanlılık iddia edilmiyor. | "Güvenli" kelimesi, jüriye zamanlama ve ağ güvenliğini de kanıtladığımızı düşündürüyordu. Bunları kanıtlamadık. |
| Özet | "PQC-Drop'ta Wi-Fi paket yakalamasıyla **doğrulanmış**, ESP32'de sınanmıştır" | Decaps'ta dışarıya bilgi sızmadığı; sabit zamanlılık iddia edilmediği; PQC-Drop'ta kimlik doğrulama olmadığı yazıldı. Wi-Fi/ESP32 cümlesi çıktı. | "Doğrulanmış" abartıydı. Wi-Fi deneyi yalnızca metnin açık görünmediğini gösteriyor. |
| 5. Sonuç, yeni paragraf | yoktu | "Doğru genişlik, güvenli uygulama demek değildir." | Sonuç bölümü, özetle aynı sınırı söylemeli. |
| Katkılar sonu | — | E8'de güvenlik sınırlarının incelendiği eklendi. | E8 yeni bir deney; okuyucu nereden geldiğini bilmeli. |

## 2. Zamanlama (yeni 4.5 ve Sınırlılık 4)

| Önce | Sonra | Neden |
|---|---|---|
| Sınırlılık 3: "sabit zamanlı değil, incelenmedi" | Ölçülenler yazıldı: paket(s) 196–205 iç basamak, anahtar başına en çok ~5 bit, tek çarpımda ~0,3 µs/sıfır katsayı; Decaps'ta 1.920 ölçümde fark görülmedi; PQC-Drop her bağlantıda yeni anahtar üretiyor. | Artık ölçtük. "İncelenmedi" yazmak yanlış olurdu. Ama "sızıntı yok" da yazmadık: Decaps'ta görmemek, olmadığı anlamına gelmiyor. |

Dikkat: Koordinatörün notunda "200–205 basamak" yazıyordu. Ham çıktıda en küçük değer 196 (500 anahtarda yalnız 1 polinom). Raporda doğru aralığı (196–205) kullandım.

## 3. H4'ün tam Decaps ile düzeltilmesi (4.4 sonu, yeni Tablo 14)

| Önce | Sonra | Neden |
|---|---|---|
| "Kapsül açmanın tamamı çalıştırılmadı", "zamanlama ölçülmedi" | Tablo 14: elle kurulmuş c'de Decaps her zaman aynı sahte anahtarı döndürdü (40/40). Normal c'lerde hata yalnız ℓ ≤ 17'de. | Yeniden şifreleme denetimi (Fujisaki–Okamoto) ve örtük reddetme yüzünden taşma dışarıya çıkmıyor. Bunu önce sözle söylüyorduk, şimdi ölçtük. |
| Sınırlılık 4 | Sınırlılık 5: tam Decaps yapıldı ama sınırlı sayıda anahtarla ve yalnız 512/768. | Dürüst kapsam. ML-KEM-768'de 18–20 bit ölçülmedi, bu yüzden "ölçülen genişlikler içinde" yazdım. |
| Öneri 4: "Decaps'ın tamamı ölçülmeli" | Öneri 4: sabit zamanlı C/donanım uygulaması ve 1024 ile genişletme. | Eski öneri yapıldı. |

## 4. PQC-Drop'ta araya giren saldırgan (MITM)

| Bölüm | Önce | Sonra | Neden |
|---|---|---|---|
| 3.8 | — | "Alıcı her bağlantıda yeni anahtar üretir. Karşı tarafın kimliği doğrulanmaz." | Kodda gerçekten böyle (`pqcdrop.py`, `el_sikis_alici`). |
| 4.5 | — | Gösterim: saldırgan metadata'yı değiştirdi, alıcı fark etmedi. "KUANTUM KORUMALI" yalnız anahtar kurulumunu anlatır, güvenli aktarım demek değildir. | Arayüz ile raporun sınırlılık maddesi çelişiyordu. |
| Sınırlılık 8 (eski 7) | MITM vardı | E8'de gösterildiği ve arayüz ifadesinin bunu yansıtmadığı eklendi. | Tutarlılık. |
| Öneri 6 | "karşı tarafı doğrulama eklenmeli" | Kısa doğrulama kodu (iki ekranda karşılaştırılan sayı) veya ML-DSA (FIPS 204) imzası; o zamana kadar arayüzde "kimlik doğrulama yok" uyarısı. | Somut gelecek çalışma. |

Uygulama kodundaki "KUANTUM KORUMALI" yazılarını (gui.py, tui.py) **değiştirmedim**. Bunu değiştirmek ister misin, sen karar ver.

## 5. Python kıyası ve NTT

| Bölüm | Önce | Sonra | Neden |
|---|---|---|---|
| Sınırlılık 1 | "Python uygulamalarına aittir" | "CPython'a özgüdür"; NTT Python'da yorumlanırken büyük sayı çarpımı C çekirdeğinde. | Kıyas adil değil; jüri bunu sorar. |
| Yeni Sınırlılık 2 | — | Ters/ileri NTT süresi ayrı ölçülmedi; yavaşlığın ne kadarının buradan geldiği bilinmiyor. | Bu bilgi metinde dağınıktı, sınırlılıklarda yoktu. |
| 3.6 | "bağımsız kalem olarak kaydedilmemiştir" | "ayrı ölçülmemiştir. Bu yüzden ... bilinmemektedir." | Daha açık. |

## 6. E3-ek işlemci modeli

3.7.1 ve Sınırlılık 1'e "işlemci modeli kaydedilmemiştir" düz cümle olarak yazıldı. E8 bilgisayarı için de aynı not eklendi (orada da yalnız "x86_64" kayıtlı).

## 7. E5 ve E6 eke taşındı, ESP32 MPI yer tutucusu

| Önce | Sonra | Neden |
|---|---|---|
| 4.5 (E5) ve 4.6 (E6) Bulgular'daydı | "Ek A. Ana Soruyla Bağlantısı Sınırlı Deneyler" altında A.1 ve A.2; tablolar A1, A2 oldu. Yöntem paragrafları da oraya taşındı. Tablo 4'te "(Ek A)" işareti. | İkisi de dört araştırma sorusuna cevap vermiyor. E6 Kronecker bile değil (büyük sayı paketlemesi yok). |
| — | A.3: "ESP32 donanım büyük sayı çarpıcısı (E7, ölçüm bekleniyor)" + `[Ölçüm sonucu buraya eklenecek.]` | Kart sonucu yok. Ölçülmemiş sayı yazılmadı. |
| A.1 sonu | — | "Metnin açık görünmediğini gösterir; etkin saldırgana karşı koruma göstermez." | E5'in ne kanıtladığını sınırlamak için. |

## 8. Diğer

- İş-zaman çizelgesine "Güvenlik kapsamı analizi (E8) — Aralık" satırı eklendi.
- Yapay zekâ kullanımı: "E8 betikleri bir yapay zekâ ajanıyla yazılıp çalıştırıldı" eklendi. Bu dürüstlük için gerekli; jüri sorarsa ham çıktıları kendin açıklayabilmelisin.
- E8 betikleri ve ham çıktıları aynı dala eklendi (`experiments/08-derin-guvenlik/`), çünkü rapor artık onlara atıf yapıyor.

## Kendini kontrol et

1. "Taşma olmaz" ile "güvenli" neden aynı şey değil?
2. Elle kurulmuş şifreli metinde içeride taşma olduğu hâlde neden dışarıya bilgi çıkmıyor?
3. Zamanlama farkı tek çarpımda görülüyor ama Decaps'ta görülmüyor. Bu neden "sızıntı yok" demek değil?
4. AES-GCM etiketi geçerliyse, veri neden yine de saldırgandan gelmiş olabilir?
5. E6 neden "Kronecker deneyi" sayılmaz?
