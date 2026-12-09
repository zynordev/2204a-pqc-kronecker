# TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması — Proje Raporu

**Proje Ana Alanı:** Yazılım
**Proje Tematik Alanı:** Siber Güvenlik
**Proje Adı (Başlığı):** ML-KEM Polinom Çarpımında Merkezlenmiş Kronecker İkamesi İçin Bit Genişliği Sınırının İspatı ve Deneysel Sınanması

---

## Özet

İnternette anahtar kurulumunda kullanılan RSA ve eliptik eğri tabanlı yöntemler, yeterince büyük bir kuantum bilgisayarla kırılabilir. Bu tehdide karşı standartlaştırılan ML-KEM’de (FIPS 203) temel işlemlerden biri, 256 katsayılı polinomların çarpımıdır. Bu çalışmada, iki polinomu büyük tamsayılara paketleyip tek çarpımla işleyen Kronecker ikamesi incelenmiştir. Katsayılar sıfırın çevresinde gösterildiğinde çarpım katsayılarını doğru geri okumak için gereken en küçük genişliğin ℓ = bitlen(n·A·η) + 1 olduğu ispatlanmıştır. Tek polinom çarpımı için bu sınır ML-KEM-512’de 22, diğer iki parametre setinde 21 bittir. Bir bit eksildiğinde hataya yol açan bir örnek verilmiştir. Sekiz uygulama varyantı, resmî test vektörlerinden ve 10.000 rastgele örnekten hatasız geçmiştir. Olasılık modeli 200.000 denemeyle sınanmıştır. Model, seyrek hataların ölçüldüğü sekiz noktada %95 güven aralığında kalmış, sık hataların ölçüldüğü altı noktada ise oranı en çok 1,6 yüzde puan fazla tahmin etmiştir. Saf tamsayı çarpımı deneyinde 8192 bitten 5632 bite inildiğinde çarpım 2,05 kat hızlanmıştır. Python’da paketleme ve açma maliyetleri bu kazancın tek polinom çarpımına aynı oranda yansımasını engellemiş, uçtan uca ML-KEM işlemlerinde ise standart NTT yolu daha hızlı kalmıştır. Özel seçilmiş bir girdide 18–19 bit, gerçek dağılımdan örneklenen 700 gizli vektörün tümünde yanlış sonuç vermiştir. 20 bitte hata yalnızca normu eşiğe ulaşan vektörlerde görülmüştür. Bu sonuç, sınırın altında doğruluğun gizli vektöre bağlı olduğunu gösterir. Bulgular, genişliğin ispatla seçilmesi ve performansın işlem bütünü üzerinden ölçülmesi gerektiğini göstermektedir.

**Anahtar kelimeler:** kuantum sonrası kriptografi, ML-KEM, Kronecker ikamesi, polinom çarpımı, taşma sınırı

---

## 1. Amaç

Bu projenin amacı, ML-KEM standardındaki polinom çarpımının Kronecker ikamesiyle hangi koşullarda **doğru**, hangi koşullarda **hızlı** ve hangi koşullarda **güvenli** yapılabildiğini belirlemektir. Araştırma dört soru çevresinde yürütülmüştür:

1. Katsayılar sıfırın çevresinde (merkezlenmiş) gösterildiğinde, çarpımın katsayıları birbirine karışmadan geri okunabilmesi için katsayı başına en az kaç bit gerekir? Bu sınır gerçekten en küçük müdür?
2. Rastgele girdilerde daha dar genişlikler ne sıklıkla hata verir? Bu sıklık önceden hesaplanabilir mi?
3. Daha dar paketleme, büyük tamsayı çarpımını, tek bir polinom çarpımını ve ML-KEM'in tamamını ne kadar hızlandırır?
4. Genişlik sınırın altında seçilirse hatanın ortaya çıkması gizli anahtara bağlı mıdır?

Bu sorulara karşılık dört hipotez kurulmuştur:

- **H1 (doğruluk):** Kronecker ile çarpım yapan ML-KEM, standardın resmî test vektörleriyle bayt bayt aynı çıktıyı verir.
- **H2 (teori–deney uyumu):** İspatlanan sınır her girdi için yeterlidir ve bir bit eksiği yetersizdir; rastgele girdilerdeki hata oranı olasılık modelinin öngördüğü değerdedir.
- **H3 (performans):** Paketlenen sayı 8192 bitten 5632 bite indiğinde büyük tamsayı çarpımı yaklaşık 1,8 kat hızlanır; bu kazanç ML-KEM'in tamamına aynı oranda yansımaz.
- **H4 (güvenlik):** Sınırın altındaki genişliklerde, özel seçilmiş bir girdide çarpımın bozulup bozulmaması gizli vektörün mutlak değerleri toplamına (‖s‖₁) bağlıdır.

Her hipotezin beklenen sayısal sonucu deneyden önce yazılmış, sonradan değiştirilmemiştir.

## 2. Giriş

Açık anahtarlı anahtar kurulumunda yaygın olarak kullanılan RSA ve eliptik eğri tabanlı yöntemlerin güvenliği, büyük tamsayıları çarpanlarına ayırma ve ayrık logaritma problemlerinin klasik bilgisayarlarda verimli biçimde çözülemediği varsayımına dayanmaktadır. Shor (1994), bu iki problemi kuantum bilgisayarda polinom zamanda çözen algoritmalar ortaya koymuştur. Bu nedenle büyük ölçekli kuantum bilgisayarların geliştirilmesi durumunda, güvenliği bu problemlere dayanan açık anahtarlı sistemlerin risk altına gireceği belirtilmektedir (NIST, 2024). Mosca (2018), bir verinin gizli kalması gereken süre ile sistemlerin yeni yöntemlere geçirilmesi için gereken sürenin toplamı, büyük ölçekli kuantum bilgisayarların ortaya çıkmasına kalan süreyi aşıyorsa bugün korunan verinin gelecekte açığa çıkabileceğini belirtmiş ve geçişin kuantum bilgisayarlar inşa edilmeden önce tamamlanması gerektiğini vurgulamıştır.

Bu tehdide karşı NIST, kuantum sonrası kriptografi standardizasyon sürecinin sonucunda Ağustos 2024'te ML-KEM anahtar kapsülleme mekanizmasını FIPS 203 olarak yayımlamıştır (NIST, 2024). ML-KEM, bu sürece sunulan CRYSTALS-Kyber algoritmasından türetilmiştir (Bos ve ark., 2018; NIST, 2024). Güvenliği, modül üzerinde hatalarla öğrenme (Module-LWE) probleminin zor olduğu varsayımına dayanmaktadır (Langlois ve Stehlé, 2015; NIST, 2024). Standart, güvenlik düzeyine göre üç parametre seti tanımlamaktadır (ML-KEM-512, ML-KEM-768 ve ML-KEM-1024); bu setler, polinom matrisinin boyutunu belirleyen k ve gizli katsayıların sınırını belirleyen η parametreleriyle birbirinden ayrılmaktadır (NIST, 2024).

ML-KEM'deki aritmetik, n = 256 ve q = 3329 olmak üzere R_q = ℤ_q[X]/(Xⁿ + 1) halkasındaki polinomlar üzerinde yürütülmektedir (NIST, 2024). Anahtar üretimi, kapsülleme ve kapsül açma işlemleri, k × k boyutlu bir polinom matrisinin polinom vektörleriyle çarpımını içermektedir. Bu çarpımlarda çarpanlardan biri, katsayıları merkezli binom dağılımından örneklenen ve [−η, η] aralığında kalan küçük katsayılı bir polinomdur. Standart, bu çarpımları Sayı Teorik Dönüşüm (NTT) ile gerçekleştirmekte (sonlu cisimde hızlı Fourier dönüşümü için bkz. Pollard, 1971) ve NTT gösterimiyle çalışmanın polinom çarpımını belirgin biçimde hızlandırdığını belirtmektedir. Bu nedenle matris doğrudan NTT gösteriminde üretilmekte, anahtarlar da bu gösterimde saklanmaktadır. Bununla birlikte standart, belirtilen adımların yerine her girdi için doğru çıktıyı üreten, matematiksel olarak eşdeğer farklı bir yöntemin kullanılabileceğini kabul etmektedir (NIST, 2024).

Bu çarpımı yapmanın bir başka yolu, Kronecker'e (1882) dayanan Kronecker ikamesidir. Bu yöntemde polinomun değişkeni yerine yeterince büyük bir taban (bilgisayarda 2^ℓ) konur. Böylece iki polinomun çarpımı tek bir büyük tamsayı çarpımına dönüşür ve sonuç ℓ bitlik dilimlere ayrılarak katsayılar geri okunur. Yöntem hızlı polinom çarpımında uzun süredir kullanılmakta (Schönhage, 1982) ve işaretli katsayılarla çalışan varyantları da bulunmaktadır (Harvey, 2009). Kuantum sonrası kriptografide Albrecht ve ark. (2019), Kyber'in akıllı kartlardaki RSA büyük tamsayı çarpıcısına uyarlanmış bir varyantını bu yöntemle gerçekleştirmiş ve katsayıların birbirine karışmaması için tabanın sağlaması gereken bir büyüklük sınırı vermiştir. Bos ve ark. (2022) aynı donanım hedefi için daha gelişmiş varyantlar önermiştir. Bu çalışmalar, NTT için özel donanımı bulunmayan ancak RSA için büyük tamsayı çarpıcısı taşıyan cihazlarda Kronecker ikamesinin bir seçenek olarak ele alındığını göstermektedir.

Çalışmanın çıkış noktası, onluk sistemdeki bir sayı çarpımının polinom çarpımı olarak okunabilmesidir. Örneğin x = 10 için 12 = x + 2 ve 13 = x + 3 olduğundan (x + 2)(x + 3) = x² + 5x + 6 ifadesi 156’yı verir. 1, 5 ve 6 katsayılarının her biri 10’dan küçük olduğu için basamaklardan doğrudan okunur. Bir katsayı tabana ulaşırsa elde bir sonraki basamağa geçer ve katsayılar doğrudan okunamaz. Bu gözlem, Kronecker ikamesinde taban seçimi sorusuna götürür.

### Bu çalışmanın katkıları

- Albrecht ve ark. (2019) katsayıların karışmasını önleyen bir yeterlilik koşulu vermiştir. Bu çalışmada FIPS 203 parametreleriyle tek polinom çarpımı için merkezlenmiş bit genişliği sınırının yeterliliği ispatlanmış ve bir bit eksiğinde yanlış sonuç veren bir karşı örnekle sınırın gerekliliği gösterilmiştir.
- Tipik durum ile en kötü durum arasındaki yaklaşık 4–5 bitlik farkı açıklamak için bir olasılık modeli kullanılmıştır. Model, on deney serisinde toplam 200.000 rastgele denemeyle sınanmış ve Tablo 6’da güven aralığıyla karşılaştırılabilen 14 ölçüm noktası raporlanmıştır.
- İspatlanan sınırın altında çarpım hatasının gizli vektörün ‖s‖₁ normuna bağlı bir eşikle ortaya çıktığı 7500 karşılaştırmada incelenmiştir. Ölçülen sonuçlar bu karşılaştırmaların tamamında teorik eşikle uyuşmuştur.

Ayrıca paketlemenin sağladığı hız kazancı hem tek polinom çarpımında hem de uçtan uca ML-KEM işlemlerinde ölçülmüş ve yöntem PQC-Drop dosya aktarım prototipinde kullanılmıştır.

## 3. Yöntem

### 3.1. Kullanılan Sayılar ve Nereden Geldikleri

Yöntemin temel sayıları proje ekibi tarafından keyfî olarak seçilmemiştir; hepsi ya standarttan alınmış ya da standarttaki değerlerden hesaplanmıştır (Tablo 1).

**Tablo 1.** Temel sayılar, kaynakları ve anlamları

| Sembol | Değer | Kaynağı | Ne anlama gelir? |
|---|---|---|---|
| n | 256 | FIPS 203 | Her polinomdaki katsayı sayısı (kutunun boyu) |
| q | 3329 | FIPS 203 | Hesapların yapıldığı modül. Asal bir sayıdır ve 3329 − 1 = 13 · 256 olduğu için standardın NTT dönüşümüne uygundur |
| A | 1664 | Hesaplanır: (q − 1)/2 | Büyük katsayının merkezlenmiş gösterimde alabileceği en büyük mutlak değer |
| η | 3 veya 2 | FIPS 203 | Gizli katsayıların sınırı: ML-KEM-512'de −3…+3, ML-KEM-768/1024'te −2…+2 |
| k | 2, 3, 4 | FIPS 203 | Polinom tablosunun boyu (ML-KEM-512, -768, -1024). Büyüdükçe güvenlik artar |
| ℓ | 21–32 | Bu çalışmada hesaplanır | Kronecker ikamesinde her katsayıya ayrılan bit sayısı (kutunun genişliği) |
| 1.277.952 | 256 · 1664 · 3 | Hesaplanır (Teorem 1) | Bir çarpım katsayısının ML-KEM-512'de ulaşabileceği en büyük mutlak değer |

Bir çarpım katsayısının en fazla ne kadar büyüyebileceği sade bir akıl yürütmeyle bulunur. Her sonuç katsayısı en fazla 256 küçük çarpımın toplamıdır. Bu çarpımların her biri en fazla 1664 · 3 = 4992 olabilir. Öyleyse toplam en fazla 256 · 4992 = 1.277.952 olur. Bu en kötü durum ancak bütün büyük katsayılar 1664, bütün gizli katsayılar 3 olduğunda (ya da işaretleri birbirine uyduğunda) ortaya çıkar.

### 3.2. Matematiksel Çerçeve

Bu bölüm, Giriş’teki taban seçimi örneğini işaretli katsayılara uygular ve 3.1’deki üst sınırı ispatlar. Sonuçlar 3.3’te karşılaştırılmıştır.

n = 256, q = 3329 alınmıştır. Katsayılar merkezlenmiş biçimde, yani {−1664, …, 1664} aralığında tutulur; A = (q − 1)/2 = 1664'tür. Küçük polinomun katsayıları s_j ∈ [−η, η] aralığındadır (ML-KEM-512'de η = 3, ML-KEM-768 ve ML-KEM-1024'te η = 2). İki polinomun indirgenmemiş çarpımının katsayıları c_k = Σ_{i+j=k} a_i·s_j, X²⁵⁶ = −1 kuralıyla indirgenmiş katsayılar ise d_k = c_k − c_{k+n} biçimindedir.

Kronecker ikamesinde B = 2^ℓ seçilir ve P_a = Σ a_i·B^i, P_s = Σ s_j·B^j tamsayıları oluşturulur. Polinomda x yerine sayı koymak çarpma ve toplamayı koruduğundan P_a·P_s = Σ c_k·B^k olur. Geriye tek soru kalır: c_k'ler bu tamsayıdan tek türlü geri okunabilir mi?

**Lemma 1 (dengeli gösterimin tekliği).** Her rakamı D_ℓ = {−2^(ℓ−1), …, 2^(ℓ−1) − 1} kümesinden olan C = Σ d_k·B^k gösterimi tektir ve rakamlar şu adımla sırayla bulunur: C'nin alt ℓ biti alınır; değer 2^(ℓ−1) veya daha büyükse 2^ℓ çıkarılır; bulunan rakam C'den çıkarılıp sonuç 2^ℓ'ye bölünür. İspat, iki farklı gösterimin ilk ayrıldığı basamakta farkın B'ye bölünmesi gerektiği, oysa farkın mutlak değerinin B'den küçük olduğu çelişkisine dayanır. Örneğin B = 16 ve C = 31 ise alt basamak 15’tir. Dengeli gösterimde 15 − 16 = −1 okunur ve kalan bölüm (31 − (−1))/16 = 2 olur. Böylece 31 = 2·16 − 1 yazılır.

**Teorem 1 (gereken genişlik).** |a_i| ≤ A ve |s_j| ≤ η ise her katsayı için |c_k| ≤ n·A·η olur; çünkü bir katsayıya en çok n terim katkı verir. n·A·η < 2^(ℓ−1) ise bütün katsayılar D_ℓ içindedir ve Lemma 1 ile tam olarak geri okunur. Bu koşulu sağlayan en küçük genişlik

**ℓ_min = bitlen(n·A·η) + 1**

olur. η = 3 için n·A·η = 256·1664·3 = 1.277.952 ve ℓ_min = 22; η = 2 için 851.968 ve ℓ_min = 21'dir.

**Önerme 1 (sınır en küçüktür).** Bütün a_i = 1664 ve bütün s_j = η seçilirse c_{n−1} = n·A·η olur. Genişlik bir bit azaltıldığında bu değer D_ℓ'nin dışında kalır ve açma kesinlikle yanlış sonuç verir. Daha genel olarak a_i'lerin işareti s'nin işaretlerine uydurulursa c_{n−1} = 1664·‖s‖₁ elde edilir; yani dar genişlikte hatanın oluşması gizli vektöre bağlıdır (H4'ün dayanağı).

**Önerme 2 (indirgemenin tamsayıda yapılması).** x = 2^ℓ için X^n + 1 ifadesi M = 2^(nℓ) + 1 sayısına karşılık gelir. Çarpımın M'ye göre kalanı alınırsa doğrudan indirgenmiş d_k katsayıları elde edilir; her d_k tam n terim içerdiğinden gereken genişlik değişmez, açılacak dilim sayısı ise 511'den 256'ya iner.

**Sonuç 1 (toplamın açılmadan yapılması).** ML-KEM'de çarpımlar k terimli toplamlar hâlinde gelir (k = 2, 3, 4). Terimler tamsayı olarak toplanıp bir kez açılırsa sınır k·n·A·η olur ve üç parametre setinde de ℓ_min = 23 çıkar; bayt sınırına denk gelen 24 bit üçüne de yeter.

**Tablo 2.** Gereken en küçük genişlikler

| Durum | En büyük katsayı | ℓ_min | 256 katsayının toplam boyutu |
|---|---:|:---:|---:|
| Yalın paketleme (iki çarpan da 0…3328) | 256·3328² = 2.835.349.504 | 32 | 8192 bit |
| Merkezlenmiş, η = 3 (ML-KEM-512) | 1.277.952 | 22 | 5632 bit |
| Merkezlenmiş, η = 2 (ML-KEM-768/1024) | 851.968 | 21 | 5376 bit |
| Merkezlenmiş, toplam açılmadan (üç set) | 2.555.904 – 3.407.872 | 23 | 5888 bit |

### 3.3. Yalın, Kaydırılmış ve Merkezlenmiş Paketleme

ML-KEM-512’de tek polinom çarpımında 32 bitten 23 bite iniş, küçük çarpanın gerçek katsayı aralığına göre paketlenmesinden gelir. 23 bitten 22 bite inen son bir bit ise merkezlenmiş gösterimle elde edilir.

1. **Yalın işaretsiz gösterim (32 bit).** İki çarpanın katsayıları da 0…3328 aralığında tutulursa en büyük çarpım katsayısı 256 · 3328² = 2.835.349.504 olur. İşaretsiz gösterimde bu katsayı için 32 bit gerekir.
2. **Kaydırılmış işaretsiz gösterim (23 bit).** Büyük çarpanın katsayıları 0…3328 aralığında kalır. Küçük çarpanın −3…+3 aralığındaki katsayılarına 3 eklenirse katsayılar 0…6 aralığına girer. Bu durumda üst sınır 256 · 3328 · 6 = 5.111.808 olur ve paketleme için 23 bit yeter. Özgün çarpımı elde etmek için kaydırmanın eklediği terim ayrıca çıkarılır.
3. **Merkezlenmiş gösterim (22 bit).** Büyük katsayılar −1664…+1664 aralığında, küçük katsayılar −3…+3 aralığında gösterilir. Saatte 11’den iki saat sonra kadranda 1’in görülmesi gibi, modüler hesapta bir tam tur sonucu değiştirmez. Örneğin 3328 ile −1, modül 3329’a göre aynı kalanı verir. Bu gösterimde en büyük mutlak katsayı 1.277.952’dir. Büyüklük 21 bite sığar. Dengeli gösterim için işaret de hesaba katıldığında 22 bit gerekir.

256 katsayı için yalın 32 bitlik paket 8192 bit, merkezlenmiş 22 bitlik paket 5632 bit yer tutar. Tablo 8 bunlara karşılık gelen boyutlarda saf tamsayı çarpımını karşılaştırır. Kaydırılmış işaretsiz 23 bitlik varyantın süresi mevcut deneylerde ölçülmemiştir.

**Neden daha az bit yeterli değildir?** ML-KEM-512’de tek polinom çarpımında 21 bit seçilirse bazı girdilerde katsayılar doğru açılamaz (Önerme 1). Rastgele denemeler bu tür girdileri yakalamayabilir. PQC-Drop’ta 24 bit üç bayta karşılık gelir ve çarpım terimleri açılmadan toplandığında gereken 23 bitlik sınırı da karşılar.

### 3.4. Basit Bir Şifreleme Örneği

Bu örnek, depodaki `docs/ornekler/okul_metni_sifreleme.py` betiğiyle yeniden üretilebilir.

**Tek bir harfin elle izlenebilir şifrelenmesi.** ML-KEM'in fikri, gerçek değerler yerine küçük sayılarla gösterilmiştir: 256 yerine 8 katsayı, 3329 yerine 97 modülü. Şifrelenecek şey "O" harfidir. Bilgisayarda "O" harfi 79 sayısıyla, ikilik sistemde 01001111 olarak tutulur. Bu 8 bit, en sağdaki bitten başlayarak mesaj polinomunun katsayıları olur: m = [1, 1, 1, 1, 0, 0, 1, 0].

**Tablo 3.** "O" harfinin oyuncak ML-KEM ile şifrelenmesi (n = 8, q = 97)

| Adım | Kim yapar? | İşlem | Örnek değerler |
|---|---|---|---|
| 1. Anahtar üretimi | Alıcı | Rastgele bir **a** polinomu ve gizli küçük **s**, **e** seçer; **b = a·s + e** hesaplar. (a, b) herkese açıktır, s gizli kalır | a = [6, 8, −1, 34, 24, 42, 11, 16], s = [1, 0, 1, −1, 0, 0, 0, 0] → b = [36, 2, 21, 36, 15, −20, 1, 35] |
| 2. Şifreleme | Gönderici | Yeni küçük **r**, **e₁**, **e₂** seçer; **u = a·r + e₁** ve **v = b·r + e₂ + 49·m** hesaplar ve (u, v)'yi gönderir | m = [1, 1, 1, 1, 0, 0, 1, 0] → u = [23, 8, −31, −9, 17, 48, 33, −23], v = [−13, 17, 16, 27, −24, −27, 11, 8] |
| 3. Çözme | Alıcı | Gizli s ile **w = v − s·u** hesaplar; 0'a yakın değerler 0, ±49'a yakın değerler 1 bitidir | w = [46, −47, 47, −46, −2, 0, −48, 0] → bitler 01001111 → **"O"** |

Çözmenin neden çalıştığı şöyle açıklanabilir. v − s·u hesaplanınca a·s·r terimleri birbirini götürür ve geriye yalnızca 49·m ile küçük gürültü terimleri (e·r + e₂ − s·e₁) kalır. Bu örnekte gürültü en fazla 3'tür. 0 ile 49 arasındaki farka göre çok küçük olduğu için her bit doğru okunur. Gerçek boyutlarda (256 katsayı, 3329 modülü, k adet polinom), gizli s'yi bilmeyen biri u ve v'deki sayıların rastgele görünen karışımından mesajı ayıramaz. Bu oyuncak örnek ise yalnızca fikri göstermek içindir; sayılar o kadar küçüktür ki tüm olasılıklar denenerek kolayca kırılabilir.

Tablodaki bütün polinom çarpımları (a·s, a·r, b·r, s·u) Kronecker ikamesiyle yapılmış ve okul yöntemiyle karşılaştırılmıştır. Kolay okunsun diye x yerine 2^ℓ değil 1000 konmuştur. Örneğin a polinomu tek bir sayıya dönüştürülünce

  P_a = 16.011.042.024.033.999.008.006

olur. Bu sayı sağdan üçer basamaklı gruplara ayrılınca 006, 008, 999 (yani −1), 033 (yani 34; bir önceki −1 için bir ödünç alındığı için) … biçiminde a'nın katsayıları geri okunur. 1000 tabanının yetip yetmediği de Teorem 1 ile aynı akıl yürütmeyle denetlenmiştir: 8 terim × en fazla 48 × en fazla 1 = 384, ve 384 < 500 olduğundan katsayılar karışmaz.

### 3.5. Rastgele Girdiler İçin Olasılık Modeli

Teorem 1, bütün katsayıların aynı anda en büyük değerde ve aynı işaretli olduğu en kötü durumu ele alır. ML-KEM'de ise büyük polinomun katsayıları düzgün dağılır (varyansı (q² − 1)/12 = 923.520), küçük polinomunkiler merkezli binom dağılımından gelir (varyansı η/2). Bir çarpım katsayısı, T adet bağımsız terimin toplamı olduğundan Merkezi Limit Teoremi ile yaklaşık normal dağılır: σ² = T·923.520·η/2 (T: dilime katkı veren terim sayısı, tek çarpımda en çok n ve k terimli toplamda en çok k·n). Tek bir dilimin D_ℓ dışına çıkma olasılığı p_k ≈ 2Φ(−2^(ℓ−1)/σ_k), çarpımın bozulma olasılığı ise 1 − Π(1 − p_k) olarak modellenmiştir. Modelin iki yaklaşıklığı baştan bilinmektedir: dilimler aynı katsayıları paylaştığı için tam bağımsız değildir ve terimler sınırlı olduğu için gerçek dağılımın kuyruğu normalden incedir.

### 3.6. Yazılım

ML-KEM'in üç parametre seti, standarttaki algoritma numaraları izlenerek Python ile sıfırdan yazılmıştır; özet fonksiyonları için yalnızca Python'un standart kütüphanesi kullanılmıştır. Kronecker ikamesi beş seçimle tanımlanan bir yapı olarak kodlanmıştır: dilim genişliği, katsayıların işaretli olup olmadığı, paketleme ve açmanın döngüyle mi bayt dönüşümüyle mi yapıldığı, indirgemenin tamsayıda yapılıp yapılmadığı (Önerme 2) ve toplamın açılmadan yapılıp yapılmadığı (Sonuç 1). Bu seçimlerden sekiz varyant oluşturulmuştur (Tablo 5'te adlarıyla verilmiştir).

Standart, açık anahtarı ve A matrisini NTT biçiminde ürettiği için Kronecker yolu bunları önce ters dönüşümle katsayı biçimine çevirir, çarpar ve sonucu geri çevirir. Böylece çıktı standartla bayt bayt aynı kalır. Ek dönüşümler uçtan uca ölçümün içindedir. Deneyde bunların süresi ayrı bir kalem olarak kaydedilmemiştir.

Doğruluk üç bağımsız kaynağa karşı sınanmıştır: NIST'in resmî test vektörleri, katsayıları tek tek çarpıp toplayan okul yöntemi ve Teorem 1'in sayısal değerleri. Testlerin hata yakalama gücünü görmek için koda bilerek 12 ayrı hata yerleştiren bir araç yazılmıştır. Depoda toplam 1884 otomatik test bulunmaktadır.

### 3.7. Deneyler Nerede, Neyle ve Nasıl Yapıldı?

**Kullanılan cihazlar.** Deneyler üç gerçek cihazda yapılmıştır; hiçbiri sanal makine ya da bulut sunucusu değildir:

- **Raspberry Pi 5:** Kredi kartı boyutunda, 64 bit ARM işlemcili küçük bir bilgisayardır. Doğruluk deneyleri (E1) bunda, Python 3.13.5 ile yapılmıştır. 10.000 rastgele örneğin sekiz varyantla denetlenmesi 405 saniye sürmüştür.
- **Masaüstü bilgisayar (Intel Core i3-14100 işlemci, Linux):** Teori, performans ve güvenlik deneyleri (E2, E3, E4) bunda, Python 3.11.2 ile yapılmıştır. Ek performans ölçümü (E3-ek) ise ikinci bir x86-64 bilgisayarda Python 3.14.8 ile yapılmıştır. Deney kaydında bu bilgisayarın işlemci modeli belirtilmemiştir.
- **ESP32 geliştirme kartı (ESP32-D0WD-V3):** Akıllı ev cihazlarında kullanılan türden, 80 MHz'de çalışan küçük bir mikrodenetleyicidir. Çarpım kodu C++ ile yazılıp karta yüklenmiştir (E6).

ESP32 kodu dışındaki bütün yazılım Python ile yazılmıştır. Kod, ölçüm betikleri ve ham sonuç dosyaları (CSV) proje deposunda bulunmaktadır.

**"Bir deneme" ne demektir?** Raporda "200.000 deneme" gibi ifadeler geçtiğinde, tek bir deneme şu adımlardan oluşur:

1. Bilgisayar 256 katsayılı rastgele bir büyük polinom üretir (her katsayı 0…3328 arasında, eşit olasılıkla).
2. 256 katsayılı rastgele bir gizli polinom üretir (her katsayı, η çift bağımsız yazı-tura atışında çiftlerin ilk ve ikinci atışlarındaki yazı sayılarının farkı olarak üretilir ve [−η, η] aralığında kalır).
3. Önce "doğru cevap" hesaplanır. Doğruluk deneyinde (E1) bu, en güvenilir yöntem olan okul yöntemiyle (65.536 çarpma) yapılır. Teori deneyinde (E2) ise Kronecker ikamesi hiçbir zaman taşmayacak kadar geniş, 40 bitlik kutularla çalıştırılır.
4. Aynı çarpım incelenen genişlikteki Kronecker ikamesiyle yapılır ve 256 sonuç katsayısının hepsi doğru cevapla tek tek karşılaştırılır. Tek bir katsayı bile farklıysa deneme "hatalı" sayılır. E2'de aynı deneme 14 bitten ℓ_min'e kadar her genişlik için tekrarlanır.

Örneğin `docs/ornekler/okul_metni_sifreleme.py` betiğinde sabit tohumla yapılan bir denemede gizli polinomdaki 256 katsayının 78'i 0, 121'i ±1, 52'si ±2, 5'i ±3 çıkmıştır. Çarpım sonucundaki en büyük katsayı 48.221 olmuş, yani bu deneme için 17 bit yetmiştir. En kötü durum sınırı ise 1.277.952'dir ve 22 bit gerektirir. Rastgele denemelerin sınıra neden hiç yaklaşmadığı (4.2) bu örnekte de görülmektedir.

**Rastgelelik ve tekrarlanabilirlik.** Rastgele sayılar bilgisayarın sözde rastgele sayı üretecinden sabit bir başlangıç değeriyle (tohum: 20261027 ve 20261030) üretilmiştir. Aynı tohumla betik yeniden çalıştırıldığında aynı rastgele girdiler ve aynı hata sayıları elde edilir; isteyen herkes deneyleri tekrarlayabilir. Süre ölçümleri ise bilgisayarın o anki durumuna bağlı olduğu için küçük farklarla değişir. ML-KEM'in kendi anahtar üretimi ise standarttaki SHAKE fonksiyonlarını kullanır ve NIST'in resmî test vektörleriyle ayrıca denetlenmiştir.

**Süre ölçümü.** Süreler, Python'un nanosaniye çözünürlüklü saati (`perf_counter_ns`) ile ölçülmüştür. Ölçümden önce birkaç ısınma turu atılmış, ölçüm sırasında Python'un bellek temizleyicisi kapatılmıştır. Tek bir ölçüm yerine yüzlerce ya da binlerce tekrarın **ortanca (medyan)** değeri raporlanmıştır. Böylece bilgisayarın arka planda başka bir iş yaptığı anlardaki sapmalar sonucu bozmaz.

**Tablo 4.** Deneyler ve ölçüm ortamları

| Deney | İçerik | Ortam |
|---|---|---|
| E1 | Resmî test vektörleri (NTT + 8 varyant); 10.000 rastgele çarpım × 8 varyant; en kötü durum girdileri | Raspberry Pi 5, Python 3.13 |
| E2 | En kötü durum girdileri (60 çalıştırma); 10 seri × 20.000 rastgele deneme, ℓ = 14 … ℓ_min | Intel Core i3-14100, Python 3.11 |
| E3 | Büyük tamsayı çarpımı (15.000 tekrar), tek polinom çarpımı (1000), adım adım süre dağılımı, ML-KEM'in tamamı (100) | Intel Core i3-14100, Python 3.11 |
| E3-ek | Tek polinom çarpımı ve ML-KEM'in tamamı (500 tekrar), Python bellek tahsisi | x86-64 bilgisayar, Python 3.14.8 |
| E4 | ℓ = 18 … 22 için 1500 gizli vektör; 150 ML-KEM-512 anahtarı | Intel Core i3-14100, Python 3.11 |
| E5 | 16.384 baytlık içeriğin şifresiz ve PQC-Drop akışıyla aktarımı | Tek bilgisayar, yerel döngü arayüzü |
| E6 | Çarpımın iki biçiminin çevrim sayısı (100 çalıştırma) | ESP32-D0WD-V3, 80 MHz, C++ |

**E2.** Seriler ML-KEM'de gerçekten oluşan durumlardır: tek çarpım (η = 3 ve η = 2) ve k = 2, 3, 4 terimli toplamlar; her biri hem tam açma (511 dilim) hem tamsayıda indirgeme (256 dilim) ile. Her denemede dilimlerin kesin değerleri 40 bitlik genişlikle hesaplanmış ve o deneme için gereken en küçük taban kaydedilmiştir; böylece hata oranı yalnızca tam sayı ℓ değerlerinde değil, sürekli bir eksende de ölçülmüştür. Oranlar için %95 Wilson güven aralığı kullanılmıştır (Wilson, 1927). Rastgele sayı tohumu sabittir.

**E3.** Süreler `perf_counter_ns` ile, ısınma turundan sonra ve çöp toplayıcı kapatılarak ölçülmüş; medyan ve çeyrekler arası aralık (ÇAA) raporlanmıştır.

**E4.** Önerme 1'deki girdi (her katsayısı ±1664 olan ve işaretleri gizli vektöre uydurulmuş polinom) kullanılarak çarpımın bozulup bozulmadığı ‖s‖₁ ile karşılaştırılmıştır. 1500 vektörün 700'ü ML-KEM'in gerçek dağılımından alınmış, 800'ünün normu eşik çevresini taramak için yapay olarak 156–673 aralığına ayarlanmıştır. 150 anahtarın 75'i gerçek anahtar üretiminden gelmiş, 75'inin gizli vektörü deney amacıyla büyütülmüştür. Girdi, standardın 10 bitlik şifreli metin sıkıştırmasından geçebilen uç değerlerle kurulmuştur. Bu deneyde kapsül açma işleminin tamamı değil, içindeki çarpım ölçülmüştür.

**E6.** ESP32 üzerinde büyük tamsayı paketlemesi uygulanmamıştır. Ölçülen, aynı çarpımın iki C++ biçimidir: sonuçları 511 elemanlı bir ara dizide biriktiren okul yöntemi ve her sonuç katsayısını tek bir 32 bitlik toplayıcıda hesaplayan, ara dizi kullanmayan biçim. Teorem 1'e göre toplayıcının değeri 1.277.952'yi aşamayacağından 32 bit taşmaz. Bir rastgele girdi çifti üretilmiş, iki biçimin çıktıları karşılaştırılmış ve her biri 100 kez çalıştırılarak işlemcinin çevrim sayacı okunmuştur.

### 3.8. PQC-Drop Prototipi

PQC-Drop, aynı ağdaki iki cihaz arasında dosya aktaran bir araçtır. Alıcı ML-KEM-768 anahtar çifti üretip açık anahtarı (1184 bayt) gönderir; gönderici kapsülü (1088 bayt) yollar; iki taraf 32 baytlık ortak sırdan HKDF-SHA256 ile bir AES anahtarı türetir. Dosya 64 KB'lık parçalar hâlinde AES-256-GCM ile şifrelenir; her parça kendi doğrulama etiketiyle, aktarımın sonunda bütün dosya SHA-256 özetiyle denetlenir. Polinom çarpımları 24 bitlik, bayt hizalı ve tamsayıda indirgeme yapan Kronecker varyantıyla yapılır. ML-KEM ve Kronecker katmanı projenin kendi kodudur; AES-GCM ve HKDF için hazır `cryptography` kütüphanesi kullanılmıştır. Aracın komut satırı, masaüstü ve terminal arayüzleri ile aynı ağdaki cihazları bulan bir keşif servisi vardır.

### 3.9. Proje İş-Zaman Çizelgesi

| İşin tanımı | Ekim | Kasım | Aralık | Ocak |
|---|:---:|:---:|:---:|:---:|
| Literatür taraması | X | X | | |
| Teori: ispatlar ve olasılık modeli | X | X | | |
| ML-KEM uygulaması ve resmî testler | X | | | |
| Kronecker varyantları ve deneyler (E1–E4) | X | X | | |
| PQC-Drop prototipi, ağ ve ESP32 ölçümleri | X | X | X | |
| Proje raporunun yazımı | | X | X | X |

## 4. Bulgular

### 4.1. Doğruluk (H1)

Standardın yolu (NTT) ve sekiz Kronecker varyantının her biri, üç parametre setindeki 180 anahtar üretimi, kapsülleme ve kapsül açma vakasının tamamında resmî beklenen çıktıyı bayt bayt üretmiştir; 60 anahtar denetimi vakası da geçmiştir. 10.000 rastgele çarpımda sekiz varyantın hiçbiri okul yönteminden sapmamıştır (Tablo 5). Bütün katsayıların uç değerde olduğu en kötü durum girdileri de sekiz varyantta doğru sonuç vermiştir. Koda bilerek yerleştirilen 12 hatanın 12'si testlerce yakalanmıştır.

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

Sıfır hata, %95 güvenle hata oranının 10.000'de 3'ün altında olduğunu söyler; daha fazlasını söylemez. Rastgele girdilerde katsayılar 17–18 bit civarında kaldığından bu deney sınırın yakınına hiç gelmemektedir. Sınırın yeterli olduğunu gösteren şey ispat ve en kötü durum girdileridir; bu deney yöntemin gerçek dağılımlarda da sorunsuz çalıştığını gösterir. **H1 desteklenmiştir.**

### 4.2. Teori ile Deneyin Karşılaştırılması (H2)

**Sınırın en küçük olması.** On serinin her birinde en kötü durum girdileri ℓ_min genişliğinde doğru, bir bit dar genişlikte bozuk sonuç vermiştir (60 çalıştırmanın 60'ı beklendiği gibi). 200.000 rastgele denemenin hiçbirinde, gerçek açma sonucu ile Lemma 1'in ölçütü birbirinden ayrılmamıştır.

**Model ile ölçüm.** Tablo 6, hata oranının 0 ile 1 arasında ölçülebildiği noktaları göstermektedir. Sonuç iki bölgede farklıdır. Hatanın seyrek olduğu bölgede (oran 0,15'in altında) model sekiz noktanın sekizinde güven aralığının içindedir. Hatanın sık olduğu bölgede (oran 0,7'nin üstünde) ise model altı noktanın altısında aralığın dışında kalmış ve oranı 0,3 ile 1,6 puan arasında **fazla** tahmin etmiştir.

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
| Tek çarpım, η = 2, tam açma | 16 | 19.360 | 0,9680 | [0,9655; 0,9704] | 0,9822 | hayır (+1,4 puan) |
| Toplam, k = 2, tam açma | 17 | 14.770 | 0,7385 | [0,7324; 0,7445] | 0,7546 | hayır (+1,6 puan) |
| Toplam, k = 2, indirgemeli | 17 | 19.232 | 0,9616 | [0,9589; 0,9642] | 0,9719 | hayır (+1,0 puan) |
| Toplam, k = 3, tam açma | 17 | 14.921 | 0,7461 | [0,7400; 0,7520] | 0,7546 | hayır (+0,9 puan) |
| Toplam, k = 3, indirgemeli | 17 | 19.366 | 0,9683 | [0,9658; 0,9706] | 0,9719 | hayır (+0,4 puan) |
| Toplam, k = 4, tam açma | 17 | 19.578 | 0,9789 | [0,9768; 0,9808] | 0,9822 | hayır (+0,3 puan) |

Model, güven aralığının dışında kaldığı altı noktanın tamamında hata oranını olduğundan yüksek tahmin etmiştir. Dilimler aynı katsayıları paylaştığı için bağımsızlık varsayımı bu sapmaya katkıda bulunabilir. Ölçülen noktalardaki fazla tahmin, modelin tüm genişlikler için bir üst sınır verdiğini göstermez.

Genişlik 19 bit ve üzerindeyken hiçbir seride 20.000 denemede hata görülmemiştir. Bu sonuç, modelin bu bölgedeki çok küçük tahminlerini (10⁻¹⁵'in altı) **doğrulamaz**; yalnızca hata oranının 1,9·10⁻⁴'ün altında olduğunu gösterir.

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

Rastgele girdiler 17–18 bitte kalırken ispatın istediği genişlik 21–23 bittir (Şekil 3). Bu 4–5 bitlik aralık, 4.4'teki deneyin konusudur. **H2'nin ispatla ilgili bölümü tümüyle, modelle ilgili bölümü kısmen desteklenmiştir:** model geçiş bölgesinin yerini 0,01 bit doğrulukla ve seyrek hata oranlarını güven aralığı içinde vermekte, sık hata oranlarını ise en çok 1,6 puan fazla tahmin etmektedir.

### 4.3. Performans (H3)

**Büyük tamsayı çarpımı.** 8192 ve 5632 bitlik boyutlarda üretilen rastgele tamsayı çiftlerinde çarpım medyanı sırasıyla 20,35 µs ve 9,94 µs’dir (Tablo 8). Beklenen hızlanma yaklaşık 1,8 kat, ölçülen hızlanma 2,05 kattır. Deneyde kullanılan CPython 3.11.2’de farklı iki tamsayının çarpımında Karatsuba eşiği 70 iç basamaktır (Karatsuba ve Ofman, 1962; Python Software Foundation, 2023). Bu iki boyutta da ilk adım aynı eşiğin üzerindedir. Özyinelemede oluşan alt çarpımların boyutları ölçülen farka katkıda bulunabilir. Mevcut ölçümler bu açıklamayı tek başına doğrulamaz.

**Tablo 8.** Yalnızca büyük tamsayı çarpımı (15.000 tekrar)

| Paketleme | Sayının boyutu (bit) | Medyan (µs) | ÇAA (µs) | Hızlanma |
|---|:---:|:---:|:---:|:---:|
| 32 bit | 8192 | 20,35 | 0,86 | 1,00× |
| 24 bit | 6144 | 11,68 | 0,05 | 1,74× |
| 22 bit | 5632 | 9,94 | 0,18 | 2,05× |
| 21 bit | 5376 | 9,20 | 0,04 | 2,21× |

**Tek polinom çarpımı.** Paketleme ve açma da hesaba katıldığında tablo değişmektedir (Tablo 9). Bayt dönüşümü kullanan Kronecker varyantları (106–145 µs) Python ile yazılmış NTT'den (284 µs) hızlıdır; döngüyle açan varyantlar değildir. Bu deneyin beklenmedik bulgusu, **en hızlı varyantın 32 bitlik işaretsiz varyant olmasıdır** (106 µs; 24 bitlik işaretli varyant 130 µs). Adım adım ölçüm bunun nedenini göstermektedir (Tablo 10): dar paketlemenin çarpımda kazandırdığı yaklaşık 10 µs, toplam 80–90 µs tutan paketleme ve açma içinde kaybolmaktadır. Döngüyle işaretli açma sürenin %75'ini alırken bayt dönüşümüyle açma bu adımı 212 µs'den 55 µs'ye indirmiştir. Farklı bir bilgisayarda 500 tekrarla yapılan ek ölçüm aynı sıralamayı vermiştir (32 bit işaretsiz 2,46 kat, 24 bit işaretli 2,22 kat NTT'den hızlı).

Bu karşılaştırma dikkatle okunmalıdır: NTT burada satır satır Python ile çalışırken büyük tamsayı çarpımı Python'un C ile yazılmış çekirdeğinde yapılmaktadır. "Kronecker NTT'den 2,2 kat hızlıdır" cümlesi yalnızca bu ortam için geçerlidir; iki yöntemin C ile yazıldığı bir karşılaştırma yapılmamıştır.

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

Tablo 10'un son iki satırı ikinci bir darboğazı göstermektedir: tamsayıda indirgeme açılacak dilim sayısını yarıya indirmekte, fakat kalan alma işlemi çarpım adımını 12 µs'den 55 µs'ye çıkarmaktadır.

**ML-KEM'in tamamı.** Kronecker yolunda standartla aynı çıktıyı üretmek için ML-KEM-768 kapsüllemesinde 12 ters NTT uygulanır. Kapsülleme medyanı NTT yolunda 6227 µs, Kronecker yolunda 8242 µs’dir (Tablo 11). Aradaki 2015 µs uçtan uca farktır. Ters dönüşümlerin bu farka katkısı ayrı ölçülmemiştir. Kronecker yolunun medyan süresi standart yola göre anahtar üretiminde %39–63, kapsüllemede %20–43 ve kapsül açmada %22–45 daha uzundur. Bu süre farkları parametre seti büyüdükçe artmaktadır. A matrisinin katsayı biçimi bellekte hazır tutulduğunda fark küçülmekte ama kapanmamaktadır: üç işlemin toplamında Kronecker yolu standardın 0,90 / 0,85 / 0,82 katı hızdadır (Tablo 12). Aynı ek ölçümde 24 bitlik Kronecker çarpımı, Python'un izlediği en yüksek bellek tahsisini NTT'ye göre %56,9 artırmıştır; yani paketlenen sayının %31 küçülmesi programın bellek kullanımının azalması anlamına gelmemektedir.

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

**H3 desteklenmiştir:** çarpım adımı beklenenden biraz fazla hızlanmış, kazanç bütüne yansımamıştır. "Kronecker ikamesi ML-KEM'i hızlandırır" iddiası bu verilerle desteklenmemektedir.

### 4.4. Sınırın Altında Anahtara Bağlı Davranış (H4)

4.2’de rastgele girdilerde 18 bitte bazı serilerde seyrek hata görüldü. 19 bit ve üzerindeki genişliklerde ise bu örneklemde hata görülmedi. Bu bölüm "öyleyse 22 yerine 18–20 bit kullanılsın" seçiminin sonucunu inceler. Önerme 1'e göre özel seçilmiş girdide hata koşulu 1664·‖s‖₁ ≥ 2^(ℓ−1) olur (Tablo 13).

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
*Şekil 6. Beş genişlik için ‖s‖₁'e karşı çarpımın bozulması ve teorik eşikler.*

Bu sonucun ölçüsü dikkatle verilmelidir. Deneyde, gerçek dağılımdan örneklenen 700 vektörün tümünde 18 ve 19 bitte yanlış çarpım sonucu görülmüştür. 20 bitte sonuç ancak vektör normu Tablo 13’teki eşiğe ulaştığında bozulmuştur. 22 bit, Teorem 1 kapsamındaki tek çarpım için yeterlidir. Gösterilmeyen ise şudur: bu davranışın gerçek bir saldırıya dönüştüğü. Deneydeki girdi gizli vektörün işaretleri bilinerek kurulmuştur. Ayrıca standart, kapsül açma sırasında mesajı yeniden şifreleyip gelen şifreli metinle karşılaştırır; elle kurulmuş bir şifreli metin bu denetimi taşma olsa da olmasa da geçemez ve sonuç her iki durumda da sahte bir anahtardır. Bilginin dışarı sızması için zamanlama gibi ek bir yan kanal gerekir ve bu ölçülmemiştir. **H4, çarpım düzeyinde desteklenmiştir;** anahtarın ele geçirilebildiği yönünde bir bulgu yoktur.

### 4.5. PQC-Drop ve Ağ Üzerindeki Görünüm (E5)

PQC-Drop ile dosya aktarımı, otomatik testlerde aynı bilgisayardaki iki uç arasında gönderilen ve alınan dosyanın bayt bayt eşleşmesiyle doğrulanmış; masaüstü ve terminal arayüzleri bir dizüstü bilgisayar ile Raspberry Pi 5 arasında kablolu ve kablosuz ağda denenmiştir.

E5’te aynı 16.384 baytlık içerik, tek bilgisayarın yerel döngü arayüzünde HTTP ve PQC-Drop deney akışıyla gönderilmiştir (Tablo 14). Sayım uygulama verisini kapsar. PQC-Drop akışındaki 2300 ek baytın 2272’si açık anahtar ve kapsüldür.

**Tablo 14.** Aynı 16.384 baytlık içerik için yerel soketteki uygulama verisi

| Ölçüt | Şifresiz HTTP | PQC-Drop akışı |
|---|:---:|:---:|
| Toplam bayt | 16.493 | 18.684 |
| İçerik dışındaki bayt | 109 | 2300 |
| Açık metin araması | bulundu | bulunamadı |
| Bayt entropisi (en çok 8) | 4,130 | 7,992 |

Entropi kaydedilen baytların dağılımını özetler. Raspberry Pi ile dizüstü arasında bağımsız paket yakalama yapılmamıştır.

### 4.6. ESP32’de 32 Bitlik Toplayıcıyla Polinom Çarpımı (E6)

**Tablo 15.** ESP32-D0WD-V3, 80 MHz, n = 256, aynı girdiyle 100 çalıştırmanın ortalaması

| Biçim | Ortalama çevrim | Süre (ms) | Ara dizi |
|---|---:|---:|---|
| Okul yöntemi (511 elemanlı ara dizi) | 677.956 | 8,47 | 2044 bayt |
| Tek toplayıcıda biriktirme (ara dizisiz) | 841.234 | 10,51 | yok |

ESP32’de katsayı çarpımlarını biriktiren iki yöntem karşılaştırılmıştır. Büyük tamsayı paketlemesi bu deneyde uygulanmamıştır. Aynı girdi çiftiyle yapılan 100 çalıştırmada iki yöntem 256 katsayının tamamında aynı sonucu vermiştir. Ara dizi kullanmayan biçim yaklaşık %24 daha fazla çevrim harcamış (0,81 kat hız) ve kodda 2044 baytlık ara diziye ihtiyaç duymamıştır. 32 bitlik toplayıcının test edilen katsayı aralığında yeterli oluşu Teorem 1’deki üst sınıra dayanır. Kart üzerindeki doğruluk kontrolünün kapsamı tek girdi çiftidir. Enerji tüketimi ve gerçek bellek kullanımı ölçülmemiştir.

## 5. Sonuç ve Tartışma

**Gereken genişlik ispatlandı ve en küçüktür.** Merkezlenmiş Kronecker ikamesinde katsayıların karışmadan geri okunması için gereken genişlik ℓ_min = bitlen(n·A·η) + 1'dir: ML-KEM-512 için 22, diğer setler için 21, toplam açılmadan yapıldığında üç set için 23 bit. Bir bit eksiğinde yanlış sonuç veren girdi açıkça verilmiş, 60 en kötü durum çalıştırması ve 200.000 rastgele deneme ispatla uyumlu çıkmıştır. Albrecht ve ark. (2019) tabanın sağlaması gereken bir yeterlilik koşulu vermiştir. Bu çalışma FIPS 203 parametrelerinde merkezlenmiş sınırın tek polinom çarpımı için gerekli olduğunu bir karşı örnekle göstermiş, tipik durum ile en kötü durum arasındaki farkı bir olasılık modeliyle incelemiş ve dar genişliklerdeki hatanın gizli vektörün normuna bağlı eşiğini 7500 karşılaştırmayla doğrulamıştır.

**Tipik durum ile en kötü durum arasında 4–5 bit vardır ve bu fark hesaplanabilir.** Olasılık modeli geçiş bölgesinin yerini doğru vermiş ve hatanın seyrek olduğu sekiz noktanın sekizinde güven aralığının içinde kalmıştır. Hatanın sık olduğu altı noktada ise oranı 0,3–1,6 puan fazla tahmin etmiştir; dilimlerin bağımsız sayılması bu sapmaya katkıda bulunabilir. Modelin çok küçük olasılıklardaki tahminleri bu örneklemle sınanamamıştır; 20.000 denemede sıfır hata yalnızca bir üst sınır verir.

**Hız kazancı çarpım adımındadır, bütünde değildir.** Saf tamsayı çarpımı deneyinde 8192 yerine 5632 bitlik sayılar kullanıldığında hızlanma 2,05 kattır. Ancak Python ortamında tek polinom çarpımının süresini paketleme ve açma belirlemekte, bu yüzden 32 bitlik yalın varyant 24 bitlik merkezlenmiş varyanttan hızlı çıkmaktadır. Uçtan uca ML-KEM ölçümlerinde standart NTT yolu daha kısa sürmüştür. Kronecker yolu, NTT biçiminde saklanan veriler için ek dönüşümler içerir. Bu dönüşümlerin süre farkı içindeki payı ayrı ölçülmemiştir. Yöntemin performans açısından ayrıca sınanabileceği donanım, NTT hızlandırıcısı bulunmayan ve RSA tipi büyük tamsayı çarpıcısı olan cihazlardır (Albrecht ve ark., 2019; Bos ve ark., 2022). Bu çalışmada böyle bir cihazda ölçüm yapılmamıştır.

**En kötü durum girdisi bir doğruluk testi olarak kullanılabilir.** Önerme 1’deki girdi, Kronecker tabanlı ML-KEM uygulamalarının test paketine eklenebilir. Bu girdi, sınırın bir bit altındaki genişlikte yanlış sonucu tek bir çarpımda ortaya çıkarır. Rastgele denemeler ise ispatlanan genişliğin gerekliliğini tek başına göstermez. Testin kapsamı polinom çarpımının doğruluğudur.

**Sınırlılıklar.**
1. E3 ve E3-ek süreleri Python uygulamalarına aittir ve C uygulamalarına doğrudan genellenemez. İki bilgisayarda farklı ölçüm protokolleri kullanılmıştır. ESP32’deki C++ deneyi ise iki katsayı biriktirme biçimiyle sınırlıdır.
2. 32 bitlik karşılaştırma tabanı en yalın uygulamadır; küçük çarpanı kaydıran işaretsiz bir uygulama 23 bitle çalışır (3.3). Merkezlemenin buna göre kazancı bir bittir.
3. Uygulama sabit zamanlı değildir; işlem süresi verilere bağlı olabilir (bkz. Bernstein ve ark., 2024). Bunun bilgi sızdırıp sızdırmadığı incelenmemiştir.
4. H4 deneyinde eşik çevresi yapay vektörlerle taranmış, girdi gizli vektör bilinerek kurulmuş ve kapsül açmanın tamamı çalıştırılmamıştır.
5. E5 tek bilgisayarın yerel döngü arayüzünde yapılmıştır. Eski TLS satırı yapay olarak üretilmiş baytlara dayanıyordu. Tablo 14 uygulama düzeyinde kaydedilen iki akışla sınırlıdır. Bağımsız paket yakalama yapılmamıştır.
6. ESP32 ölçümü tek girdiyle ve yalnızca çarpım düzeyindedir; büyük tamsayı paketlemesini içermez.
7. PQC-Drop bir araştırma prototipidir. Açık anahtarın kime ait olduğu doğrulanmadığından araya giren etkin bir saldırgana karşı koruma sağlamaz; alıcı gelen dosyayı kullanıcıya sormadan kabul eder ve gelen dosya adı ile boyut bilgisine yönelik denetimler yeterli değildir. Bağımsız bir güvenlik incelemesinden geçmemiştir.

**Yapay zekâ kullanımı.** Çalışmada kod yazımı, grafiklerin hazırlanması ve metnin dil düzenlemesinde üretken yapay zekâ araçlarından destek alınmıştır. Deneyler proje ekibi tarafından çalıştırılmış, sonuçlar ham verilerle karşılaştırılarak denetlenmiştir.

## 6. Öneriler

1. Büyük tamsayı paketlemesi, RSA çarpıcısı bulunan bir mikrodenetleyicide C ile uygulanmalı ve süre, enerji ve bellek birlikte ölçülmelidir. Bir ön adım olarak ESP32’deki mevcut biriktirme yöntemlerinin doğruluğu en kötü durum girdisiyle ve daha geniş bir rastgele örneklemle sınanabilir. Benzer ölçüm düzeneklerine ARM Cortex-M4 için pqm4 örnek gösterilebilir (Kannwischer ve ark., 2019).
2. Kronecker tabanlı uygulamalarda genişlik, rastgele testlerde yeterli görünen değere göre değil Teorem 1'deki sınıra göre seçilmelidir.
3. Her dilimin gerçek taşma olasılığı p_k ise, dilimler bağımlı olsa bile en az bir taşmanın olasılığı Σ p_k’yı aşamaz. Gelecek bir deneyde, her dilim içindeki bağımsız ve sınırlı terimlere Hoeffding (1963) eşitsizliği uygulanarak normal yaklaşım gerektirmeyen bir üst sınır hesaplanabilir. Ölçüm örneklemi de seyrek hataları yakalayacak biçimde genişletilebilir.
4. Sınırın altındaki genişliklerde kapsül açma işleminin tamamı çalıştırılarak hatanın dışarıdan gözlenip gözlenemediği (anahtar uyuşmazlığı, süre farkı) ölçülmelidir.
5. Tamsayıda indirgeme adımındaki kalan alma işlemi, 2^(nℓ) ≡ −1 özelliğinden yararlanan kaydırma ve çıkarma işlemleriyle değiştirilerek Tablo 10'daki ikinci darboğaz giderilebilir.
6. PQC-Drop'a karşı tarafın doğrulanması (iki ekranda karşılaştırılan kısa bir doğrulama kodu ya da ML-DSA imzası), alıcı onayı ve gelen dosya adı denetimi eklenmeli; ağ deneyi iki ayrı bilgisayar arasında, gerçek bir TLS oturumuyla ve bağımsız paket yakalama aracıyla yinelenmelidir.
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

Schönhage, A. (1982). Asymptotically fast algorithms for the numerical multiplication and division of polynomials with complex coefficients. J. Calmet (Ed.), *Computer Algebra (EUROCAM '82)* içinde (Lecture Notes in Computer Science, Cilt 144, s. 3–15). Springer.

Shor, P. W. (1994). Algorithms for quantum computation: Discrete logarithms and factoring. *Proceedings 35th Annual Symposium on Foundations of Computer Science* içinde (s. 124–134). IEEE.

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association, 22*(158), 209–212. https://doi.org/10.1080/01621459.1927.10502953
