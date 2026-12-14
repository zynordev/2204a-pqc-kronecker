# E8: Güvenlik analizini derinleştirme (zamanlama, tam Decaps, MITM)

Bu not, bir arkadaşının yaptığı üç eleştiriyi ölçümlerle sınıyor. Notu sen okuyup anlayasın diye
yazdım. **Rapor metni değil.** Rapora ne yazacağına sen karar vereceksin. Sonda her başlık için
"rapora girmesi gereken noktalar" listesi var, ama o cümleleri senin kurman gerekiyor.

Çalıştırma (depo kökünden):

```
PYTHONPATH=src python experiments/08-derin-guvenlik/e8a_zamanlama.py   # ~2 dk
PYTHONPATH=src python experiments/08-derin-guvenlik/e8b_tam_decaps.py  # ~4 dk
PYTHONPATH=src python experiments/08-derin-guvenlik/e8c_mitm.py        # birkaç saniye
```

Ham çıktılar şu dosyalarda: `cikti_e8a.txt`, `cikti_e8b.txt`, `cikti_e8c.txt`. Ölçümlerin hepsi
x86_64 üzerinde, Python 3.13 ile, tek bir bilgisayarda alındı.

## Kısa özet

| Eleştiri | Rapor bugün ne diyor? | Ölçtüğümüz | Sonuç |
|---|---|---|---|
| 1. Zamanlama yan kanalı | Sınırlılık 3 ve 4.4'te tek cümle: "sabit zamanlı değil, incelenmedi" | paket(s)'in uzunluğu, tek çarpımın süresi, Decaps'ın süresi | **Sızıntı var ama küçük.** Uzunluk gizli s'e bağlı ve tek çarpımda süre farkı ölçüldü. Decaps düzeyinde, 1.920 ölçümde fark görülmedi. Sızan bilgi anahtar başına en çok ~5 bit. "Anahtar sızar" iddiası gösterilmedi. |
| 2. H4 tam Decaps'ta yok | Sınırlılık 4 ve Öneri 4: "kapsül açmanın tamamı çalıştırılmadı" | Elle kurulmuş c ve dürüst c ile tam Decaps | **Elle kurulmuş c ile kehanet (oracle) yok:** örtük reddetme her durumda aynı sahte anahtarı döndürüyor. Dürüst c'lerde hata yalnızca ℓ ≤ 17'de var. |
| 3. PQC-Drop'ta MITM | Sınırlılık 7 ve Öneri 6 bunu söylüyor, ama arayüzde "KUANTUM KORUMALI AKTARIM" yazıyor | Gerçek el sıkışma fonksiyonlarıyla araya girme gösterimi | **Açık gerçek.** Saldırgan metadata'yı okudu ve değiştirdi, alıcı hiçbir şey fark etmedi. Taahhütlü doğrulama koduyla (SAS) saldırı görünür hâle geliyor. |

---

## 1. Zamanlama yan kanalı

### Fikir (basitçe)

Kronecker'de gizli polinom s tek bir büyük sayıya dönüşüyor: paket(s) = s₀ + s₁·2²⁴ + s₂·2⁴⁸ + …
Python bu sayıyı 30 bitlik "basamaklar" hâlinde tutuyor ve **baştaki sıfır basamakları saklamıyor.**
s'in en üstteki katsayıları 0 ise sayı kısalıyor. Kısa sayıyla çarpma ve mod alma da biraz daha az
sürüyor. Süreyi ölçen biri, sayının kısa mı uzun mu olduğunu tahmin edebilir. Bu da gizli s hakkında
bilgi demek.

### Ölçümler

**A1: Uzunluk gerçekten s'e bağlı mı?** Evet, bu kesin.

500 ML-KEM-768 anahtarında, 1.500 polinom incelendi:

- En üstte 0 olan katsayı sayısı: 0 tane (897 polinom), 1 tane (372), 2 tane (157), 3 tane (54), 4 ve daha fazla (20).
- paket(s)'in basamak sayısı 196 ile 205 arasında değişiyor.
- Dışarıdan görülebilecek en fazla bilgi, bu basamak sayısının entropisi kadar: **polinom başına
  1,65 bit, ML-KEM-768 anahtarı başına en çok yaklaşık 5 bit.** Karşılaştırma için, gizli anahtarın
  tamamı yüzlerce bitlik bilgi taşır.

**A2: Bu uzunluk farkı süreye yansıyor mu?** Tek bir çarpımda yansıyor.

Bir iç çarpım terimi (paketleme, çarpma, mod 2^(nℓ)+1 ve açma) yaklaşık 240 µs sürüyor:

- Mevcut motorda (`isaretli24-bayt-negmod`) sıfır olan her baştaki katsayı süreyi **yaklaşık 0,32 µs** kısaltıyor.
- 0 ve 4 sıfır arasındaki fark +1,45 µs. %95 güven aralığı +0,5 … +2,2 µs. Aralık 0'ı içermediği için fark istatistiksel olarak gerçek.

**A4: Decaps'ın tamamında görülüyor mu?** Bizim ölçümümüzde görülmedi.

Kurulum şöyleydi: 8 anahtarın hiç baştaki sıfırı yoktu, 8 anahtarın toplamda 4 veya daha fazla
baştaki sıfırı vardı. Her biri 120 kez, karışık sırayla ölçüldü.

| Motor | Decaps medyanı | Fark (sıfır yok − çok sıfır) | %95 GA | Tek ölçüm saçılımı (ÇAA) |
|---|---|---|---|---|
| NTT (standart) | 10,9 ms | −9 µs | −59 … +37 µs | 585 µs |
| Kronecker (mevcut) | 14,6 ms | −48 µs | −126 … +68 µs | 1.360 µs |
| Kronecker (sabit genişlik) | 13,8 ms | −41 µs | −92 … +5 µs | 860 µs |

Beklenen sinyal yaklaşık 1,5 µs, gürültü ise yaklaşık 1.000 µs. Kaba bir hesapla, farkı görebilmek
için **aynı anahtarla milyonlarca (yaklaşık 7 milyon) ölçüm** gerekir. Bu hesap, aynı bilgisayardaki
ölçüm içindir. Ağ üzerinden ölçülürse gürültü çok daha büyük olur.

**A3: Standart NTT yolu sabit zamanlı mı?** Hayır.

Python'un küçük sayı işlemleri de değere bağlı. Örneğin `(a − b) % q` işlemi, a − b negatif
olduğunda yaklaşık 2 ns daha uzun sürüyor. NTT kodu bu işlemi binlerce kez yapıyor. Python'daki
hiçbir ML-KEM uygulaması sabit zamanlı değildir. Kronecker yeni bir sorun icat etmiyor, ama **yeni
ve daha büyük bir bağımlılık ekliyor.** Bu bağımlılık doğrudan gizli s'in yapısıyla ilgili, kolay
açıklanıyor ve tek çarpımda ölçülebiliyor.

### PQC-Drop için ne anlama geliyor?

Zamanlama saldırısı, **aynı gizli anahtarı** çok kez ölçmeyi gerektirir. PQC-Drop ise her bağlantıda
yeni bir anahtar çifti üretiyor (`pqcdrop.py` içinde `el_sikis_alici` → `mlkem.keygen`). Bu yüzden
her anahtar yalnızca bir kez kullanılıyor ve saldırganın tek bir ölçümü oluyor. Bu kullanımda
pratik bir saldırı görmüyoruz.

Ama dikkat: Kronecker motoru, anahtarın uzun süre saklandığı bir sunucuda kullanılsaydı bu koruma
ortadan kalkardı.

### Arkadaşın haklı olduğu ve olmadığı yerler

- **Haklı:** Uzunluk gizli anahtara bağlı. Python'da Kronecker sabit zamanlı değil. Rapor bunu tek
  cümleyle geçiyor.
- **Gösterilmedi:** "22 bit seçsen bile sistem anahtar sızdırır." Ölçtüğümüz mekanizma anahtar başına
  en çok ~5 bit sızdırıyor, anahtarın tamamını değil. Decaps düzeyinde de bu ölçümle görülemedi.
- **Bilinmeyen:** CPython'un Karatsuba çarpımı, iç adımlarda da baştaki sıfırları atıyor. Bu yüzden
  s'in ortadaki katsayılarına bağlı başka küçük farklar olabilir. Bunu sistematik olarak ölçmedik.

### Çözüm önerileri

1. **Sabit genişlik ("nöbetçi bit") prototipi.** Dosya: `sabit_genislik.py`.
   - Fikir: paket(s)'e T = 2^(nℓ+1) eklenir. Böylece sayının basamak sayısı her zaman aynı kalır
     (A1: 0 ve 8 sıfırda ikisi de 205 basamak).
   - Mod M = 2^(nℓ)+1'de 2^(nℓ) ≡ −1 olduğu için, eklenen kısım sonda yalnızca **+2U** ile düzeltilir.
     U şifreli metinden gelir, yani açık bir değerdir.
   - Sonuç: 300 rastgele testte mevcut motorla bire bir aynı çıktı.
   - A2'de eğim −321'den **−84 ns/sıfır**'a düştü. Güven aralığı 0'ı içeriyor, yani artık anlamlı bir fark görünmüyor.
   - Üstelik yaklaşık %5 daha hızlı (230 µs, 242 µs'ye karşı).
   - **Ama bu Python'u sabit zamanlı yapmaz.** Yalnızca bizim bulduğumuz uzunluk bağımlılığını kapatır.
2. **Gerçek çözüm: C veya donanım.** Çarpma, sabit sayıda limb (sözcük) ile ve dallanmasız kodla
   yapılmalı. Ciddi uygulamalar böyle yapar. Örneğin KyberSlash (Bernstein ve ark., 2024) tam olarak
   gizli değere bağlı bir bölme süresinden çıkmıştır.
3. **ESP32 testi (E7 için öneri).** mbedTLS'in `mbedtls_mpi_mul_mpi` fonksiyonu da baştaki sıfır
   limb'leri atlıyor ve ESP32'nin RSA donanımı işlenen uzunluğuna göre çalışıyor. Bu yüzden aynı etki
   kartta da beklenebilir. Test şöyle yapılabilir:
   - Aynı U ile iki s hazırla: (a) rastgele s, (b) en üst 8–16 katsayısı 0 olan s.
   - Her birini 100 kez çarp ve çevrim sayısını karşılaştır.
   - Fark çıkarsa, düzeltme kartta da aynı: s'i sabit genişlikte yükle (nöbetçi bit), ya da MPI'yi
     sabit boyuta `mbedtls_mpi_grow` ile büyüt ve süreyi yeniden ölç.

---

## 2. H4: tam ML-KEM.Decaps üzerinde

### Hatırlatma: Decaps ne yapıyor? (FIPS 203, Algoritma 18)

1. Şifreli metni çöz ve m′ mesajını bul.
2. m′'den anahtarı ve rastgeleliği türet. **Mesajı yeniden şifrele** ve c′ elde et.
3. c′ gelen c'ye eşit değilse, gerçek anahtar yerine sahte bir anahtar döndür: K̄ = J(z‖c).
   Buna **örtük reddetme** denir: hata mesajı yok, yalnızca "yanlış" bir anahtar dönüyor.

### B1: Elle kurulmuş şifreli metin (E4'teki girdinin aynısı)

ML-KEM-512'de 40 anahtar kullanıldı. Bunların yarısında s₀'ın normu yapay olarak 340'a çıkarıldı.

| ℓ | m′ bozuldu | Decaps = J(z‖c) (sahte) | dar ℓ çıktısı = doğru ℓ çıktısı |
|---|---|---|---|
| 18 | 29/40 | 40/40 | 40/40 |
| 19 | 40/40 | 40/40 | 40/40 |
| 20 | 1/40 | 40/40 | 40/40 |
| 22 | 0/40 | 40/40 | 40/40 |

Bu tablo üç şey gösteriyor:

- **Taşma içeride gerçekten oluyor:** m′ bozuluyor.
- **Dışarıya hiçbir şey çıkmıyor.** Elle kurulmuş c, yeniden şifreleme kontrolünden zaten hiç
  geçemiyor. Bu yüzden Decaps her durumda aynı sahte anahtarı döndürüyor. Taşma olsa da olmasa da
  çıktı bit bit aynı. Yani bu girdiyle bir kehanet (oracle) yok. Raporun 4.4'te sözle söylediği şey,
  artık ölçümle de doğrulandı.
- **Neden ℓ = 20'de m′ neredeyse hiç bozulmuyor?** Taşmada katsayı 2^ℓ kadar kayıyor. Mod q'da
  2²⁰ ≡ −59, yani küçük bir kayma, ve mesaj biti çoğu zaman değişmiyor. Buna karşılık 2¹⁹ ≡ 1635 ≈ q/2,
  yani bit hep değişiyor. (E4.2'de "20 bitte çarpım bozuldu" demiştik, bu doğru. Ama çarpımın
  bozulması, mesajın bozulması demek değil.)

### B2: Dürüst şifreli metinler

Şifreli metinler standart Encaps ile üretildi. Sonra dar ℓ ile Decaps yapıldı. Ayrıca "hata
artırma" denendi: çok sayıda c üretip ‖u‖₂'si en büyük olanları seçmek.

| ℓ | ML-KEM-512 (rastgele / seçilmiş c) | ML-KEM-768 (rastgele / seçilmiş c) |
|---|---|---|
| 14–16 | 600/600 hatalı | 360/360 hatalı |
| 17 | 371/600 / 399/600 | 33/360 / 36/360 |
| 18 | 0/600 | — |
| 21–22 | 0/600 | 0/360 |

Gerçek bir kehanet ancak buradan çıkabilir: dürüst bir c'de Decaps yanlış anahtar verirse, karşı
taraf bunu fark eder. PQC-Drop'ta bu şöyle görünür: alıcı metadata'yı çözemez, "GÜVENLİK İHLALİ …
Saldırı tespit edildi" yazar ve bağlantıyı kapatır (`pqcdrop.py`, `dosya_al`). Yani **gözlenebilir bir
kanal var.** Yine de üç neden bu kanalı kullanılamaz kılıyor:

- PQC-Drop 24 bit kullanıyor. Teorem 1'e göre bu genişlikte taşma hiç olamaz, ölçümde de 0 hata çıktı.
- Hata yalnızca ℓ ≤ 17'de görülüyor. Bu genişlikte uygulama zaten bozuk: ML-KEM-512'de dürüst
  bağlantıların yarısından fazlası başarısız oluyor.
- Anahtar her bağlantıda yenileniyor. Hata artırma saldırıları ise aynı anahtara binlerce sorgu
  gerektirir. Bizim basit hata artırma denememiz oranı da anlamlı biçimde artırmadı.

---

## 3. PQC-Drop'ta araya giren saldırgan (MITM)

### C1: Gösterim

`e8c_mitm.py`, PQC-Drop'un **gerçek** `el_sikis_alici` ve `el_sikis_gonderici` fonksiyonlarını
kullanıyor. Saldırgan iki ayrı el sıkışma yapıyor: göndericiye "alıcı" gibi, alıcıya da "gönderici"
gibi davranıyor. Sonuç (`cikti_e8c.txt`):

- Saldırgan iki tarafla da ortak anahtar kurdu.
- Metadata'yı (dosya adı, boyut, SHA-256) okudu ve değiştirdi.
- Alıcı değiştirilmiş metadata'yı **geçerli AES-GCM etiketiyle** kabul etti. Hiçbir uyarı çıkmadı.

Sebebi basit: AES-GCM yalnızca "bu veriyi, anahtarı bilen biri gönderdi" der. Kimin gönderdiğini
söylemez. Saldırgan da anahtarı biliyor, çünkü el sıkışmayı onunla yaptın.

Rapor bu durumu sınırlılık 7'de zaten söylüyor, bu iyi. Sorun, arayüzlerin buna uymaması:
`gui.py` ve `tui.py` "KUANTUM KORUMALI AKTARIM" ve "Saldırı tespit edildi" yazıyor. Jüri uygulamayı
görünce bu sözlerle sınırlılık maddesi arasındaki çelişkiyi fark eder.

### Düzeltme seçenekleri

1. **Taahhütlü kısa doğrulama kodu (SAS).** `e8c_mitm.py`, C2'de çalışan bir örneği var.
   - İki ekran da SHA-256(ek ‖ c ‖ N_R)'den üretilen 6 haneli bir kodu gösterir. Kullanıcılar
     kodları karşılaştırır: tutuyorsa devam ederler.
   - Saldırgan varsa kodlar tutmaz. Gösterimde 397298 ile 919884 çıktı.
   - **Taahhüt neden şart?** Saf H(ek ‖ c) kullanılsaydı, c'yi seçen saldırgan yaklaşık 10⁶ deneme
     yaparak aynı kodu tutturabilirdi. Bunu önlemek için alıcı, rastgele N_R'yi c gelmeden önce
     yalnızca özet olarak gönderir ve c geldikten sonra açıklar. Bluetooth eşleştirmesindeki "sayılar
     aynı mı?" sorusu da aynı fikre dayanır.
   - Kullanıcıya bir adım ekler, ama yerel ağda dosya paylaşımı için en uygun seçenek bu.
2. **Önceden paylaşılan sır.** HKDF'ye girdi olarak K ‖ PSK verilir.
   - Kod değişikliği tek satır, ve PSK'yı bilmeyen saldırganın el sıkışması başarısız olur.
   - Ama PSK kısa bir parolaysa, saldırgan yakaladığı veriyle parolayı çevrimdışı tahmin edebilir.
     Uzun ve rastgele bir sır olmalı.
3. **ML-DSA imzası (FIPS 204).** Alıcı, ek'i uzun ömürlü bir anahtarla imzalar.
   - Göndericinin bu imza anahtarını önceden güvenli bir yoldan bilmesi gerekir (ör. QR kod).
   - Ayrıca depoda ML-DSA uygulaması yok. 4 Ocak'a kadar en ağır seçenek bu.

Hangisini seçeceğin senin kararın. Bir öneri: SAS'ı uygulamaya eklemek yarım günlük bir iş. Hiç
eklemesen bile arayüzdeki "kuantum korumalı" ifadesinin yanına "kimlik doğrulama yok" bilgisini
koymak dürüstlük açısından önemli.

---

## Rapora girmesi gereken noktalar (cümleleri sen kur)

**Sınırlılık 3 (zamanlama) için:**

- paket(s)'in uzunluğu gizli s'in baştaki sıfır katsayılarına bağlı. Ölçüldü: 196–205 basamak, polinom başına ≤1,65 bit.
- Tek çarpımda süre farkı ölçüldü: ≈0,3 µs/sıfır. Decaps düzeyinde 1.920 ölçümde görülmedi.
- PQC-Drop her bağlantıda yeni anahtar kullandığı için tek ölçüm mümkün.
- NTT yolu da Python'da sabit zamanlı değil.
- Sabit genişlik prototipi uzunluk bağımlılığını ölçülemez düzeye indirdi, ama gerçek sabit zamanlılık C veya donanım ister.

**Sınırlılık 4 ve 4.4 (H4) için:**

- Tam Decaps çalıştırıldı.
- Elle kurulmuş c'de örtük reddetme her durumda aynı çıktıyı verdi, yani kehanet yok.
- Dürüst c'lerde hata yalnızca ℓ ≤ 17'de var.
- Gözlenebilir kanal (AES-GCM hatası) var, ama 24 bitte ve tek kullanımlık anahtarla kullanılamaz.

**Sınırlılık 7 ve Öneri 6 (MITM) için:**

- Gösterim yapıldı: saldırgan metadata'yı değiştirdi ve fark edilmedi.
- Önerilen düzeltme: taahhütlü SAS (veya PSK ya da ML-DSA).
- Arayüzdeki iddialar bu sınırlılıkla uyumlu hâle getirilmeli.

### Kendini kontrol et (savunmada sorulabilir)

1. Python neden 205 basamaklı bir sayıyı bazen 204 basamakla saklıyor?
2. Nöbetçi bit T = 2^(nℓ+1) eklenince düzeltme için neden sonuca +2U ekliyoruz? İpucu: 2^(nℓ) ≡ −1 (mod M).
3. Elle kurulmuş bir c, taşma olsa bile neden saldırgana bilgi vermiyor?
4. Bir saldırı için neden "aynı anahtarla çok sorgu" gerekiyor, ve PQC-Drop bunu nasıl engelliyor?
5. AES-GCM etiketi geçerliyse, veri neden yine de saldırgandan gelmiş olabilir?
