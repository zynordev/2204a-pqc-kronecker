# TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması — Proje Raporu

**Proje Ana Alanı:** Yazılım
**Proje Tematik Alanı:** Siber Güvenlik
**Proje Adı (Başlığı):** ML-KEM Polinom Çarpımında Merkezlenmiş Kronecker İkamesi İçin Bit Genişliği Sınırının İspatı ve Deneysel Sınanması

---

## Özet

İnternette anahtar kurulumunda kullanılan RSA ve eliptik eğri tabanlı yöntemler, yeterince büyük bir kuantum bilgisayarla kırılabilir. Bu tehdide karşı standartlaştırılan ML-KEM’de (FIPS 203) temel işlemlerden biri, 256 katsayılı polinomların çarpımıdır. Çalışmada iki polinomu büyük tamsayılara paketleyip tek çarpımla işleyen Kronecker ikamesi incelenmiştir. Katsayılar sıfırın çevresinde gösterildiğinde çarpım katsayılarını doğru geri okumak için gereken en küçük genişliğin ℓ = bitlen(n·A·η) + 1 olduğu ispatlanmıştır. Tek polinom çarpımı için bu sınır ML-KEM-512’de 22, diğer iki parametre setinde 21 bittir. Bir bit eksildiğinde hataya yol açan bir örnek verilmiştir. Sekiz uygulama varyantı, resmî test vektörlerinden ve 10.000 rastgele örnekten hatasız geçmiştir. Olasılık modeli 200.000 denemeyle sınanmıştır. Model, seyrek hatalı sekiz noktada %95 güven aralığında kalmış, sık hatalı altı noktada oranı en çok 1,6 yüzde puan fazla tahmin etmiştir. Saf tamsayı çarpımında 8192 bitten 5632 bite inildiğinde işlem 2,05 kat hızlanmıştır. Python’da paketleme ve açma maliyetleri bu kazancın tek polinom çarpımına aynı oranda yansımasını engellemiş, uçtan uca ML-KEM’de standart NTT yolu daha hızlı kalmıştır. Özel seçilmiş girdide 18–19 bit, gerçek dağılımdan örneklenen 700 gizli vektörün tümünde yanlış sonuç vermiştir. 20 bitte hata yalnızca normu eşiğe ulaşan vektörlerde görülmüştür. Bu sonuç, sınırın altında doğruluğun gizli vektöre bağlı olduğunu gösterir. Kapsül açmanın tamamı çalıştırıldığında, elle kurulmuş şifreli metinlerde bu hata dışarıya bilgi vermemiştir. Çalışma bir doğruluk sınırı verir; uygulamanın sabit zamanlı olduğunu iddia etmez. Yöntem PQC-Drop prototipinde uygulanmış, E8’de saptanan araya girme açığı taahhütlü kısa doğrulama koduyla (SAS) giderilmiştir. Çalışmada genişlik rastgele testler yerine ispatlanan sınırla belirlenmiş, performans işlem bütünü üzerinden ölçülmüştür.

**Anahtar kelimeler:** kuantum sonrası kriptografi, ML-KEM, Kronecker ikamesi, polinom çarpımı, taşma sınırı

---

## 1. Amaç

Bu projenin amacı, ML-KEM standardındaki polinom çarpımının Kronecker ikamesiyle hangi koşullarda **doğru** ve hangi koşullarda **hızlı** yapılabildiğini, genişlik yetersiz seçildiğinde hatanın gizli anahtara bağlı olup olmadığını belirlemektir. Çalışmanın güvenlikle ilgili iddiası “seçilen bit genişliği yeterlidir, taşma olmaz” biçiminde bir doğruluk iddiasıdır. Uygulamanın sabit zamanlı olduğu veya yan kanallara karşı korunduğu iddia edilmemektedir. Araştırma dört soru çevresinde yürütülmüştür:

1. Katsayılar sıfırın çevresinde (merkezlenmiş) gösterildiğinde, çarpımın katsayıları birbirine karışmadan geri okunabilmesi için katsayı başına en az kaç bit gerekir? Bu sınır gerçekten en küçük müdür?
2. Rastgele girdilerde daha dar genişlikler ne sıklıkla hata verir? Bu sıklık önceden hesaplanabilir mi?
3. Daha dar paketleme, büyük tamsayı çarpımını, tek bir polinom çarpımını ve ML-KEM’in tamamını ne kadar hızlandırır?
4. Genişlik sınırın altında seçilirse hatanın ortaya çıkması gizli anahtara bağlı mıdır?

Bu sorulara karşılık dört hipotez kurulmuştur:

- **H1 (doğruluk):** Kronecker ile çarpım yapan ML-KEM, standardın resmî test vektörleriyle bayt bayt aynı çıktıyı verir.
- **H2 (teori–deney uyumu):** İspatlanan sınır her girdi için yeterlidir ve bir bit eksiği yetersizdir; rastgele girdilerdeki hata oranı olasılık modelinin öngördüğü değerdedir.
- **H3 (performans):** Paketlenen sayı 8192 bitten 5632 bite indiğinde büyük tamsayı çarpımı yaklaşık 1,8 kat hızlanır; bu kazanç ML-KEM’in tamamına aynı oranda yansımaz.
- **H4 (güvenlik):** Sınırın altındaki genişliklerde, özel seçilmiş bir girdide çarpımın bozulup bozulmaması gizli vektörün mutlak değerleri toplamına (‖s‖₁) bağlıdır.

Her hipotezin beklenen sayısal sonucu deneyden önce yazılmış, sonradan değiştirilmemiştir.

## 2. Giriş

Açık anahtarlı anahtar kurulumunda yaygın olarak kullanılan RSA ve eliptik eğri tabanlı yöntemlerin güvenliği, büyük tamsayıları çarpanlarına ayırma ve ayrık logaritma problemlerinin klasik bilgisayarlarda verimli biçimde çözülemediği varsayımına dayanmaktadır. Shor (1994), bu iki problemi kuantum bilgisayarda polinom zamanda çözen algoritmalar ortaya koymuştur. Bu nedenle büyük ölçekli kuantum bilgisayarların geliştirilmesi durumunda, güvenliği bu problemlere dayanan açık anahtarlı sistemlerin risk altına gireceği belirtilmektedir (NIST, 2024). Mosca (2018), bir verinin gizli kalması gereken süre ile sistemlerin yeni yöntemlere geçirilmesi için gereken sürenin toplamı, büyük ölçekli kuantum bilgisayarların ortaya çıkmasına kalan süreyi aşıyorsa bugün korunan verinin gelecekte açığa çıkabileceğini belirtmiş ve geçişin kuantum bilgisayarlar inşa edilmeden önce tamamlanması gerektiğini vurgulamıştır.

Bu tehdide karşı NIST, kuantum sonrası kriptografi standardizasyon sürecinin sonucunda Ağustos 2024’te ML-KEM anahtar kapsülleme mekanizmasını FIPS 203 olarak yayımlamıştır (NIST, 2024). ML-KEM, bu sürece sunulan CRYSTALS-Kyber algoritmasından türetilmiştir (Bos ve ark., 2018; NIST, 2024). Güvenliği, modül üzerinde hatalarla öğrenme (Module-LWE) probleminin zor olduğu varsayımına dayanmaktadır (Langlois ve Stehlé, 2015; NIST, 2024). Standart, güvenlik düzeyine göre üç parametre seti tanımlamaktadır (ML-KEM-512, ML-KEM-768 ve ML-KEM-1024); bu setler, polinom matrisinin boyutunu belirleyen k ve gizli katsayıların sınırını belirleyen η parametreleriyle birbirinden ayrılmaktadır (NIST, 2024).

ML-KEM’deki aritmetik, n = 256 ve q = 3329 olmak üzere R_q = ℤ_q[X]/(Xⁿ + 1) halkasındaki polinomlar üzerinde yürütülmektedir (NIST, 2024). Anahtar üretimi, kapsülleme ve kapsül açma işlemleri, k × k boyutlu bir polinom matrisinin polinom vektörleriyle çarpımını içermektedir. Bu çarpımlarda çarpanlardan biri, katsayıları merkezli binom dağılımından örneklenen ve [−η, η] aralığında kalan küçük katsayılı bir polinomdur. Standart, bu çarpımları Sayı Teorik Dönüşüm (NTT) ile gerçekleştirmekte (sonlu cisimde hızlı Fourier dönüşümü için bkz. Pollard, 1971) ve NTT gösterimiyle çalışmanın polinom çarpımını belirgin biçimde hızlandırdığını belirtmektedir. Bu nedenle matris doğrudan NTT gösteriminde üretilmekte, anahtarlar da bu gösterimde saklanmaktadır. Bununla birlikte standart, belirtilen adımların yerine her girdi için doğru çıktıyı üreten, matematiksel olarak eşdeğer farklı bir yöntemin kullanılabileceğini kabul etmektedir (NIST, 2024).

Bu çarpımı yapmanın bir başka yolu, Kronecker’e (1882) dayanan Kronecker ikamesidir. Bu yöntemde polinomun değişkeni yerine yeterince büyük bir taban (bilgisayarda 2^ℓ) konur. Böylece iki polinomun çarpımı tek bir büyük tamsayı çarpımına dönüşür ve sonuç ℓ bitlik dilimlere ayrılarak katsayılar geri okunur. Yöntem hızlı polinom çarpımında uzun süredir kullanılmakta (Schönhage, 1982) ve işaretli katsayılarla çalışan varyantları da bulunmaktadır (Harvey, 2009). Kuantum sonrası kriptografide Albrecht ve ark. (2019), Kyber’in akıllı kartlardaki RSA büyük tamsayı çarpıcısına uyarlanmış bir varyantını bu yöntemle gerçekleştirmiş ve katsayıların birbirine karışmaması için tabanın sağlaması gereken bir büyüklük sınırı vermiştir. Bos ve ark. (2022) aynı donanım hedefi için daha gelişmiş varyantlar önermiştir. Bu çalışmalar, NTT için özel donanımı bulunmayan ancak RSA için büyük tamsayı çarpıcısı taşıyan cihazlarda Kronecker ikamesinin bir seçenek olarak ele alındığını göstermektedir.

Çalışmanın çıkış noktası, onluk sistemdeki bir sayı çarpımının polinom çarpımı olarak okunabilmesidir. Örneğin x = 10 için 12 = x + 2 ve 13 = x + 3 olduğundan (x + 2)(x + 3) = x² + 5x + 6 ifadesi 156’yı verir. 1, 5 ve 6 katsayılarının her biri 10’dan küçük olduğu için basamaklardan doğrudan okunur. Bir katsayı tabana ulaşırsa elde bir sonraki basamağa geçer ve katsayılar doğrudan okunamaz. Bu gözlem, Kronecker ikamesinde taban seçimi sorusuna götürür.

### Bu çalışmanın katkıları

- Albrecht ve ark. (2019) katsayıların karışmasını önleyen bir yeterlilik koşulu vermiştir. Bu çalışmada FIPS 203 parametreleriyle tek polinom çarpımı için merkezlenmiş bit genişliği sınırının yeterliliği ispatlanmış ve bir bit eksiğinde yanlış sonuç veren bir karşı örnekle sınırın gerekliliği gösterilmiştir.
- Tipik durum ile en kötü durum arasındaki yaklaşık 4–5 bitlik farkı açıklamak için bir olasılık modeli kullanılmıştır. Model, on deney serisinde toplam 200.000 rastgele denemeyle sınanmış ve Tablo 6’da güven aralığıyla karşılaştırılabilen 14 ölçüm noktası raporlanmıştır.
- İspatlanan sınırın altında çarpım hatasının gizli vektörün ‖s‖₁ normuna bağlı bir eşikle ortaya çıktığı 7500 karşılaştırmada incelenmiştir. Ölçülen sonuçlar bu karşılaştırmaların tamamında teorik eşikle uyuşmuştur.

Ayrıca paketlemenin sağladığı hız kazancı hem tek polinom çarpımında hem de uçtan uca ML-KEM işlemlerinde ölçülmüş ve yöntem PQC-Drop dosya aktarım prototipinde kullanılmıştır. Son olarak bu yöntemin güvenlikle ilgili sınırları (zamanlama, kapsül açmanın tamamı, araya giren saldırgan) ayrı bir deneyle (E8) incelenmiştir.

## 3. Yöntem

### 3.1. Temel Parametreler ve Gösterim

Çalışmada kullanılan parametreler NIST FIPS 203 (NIST, 2024) standardından alınmış veya bu standarttaki değerlerden türetilmiştir (Tablo 1).

**Tablo 1.** Temel parametreler, kaynakları ve tanımları

| Sembol | Değer | Kaynağı | Tanım |
|---|---|---|---|
| n | 256 | FIPS 203 | Polinom derecesi (her polinomdaki katsayı sayısı) |
| q | 3329 | FIPS 203 | İşlem modülü (asal; 3329 − 1 = 13·256 olduğundan NTT dönüşümüne uygundur) |
| A | 1664 | (q − 1)/2 | Merkezlenmiş gösterimde büyük katsayının en büyük mutlak değeri |
| η | 3 veya 2 | FIPS 203 | Gizli katsayı sınırı (ML-KEM-512 için [−3, 3]; ML-KEM-768/1024 için [−2, 2]) |
| k | 2, 3, 4 | FIPS 203 | Modül boyutu (sırasıyla ML-KEM-512, ML-KEM-768 ve ML-KEM-1024) |
| ℓ | 21–32 | Teorem 1 | Kronecker ikamesinde katsayı başına ayrılan dilim genişliği (bit) |
| n·A·η | 1.277.952 (η = 3); 851.968 (η = 2) | Teorem 1 | Tek polinom çarpımında bir katsayının ulaşabileceği en büyük mutlak değer |

### 3.2. Matematiksel Çerçeve ve Teorik Sınırlar

Çalışmada n = 256 ve q = 3329 olmak üzere R_q = ℤ_q[X]/(Xⁿ + 1) halkasındaki polinom çarpımı incelenmektedir. Büyük polinomun katsayıları merkezlenmiş gösterimle a_i ∈ [−A, A] (A = (q − 1)/2 = 1664), gizli polinomun katsayıları ise s_j ∈ [−η, η] aralığında tanımlanır (ML-KEM-512 için η = 3; ML-KEM-768 ve ML-KEM-1024 için η = 2). İki polinomun indirgenmemiş çarpım katsayıları c_k = Σ_{i+j=k} a_i·s_j (0 ≤ k ≤ 2n − 2), Xⁿ = −1 kuralıyla indirgenmiş katsayıları ise d_k = c_k − c_{k+n} (0 ≤ k ≤ n − 1) biçimindedir.

Kronecker ikamesinde B = 2^ℓ tabanı seçilerek P_a = Σ_{i=0}^{n−1} a_i·B^i ve P_s = Σ_{j=0}^{n−1} s_j·B^j tamsayıları oluşturulur. Polinom değerlendirmesi halka homomorfizması olduğundan P_a·P_s = Σ_{k=0}^{2n−2} c_k·B^k eşitliği sağlanır. Çarpım katsayılarının bu tamsayıdan tek türlü geri okunabilmesi için gerekli ve yeterli dilim genişliği aşağıda ispatlanmaktadır.

**Lemma 1 (Dengeli gösterimin tekliği).** B = 2^ℓ ve rakam kümesi D_ℓ = {−2^(ℓ−1), …, 2^(ℓ−1) − 1} olmak üzere, tüm rakamları d_k ∈ D_ℓ koşulunu sağlayan C = Σ d_k·B^k gösterimi tektir. Rakamlar yinelemeli olarak elde edilir: C’nin en düşük ℓ biti okunur; okunan değer 2^(ℓ−1) veya daha büyükse 2^ℓ çıkarılarak d_0 ∈ D_ℓ bulunur; ardından C ← (C − d_0)/2^ℓ güncellenir. *İspat:* Aynı C tamsayısının iki farklı dengeli gösterimi varsa, ayrıştıkları en küçük m basamağında d_m − d′_m farkı B’ye bölünmelidir; ancak d_m, d′_m ∈ D_ℓ olduğundan 0 < |d_m − d′_m| < B çelişkisi doğar.

**Teorem 1 (Yeterli dilim genişliği).** |a_i| ≤ A ve |s_j| ≤ η varsayımları altında her indirgenmemiş katsayı en fazla n terimin toplamı olduğundan |c_k| ≤ n·A·η eşitsizliği sağlanır. n·A·η < 2^(ℓ−1) koşulu sağlandığında tüm c_k değerleri D_ℓ kümesine düşer ve Lemma 1 uyarınca tek türlü geri okunur. Bu koşulu sağlayan en küçük tamsayı genişlik

**ℓ_min = bitlen(n·A·η) + 1**

olarak elde edilir. Buna göre η = 3 için n·A·η = 256·1664·3 = 1.277.952 ile ℓ_min = 22, η = 2 için n·A·η = 256·1664·2 = 851.968 ile ℓ_min = 21 bit gerekir.

**Önerme 1 (Sınırın keskinliği).** Tüm a_i = A ve s_j = η seçildiğinde c_{n−1} = n·A·η değerine ulaşılır. Genişlik ℓ_min − 1 alındığında c_{n−1} ∉ D_{ℓ_min−1} olduğundan açma işlemi kesinlikle hatalı sonuç üretir. Daha genel olarak, her i için a_i = A·sgn(s_{n−1−i}) seçildiğinde c_{n−1} = A·‖s‖₁ elde edilir; bu nedenle ℓ < ℓ_min durumunda taşma koşulu gizli vektörün ℓ₁ normuna (‖s‖₁) bağlı hâle gelir (H4 hipotezinin teorik dayanağı).

**Önerme 2 (Tamsayı alanında negasiklik indirgeme).** X = 2^ℓ değerlendirmesinde X^n + 1 modülü M = 2^(nℓ) + 1 tamsayısına karşılık gelir. P_a·P_s (mod M) işlemi doğrudan indirgenmiş d_k katsayılarını üretir. Her d_k katsayısı tam n terimin toplamı olduğundan |d_k| ≤ n·A·η sınırı ve dolayısıyla ℓ_min değeri değişmez; buna karşılık açılacak dilim sayısı 511’den 256’ya iner.

**Sonuç 1 (Toplamın paketli alanda yapılması).** ML-KEM’de k terimli iç çarpımlarda (k ∈ {2, 3, 4}) tamsayı çarpımları açılmadan toplanıp tek seferde çözüldüğünde üst sınır k·n·A·η olur. Üç parametre setinde de (2.555.904–3.407.872 aralığı) ℓ_min = 23 elde edilir; bayt sınırına hizalanan 24 bitlik (3 bayt) genişlik üç parametre setini de kapsar (Tablo 2).

**Tablo 2.** Paketleme durumlarına göre en küçük dilim genişlikleri (ℓ_min)

| Durum | En büyük katsayı | ℓ_min | 256 katsayının toplam boyutu |
|---|---:|:---:|---:|
| Yalın paketleme (iki çarpan da [0, 3328]) | 256·3328² = 2.835.349.504 | 32 | 8192 bit |
| Merkezlenmiş, η = 3 (ML-KEM-512) | 1.277.952 | 22 | 5632 bit |
| Merkezlenmiş, η = 2 (ML-KEM-768/1024) | 851.968 | 21 | 5376 bit |
| Merkezlenmiş, paketli alanda toplam (üç set) | 2.555.904–3.407.872 | 23 | 5888 bit |

### 3.3. Yalın, Kaydırılmış ve Merkezlenmiş Paketleme Karşılaştırması

ML-KEM-512 (n = 256, η = 3) için tek polinom çarpımında dilim genişliğinin 32 bitten 22 bite düşüşü üç paketleme yaklaşımıyla ayrıştırılabilir:

1. **Yalın işaretsiz gösterim (32 bit):** Her iki çarpanın katsayıları [0, 3328] aralığında tutulduğunda üst sınır 256·3328² = 2.835.349.504 olup işaretsiz gösterimde 32 bit (256 katsayı için 8192 bit) gerekir.
2. **Kaydırılmış işaretsiz gösterim (23 bit):** Büyük çarpan [0, 3328] aralığında bırakılıp küçük çarpanın [−3, 3] aralığındaki katsayılarına 3 eklenerek [0, 6] aralığına taşındığında üst sınır 256·3328·6 = 5.111.808 olur ve 23 bit yeterlidir; özgün çarpımı elde etmek için kaydırmadan doğan ek terim çıkarılır.
3. **Merkezlenmiş işaretli gösterim (22 bit):** Modüler denklik (a ≡ a − q (mod q)) kullanılarak büyük katsayılar [−1664, 1664], küçük katsayılar [−3, 3] aralığına alındığında üst sınır 1.277.952 olur. Büyüklük 21 bite sığar; dengeli işaretli gösterim için 1 bit eklendiğinde 22 bit (256 katsayı için 5632 bit) gerekir.

Buna göre 32 bitten 23 bite iniş küçük çarpanın gerçek katsayı aralığının kullanılmasından, 23 bitten 22 bite inen son bit ise merkezlenmiş gösterimden kaynaklanmaktadır. Kaydırılmış 23 bitlik varyant bu çalışmanın deney kapsamı dışında bırakılmıştır. Önerme 1 gereği ℓ_min altındaki genişlikler belirli girdilerde taşmaya yol açtığından, PQC-Drop uygulamasında hem bayt hizalaması (3 bayt) hem de Sonuç 1’deki 23 bitlik toplam sınırını sağlamak amacıyla 24 bitlik genişlik seçilmiştir.

### 3.4. Küçük Ölçekli Şema Örneği

ML-KEM’in anahtar üretimi, şifreleme ve çözme adımlarında Kronecker ikamesinin işleyişini şematik olarak göstermek amacıyla küçük ölçekli bir örnek (n = 8, q = 97; mesaj: “O” = 01001111₂, m = [1, 1, 1, 1, 0, 0, 1, 0]) Tablo 3’te özetlenmiştir. Bu örnek yalnızca kodlama ve çözme mekanizmasını görselleştirmek içindir; güvenlik düzeyi taşımaz ve deneysel bulgu niteliğinde değildir.

**Tablo 3.** Küçük ölçekli ML-KEM şema örneği (n = 8, q = 97)

| Adım | Taraf | İşlem | Örnek değerler |
|---|---|---|---|
| 1. Anahtar üretimi | Alıcı | Rastgele a polinomu ile gizli küçük s, e seçilir; b = a·s + e hesaplanır. (a, b) açık anahtar, s gizli anahtardır. | a = [6, 8, −1, 34, 24, 42, 11, 16], s = [1, 0, 1, −1, 0, 0, 0, 0] → b = [36, 2, 21, 36, 15, −20, 1, 35] |
| 2. Şifreleme | Gönderici | Küçük r, e₁, e₂ seçilir; u = a·r + e₁ ve v = b·r + e₂ + 49·m hesaplanıp (u, v) iletilir. | m = [1, 1, 1, 1, 0, 0, 1, 0] → u = [23, 8, −31, −9, 17, 48, 33, −23], v = [−13, 17, 16, 27, −24, −27, 11, 8] |
| 3. Çözme | Alıcı | Gizli s ile w = v − s·u hesaplanır; 0’a yakın katsayılar 0, ±49’a yakın katsayılar 1 biti olarak okunur. | w = [46, −47, 47, −46, −2, 0, −48, 0] → bitler 01001111 → “O” |

Çözme adımında w = v − s·u hesaplandığında a·s·r terimleri birbirini götürür ve geriye 49·m + (e·r + e₂ − s·e₁) kalır; bu örnekte gürültü teriminin mutlak değeri en fazla 3 olduğundan her bit doğru biçimde geri okunur. Örnekteki polinom çarpımlarında Kronecker ikamesi B = 1000 tabanıyla gösterilebilir; örneğin a polinomu P_a = 16.011.042.024.033.999.008.006 tamsayısına karşılık gelir (a₂ = −1 katsayısı için dengeli gösterimde bir sonraki basamaktan ödünç alınmasıyla 34 değeri 033 olarak kodlanır). B = 1000 tabanının yeterliliği Teorem 1 ile aynı ilkeye göre 8·48·1 = 384 < 500 eşitsizliğiyle doğrulanır.

### 3.5. Rastgele Girdiler İçin Olasılık Modeli

Teorem 1, tüm katsayıların eşzamanlı olarak uç değer aldığı en kötü durumu belirler. Rastgele ML-KEM girdilerinde ise a_i katsayıları {−1664, …, 1664} üzerinde düzgün dağılımlı (Var(a_i) = (q² − 1)/12 = 923.520), s_j katsayıları ise merkezli binom dağılımından (Var(s_j) = η/2) gelmektedir. T_k bağımsız terimin toplamından oluşan bir dilim katsayısı, Merkezi Limit Teoremi yaklaşımıyla sıfır ortalamalı ve σ_k² = T_k·923.520·η/2 varyanslı normal dağılımla modellenmiştir (tek çarpımda T_k ≤ n, k terimli toplamda T_k ≤ k·n). Tek bir dilimin D_ℓ dışına çıkma olasılığı p_k ≈ 2Φ(−2^(ℓ−1)/σ_k), çarpımda en az bir taşma görülme olasılığı ise dilimlerin bağımsızlığı varsayımı altında P ≈ 1 − Π_k (1 − p_k) biçiminde hesaplanmıştır. Model iki yaklaşıklığa dayanmaktadır: (i) dilimler ortak katsayılar içerdiğinden tam bağımsız değildir; (ii) terimler sınırlı aralıklardan geldiğinden gerçek dağılımın kuyruk olasılığı normal yaklaşımdan daha incedir.

### 3.6. Yazılım Mimarisi ve Doğrulama Yöntemi

ML-KEM-512, ML-KEM-768 ve ML-KEM-1024 parametre setleri, FIPS 203 algoritma numaraları izlenerek Python ile sıfırdan uygulanmış; özet ve genişletilebilir çıktı fonksiyonları için yalnızca Python standart kütüphanesi kullanılmıştır. Kronecker ikamesi beş yapılandırma ekseniyle parametrik olarak kodlanmıştır: (i) dilim genişliği, (ii) işaretli veya işaretsiz katsayı gösterimi, (iii) döngü veya bayt dönüşümü temelli paketleme/açma, (iv) tamsayı alanında negasiklik indirgeme (Önerme 2) ve (v) paketli alanda toplama (Sonuç 1). Bu eksenlerden sekiz varyant türetilmiştir.

Standart, açık anahtarı ve A matrisini NTT alanında ürettiğinden, Kronecker yolu standartla bayt bayt özdeş çıktı üretmek amacıyla çarpım öncesinde ters NTT, sonrasında ileri NTT uygulamaktadır. Bu ek dönüşümler uçtan uca ML-KEM süre ölçümüne dâhil edilmiş, ayrı bir kalem olarak ölçülmemiştir. Bu yüzden Kronecker yolunun yavaşlığının ne kadarının bu dönüşümlerden geldiği bilinmemektedir.

Yazılımın doğruluğu üç bağımsız referansa karşı sınanmıştır: NIST ACVP resmî test vektörleri (NIST, t.y.), okul yöntemiyle negasiklik çarpım ve Teorem 1’in teorik sınırları. Doğrulama paketi 1884 otomatik test ile test kapsamının hata yakalama gücünü ölçen 12 yapay hata enjeksiyonunu (mutasyon kontrolü) içermektedir.

### 3.7. Deneysel Tasarım, Donanım Ortamları ve Ölçüm Protokolü

#### 3.7.1. Donanım ve Yazılım Ortamları

- **Raspberry Pi 5 (64 bit ARM, Python 3.13.5):** E1 doğruluk deneylerinin yürütülmesinde ve E5 Wi-Fi aktarım deneyinde gönderici uç olarak kullanılmıştır.
- **Masaüstü bilgisayar (Intel Core i3-14100, Linux, Python 3.11.2):** E2, E3 ve E4 deneyleri bu ortamda çalıştırılmıştır. Ek performans ve bellek ölçümü (E3-ek) ikinci bir x86-64 bilgisayarda Python 3.14.8 ile yapılmıştır. Bu bilgisayarın işlemci modeli deney kaydına yazılmamıştır.
- **HP Victus dizüstü bilgisayar (Intel Core i7-14700HX, Linux):** E5 Wi-Fi deneyinde alıcı uç ve ağ paketi yakalama ortamı olarak kullanılmıştır.
- **ESP32 geliştirme kartı (ESP32-D0WD-V3, 80 MHz):** E6 mikrodenetleyici çarpım karşılaştırması (Ek A) C++ ile derlenerek bu kart üzerinde çalıştırılmıştır.
- **x86-64 bilgisayar (Python 3.13):** E8 güvenlik kapsamı ölçümleri bu ortamda yapılmıştır. İşlemci modeli kaydedilmemiştir.

ESP32 kodu dışındaki tüm yazılım, ölçüm betikleri ve ham CSV veri dosyaları Python ortamında geliştirilerek proje deposunda arşivlenmiştir.

#### 3.7.2. Deneme Tanımı, Tekrarlanabilirlik ve Süre Ölçümü

E1 ve E2 deneylerindeki her bir rastgele deneme dört aşamalı standart protokolle yürütülmüştür:

1. Büyük polinomun 256 katsayısı [0, 3328] aralığından ayrık düzgün dağılımla üretilir.
2. Gizli polinomun 256 katsayısı merkezli binom dağılımıyla (η çift bağımsız Bernoulli denemesindeki başarı sayılarının farkı olarak [−η, η] aralığında) örneklenir.
3. Referans çarpım sonucu hesaplanır; bu amaçla E1’de okul yöntemi (65.536 çarpma), E2’de ise taşma oluşmayacak genişlikte 40 bitlik Kronecker ikamesi kullanılır.
4. Aynı çarpım incelenen ℓ genişliğindeki Kronecker varyantıyla çalıştırılır ve 256 katsayının tamamı referans sonuçla karşılaştırılır; en az bir katsayıda sapma oluşması denemenin hatalı sayılması için yeterlidir (E2’de her deneme ℓ = 14…ℓ_min aralığında değerlendirilir).

**Tekrarlanabilirlik ve süre ölçümü.** Rastgele deneylerde sözde rastgele sayı üreteçleri sabit tohum değerleriyle (20261027 ve 20261030) başlatılmıştır; ML-KEM anahtar üretimi ise FIPS 203’teki SHAKE fonksiyonlarıyla yürütülüp NIST ACVP vektörleriyle doğrulanmıştır. Python süre ölçümleri `perf_counter_ns` sayacıyla, ısınma turlarının ardından çöp toplayıcı (garbage collector) devre dışı bırakılarak gerçekleştirilmiş; arka plan işletim sistemi gürültüsünün etkisini azaltmak amacıyla medyan ve çeyrekler arası aralık (ÇAA) raporlanmıştır.

#### 3.7.3. Deney Matrisi ve Deneye Özgü Protokoller

Çalışmada yürütülen deneylerin kapsamı ve ölçüm ortamları Tablo 4’te özetlenmiştir. E5 ve E6’nın araştırma sorularıyla bağlantısı sınırlı olduğu için yöntemleri ve sonuçları Ek A’ya taşınmıştır.

**Tablo 4.** Deneyler, kapsamları ve ölçüm ortamları

| Deney | Kapsam | Ortam |
|---|---|---|
| E1 | NIST ACVP test vektörleri (NTT + 8 varyant); 10.000 rastgele çarpım × 8 varyant; en kötü durum girdileri | Raspberry Pi 5, Python 3.13.5 |
| E2 | En kötü durum girdileri (60 çalıştırma); 10 seri × 20.000 rastgele deneme, ℓ = 14…ℓ_min | Intel Core i3-14100, Python 3.11.2 |
| E3 | Büyük tamsayı çarpımı (15.000 tekrar), tek polinom çarpımı (1000), adım adım süre dağılımı, uçtan uca ML-KEM (100) | Intel Core i3-14100, Python 3.11.2 |
| E3-ek | Tek polinom çarpımı ve uçtan uca ML-KEM (500 tekrar), Python bellek tahsisi | x86-64 bilgisayar, Python 3.14.8 |
| E4 | ℓ = 18…22 için 1500 gizli vektör; 150 ML-KEM-512 anahtarı | Intel Core i3-14100, Python 3.11.2 |
| E8 | Zamanlama: paket(s) uzunluğu (500 anahtar), tek çarpım süresi, Decaps süresi; tam Decaps ile H4; PQC-Drop’ta araya girme gösterimi | x86-64 bilgisayar, Python 3.13 |
| E5 (Ek A) | 16.384 baytlık test dosyası; HTTP, TLS 1.3 ve PQC-Drop ile üçer aktarım | Raspberry Pi 5 → HP Victus dizüstü, Wi-Fi |
| E6 (Ek A) | Polinom çarpımının iki C++ biçiminin işlemci çevrim sayısı (100 tekrar) | ESP32-D0WD-V3, 80 MHz, C++ |

**E2 (Teori–deney uyumu).** ML-KEM’de oluşan on durum (tek çarpımda η = 3 ve η = 2; k = 2, 3, 4 terimli toplamlar; her biri için 511 dilimli tam açma ve 256 dilimli tamsayıda indirgeme) seri başına 20.000 rastgele denemeyle incelenmiştir. Her denemede kesin dilim değerleri 40 bitlik genişlikle hesaplanarak gereken en küçük sürekli taban kaydedilmiş, oranlar için %95 Wilson güven aralığı kullanılmıştır (Wilson, 1927).

**E4 (Anahtara bağlı davranış).** Önerme 1’deki uç girdi (a_i = ±1664, işaretleri gizli vektöre uyumlu) kullanılarak çarpımın bozulma durumu ‖s‖₁ normuyla karşılaştırılmıştır. 1500 vektörün 700’ü gerçek merkezli binom dağılımından örneklenmiş, 800’ünün normu eşik çevresini taramak amacıyla yapay olarak 156–673 aralığına ayarlanmıştır. Ayrıca 75 gerçek ve 75 normu büyütülmüş toplam 150 ML-KEM-512 anahtarı, standardın 10 bitlik şifreli metin sıkıştırmasından geçebilen uç girdilerle test edilmiştir; ölçüm kapsül açmanın tamamı yerine içindeki polinom çarpımı düzeyinde yapılmıştır.

**E8 (Güvenlik kapsamı).** Üç ölçüm yapılmıştır. (i) Zamanlama: 500 ML-KEM-768 anahtarında gizli polinomun paketlenmiş hâlinin (paket(s)) Python’daki uzunluğu sayılmış, tek bir çarpım terimi ve kapsül açmanın tamamı (Decaps) baştaki sıfır katsayı sayısı farklı anahtarlarla karışık sırada ölçülmüştür. (ii) Tam Decaps: E4’teki elle kurulmuş şifreli metin 40 ML-KEM-512 anahtarında ℓ = 18, 19, 20, 22 ile; standart Encaps ile üretilen şifreli metinler ise ℓ = 14…22 aralığında kapsül açmanın tamamından geçirilmiştir. (iii) Araya girme: PQC-Drop’un el sıkışma fonksiyonları kullanılarak iki tarafla ayrı ayrı anahtar kuran bir saldırgan programı çalıştırılmıştır. Betikler ve ham çıktılar `experiments/08-derin-guvenlik/` klasöründedir.

### 3.8. PQC-Drop Prototipi

PQC-Drop, aynı yerel ağdaki iki cihaz arasında dosya aktarımı sağlayan bir araştırma prototipidir. Protokolde alıcı ML-KEM-768 anahtar çifti üreterek açık anahtarı (1184 bayt) iletir; gönderici kapsülü (1088 bayt) döndürür ve her iki taraf 32 baytlık ortak sırdan HKDF-SHA256 ile simetrik anahtar türetir. Dosya 64 KB’lık parçalar hâlinde AES-256-GCM ile şifrelenir; her parça kendi doğrulama etiketiyle, aktarım sonunda ise tüm dosya SHA-256 özetiyle doğrulanır. Polinom çarpımlarında 24 bitlik, bayt hizalı ve tamsayıda indirgeme yapan Kronecker varyantı kullanılmıştır. ML-KEM ve Kronecker katmanı proje kapsamında geliştirilmiş, AES-GCM ve HKDF işlemleri için `cryptography` kütüphanesi kullanılmıştır. Prototip komut satırı, masaüstü ve terminal arayüzleri ile yerel ağ keşif servisini içermektedir. Alıcı her bağlantıda yeni bir ML-KEM anahtar çifti üretir. Aktif araya girme (MITM) saldırılarına karşı el sıkışma taahhütlü kısa doğrulama koduyla (SAS) güçlendirilmiştir: alıcı açık anahtarla birlikte 32 baytlık rastgele N_R değerinin SHA-256 taahhüdünü gönderir, N_R’yi yalnızca kapsül c alındıktan sonra açıklar; iki taraf SHA-256("PQC-Drop SAS v1" ‖ ek ‖ c ‖ N_R) özetinden türetilen 6 haneli kodu ekranda görsel olarak onaylar ve kararlar döküme bağlı oturum anahtarıyla rol ayrıştırmalı HMAC-SHA256 etiketiyle doğrulanır (bkz. 4.5).

### 3.9. Proje İş-Zaman Çizelgesi

| İşin tanımı | Ekim | Kasım | Aralık | Ocak |
|---|:---:|:---:|:---:|:---:|
| Literatür taraması | X | X | | |
| Teori: ispatlar ve olasılık modeli | X | X | | |
| ML-KEM uygulaması ve resmî testler | X | | | |
| Kronecker varyantları ve deneyler (E1–E4) | X | X | | |
| PQC-Drop prototipi, ağ ve ESP32 ölçümleri | X | X | X | |
| Güvenlik kapsamı analizi (E8) | | | X | |
| Proje raporunun yazımı | | X | X | X |

## 4. Bulgular

### 4.1. Doğruluk (H1)

Standardın yolu (NTT) ve sekiz Kronecker varyantının her biri, üç parametre setindeki 180 anahtar üretimi, kapsülleme ve kapsül açma vakasının tamamında resmî beklenen çıktıyı bayt bayt üretmiştir; 60 anahtar denetimi vakası da geçmiştir. 10.000 rastgele çarpımda sekiz varyantın hiçbiri okul yönteminden sapmamıştır (Tablo 5). Bütün katsayıların uç değerde olduğu en kötü durum girdileri de sekiz varyantta doğru sonuç vermiştir. Koda bilerek yerleştirilen 12 hatanın 12’si testlerce yakalanmıştır.

**Tablo 5.** 10.000 rastgele çarpımda hata sayısı

| Varyant | Genişlik | Hatalı / toplam |
|---|:---:|:---:|
| İşaretsiz, döngü | 32 | 0 / 10.000 |
| İşaretsiz, bayt | 32 | 0 / 10.000 |
| İşaretli, döngü | 22 | 0 / 10.000 |
| İşaretli, tamsayıda indirgeme | 22 | 0 / 10.000 |
| İşaretli, bayt | 24 | 0 / 10.000 |
| İşaretli, bayt, tamsayıda indirgeme | 24 | 0 / 10.000 |
| İşaretli, bayt, toplam açılmadan | 24 | 0 / 10.000 |
| İşaretli, bayt, indirgeme + toplam | 24 | 0 / 10.000 |

Sıfır hata, %95 güvenle hata oranının 10.000’de 3’ün altında olduğunu söyler; daha fazlasını söylemez. Rastgele girdilerde katsayılar 17–18 bit civarında kaldığından bu deney sınırın yakınına hiç gelmemektedir. Sınırın yeterli olduğunu gösteren şey ispat ve en kötü durum girdileridir; bu deney yöntemin gerçek dağılımlarda da sorunsuz çalıştığını gösterir. **H1 desteklenmiştir.**

### 4.2. Teori ile Deneyin Karşılaştırılması (H2)

**Sınırın en küçük olması.** On serinin her birinde en kötü durum girdileri ℓ_min genişliğinde doğru, bir bit dar genişlikte bozuk sonuç vermiştir (60 çalıştırmanın 60’ı beklendiği gibi). 200.000 rastgele denemenin hiçbirinde, gerçek açma sonucu ile Lemma 1’in ölçütü birbirinden ayrılmamıştır.

**Model ile ölçüm.** Tablo 6, hata oranının 0 ile 1 arasında ölçülebildiği noktaları göstermektedir. Sonuç iki bölgede farklıdır. Hatanın seyrek olduğu bölgede (oran 0,15’in altında) model sekiz noktanın sekizinde güven aralığının içindedir. Hatanın sık olduğu bölgede (oran 0,7’nin üstünde) ise model altı noktanın altısında aralığın dışında kalmış ve oranı 0,3 ile 1,6 yüzde puan arasında **fazla** tahmin etmiştir.

**Tablo 6.** Olasılık modelinin tahmini ile ölçülen hata oranı (seri başına 20.000 deneme)

| Seri | ℓ | Hatalı | Ölçülen oran | %95 güven aralığı | Model | Model aralıkta mı? |
|---|:---:|---:|:---:|:---:|:---:|:---:|
| Tek çarpım, η = 3, tam açma | 17 | 602 | 0,0301 | [0,0278; 0,0326] | 0,0306 | evet |
| Tek çarpım, η = 3, indirgemeli | 17 | 2434 | 0,1217 | [0,1172; 0,1263] | 0,1205 | evet |
| Tek çarpım, η = 2, tam açma | 17 | 23 | 0,00115 | [0,00077; 0,00173] | 0,00091 | evet |
| Tek çarpım, η = 2, indirgemeli | 17 | 99 | 0,00495 | [0,00407; 0,00602] | 0,00517 | evet |
| Toplam, k = 2, indirgemeli | 18 | 4 | 0,00020 | [0,00008; 0,00051] | 0,00022 | evet |
| Toplam, k = 3, indirgemeli | 18 | 6 | 0,00030 | [0,00014; 0,00065] | 0,00022 | evet |
| Toplam, k = 4, tam açma | 18 | 12 | 0,00060 | [0,00034; 0,00105] | 0,00091 | evet |
| Toplam, k = 4, indirgemeli | 18 | 110 | 0,00550 | [0,00457; 0,00662] | 0,00517 | evet |
| Tek çarpım, η = 2, tam açma | 16 | 19.360 | 0,9680 | [0,9655; 0,9704] | 0,9822 | hayır (+1,4 yüzde puan) |
| Toplam, k = 2, tam açma | 17 | 14.770 | 0,7385 | [0,7324; 0,7445] | 0,7546 | hayır (+1,6 yüzde puan) |
| Toplam, k = 2, indirgemeli | 17 | 19.232 | 0,9616 | [0,9589; 0,9642] | 0,9719 | hayır (+1,0 yüzde puan) |
| Toplam, k = 3, tam açma | 17 | 14.921 | 0,7461 | [0,7400; 0,7520] | 0,7546 | hayır (+0,9 yüzde puan) |
| Toplam, k = 3, indirgemeli | 17 | 19.366 | 0,9683 | [0,9658; 0,9706] | 0,9719 | hayır (+0,4 yüzde puan) |
| Toplam, k = 4, tam açma | 17 | 19.578 | 0,9789 | [0,9768; 0,9808] | 0,9822 | hayır (+0,3 yüzde puan) |

Model, güven aralığının dışında kaldığı altı noktanın tamamında hata oranını olduğundan yüksek tahmin etmiştir. Dilimler aynı katsayıları paylaştığı için bağımsızlık varsayımı bu sapmaya katkıda bulunabilir. Ölçülen noktalardaki fazla tahmin, modelin tüm genişlikler için bir üst sınır verdiğini göstermez.

Genişlik 19 bit ve üzerindeyken hiçbir seride 20.000 denemede hata görülmemiştir. Bu sonuç, modelin bu bölgedeki çok küçük tahminlerini (10⁻¹⁵’in altı) **doğrulamaz**; yalnızca hata oranının 1,9·10⁻⁴’ün altında olduğunu gösterir.

Sürekli eksende ölçülen eğriler modelle üst üste gelmiştir (Şekil 1, Şekil 2): hata olasılığının yarıya düştüğü taban, model ve ölçümde en fazla 0,01 bit farkla aynıdır (Tablo 7). k = 2, η = 3 ile k = 3, η = 2 serilerinin aynı eğriyi vermesi, modelin yalnızca k·η çarpımına bağlı olduğu öngörüsünü doğrulamıştır.

**Tablo 7.** Rastgele girdide gereken genişlik ile ispatın verdiği sınır

| Seri | Model medyanı (bit) | Ölçülen medyan | 20.000 denemede en büyük | ℓ_min | Fark |
|---|:---:|:---:|:---:|:---:|:---:|
| Tek çarpım, η = 3 | 16,62 | 16,61 | 17,49 | 22 | 4,5 bit |
| Tek çarpım, η = 2 | 16,32 | 16,32 | 17,20 | 21 | 3,8 bit |
| Toplam, k = 2 | 17,12 | 17,11 | 17,92 | 23 | 5,1 bit |
| Toplam, k = 3 | 17,12 | 17,12 | 17,98 | 23 | 5,0 bit |
| Toplam, k = 4 | 17,32 | 17,33 | 18,16 | 23 | 4,8 bit |

![Şekil 1](../experiments/02-teori-deney/grafik_e24.png)
*Şekil 1. Tam açma serilerinde model eğrisi ve ölçülen hata oranları (%95 güven aralığıyla).*

![Şekil 2](../experiments/02-teori-deney/grafik_e24_neg.png)
*Şekil 2. Tamsayıda indirgeme yapılan serilerde aynı karşılaştırma.*

![Şekil 3](../experiments/02-teori-deney/grafik_fark.png)
*Şekil 3. Rastgele girdide gereken genişliğin dağılımı ve ispatlanan sınır.*

Rastgele girdiler 17–18 bitte kalırken ispatın istediği genişlik 21–23 bittir (Şekil 3). Bu 4–5 bitlik aralık, 4.4’teki deneyin konusudur. **H2’nin ispatla ilgili bölümü tümüyle, modelle ilgili bölümü kısmen desteklenmiştir:** model geçiş bölgesinin yerini 0,01 bit doğrulukla ve seyrek hata oranlarını güven aralığı içinde vermekte, sık hata oranlarını ise en çok 1,6 yüzde puan fazla tahmin etmektedir.

### 4.3. Performans (H3)

**Büyük tamsayı çarpımı.** 8192 ve 5632 bitlik boyutlarda üretilen rastgele tamsayı çiftlerinde çarpım medyanı sırasıyla 20,35 µs ve 9,94 µs’dir (Tablo 8). Beklenen hızlanma yaklaşık 1,8 kat, ölçülen hızlanma 2,05 kattır. Deneyde kullanılan CPython 3.11.2’de farklı iki tamsayının çarpımında Karatsuba eşiği 70 iç basamaktır (Karatsuba ve Ofman, 1962; Python Software Foundation, 2023). Bu iki boyutta da ilk adım aynı eşiğin üzerindedir. Özyinelemede oluşan alt çarpımların boyutları ölçülen farka katkıda bulunabilir. Mevcut ölçümler bu açıklamayı tek başına doğrulamaz.

**Tablo 8.** Yalnızca büyük tamsayı çarpımı (15.000 tekrar)

| Paketleme | Sayının boyutu (bit) | Medyan (µs) | ÇAA (µs) | Hızlanma |
|---|:---:|:---:|:---:|:---:|
| 32 bit | 8192 | 20,35 | 0,86 | 1,00× |
| 24 bit | 6144 | 11,68 | 0,05 | 1,74× |
| 22 bit | 5632 | 9,94 | 0,18 | 2,05× |
| 21 bit | 5376 | 9,20 | 0,04 | 2,21× |

**Tek polinom çarpımı.** Paketleme ve açma da hesaba katıldığında tablo değişmektedir (Tablo 9). Bayt dönüşümü kullanan Kronecker varyantları (106–145 µs) Python ile yazılmış NTT’den (284 µs) hızlıdır; döngüyle açan varyantlar değildir. Bu deneyin beklenmedik bulgusu, **en hızlı varyantın 32 bitlik işaretsiz varyant olmasıdır** (106 µs; 24 bitlik işaretli varyant 130 µs). Adım adım ölçüm bunun nedenini göstermektedir (Tablo 10): dar paketlemenin çarpımda kazandırdığı yaklaşık 10 µs, toplam 80–90 µs tutan paketleme ve açma içinde kaybolmaktadır. Döngüyle işaretli açma sürenin %75’ini alırken bayt dönüşümüyle açma bu adımı 212 µs’den 55 µs’ye indirmiştir. Farklı bir bilgisayarda 500 tekrarla yapılan ek ölçüm aynı sıralamayı vermiştir (32 bit işaretsiz 2,46 kat, 24 bit işaretli 2,22 kat NTT’den hızlı).

Bu karşılaştırma dikkatle okunmalıdır: NTT burada satır satır Python ile çalışırken büyük tamsayı çarpımı Python’un C ile yazılmış çekirdeğinde yapılmaktadır. “Kronecker NTT’den 2,2 kat hızlıdır” cümlesi yalnızca bu ortam için geçerlidir; iki yöntemin C ile yazıldığı bir karşılaştırma yapılmamıştır.

**Tablo 9.** Tek polinom çarpımı (1000 tekrar, medyan)

| Yöntem | Medyan (µs) | ÇAA (µs) |
|---|---:|---:|
| Okul yöntemi | 3290,95 | 322,47 |
| NTT (iki ileri dönüşüm + çarpım + ters dönüşüm) | 284,28 | 11,53 |
| NTT (yalnızca dönüşmüş biçimde çarpım) | 21,49 | 1,00 |
| Kronecker, 32 bit işaretsiz, döngü | 207,79 | 1,61 |
| Kronecker, 32 bit işaretsiz, bayt | 106,10 | 2,34 |
| Kronecker, 22 bit işaretli, döngü | 314,83 | 6,49 |
| Kronecker, 22 bit işaretli, tamsayıda indirgeme | 196,45 | 1,64 |
| Kronecker, 24 bit işaretli, bayt | 130,18 | 2,32 |
| Kronecker, 24 bit, bayt, tamsayıda indirgeme | 145,17 | 1,53 |
| Kronecker, 24 bit, bayt, toplam açılmadan | 122,85 | 2,24 |

**Tablo 10.** Kronecker çarpımında sürenin adımlara dağılımı (µs)

| Varyant | Paketleme | Tamsayı çarpımı | Açma ve indirgeme | Toplam |
|---|---:|---:|---:|---:|
| 32 bit işaretsiz, döngü | 80,8 | 21,5 | 102,6 | 204,8 |
| 32 bit işaretsiz, bayt | 25,4 | 20,6 | 51,8 | 97,7 |
| 22 bit işaretli, döngü | 60,3 | 10,3 | 212,4 | 283,0 |
| 24 bit işaretli, bayt | 28,8 | 12,5 | 55,0 | 96,3 |
| 22 bit işaretli, tamsayıda indirgeme | 61,6 | 46,1 | 48,9 | 156,6 |
| 24 bit, bayt, tamsayıda indirgeme | 27,6 | 54,6 | 27,4 | 109,6 |

Tablo 10’un son iki satırı ikinci bir darboğazı göstermektedir: tamsayıda indirgeme açılacak dilim sayısını yarıya indirmekte, fakat kalan alma işlemi çarpım adımını 12 µs’den 55 µs’ye çıkarmaktadır.

**ML-KEM’in tamamı.** Kronecker yolunda standartla aynı çıktıyı üretmek için ML-KEM-768 kapsüllemesinde 12 ters NTT uygulanır. Kapsülleme medyanı NTT yolunda 6227 µs, Kronecker yolunda 8242 µs’dir (Tablo 11). Aradaki 2015 µs uçtan uca farktır. Ters dönüşümlerin bu farka katkısı ayrı ölçülmemiştir. Kronecker yolunun medyan süresi standart yola göre anahtar üretiminde %39–63, kapsüllemede %20–43 ve kapsül açmada %22–45 daha uzundur. Bu süre farkları parametre seti büyüdükçe artmaktadır. A matrisinin katsayı biçimi bellekte hazır tutulduğunda fark küçülmekte ama kapanmamaktadır: üç işlemin toplamında Kronecker yolu standardın 0,90 / 0,85 / 0,82 katı hızdadır (Tablo 12). Aynı ek ölçümde 24 bitlik Kronecker çarpımı, Python’un izlediği en yüksek bellek tahsisini NTT’ye göre %56,9 artırmıştır; yani paketlenen sayının %31 küçülmesi programın bellek kullanımının azalması anlamına gelmemektedir.

**Tablo 11.** ML-KEM işlemleri (100 tekrar, medyan, µs)

| Parametre seti | Çarpım yolu | Anahtar üretimi | Kapsülleme | Kapsül açma |
|---|---|---:|---:|---:|
| ML-KEM-512 | NTT (standart) | 2692 | 4289 | 4698 |
| | Kronecker, 24 bit | 3736 | 5167 | 5728 |
| ML-KEM-768 | NTT (standart) | 4138 | 6227 | 6532 |
| | Kronecker, 24 bit | 6153 | 8242 | 8903 |
| ML-KEM-1024 | NTT (standart) | 5516 | 8156 | 8688 |
| | Kronecker, 24 bit | 8987 | 11698 | 12579 |

**Tablo 12.** Üç işlemin toplamı, A matrisi hazır tutulduğunda (500 tekrar, medyan)

| Parametre seti | Standart (ms) | Kronecker (ms) | Kronecker / standart hızı |
|---|---:|---:|:---:|
| ML-KEM-512 | 14,64 | 16,34 | 0,90× |
| ML-KEM-768 | 21,25 | 24,91 | 0,85× |
| ML-KEM-1024 | 29,40 | 35,87 | 0,82× |

![Şekil 4](../experiments/04-performans/grafik_e33.png)
*Şekil 4. Kronecker varyantlarında sürenin adımlara dağılımı.*

![Şekil 5](../experiments/04-performans/grafik_e34.png)
*Şekil 5. ML-KEM işlemlerinde standart yol ile Kronecker yolunun süreleri.*

**H3 desteklenmiştir:** çarpım adımı beklenenden biraz fazla hızlanmış, kazanç bütüne yansımamıştır. “Kronecker ikamesi ML-KEM’i hızlandırır” iddiası bu verilerle desteklenmemektedir.

### 4.4. Sınırın Altında Anahtara Bağlı Davranış (H4)

4.2’de rastgele girdilerde 18 bitte bazı serilerde seyrek hata görülmüş, 19 bit ve üzerindeki genişliklerde ise bu örneklemde hata gözlenmemiştir. Bu bölümde, 22 bit yerine 18–20 bit genişlik seçilmesinin çarpım doğruluğu üzerindeki etkisi incelenmektedir. Önerme 1’e göre özel seçilmiş girdide hata koşulu 1664·‖s‖₁ ≥ 2^(ℓ−1) biçimindedir (Tablo 13).

**Tablo 13.** Hata için gereken en küçük ‖s‖₁ ve ölçülen sonuç

| ℓ | Eşik | Gerçek dağılımdan 700 vektör (en büyük norm 282) | Yapay normlu 800 vektör |
|:---:|:---:|---|---|
| 18 | 79 | hepsi bozuldu | hepsi bozuldu |
| 19 | 158 | hepsi bozuldu | eşiğe ulaşanlar bozuldu |
| 20 | 316 | hiçbiri bozulmadı | eşiğe ulaşanlar bozuldu |
| 21 | 631 | hiçbiri bozulmadı | eşiğe ulaşanlar bozuldu |
| 22 | 1261 (ulaşılamaz: en fazla 768) | hiçbiri bozulmadı | hiçbiri bozulmadı |

1500 vektör ve beş genişlik için yapılan 7500 karşılaştırmanın hiçbirinde ölçülen sonuç teorik eşikten ayrılmamıştır; bozulma, normun eşiğe ulaştığı noktada başlayan bir basamak biçimindedir (Şekil 6). 150 ML-KEM-512 anahtarında, sıkıştırmadan geçebilen girdiyle 20 bit için aynı eşik (316) yine sıfır uyumsuzlukla gözlenmiştir: 75 gerçek anahtarın hiçbiri bozulmamış (en büyük norm 270), yapay olarak büyütülen anahtarlardan eşiği aşanların tamamı bozulmuştur.

![Şekil 6](../experiments/03-guvenlik/grafik_e41.png)
*Şekil 6. Beş genişlik için ‖s‖₁’e karşı çarpımın bozulması ve teorik eşikler.*

Bu sonucun ölçüsü dikkatle verilmelidir. Deneyde, gerçek dağılımdan örneklenen 700 vektörün tümünde 18 ve 19 bitte yanlış çarpım sonucu görülmüştür. 20 bitte sonuç ancak vektör normu Tablo 13’teki eşiğe ulaştığında bozulmuştur. 22 bit, Teorem 1 kapsamındaki tek çarpım için yeterlidir. Gösterilmeyen ise şudur: bu davranışın gerçek bir saldırıya dönüştüğü. Deneydeki girdi gizli vektörün işaretleri bilinerek kurulmuştur. Ayrıca standart, kapsül açma sırasında mesajı yeniden şifreleyip gelen şifreli metinle karşılaştırır; elle kurulmuş bir şifreli metin bu denetimi taşma olsa da olmasa da geçemez ve sonuç her iki durumda da sahte bir anahtardır. Bu açıklamayı ölçümle sınamak için E8’de kapsül açmanın tamamı da çalıştırılmıştır (Tablo 14).

**Tablo 14.** Tam kapsül açma (Decaps) sonuçları

| Girdi | ℓ | Sonuç |
|---|:---:|---|
| Elle kurulmuş şifreli metin, ML-KEM-512, 40 anahtar | 18, 19, 20, 22 | İçteki mesaj 18 ve 19 bitte bozuldu (29/40, 40/40), 20 bitte 1/40, 22 bitte 0/40. Her durumda Decaps aynı sahte anahtarı döndürdü (40/40). |
| Standart Encaps ile üretilen şifreli metin, ML-KEM-512 | 14–16 / 17 / 18 ve 22 | 600/600 hatalı / 371/600 hatalı / 0/600 hatalı |
| Standart Encaps ile üretilen şifreli metin, ML-KEM-768 | 14–16 / 17 / 21 | 360/360 hatalı / 33/360 hatalı / 0/360 hatalı |

Elle kurulmuş şifreli metin, yeniden şifreleme denetimini (Fujisaki–Okamoto dönüşümü) hiç geçemez. Standart bu durumda hata mesajı vermeden sahte bir anahtar döndürür (örtük reddetme). Bu yüzden içeride taşma olsa da olmasa da dışarıya giden çıktı aynıdır ve bu girdiyle dışarıya bilgi sızmamıştır. Normal şifreli metinlerde hata, ölçülen genişlikler içinde yalnızca ℓ ≤ 17’de görülmüştür. Bu genişlikte normal bağlantılar da bozulur, yani uygulama zaten çalışmaz. PQC-Drop’un kullandığı 24 bitte Teorem 1’e göre taşma olamaz. **H4, çarpım düzeyinde desteklenmiştir;** kapsül açmanın tamamında anahtarın ele geçirilebildiği yönünde bir bulgu yoktur.

### 4.5. Güvenlik Kapsamı: Zamanlama ve PQC-Drop (E8)

**Zamanlama.** Python büyük sayıların baştaki sıfır basamaklarını saklamaz. Gizli polinomun en üst katsayıları 0 olduğunda paket(s) kısalır. 500 anahtarda paket(s)’in uzunluğu 196 ile 205 iç basamak arasında değişmiştir. Bu uzunluktan çıkarılabilecek bilgi polinom başına en çok 1,65 bit, ML-KEM-768 anahtarı başına en çok yaklaşık 5 bittir. Tek bir çarpım teriminde her baştaki sıfır katsayı süreyi yaklaşık 0,3 µs kısaltmıştır (0 ile 4 sıfır arasındaki fark +1,45 µs, %95 GA +0,5 … +2,2 µs). Kapsül açmanın tamamında ise 16 anahtar ve 1.920 ölçümde fark görülmemiştir; beklenen fark yaklaşık 1,5 µs, tek ölçüm saçılımı ise yaklaşık 1 ms’dir. Standart NTT yolu da Python’da sabit zamanlı değildir. Bir zamanlama saldırısı aynı gizli anahtarın çok kez ölçülmesini gerektirir; PQC-Drop her bağlantıda yeni anahtar ürettiği için bu kullanımda pratik bir saldırı görülmemiştir. Sayıya sabit bir üst bit ekleyen bir deneme (sabit genişlik) bu uzunluk farkını ölçülemez düzeye indirmiştir; ancak bu, uygulamayı sabit zamanlı yapmaz.

**Araya giren saldırgan.** PQC-Drop’un ilk sürümünde açık anahtarın kime ait olduğu doğrulanmıyordu; E8’deki gösterimde saldırgan iki tarafla ayrı ayrı anahtar kurmuş, dosya adı, boyut ve özet bilgisini okuyup değiştirmiş, alıcı ise geçerli AES-GCM etiketi nedeniyle bunu fark etmemiştir. AES-GCM verinin anahtarı bilen biri tarafından gönderildiğini gösterir, kimin gönderdiğini göstermez. Bu açığı kapatmak üzere el sıkışmaya taahhütlü kısa doğrulama kodu (SAS) eklenmiştir: alıcı ek ile birlikte SHA-256(N_R) taahhüdünü gönderip N_R’yi yalnızca c alındıktan sonra açıklar; böylece saldırganın c üzerinde ön hesaplama yaparak aynı 6 haneli kodu tutturması engellenir. İki taraf ekrandaki kodu görsel olarak onaylayıp rol ayrıştırmalı HMAC-SHA256 onay etiketi değiş tokuş eder; oturum anahtarı da (ek, c, N_R) dökümüne bağlanır. Aktif araya girme, taahhüt manipülasyonu ve sahte onay enjeksiyonu senaryolarında bağlantının veri aktarımı başlamadan reddedildiği otomatik testlerle doğrulanmıştır.

## 5. Sonuç ve Tartışma

**Gereken genişlik ispatlandı ve en küçüktür.** Merkezlenmiş Kronecker ikamesinde katsayıların karışmadan geri okunması için gereken genişlik ℓ_min = bitlen(n·A·η) + 1’dir: ML-KEM-512 için 22, diğer setler için 21, toplam açılmadan yapıldığında üç set için 23 bit. Bir bit eksiğinde yanlış sonuç veren girdi açıkça verilmiş, 60 en kötü durum çalıştırması ve 200.000 rastgele deneme ispatla uyumlu çıkmıştır. Albrecht ve ark. (2019) tabanın sağlaması gereken bir yeterlilik koşulu vermiştir. Bu çalışma FIPS 203 parametrelerinde merkezlenmiş sınırın tek polinom çarpımı için gerekli olduğunu bir karşı örnekle göstermiş, tipik durum ile en kötü durum arasındaki farkı bir olasılık modeliyle incelemiş ve dar genişliklerdeki hatanın gizli vektörün normuna bağlı eşiğini 7500 karşılaştırmayla doğrulamıştır.

**Tipik durum ile en kötü durum arasında 4–5 bit vardır ve bu fark hesaplanabilir.** Olasılık modeli geçiş bölgesinin yerini doğru vermiş ve hatanın seyrek olduğu sekiz noktanın sekizinde güven aralığının içinde kalmıştır. Hatanın sık olduğu altı noktada ise oranı 0,3–1,6 yüzde puan fazla tahmin etmiştir; dilimlerin bağımsız sayılması bu sapmaya katkıda bulunabilir. Modelin çok küçük olasılıklardaki tahminleri bu örneklemle sınanamamıştır; 20.000 denemede sıfır hata yalnızca bir üst sınır verir.

**Hız kazancı çarpım adımındadır, bütünde değildir.** Saf tamsayı çarpımı deneyinde 8192 yerine 5632 bitlik sayılar kullanıldığında hızlanma 2,05 kattır. Ancak Python ortamında tek polinom çarpımının süresini paketleme ve açma belirlemekte, bu yüzden 32 bitlik yalın varyant 24 bitlik merkezlenmiş varyanttan hızlı çıkmaktadır. Uçtan uca ML-KEM ölçümlerinde standart NTT yolu daha kısa sürmüştür. Kronecker yolu, NTT biçiminde saklanan veriler için ek dönüşümler içerir. Bu dönüşümlerin süre farkı içindeki payı ayrı ölçülmemiştir. Yöntemin performans açısından ayrıca sınanabileceği donanım, NTT hızlandırıcısı bulunmayan ve RSA tipi büyük tamsayı çarpıcısı olan cihazlardır (Albrecht ve ark., 2019; Bos ve ark., 2022). Bu çalışmada böyle bir cihazda ölçüm yapılmamıştır.

**En kötü durum girdisi bir doğruluk testi olarak kullanılabilir.** Önerme 1’deki girdi, Kronecker tabanlı ML-KEM uygulamalarının test paketine eklenebilir. Bu girdi, sınırın bir bit altındaki genişlikte yanlış sonucu tek bir çarpımda ortaya çıkarır. Rastgele denemeler ise ispatlanan genişliğin gerekliliğini tek başına göstermez. Testin kapsamı polinom çarpımının doğruluğudur.

**Doğru genişlik, güvenli uygulama demek değildir.** Bu çalışmanın güvenlik iddiası, seçilen genişlikte taşma olmadığıdır. Kapsül açmanın tamamında, sınırın altındaki genişlikte bile elle kurulmuş şifreli metinlerle dışarıya bilgi sızmamıştır. Buna karşılık Python’daki Kronecker yolu sabit zamanlı değildir: paket(s)’in uzunluğu gizli anahtara bağlıdır ve bu fark tek bir çarpımda ölçülebilmiştir. Sızabilecek bilgi anahtar başına en çok yaklaşık 5 bittir ve kapsül açmanın tamamında bu fark görülmemiştir. PQC-Drop’un ilk sürümünde E8 ile saptanan araya girme (MITM) açığı ise taahhütlü 6 haneli SAS doğrulaması ve rol ayrıştırmalı HMAC-SHA256 onay adımıyla giderilmiştir; etkin koruma, iki kullanıcının ekrandaki kodu gerçekten karşılaştırmasına dayanır.

**Sınırlılıklar.**
1. E3 ve E3-ek süreleri CPython’a özgüdür ve C uygulamalarına veya başka Python yorumlayıcılarına doğrudan genellenemez. Python’da NTT satır satır yorumlanırken büyük tamsayı çarpımı C ile yazılmış çekirdekte yapılır. İki bilgisayarda farklı ölçüm protokolleri kullanılmış, E3-ek bilgisayarının işlemci modeli kaydedilmemiştir.
2. Kronecker yolundaki ters ve ileri NTT dönüşümlerinin süresi ayrı ölçülmemiştir; uçtan uca farkın ne kadarının bu dönüşümlerden geldiği bilinmemektedir.
3. 32 bitlik karşılaştırma tabanı en yalın uygulamadır; küçük çarpanı kaydıran işaretsiz bir uygulama 23 bitle çalışır (3.3). Merkezlemenin buna göre kazancı bir bittir.
4. Uygulama sabit zamanlı değildir (bkz. Bernstein ve ark., 2024). paket(s)’in uzunluğu gizli anahtara bağlıdır (196–205 iç basamak, anahtar başına en çok yaklaşık 5 bit) ve tek çarpımda her baştaki sıfır katsayı için yaklaşık 0,3 µs fark ölçülmüştür. Kapsül açmanın tamamında fark görülmemesi, farkın olmadığını değil, bu ölçümle görülemediğini gösterir. PQC-Drop her bağlantıda yeni anahtar kullandığı için bu durum orada sınırlı kalır; anahtarın uzun süre saklandığı bir kullanımda geçerli değildir. CPython’un iç çarpım adımlarındaki olası başka farklar ölçülmemiştir.
5. H4 deneyinde eşik çevresi yapay vektörlerle taranmış ve girdi gizli vektör bilinerek kurulmuştur. Kapsül açmanın tamamı E8’de çalıştırılmış, ancak yalnızca ML-KEM-512 ve ML-KEM-768 için ve sınırlı sayıda anahtarla (40 elle kurulmuş, 600 ve 360 normal şifreli metin) yapılmıştır.
6. E5 bir Wi-Fi ağı, tek dosya boyutu ve yöntem başına üç tekrarla sınırlıdır. Metin araması, kaydedilen akışlarda seçilen test dizisinin görünürlüğünü ölçer.
7. E5 ve E6’nın ana soruyla bağlantısı sınırlıdır (Ek A). ESP32 ölçümü tek girdiyle ve yalnızca çarpım düzeyindedir; büyük tamsayı paketlemesini içermez. ESP32’nin donanım büyük sayı çarpıcısıyla ölçüm henüz yapılmamıştır.
8. PQC-Drop bir araştırma prototipidir. E8’de saptanan araya girme açığı taahhütlü SAS ve kullanıcı onayıyla giderilmiş olsa da bu mekanizma kullanıcıların 6 haneli kodu gerçekten karşılaştırmasına dayanır (otomatik PKI veya ML-DSA imzası içermez); gelen dosya adı ile boyut bilgisine yönelik denetimler sınırlıdır ve prototip bağımsız bir güvenlik incelemesinden geçmemiştir.

**Yapay zekâ kullanımı.** Kod yazımı, grafiklerin hazırlanması ve metnin dil düzenlemesinde üretken yapay zekâ araçlarından destek alınmıştır. E5’in Wi-Fi ölçümünde deney düzeneği, kullanılacak araçlar (tcpdump, TShark) ve ölçütler proje ekibi tarafından belirlenmiş; komutların çalıştırılması ve kayıtların ayrıştırılması ekibin yönlendirmesiyle bir yapay zekâ ajanına yaptırılmış, sonuçlar ekip tarafından ham kayıtlarla denetlenmiştir. E8’in ölçüm betikleri de bir yapay zekâ ajanıyla yazılıp çalıştırılmıştır; ham çıktılar depoda bulunmaktadır.

## 6. Öneriler

1. Büyük tamsayı paketlemesi, RSA çarpıcısı bulunan bir mikrodenetleyicide C ile uygulanmalı ve süre, enerji ve bellek birlikte ölçülmelidir. ESP32 için hazırlanan deneyin (Ek A.3) kart üzerindeki sonucu beklenmektedir. Bir ön adım olarak ESP32’deki mevcut biriktirme yöntemlerinin doğruluğu en kötü durum girdisiyle ve daha geniş bir rastgele örneklemle sınanabilir. Benzer ölçüm düzeneklerine ARM Cortex-M4 için pqm4 örnek gösterilebilir (Kannwischer ve ark., 2019).
2. Kronecker tabanlı uygulamalarda genişlik, rastgele testlerde yeterli görünen değere göre değil Teorem 1’deki sınıra göre seçilmelidir.
3. Her dilimin gerçek taşma olasılığı p_k ise, dilimler bağımlı olsa bile en az bir taşmanın olasılığı Σ p_k’yı aşamaz. Gelecek bir deneyde, her dilim içindeki bağımsız ve sınırlı terimlere Hoeffding (1963) eşitsizliği uygulanarak normal yaklaşım gerektirmeyen bir üst sınır hesaplanabilir. Ölçüm örneklemi de seyrek hataları yakalayacak biçimde genişletilebilir.
4. Kronecker çarpımı sabit sayıda sözcükle ve dallanmasız kodla (C veya donanım) yazılarak gerçekten sabit zamanlı hâle getirilmeli ve zamanlama ölçümü bu uygulamada yinelenmelidir. Kapsül açmanın tamamı ML-KEM-1024 ve daha çok anahtarla da sınanabilir.
5. Tamsayıda indirgeme adımındaki kalan alma işlemi, 2^(nℓ) ≡ −1 özelliğinden yararlanan kaydırma ve çıkarma işlemleriyle değiştirilerek Tablo 10’daki ikinci darboğaz giderilebilir.
6. PQC-Drop’taki görsel SAS doğrulaması, kullanıcı etkileşimi gerektirmeyen senaryolar için uzun vadeli ML-DSA (FIPS 204) dijital imzalarıyla genişletilebilir; gelen dosya adı denetimi güçlendirilebilir ve E5 farklı dosya boyutları ile ağ koşullarında yinelenebilir.
7. 16–32 bit aralığında saf tamsayı çarpımı her genişlikte ölçülerek Karatsuba alt çarpımlarının boyutlarıyla süre arasındaki ilişki sınanabilir. Kaydırılmış işaretsiz 23 bitlik varyantla tek polinom çarpımı da ölçülerek merkezlemenin etkisi daha doğrudan karşılaştırılabilir.

## Kaynaklar

Albrecht, M. R., Hanser, C., Höller, A., Pöppelmann, T., Virdia, F. ve Wallner, A. (2019). Implementing RLWE-based schemes using an RSA co-processor. *IACR Transactions on Cryptographic Hardware and Embedded Systems, 2019*(1), 169–208.

Bernstein, D. J., Bhargavan, K., Bhasin, S., Chattopadhyay, A., Chia, T. K., Kannwischer, M. J., Kiefer, F., Paiva, T., Ravi, P. ve Tamvada, G. (2024). *KyberSlash: Exploiting secret-dependent division timings in Kyber implementations* (Rapor No. 2024/1049). IACR Cryptology ePrint Archive.

Bos, J., Ducas, L., Kiltz, E., Lepoint, T., Lyubashevsky, V., Schanck, J. M., Schwabe, P., Seiler, G. ve Stehlé, D. (2018). CRYSTALS-Kyber: A CCA-secure module-lattice-based KEM. *2018 IEEE European Symposium on Security and Privacy* içinde (s. 353–367). IEEE.

Bos, J. W., Renes, J. ve van Vredendaal, C. (2022). Post-quantum cryptography with contemporary co-processors: Beyond Kronecker, Schönhage-Strassen & Nussbaumer. *31st USENIX Security Symposium* içinde (s. 3683–3700). USENIX Association.

Harvey, D. (2009). Faster polynomial multiplication via multipoint Kronecker substitution. *Journal of Symbolic Computation, 44*(10), 1502–1510.

Hoeffding, W. (1963). Probability inequalities for sums of bounded random variables. *Journal of the American Statistical Association, 58*(301), 13–30. https://doi.org/10.1080/01621459.1963.10500830

Kannwischer, M. J., Rijneveld, J., Schwabe, P. ve Stoffelen, K. (2019). *pqm4: Testing and benchmarking NIST PQC on ARM Cortex-M4* (Rapor No. 2019/844). IACR Cryptology ePrint Archive. https://eprint.iacr.org/2019/844

Karatsuba, A. ve Ofman, Y. (1962). Multiplication of many-digital numbers by automatic computers. *Doklady Akademii Nauk SSSR, 145*(2), 293–294. https://www.mathnet.ru/eng/dan26729

Kronecker, L. (1882). Grundzüge einer arithmetischen Theorie der algebraischen Grössen. *Journal für die reine und angewandte Mathematik, 92*, 1–122.

Langlois, A. ve Stehlé, D. (2015). Worst-case to average-case reductions for module lattices. *Designs, Codes and Cryptography, 75*(3), 565–599. https://doi.org/10.1007/s10623-014-9938-4

Mosca, M. (2018). Cybersecurity in an era with quantum computers: Will we be ready? *IEEE Security & Privacy, 16*(5), 38–41.

National Institute of Standards and Technology. (2024). *Module-lattice-based key-encapsulation mechanism standard* (FIPS 203). U.S. Department of Commerce. https://doi.org/10.6028/NIST.FIPS.203

National Institute of Standards and Technology. (t.y.). *ACVP-Server: ML-KEM test vectors* [Veri seti]. https://github.com/usnistgov/ACVP-Server

Pollard, J. M. (1971). The fast Fourier transform in a finite field. *Mathematics of Computation, 25*(114), 365–374. https://doi.org/10.1090/S0025-5718-1971-0301966-0

Python Software Foundation. (2023). *CPython 3.11.2: Objects/longobject.c* [Kaynak kodu]. https://github.com/python/cpython/blob/v3.11.2/Objects/longobject.c

Schönhage, A. (1982). Asymptotically fast algorithms for the numerical multiplication and division of polynomials with complex coefficients. J. Calmet (Ed.), *Computer Algebra (EUROCAM ’82)* içinde (Lecture Notes in Computer Science, Cilt 144, s. 3–15). Springer.

Shor, P. W. (1994). Algorithms for quantum computation: Discrete logarithms and factoring. *Proceedings 35th Annual Symposium on Foundations of Computer Science* içinde (s. 124–134). IEEE.

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association, 22*(158), 209–212. https://doi.org/10.1080/01621459.1927.10502953

## Ek A. Ana Soruyla Bağlantısı Sınırlı Deneyler

Bu ekteki deneyler araştırmanın dört sorusuna doğrudan cevap vermez. PQC-Drop’un ağdaki görünümünü ve 32 bitlik toplayıcı sınırının bir mikrodenetleyicide kullanılmasını göstermek için yapılmıştır.

### A.1. PQC-Drop ve Ağ Üzerindeki Görünüm (E5)

**E5 (Ağ analizi).** Aynı 16.384 baytlık test dosyası, Raspberry Pi 5’ten HP Victus dizüstü bilgisayara yerel Wi-Fi ağı üzerinden HTTP, TLS 1.3 ve PQC-Drop protokolleriyle üçer kez aktarılmış ve alıcı tarafta bağımsız paket yakalama kaydı alınmıştır.

16.384 baytlık bir test dosyası, Raspberry Pi 5’ten dizüstüne Wi-Fi üzerinden HTTP, TLS 1.3 ve PQC-Drop ile üçer kez gönderilmiştir. Dizüstünde `tcpdump` ile paketler kaydedilmiş, alınan her dosyanın SHA-256 özeti kaynakla karşılaştırılmış ve yeniden birleştirilen TCP akışında test metni aranmıştır. TLS oturumları X25519MLKEM768 hibrit anahtar grubunu kullanmıştır.

**Tablo A1.** Wi-Fi üzerinden aktarılan aynı dosya için paket yakalama sonuçları

| Ölçüt | HTTP | TLS 1.3 | PQC-Drop |
|---|:---:|:---:|:---:|
| Kaynakla eşleşen dosya özeti | 3/3 | 3/3 | 3/3 |
| Test metni bulunan TCP akışı | 3/3 | 0/3 | 0/3 |
| TCP veri yükü (ortanca, bayt) | 16.599 | 21.190 | 18.854 |

Bayt sayısı, el sıkışma ve uygulama verisi dâhil iki yöndeki yeniden birleştirilmiş TCP veri yüküdür. Bu deney, test metninin ağda açık görünmediğini gösterir; aktif araya girme koruması ise E8’in ardından eklenen taahhütlü SAS adımıyla sağlanmaktadır (bkz. 4.5).

### A.2. ESP32’de 32 Bitlik Toplayıcıyla Polinom Çarpımı (E6)

**E6 (ESP32 donanım ölçümü).** ESP32-D0WD-V3 kartında büyük tamsayı paketlemesi uygulanmamış; aynı polinom çarpımının iki C++ biçimi (511 elemanlı ara dizi kullanan okul yöntemi ile her sonuç katsayısını ara dizisiz tek 32 bitlik toplayıcıda biriktiren biçim) karşılaştırılmıştır. Teorem 1 uyarınca toplayıcı 1.277.952 sınırını aşmadığından 32 bit taşma oluşmaz. Aynı rastgele girdi çiftiyle iki biçimin çıktıları doğrulanmış ve her biri 100 kez çalıştırılarak işlemci çevrim sayacı ölçülmüştür.

**Tablo A2.** ESP32-D0WD-V3, 80 MHz, n = 256, aynı girdiyle 100 çalıştırmanın ortalaması

| Biçim | Ortalama çevrim | Süre (ms) | Ara dizi |
|---|---:|---:|---|
| Okul yöntemi (511 elemanlı ara dizi) | 677.956 | 8,47 | 2044 bayt |
| Tek toplayıcıda biriktirme (ara dizisiz) | 841.234 | 10,51 | yok |

ESP32’de katsayı çarpımlarını biriktiren iki yöntem karşılaştırılmıştır. Büyük tamsayı paketlemesi bu deneyde uygulanmamıştır. Aynı girdi çiftiyle yapılan 100 çalıştırmada iki yöntem 256 katsayının tamamında aynı sonucu vermiştir. Ara dizi kullanmayan biçim yaklaşık %24 daha fazla çevrim harcamış (0,81 kat hız) ve kodda 2044 baytlık ara diziye ihtiyaç duymamıştır. 32 bitlik toplayıcının test edilen katsayı aralığında yeterli oluşu Teorem 1’deki üst sınıra dayanır. Kart üzerindeki doğruluk kontrolünün kapsamı tek girdi çiftidir. Enerji tüketimi ve gerçek bellek kullanımı ölçülmemiştir.

### A.3. ESP32 Donanım Büyük Sayı Çarpıcısı (E7, ölçüm bekleniyor)

E6 büyük tamsayı paketlemesi içermez. Kronecker ikamesinin ESP32’nin donanım büyük sayı çarpıcısıyla (mbedTLS MPI) ölçümü için bir deney hazırlanmıştır, ancak kart üzerindeki sonuç henüz alınmamıştır. [Ölçüm sonucu buraya eklenecek.]
