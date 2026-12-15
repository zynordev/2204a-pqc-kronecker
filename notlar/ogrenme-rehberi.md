# Rapordaki matematiği anlama rehberi (11–17 Aralık)

2026-12-11 · Bilgi Coder

Bu rehber, raporundaki matematiği yedi günde kendi kafanda kurman için. Her gün tek konu var ve 30–90 dakika sürüyor. Rapor metnini senin yerine yazmaz: her günün sonunda kendi cümlelerini sen yazarsın ve 18 Aralık'taki yeniden yazımda bunları kullanırsın.

## Nasıl kullanılır

Her günü aynı sırayla çalış: önce anlatımı oku, sonra örnekleri kâğıt kalemle çöz, sonra cevaplara bakmadan sınama sorularını yanıtla, en son "kendi cümlenle yaz" görevini yap. Cevaplar en sondaki Cevap anahtarı bölümünde.

- **Sadece 30 dakikan varsa:** anlatım + ilk iki elle çözülecek örnek + yazma görevi. Python'u ve kalan soruları atla.
- **90 dakikan varsa:** hepsini yap, Python deneyini de çalıştır.
- **Python:** bilgisayarında `python3` yeterli. Depodaki kodu kullanmıyoruz; her günün kodunu kendi küçük dosyana (ör. `deneme.py`) kopyalayıp çalıştır. Kodun her satırını anlamaya çalış, anlamadığın satırı bana sor.
- **Yazdıkların:** hepsini tek bir defterde ya da `notlarim.md` dosyasında topla. 18 Aralık'tan itibaren raporu yeniden yazarken ham malzemen bunlar olacak.
- **Kural:** Bir şeyi kendi örneğinle anlatamıyorsan henüz anlamamışsın demektir. Bu bir başarısızlık değil, o konuya bir gün daha ayırman gerektiği anlamına gelir.

Rapordaki semboller ve anlamları (her gün geri dön):

| Sembol | Değer | Ne anlama geliyor |
|---|---|---|
| n | 256 | Her polinomdaki katsayı sayısı |
| q | 3329 | Hesapların yapıldığı modül ("saat" büyüklüğü) |
| A | 1664 | Büyük polinomun katsayılarının en büyük mutlak değeri, (q − 1)/2 |
| η (eta) | 3 veya 2 | Gizli polinomun katsayılarının en büyük mutlak değeri |
| k | 2, 3, 4 | ML-KEM'de kaç çarpımın toplandığı |
| ℓ | 21–32 | Katsayı başına ayrılan bit sayısı (dilim genişliği) |
| B = 2^ℓ |  | Kronecker'de x yerine konan taban |

## İddia tablosu

Raporda (docs/08) ve teori dosyasında (docs/04) 20 matematiksel iddia var; jüri önünde kendin anlatabilmen gerekenler 1, 2, 4, 5, 7, 8, 11, 15 ve 17. Zor ispatlar eke, lise düzeyini aşan konular "kaynakla anılır" ya da ileri çalışma bölümüne gider. Son sütundaki işareti 17 Aralık'ta sen dolduracaksın.

Zorluk ölçeği: **Kolay** (bugün anlatabilirsin), **Orta** (bir günlük çalışma), **Zor** (ispat gerektirir), **Lise üstü** (üniversite matematiği).

| # | İddia (sade hâli) | Raporda nerede | Zorluk | Önerilen yer | Gün | Ben anlatabilir miyim? |
|---|---|---|---|---|---|---|
| 1 | x = 10 için 12 × 13 = (x + 2)(x + 3): sayı çarpımı aslında polinom çarpımıdır | §2 son paragraf | Kolay | Ana metin | 1 |  |
| 2 | Kronecker ikamesi: x yerine 2^ℓ konur, tek büyük sayı çarpımı yapılır, katsayılar ℓ bitlik dilimlerden okunur | §2, §3.2 | Kolay | Ana metin | 1 |  |
| 3 | "Değerlendirme halka homomorfizmasıdır" (x yerine sayı koymak çarpımı bozmaz) | §3.2 | Fikir kolay, terim zor | Ana metinde sade cümle; terim eke ya da hiç | 1 |  |
| 4 | Lemma 1: dengeli (işaretli) dilimlerle yazılış tektir ve açma algoritması doğrudur | §3.2 | Kural Orta, ispat Zor | Kural ve örnek ana metinde, ispat ekte | 2 |  |
| 5 | Teorem 1: \|c_k\| ≤ n·A·η, bu yüzden ℓ_min = bitlen(n·A·η) + 1; η = 3 için 22, η = 2 için 21 bit | §3.2, Tablo 2 | Orta | Ana metin (projenin kalbi) | 3 |  |
| 6 | Bir katsayıdaki terim sayısı T_k = min(k + 1, 2n − 1 − k), en fazla n | docs/04 Teorem 1(i) | Orta | Ek | 3 |  |
| 7 | Önerme 1(a): bütün a = 1664 ve bütün s = η seçilirse 21 bitte açma bozulur, yani 22 en küçüktür | §3.2, §4.2 | Kolay–Orta | Ana metin | 5 |  |
| 8 | Önerme 1(b): uyumlu girdide ortadaki katsayı 1664·‖s‖₁ olur; hata gizli vektörün normuna bağlıdır | §3.2, §4.4 | Orta | Ana metinde kısa, "saldırı değildir" notuyla | 5 |  |
| 9 | Önerme 2: mod 2^(nℓ) + 1 ile indirgeme, açılacak dilim 511'den 256'ya iner | §3.2 | Zor | Ek (ana metinde tek cümle) | 4 |  |
| 10 | Sonuç 1: k çarpım toplanıp bir kez açılırsa sınır k·n·A·η, ℓ_min = 23, 24 bit (3 bayt) üç sete yeter | §3.2, §3.8 | Orta | Ana metinde kısa (PQC-Drop'un 24 bit gerekçesi) | 3 |  |
| 11 | 32 → 23 → 22 bit karşılaştırması; merkezlemenin kendi kazancı yalnızca 1 bit | §3.3, Sınırlılık 2 | Orta | Ana metin, bu dürüst hâliyle | 3 |  |
| 12 | Küçük şema örneği (n = 8, q = 97, "O" harfi) | §3.4, Tablo 3 | Orta | Ana metin; bir adımını elle yapabilmelisin | 4 |  |
| 13 | Olasılık modeli: merkezi limit teoremi, normal dağılım, Φ, 1 − Π(1 − p_k) | §3.5, Tablo 6–7 | Lise üstü | Ana metinde sezgi ve sonuç, formüller ekte | 6 |  |
| 14 | Wilson güven aralığı; "0/10.000 hata → oran büyük ihtimalle 3/10.000'in altında" | §3.7.3, §4.1 | Sezgi Orta, formül Zor | Sezgi ana metinde, formül ekte | 6 |  |
| 15 | Hız: saf çarpım 2,05 kat hızlanır ama uçtan uca ML-KEM'de standart yol (NTT) daha hızlıdır | §4.3, Tablo 8–12 | Kolay (okumak) | Ana metin | 6 |  |
| 16 | Karatsuba eşiği ile 2,05 katın açıklanması | §4.3 | Zor; rapor da "doğrulanmadı" diyor | Eke taşı ya da çıkar | — |  |
| 17 | H4 eşikleri 79 / 158 / 316 / 631 / 1261 | Tablo 13 | Kolay (bir bölme) | Ana metin | 5 |  |
| 18 | Shor algoritması, Module-LWE, FIPS 203'ün güvenliği, NTT'nin nasıl çalıştığı | §2 | Lise üstü | Sadece kaynakla anılır; açıklama ya da ispat iddiası yok | 4 |  |
| 19 | Lemma 2: bayt ile açma | docs/04, varyant adlarında | Zor | Ek ya da yalnız "bayt varyantı" adıyla | — |  |
| 20 | Hoeffding üst sınırı; RSA çarpıcılı donanımda hız | §6 | Lise üstü | İleri çalışma (Öneriler'de kalsın) | — |  |

**Katkı cümlesine dikkat.** Albrecht ve ark. (2019) benzer bir taban sınırı zaten vermiş. Senin katkın "sınırı ilk kez buldum" değil: FIPS 203 sayılarıyla tam hesaplamak, bir bit eksiğinde bozulan girdiyi göstermek ve bunu deneylerle sınamak. Jüri "bu yeni mi?" diye sorarsa cevabın bu olmalı (Gün 7, soru J3).

## Gün 1 (11 Aralık, Cuma): Kronecker fikri

**Süre:** 30–60 dk. **Hedef:** Bir sayı çarpımının aslında bir polinom çarpımı olduğunu ve Kronecker'in bunu tersine çevirdiğini anlatabilmek. **Raporda:** §2 son paragraf, §3.2 ilk paragraf; iddia 1, 2, 3.

### Anla

**Sayılar gizli polinomlardır.** 12 sayısı 1·10 + 2 demektir. 10 yerine x yazarsan x + 2 polinomunu elde edersin. Aynı şekilde 347 = 3·10² + 4·10 + 7, yani 3x² + 4x + 7 polinomunun x = 10'daki değeridir. Basamaklar, polinomun katsayılarıdır.

**Çarpım da gizli bir polinom çarpımıdır.** (x + 2)(x + 3) = x² + 3x + 2x + 6 = x² + 5x + 6. Şimdi x = 10 koy: 100 + 50 + 6 = 156. Gerçekten de 12 × 13 = 156. katsayılar 1, 5, 6 ve bunlar 156'nın basamakları.

**Neden hep tutuyor?** x yerine hangi sayıyı koyarsan koy, çarpma ve toplama kuralları aynı kalır. "Önce polinomları çarpıp sonra x'e değer vermek" ile "önce değer verip sonra sayıları çarpmak" aynı sonucu verir. Raporda "halka homomorfizması" diye geçen şey tam olarak bu cümle. Terimi bilmen gerekmez, cümleyi anlaman yeter.

**Kronecker fikri: ters yön.** Elimizde polinomlar olsun, çarpımın katsayılarını bulmak isteyelim. Kronecker (1882) şunu önerir: x yerine büyük bir taban koy, iki sayıyı çarp, sonucu dilimlere ayır.

- (x + 2)(x + 3) için taban 100 seç: x + 2 → 102, x + 3 → 103.
- 102 × 103 = 10506.
- Sağdan ikişer basamak ayır: 1 | 05 | 06. Katsayılar 1, 5, 6, yani x² + 5x + 6.

Tek bir sayı çarpımıyla bütün polinom çarpımını yaptık. Bu "paketle, çarp, aç" düzeni projenin her yerinde var. Raporda P_a ve P_s, a ve s polinomlarının bu şekilde paketlenmiş hâlidir.

**Bilgisayarda taban neden 2^ℓ?** Bilgisayar sayıları ikilik sistemde tutar. Taban 2^ℓ olursa her katsayı tam ℓ bitlik bir dilime düşer ve dilimleri kesmek çok kolaydır. ℓ'ye "dilim genişliği" denir; projenin bütün sorusu "ℓ en az kaç olmalı?" sorusudur. Bilgisayarlar büyük sayıları çok hızlı çarptığı için bu fikir ilginçtir.

### Elle çöz

1. 21 × 13'ü polinom olarak yaz: (2x + 1)(x + 3). Polinomları çarp, x = 10 koy, sonucu normal çarpmayla kontrol et.
2. (2x + 1)(x + 4) çarpımını taban 100 ile bul: 201 × 104'ü hesapla ve ikişer basamak ayır.
3. (3x + 2)(2x + 1) çarpımını taban 100 ile bul.
4. (x² + 2x + 3)(x + 1) çarpımını taban 100 ile bul. İpucu: x² + 2x + 3 → 10203.
5. Merak sorusu: 23 × 14'ü polinomla yap: (2x + 3)(x + 4). Katsayılar 322'nin basamaklarıyla aynı mı? Neden değil? (Cevabı yarın.)

### Python deneyi (isteğe bağlı)

```python
def paketle(katsayilar, taban):
    # katsayilar listesi sabit terimden başlar: [6, 5, 1] = 6 + 5x + x²
    return sum(k * taban**i for i, k in enumerate(katsayilar))

def ac(sayi, taban, adet):
    sonuc = []
    for _ in range(adet):
        sonuc.append(sayi % taban)   # en sağdaki dilim
        sayi = sayi // taban         # o dilimi at
    return sonuc

a = [2, 1]   # x + 2
b = [3, 1]   # x + 3
C = paketle(a, 100) * paketle(b, 100)
print(C)             # 10506
print(ac(C, 100, 3)) # [6, 5, 1]  yani 6 + 5x + x²
```

Deney: aynı şeyi taban 10 ile dene, sonra a = [7, 1] ve b = [8, 1] (yani (x + 7)(x + 8)) ile hem 10 hem 100 tabanında dene. Hangisi yanlış çıktı? Not al, yarının konusu bu.

### Kendini sına

- S1.1 12 × 13 örneğinde katsayılar neden doğrudan basamaklardan okunabildi?
- S1.2 Kronecker ikamesini tek cümleyle anlat.
- S1.3 Raporda P_a ne demek?
- S1.4 Bilgisayarda taban neden 10'un değil 2'nin kuvveti seçiliyor?

### Kendi cümlenle yaz

Matematik bilmeyen bir arkadaşına 12 × 13 örneğiyle Kronecker fikrini 4–5 cümlede anlat. "Homomorfizma" kelimesini kullanma. Bitirince kontrol et: Metninde (1) sayının polinom olduğu, (2) x yerine taban konduğu, (3) sonucun dilimlere ayrıldığı geçiyor mu?

## Gün 2 (12 Aralık, Cumartesi): Elde, taşma ve negatif katsayılar

**Süre:** 45–75 dk. **Hedef:** Eldenin katsayıları neden karıştırdığını, tabanın ne kadar büyük olması gerektiğini ve negatif katsayının nasıl okunduğunu anlatabilmek. **Raporda:** §2 son paragraf, §3.2 Lemma 1; iddia 4.

### Anlatım

**Elde katsayıları karıştırır.** (x + 7)(x + 8) = x² + 15x + 56. Taban 10 koyunca 17 × 18 = 306 çıkar. Ama 306'nın basamakları 3, 0, 6; gerçek katsayılar ise 1, 15, 56. Ne oldu? 56, 10'dan büyük: 6 yazıldı, 5 elde bir sonraki basamağa geçti. 15 + 5 = 20: 0 yazıldı, 2 elde geçti. 1 + 2 = 3. Elde, katsayıları birbirine karıştırdı. Raporda buna "taşma" ya da "katsayıların birbirine karışması" deniyor.

**Çözüm: tabanı büyüt.** Taban 100 ile 107 × 108 = 11556 → 1 | 15 | 56. Katsayılar doğru okundu. Kural: **taban, çıkabilecek her katsayıdan büyük olmalı.**

**Ne kadar büyük? En kötü durumu düşün.** İki basamaklı sayılar (ax + b)(cx + d) = ac·x² + (ad + bc)·x + bd verir. Rakamlar en fazla 9 olduğundan en büyük katsayı ortadaki: 9·9 + 9·9 = 162 (99 × 99'da). Yani 163 tabanı her zaman yeter; 162 ve altı 99 × 99'da bozulur. Projenin bütün düşüncesi bu: "en kötü durumda bir katsayı ne kadar büyük olabilir?" sorusunu cevapla, tabanı ondan büyük seç.

**Negatif katsayılar ve ödünç.** ML-KEM'de katsayılar negatif de olur (Gün 4'te nedeni). (x − 2)(x + 3) = x² + x − 6. Taban 100 ile 98 × 103 = 10094. Son iki basamak 94, ama gerçek katsayı −6. Çünkü 94 = 100 − 6: bir üst basamaktan 1 ödünç alınmış.

Okuma kuralı (dengeli okuma), taban 100 için:

1. Son dilimi al: 10094'ün son iki basamağı 94.
2. Dilim tabanın yarısına (50) eşit ya da büyükse tabanı çıkar: 94 − 100 = −6. Bu katsayıdır.
3. Katsayıyı sayıdan çıkar ve tabana böl: (10094 − (−6)) / 100 = 101.
4. Aynısını tekrarla: 101 → son dilim 01 → 1; kalan 1 → 1.

Sonuç: −6, 1, 1, yani x² + x − 6. Bu kuralla taban 100'de okunabilen katsayılar −50'den 49'a kadardır: tabanın yarısı kadar negatif, yarısı kadar pozitif. Raporda D_ℓ = {−2^(ℓ−1), …, 2^(ℓ−1) − 1} diye yazılan küme budur, Lemma 1'in açma algoritması da bu dört adımdır. Lemma 1'in "teklik" kısmı şunu söyler: bu kurala uyan dilimlerle bir sayıyı yazmanın tek bir yolu vardır, tıpkı her sayının tek bir onluk yazılışı olması gibi. İspatı eke gidebilir; kuralı ve bir örneği ana metinde kendin anlatabilmelisin.

### Elle çöz

1. (x + 6)(x + 9) çarpımını taban 10 ile dene (16 × 19). Katsayılar okunabiliyor mu? Sonra taban 100 ile yap.
2. (2x − 1)(x + 4) çarpımını taban 100 ile bul: 199 × 104'ü hesapla, dengeli okuma kuralıyla katsayıları çıkar.
3. Dengeli taban 10'da (dilimler −5'ten 4'e) 37'yi yaz.
4. Üç basamaklı sayılarda (ax² + bx + c)(dx² + ex + f) çarpımının en büyük katsayısı en fazla kaç olabilir? Taban en az kaç olmalı? İpucu: x² katsayısında kaç çarpım toplanıyor?

### Python deneyi (isteğe bağlı)

```python
def ac_isaretli(sayi, taban, adet):
    sonuc = []
    for _ in range(adet):
        r = sayi % taban
        if r >= taban // 2:
            r = r - taban          # ödünç: negatif katsayı
        sonuc.append(r)
        sayi = (sayi - r) // taban
    return sonuc

def okul_carpimi(a, b):
    # kontrol için: polinomları elle çarpar gibi çarpar
    c = [0] * (len(a) + len(b) - 1)
    for i in range(len(a)):
        for j in range(len(b)):
            c[i + j] += a[i] * b[j]
    return c

print(ac_isaretli(98 * 103, 100, 3))   # [-6, 1, 1]
print(okul_carpimi([-2, 1], [3, 1]))   # [-6, 1, 1]  aynı mı?
```

Deney: Gün 1'deki `paketle` fonksiyonunu da kopyala. (x + 7)(x + 8)'i taban 10 ve 100 ile `ac_isaretli` kullanarak aç ve `okul_carpimi` ile karşılaştır. Sürpriz: taban 100'de bile yanlış çıkacak. Nedenini bul (ipucu: dengeli okumada taban 100'ün tutabildiği aralık), sonra taban 1000 ile dene. Bu sürpriz yarının "+1 bit" konusunun ta kendisi.

### Kendini sına

- S2.1 Elde neden katsayıları okumayı bozar?
- S2.2 İki basamaklı sayılarda neden 163 tabanı her zaman yeter? 162 hangi örnekte bozulur?
- S2.3 Dengeli okumada taban 100 ise hangi katsayılar okunabilir?
- S2.4 10094 örneğinde 94'ü neden −6 diye okuduk?

### Kendi cümlenle yaz

Elde (taşma) sorununu ve çözümünü kendi seçtiğin bir örnekle anlat (bugünkü örnekleri kullanma). Negatif katsayının nasıl okunduğunu tek cümleyle ekle. Kontrol: Metninde "taban, en büyük katsayıdan büyük olmalı" fikri geçiyor mu?

## Gün 3 (13 Aralık, Pazar): Bitler ve 22 bit kuralı

**Süre:** 60–90 dk (haftanın en önemli günü). **Hedef:** 22 sayısının nereden geldiğini hiç kâğıda bakmadan anlatabilmek. **Raporda:** §3.2 Teorem 1, §3.3, Tablo 2; iddia 5, 6, 10, 11.

### Anlatım

**Bit ve bitlen.** Bit, ikilik sistemde bir basamaktır. ℓ bitlik bir dilim tabanı 2^ℓ yapar. Bilmen gereken birkaç kuvvet: 2^10 = 1024, 2^19 = 524.288, 2^20 = 1.048.576, 2^21 = 2.097.152. bitlen(N), N'yi ikilik yazmak için gereken basamak sayısıdır: 5 = 101 olduğundan bitlen(5) = 3; 20 = 10100 olduğundan bitlen(20) = 5. Kısa kural: 2^(b−1) ≤ N < 2^b ise bitlen(N) = b.

**Dengeli dilim bir bit işarete harcar.** Dün taban 100'de dengeli okumanın −50 ile 49 arasını tuttuğunu gördün. İkilikte de aynısı: ℓ bitlik dengeli dilim −2^(ℓ−1) ile 2^(ℓ−1) − 1 arasını tutar. ℓ = 5 için −16…15, ℓ = 6 için −32…31. Yani bir katsayının büyüklüğü için ℓ − 1 bit kalır, bir bit işarete gider.

**Teorem 1, üç adımda.**

1. Çarpımın bir katsayısı c_k, i + j = k olan bütün a_i·s_j çarpımlarının toplamıdır. i en fazla 256 farklı değer alabildiği için toplamda en fazla n = 256 terim vardır.
2. Her terim mutlak değerce en fazla A·η = 1664·3 = 4992'dir. Öyleyse |c_k| ≤ n·A·η = 256·4992 = 1.277.952. Bu, dünkü "en kötü durumda katsayı en fazla 162" düşüncesinin aynısı.
3. Dilime sığması için |c_k| < 2^(ℓ−1) gerekir. 2^20 = 1.048.576 yetmez, 2^21 = 2.097.152 yeter. Öyleyse ℓ − 1 = 21, yani ℓ = 22.

Genel formül şöyle yazılır, "+1" işaret bitidir:

```latex
\ell_{\min} = \mathrm{bitlen}(n \cdot A \cdot \eta) + 1
```

η = 2 için: 256·1664·2 = 851.968, bu 2^19 ile 2^20 arasında, bitlen = 20, ℓ_min = 21.

**Oyuncak örnek (her şeyi elle görebilirsin).** n = 4 katsayı, A = 5, η = 1 olsun. En büyük katsayı en fazla 4·5·1 = 20. bitlen(20) = 5, demek ki ℓ_min = 6. Bütün a'lar 5, bütün s'ler 1 seçilirse çarpım 5, 10, 15, 20, 15, 10, 5 olur; ortadaki 20 sınıra tam ulaşır. ℓ = 5 dilimi (−16…15) 20'yi tutamaz ve açma bozulur. ℓ = 6 dilimi (−32…31) tutar.

**32 bit nereden geliyordu? (dürüst karşılaştırma).** Katsayıları 0…3328 arasında tutarsan en kötü katsayı 256·3328·3328 = 2.835.349.504 olur ve 32 bit gerekir. Küçük polinomun gerçekten küçük olduğunu kullanınca (0…6'ya kaydırarak) 23 bite inersin. Merkezleme (−1664…1664 ve −3…3) son biti kazandırır: 22. Yani kazancın çoğu "s küçüktür" bilgisinden, merkezlemenin kendi katkısı 1 bit. Raporda §3.3 ve Sınırlılık 2 bunu söylüyor; jüriye de böyle söylemelisin.

**24 bit nereden geliyor? (Sonuç 1, kısaca).** ML-KEM'de çarpımlar 2, 3 ya da 4 tanesi toplanarak gelir. Toplamı bir kez açarsan sınır k·n·A·η olur ve üç parametre setinde de ℓ_min = 23 çıkar. 24 bit = 3 bayt, bilgisayar için düzgün bir boyut. PQC-Drop bu yüzden 24 bit kullanıyor.

### Elle çöz

1. bitlen(7), bitlen(16), bitlen(100), bitlen(1000) kaç?
2. Oyuncak: n = 3, A = 4, η = 2. En büyük katsayı en fazla kaç? ℓ_min kaç? ℓ_min − 1 bitlik dilim neden yetmez?
3. 256·1664·3'ü elle hesapla (önce 1664·3, sonra ·256). Sonucun 2^20 ile 2^21 arasında olduğunu göster.
4. ML-KEM-512'de k = 2 çarpım toplanıyor: 2·1.277.952 kaç? Hangi iki kuvvetin arasında? ℓ_min kaç?
5. 256 katsayı × 22 bit ve 256 katsayı × 32 bit kaç bit eder? Küçülme yüzde kaç?

### Python deneyi (isteğe bağlı)

```python
for eta in (3, 2):
    N = 256 * 1664 * eta
    print("eta =", eta, " N =", N, " bitlen =", N.bit_length(), " l_min =", N.bit_length() + 1)

# Oyuncak: n = 4, A = 5, eta = 1  (paketle, ac_isaretli, okul_carpimi önceki günlerden)
a = [5, 5, 5, 5]
s = [1, 1, 1, 1]
print(okul_carpimi(a, s))                       # [5, 10, 15, 20, 15, 10, 5]
for l in (5, 6):
    B = 2 ** l
    C = paketle(a, B) * paketle(s, B)
    print(l, ac_isaretli(C, B, 7))
# l = 5 -> [5, 10, 15, -12, -16, 11, 5]   bozuk!
# l = 6 -> [5, 10, 15, 20, 15, 10, 5]     doğru
```

Deney: ℓ = 5'te sadece 20 değil, ondan sonraki katsayılar da bozuldu. Neden? (İpucu: dün öğrendiğin ödünç.)

### Kendini sına

- S3.1 ℓ_min formülündeki "+1" neden var?
- S3.2 n·A·η çarpımındaki üç sayının her biri neyi temsil ediyor?
- S3.3 Bir katsayıda neden en fazla n terim toplanır?
- S3.4 η = 2 için neden 21 bit?
- S3.5 PQC-Drop neden 22 değil 24 bit kullanıyor?
- S3.6 "Merkezleme 32 biti 22'ye indirdi" cümlesi neden tam dürüst değil?

### Kendi cümlenle yaz

22 sayısının nereden geldiğini önce hiç formül kullanmadan, sadece sayılarla 5–6 cümlede anlat. Sonra aynı şeyi formülle tek satırda yaz. Kontrol: (1) en fazla 256 terim, (2) her terim en fazla 4992, (3) bir bit işaret için: üçü de var mı?

## Gün 4 (14 Aralık, Pazartesi): ML-KEM'de polinom çarpımının rolü

**Süre:** 45–75 dk. **Hedef:** Kronecker'in ML-KEM'in içinde hangi işi yaptığını, A = 1664 ve η'nın nereden geldiğini anlatabilmek. **Raporda:** §2, §3.1, §3.4 Tablo 3, Önerme 2; iddia 9, 12, 18.

### Anlatım

**ML-KEM ne yapar?** İki bilgisayarın, aradaki ağı dinleyen birine rağmen ortak bir gizli anahtar kurmasını sağlar. PQC-Drop'ta dosyayı şifreleyen AES anahtarı bu ortak sırdan türetilir. ML-KEM'in kuantum bilgisayara dayanıklı olduğu düşünülür. Bunu sen ispatlamadın, NIST standardına (FIPS 203) ve kaynaklara dayanıyorsun. Jüriye de böyle söyle.

**Mod 3329: saat aritmetiği.** ML-KEM'de her katsayı mod q = 3329 hesaplanır: 3329'a gelince başa dönülür, tıpkı saatte 12'den sonra 1 gelmesi gibi. Bu yüzden 3330 ile 1 "aynı" sayıdır, 3328 ile −1 de aynıdır.

**Merkezlenmiş gösterim.** Bir sayıyı 0…3328 yerine sıfıra en yakın temsilcisiyle yazabilirsin: −1664…1664. Örnek: 3000 ≡ 3000 − 3329 = −329. Rapordaki A = 1664 buradan gelir; büyük polinomun katsayıları en fazla 1664 büyüklüğündedir. Merkezlemenin amacı, Kronecker'e giden sayıları küçük tutmaktır.

**x^256 = −1 kuralı.** ML-KEM polinomları 256 katsayılıdır ve çarpımda x^256 yerine −1 yazılır (raporda R_q = Z_q[X]/(X^n + 1)). Yani 256 ve üstündeki dereceler başa döner ve işaret değiştirir. Küçük örnek, n = 4 için x⁴ = −1: (x³ + 1)(x + 1) = x⁴ + x³ + x + 1 = −1 + x³ + x + 1 = x³ + x. Raporda d_k = c_k − c_{k+n} yazan formül budur. Önerme 2 aynı kuralı Kronecker'in büyük sayısında uygular; bu kısım ek için uygundur, ana metinde tek cümle yeter.

**Çarpım nerede geçiyor? "Büyük × küçük".** ML-KEM'in kalbi şu fikirdir (Tablo 3 bunun küçük bir örneği):

- Alıcının **açık anahtarı:** b = a·s + e. Burada a herkesin bildiği rastgele bir polinom (katsayıları büyük), s **gizli** ve küçük katsayılı bir polinom (her katsayı −η…η), e küçük bir gürültü.
- Gönderici mesajı şifrelerken a·r ve b·r çarpımlarını, alıcı çözerken s·u çarpımını hesaplar.
- Bu çarpımların hepsi "büyük katsayılı polinom × küçük katsayılı polinom" biçimindedir. Kronecker'in yerine geçtiği iş tam olarak budur. A (büyük tarafın sınırı) ve η (küçük tarafın sınırı) bu yüzden Teorem 1'de yer alır.
- ML-KEM-512'de η = 3, ML-KEM-768 ve 1024'te η = 2.

**NTT.** Standardın kendi hızlı çarpma yöntemi NTT'dir. Nasıl çalıştığını bilmen gerekmez: "Standart NTT ile çarpıyor; biz aynı çarpımı Kronecker ile yaptık ve sonuçların bayt bayt aynı olduğunu resmî test vektörleriyle gösterdik" demen yeterli.

**Tek sayıyla oyuncak şema (n = 1, mod 97).** Polinom yerine tek sayılar kullanalım; fikir aynı.

- Anahtar: a = 40, gizli s = 2, gürültü e = 1. Açık anahtar b = 40·2 + 1 = 81.
- Gönderici, mesaj biti m = 1 için r = 1, e₁ = −1, e₂ = 1 seçer. u = a·r + e₁ = 39. v = b·r + e₂ + 49·m = 81 + 1 + 49 = 131 ≡ 34 (mod 97).
- Alıcı: w = v − s·u = 34 − 78 = −44 ≡ 53 (mod 97). 53, 0'dan çok 49'a yakın, öyleyse m = 1.
- Neden çalıştı? a·s·r terimleri birbirini götürdü, geriye 49·m + (küçük gürültü) kaldı. Gürültü küçük kalsın diye s, r ve e'ler küçük seçilir. Bu küçüklük, Kronecker'e 22 bitin yetmesini sağlayan şeyin ta kendisi.

### Elle çöz

1. Mod 3329'da merkezle: 3328, 1700, 1664, 2000.
2. n = 4, x⁴ = −1 kuralıyla (x² + 1)(x² + x) çarpımını bul.
3. Oyuncak şemayı m = 0 ile tekrar çöz (diğer bütün sayılar aynı). w kaç çıkıyor, hangi bite karar veriyorsun?
4. s'nin katsayıları büyük olsaydı oyuncak şemada ne bozulurdu? Kronecker'in bit sayısında ne değişirdi?

### Python deneyi (isteğe bağlı)

```python
q = 97
def merkezle(x, q):
    x = x % q
    return x - q if x > q // 2 else x

a, s, e = 40, 2, 1
b = (a * s + e) % q
for m in (0, 1):
    r, e1, e2 = 1, -1, 1
    u = (a * r + e1) % q
    v = (b * r + e2 + 49 * m) % q
    w = (v - s * u) % q
    bit = 1 if abs(merkezle(w - 49, q)) < abs(merkezle(w, q)) else 0
    print("m =", m, " w =", w, " çözülen bit =", bit)

print([merkezle(x, 3329) for x in (3328, 1700, 1664, 2000)])
```

Deney: s = 30 yap (büyük gizli sayı). Şema hâlâ doğru çözüyor mu? Neden?

### Kendini sına

- S4.1 A = 1664 nereden geliyor?
- S4.2 η nedir, ML-KEM-512'de kaçtır?
- S4.3 ML-KEM'de Kronecker hangi işin yerine kullanılıyor?
- S4.4 "Merkezlenmiş" kelimesi neyi anlatıyor?
- S4.5 ML-KEM'in güvenli olduğunu bu projede ispatladın mı?

### Kendi cümlenle yaz

ML-KEM'de polinom çarpımının nerede geçtiğini ve neden "büyük × küçük" olduğunu 4–5 cümlede yaz. Kontrol: Metninde a'nın büyük, s'nin küçük ve gizli olduğu, ve bunun bit sayısını neden etkilediği geçiyor mu?

## Gün 5 (15 Aralık, Salı): Sınır neden en küçük, gizli anahtara bağlı eşik

**Süre:** 45–75 dk. **Hedef:** "22 yeter" ile "22 en küçük" arasındaki farkı ve H4'ün ne gösterip ne göstermediğini anlatabilmek. **Raporda:** §3.2 Önerme 1, §4.2, §4.4 Tablo 13; iddia 7, 8, 17.

### Anlatım

**Yeter ile en küçük farklı şeylerdir.** Teorem 1 "22 bit her girdi için yeter" der. Ama belki 21 de yetiyordur? Önerme 1 bunun cevabıdır: "21 yetmez, çünkü şu girdide bozulur." İkisi birlikte "22 en küçüktür" der. Gün 2'deki benzetme: 163 tabanı yeter (her durumda), 162 yetmez (99 × 99'da). İkisini ayrı ayrı göstermek gerekir.

**En kötü girdi.** Bütün a_i = 1664, bütün s_j = 3 seç. Ortadaki katsayı c_255'te 256 terimin hepsi 4992'dir, toplam 1.277.952. 21 bitlik dengeli dilim en fazla 2^20 − 1 = 1.048.575 tutar, bu yüzden açma bozulur. 22 bitte doğrudur. Rapor bunu 60 çalıştırmada ölçtü: 60'ın 60'ı beklendiği gibi çıktı.

**Rastgele testler bu sınırı neden bulamaz?** Rastgele girdide pozitif ve negatif terimler birbirini büyük ölçüde götürür. Katsayılar tipik olarak ±19.000 civarında, en kötü durum ise 1.277.952 (yaklaşık 67 kat büyük). 10.000 rastgele deneme hiç sınıra yaklaşmaz. Bu yüzden en kötü girdi değerli bir testtir (rapor §5).

**Gizli anahtara bağlılık (Önerme 1b, H4).** ‖s‖₁, s'nin katsayılarının mutlak değerleri toplamıdır. Örnek: s = [2, −1, 0, 3] için ‖s‖₁ = 2 + 1 + 0 + 3 = 6. a'yı s'nin işaretlerine "uyumlu" seçersen (s pozitifse +1664, negatifse −1664, sıfırsa 0) bütün terimler pozitif olur ve ortadaki katsayı tam 1664·‖s‖₁ çıkar. Bozulma koşulu şudur:

```latex
1664 \cdot \lVert s \rVert_1 \ge 2^{\ell - 1}
```

Eşik, 2^(ℓ−1)'i 1664'e bölüp yukarı yuvarlayarak bulunur. ℓ = 20 için 524.288 / 1664 = 315,08, eşik 316. Gerçek dağılımdan gelen s'lerde ‖s‖₁ ortalama 240 civarındadır (raporda en büyük 282). Bu yüzden Tablo 13'te 20 bitte gerçek vektörlerin hiçbiri bozulmadı, 19 bitte (eşik 158) hepsi bozuldu. 22 bitte eşik 1261, ama ‖s‖₁ en fazla 256·3 = 768 olabilir; hiçbir s bozulamaz.

**Savunmada en önemli cümle: bu bir saldırı değil.** Deneydeki girdi s'nin işaretleri bilinerek kuruldu; gerçek saldırgan s'yi bilmez. Ayrıca ML-KEM kapsül açmada bir kontrol yapar ve elle kurulmuş şifreli metin bu kontrolü zaten geçemez. Rapor da "anahtarın ele geçirilebildiği yönünde bir bulgu yoktur" diyor. Doğru özet: "Sınırın altında, çarpımın doğruluğu gizli vektöre bağlı hâle geliyor; bu, genişliği ispatla seçmek için bir sebep."

### Elle çöz

1. n = 4, A = 5, s = [1, −1, 1, 0]. ‖s‖₁ kaç? Uyumlu a'yı yaz (a_i, s_(3−i)'nin işaretine göre). Ortadaki katsayı c_3 = a₀s₃ + a₁s₂ + a₂s₁ + a₃s₀ kaç? 5·‖s‖₁ ile aynı mı?
2. ℓ = 18, 19 ve 21 için eşikleri hesapla. Tablo 13 ile karşılaştır.
3. Bir s'nin ‖s‖₁ değeri 300. ℓ = 19'da bozulur mu? ℓ = 20'de?
4. ℓ = 22'de neden hiçbir s bozulamaz? İki sayıyla açıkla.

### Python deneyi (isteğe bağlı)

```python
import random
# paketle, ac_isaretli, okul_carpimi önceki günlerden
n, A = 256, 1664

# 1) En kötü girdi: 21 bitte bozuk, 22 bitte doğru
a = [A] * n
s = [3] * n
c = okul_carpimi(a, s)
for l in (21, 22):
    B = 2 ** l
    acilan = ac_isaretli(paketle(a, B) * paketle(s, B), B, 2 * n - 1)
    print(l, "bit doğru mu?", acilan == c)

# 2) Gerçekçi gizli s ve uyumlu a
def cbd(eta):
    return sum(random.randint(0, 1) for _ in range(eta)) - sum(random.randint(0, 1) for _ in range(eta))
def isaret(x):
    return (x > 0) - (x < 0)

s = [cbd(3) for _ in range(n)]
norm = sum(abs(x) for x in s)
a = [A * isaret(s[n - 1 - i]) for i in range(n)]
c = okul_carpimi(a, s)
print("norm =", norm, " ortadaki katsayı =", c[n - 1], " 1664*norm =", A * norm)
for l in range(18, 23):
    B = 2 ** l
    dogru = ac_isaretli(paketle(a, B) * paketle(s, B), B, 2 * n - 1) == c
    print(l, "bit:", "doğru" if dogru else "BOZUK")
```

Deney: Programı birkaç kez çalıştır. Norm her seferinde 230–250 civarında mı? Hangi ℓ'lerde bozuluyor? Tablo 13 ile aynı mı?

### Kendini sına

- S5.1 "Yeterli" ile "en küçük" arasındaki fark nedir? Raporda hangisini hangi sonuç gösteriyor?
- S5.2 Rastgele testler sınırın 22 olduğunu neden gösteremez?
- S5.3 ‖s‖₁ nedir?
- S5.4 H4 sonucu "anahtarı ele geçirdik" anlamına mı geliyor? Neden?

### Kendi cümlenle yaz

Önerme 1'i 99 × 99 benzetmesiyle anlat. Sonra H4'ün ne gösterdiğini iki cümleyle, ne göstermediğini iki cümleyle yaz. Kontrol: "saldırı" kelimesini kullandıysan, ne olmadığını söylemek için mi kullandın?

## Gün 6 (16 Aralık, Çarşamba): Deney tablolarını okumak

**Süre:** 45–90 dk. **Hedef:** H1, H2 ve H3'ün sonuçlarını abartmadan, sayılarla anlatabilmek. **Raporda:** §1 hipotezler, §3.5, §4.1–4.3, Tablo 5–12; iddia 13, 14, 15.

### Anlatım

**Hipotez, deneyden önce yazılan tahmindir.** Raporda dört tane var (H1–H4). Her biri için soracağın üç soru: Bu tablo hangi soruya cevap veriyor? Sayılar neyi destekliyor? Neyi desteklemiyor?

**H1 ve "sıfır hata".** Tablo 5'te 8 varyantın hepsi 10.000 rastgele çarpımda 0 hata verdi. Bu "hiç hata olmaz" demek değildir. Basit bir kural (3'ler kuralı): n denemede hiç hata görmediysen, gerçek hata oranı %95 güvenle 3/n'nin altındadır. 10.000 için 3/10.000. Ayrıca rastgele girdiler sınıra hiç yaklaşmaz (Gün 5). Yöntemin doğru olduğunu gösteren şey rastgele test değil, ispat ve en kötü girdi testidir. Resmî NIST test vektörlerinde bayt bayt aynı çıktı ise "kodum standartla aynı sonucu veriyor" demektir.

**H2 ve olasılık modeli (sezgi yeter).** Çok sayıda küçük rastgele sayıyı toplayınca toplam bir çan eğrisine benzer: çoğu değer ortaya yakın, uçlar çok nadir. Buna merkezi limit teoremi denir. Bir katsayı 256 rastgele terimin toplamı olduğundan tipik büyüklüğü (standart sapma) yaklaşık 18.800'dür; en kötü durum ise 1.277.952. Model, "dar bir dilim seçersem bir katsayının dilimden taşma olasılığı ne?" sorusunu bu çan eğrisinin uçlarından hesaplar. Formülleri (Φ, σ) ezberlemen gerekmez; bu kısım eke gidebilir.

**Güven aralığı.** 60 kez zar atınca 6'nın 10 kez gelmesini beklersin ama 13 gelse de zar hileli sayılmaz; rastgele dalgalanma olur. Güven aralığı, "ölçtüğüm orana bakarak gerçek oranın büyük ihtimalle bulunduğu aralık" demektir. Tablo 6'da modelin tahmini bu aralığın içindeyse model ölçümle uyumludur. Sonuç: hatanın seyrek olduğu 8 noktanın 8'inde uyumlu; sık olduğu 6 noktada model oranı biraz (0,3–1,6 yüzde puan) fazla tahmin ediyor. Raporun dediği gibi H2'nin ispat kısmı tümüyle, model kısmı kısmen desteklendi.

**H3: hız, ama neyin hızı?** Medyan, ölçümleri sıraladığında ortadaki değerdir (tek bir aşırı yavaş ölçüm onu bozmaz). Hızlanma = eski süre / yeni süre. Tablo 8'de saf çarpım 20,35 µs'den 9,94 µs'ye indi: 20,35 / 9,94 = 2,05 kat. Ama tek polinom çarpımında paketleme ve açma süreyi yutuyor (Tablo 10), uçtan uca ML-KEM'de de standart NTT yolu daha hızlı (Tablo 11–12). Doğru cümle: "Büyük sayı çarpımı adımı hızlandı, ML-KEM'in tamamı hızlanmadı." Yanlış cümle: "Kronecker ML-KEM'i hızlandırır."

### Elle çöz

1. Tablo 6 ilk satır: 602 / 20.000 kaç? Model 0,0306; güven aralığı [0,0278; 0,0326]. Model aralıkta mı?
2. Tablo 8: 24 bitlik paketlemenin hızlanmasını hesapla (20,35 / 11,68).
3. Tablo 11, ML-KEM-768 kapsülleme: 8242 / 6227 kaç? Kronecker yüzde kaç daha yavaş?
4. 1000 denemede 0 hata gördün. Hata oranı hakkında ne söyleyebilirsin?
5. 60 zar atışında 6 kaç kez gelmeli? 13 kez geldiyse zar kesin hileli mi?

### Python deneyi (isteğe bağlı)

```python
import random
def cbd(eta):
    return sum(random.randint(0, 1) for _ in range(eta)) - sum(random.randint(0, 1) for _ in range(eta))

# Rastgele a ve s ile ortadaki katsayının büyüklüğü
en_buyuk = 0
for _ in range(2000):
    c = sum(random.randint(-1664, 1664) * cbd(3) for _ in range(256))
    en_buyuk = max(en_buyuk, abs(c))
print("2000 denemede en büyük:", en_buyuk)
print("En kötü durum sınırı:  ", 256 * 1664 * 3)
print("Bu sayılar kaç bit?    ", en_buyuk.bit_length(), "ve", (256 * 1664 * 3).bit_length())

# Zar deneyi: 60 atışta 6 kaç kez geliyor?
print([sum(random.randint(1, 6) == 6 for _ in range(60)) for _ in range(10)])
```

Deney: En büyük rastgele değer 70.000 civarında, sınır 1.277.952. Bit sayıları raporun "rastgele girdiler 17–18 bitte kalıyor" cümlesiyle uyuşuyor mu? (İşaret bitini unutma.) Zar listesinde 10'dan ne kadar sapma görüyorsun?

### Kendini sına

- S6.1 0/10.000 neden "hiç hata yok" anlamına gelmez?
- S6.2 Güven aralığını tek cümleyle anlat.
- S6.3 Model hangi bölgede iyi, hangi bölgede biraz fazla tahmin ediyor?
- S6.4 Çarpım 2,05 kat hızlandıysa neden ML-KEM hızlanmadı?
- S6.5 Rastgele girdilerde katsayılar neden en kötü duruma hiç yaklaşmıyor?

### Kendi cümlenle yaz

H3'ün sonucunu dürüstçe, abartmadan 3 cümlede yaz. "Hızlandırır" kelimesini yalnızca neyin hızlandığını açıkça söylüyorsan kullan. Sonra H1 için tek cümle yaz: sıfır hatanın ne gösterdiği ve ne göstermediği.

## Gün 7 (17 Aralık, Perşembe): Tekrar ve jüri provası

**Süre:** 60–90 dk. **Hedef:** Haftayı birleştirmek, eksik kalan konuyu bulmak ve 18 Aralık'taki yeniden yazıma hazır malzeme çıkarmak.

### Adımlar

1. **15 dk — Kendini işaretle.** İddia tablosunun son sütununa her satır için "anlatabilirim / kısmen / anlatamam" yaz. "Anlatamam" dediğin ana metin satırları varsa o günü yarın 30 dakika tekrar et ya da bana sor.
2. **20 dk — 5 dakikalık anlatım.** Kâğıda ya da tahtaya bakarak, notsuz şu sırayla anlat: 12 × 13 → elde sorunu → 22 bit kuralı → 21 bitte bozulan girdi → deney sonuçları (H1–H4 birer cümle). Telefonla kaydet, dinle. Takıldığın yeri işaretle.
3. **20 dk — Jüri soruları.** Aşağıdaki soruları sesli cevapla, sonra cevap anahtarındaki "iyi cevapta olması gerekenler" listesiyle karşılaştır. Cevap anahtarında hazır cümle yok; cümleler senin olmalı.
4. **15 dk — Yeniden yazıma hazırlık.** Haftanın "kendi cümlenle yaz" metinlerini yan yana koy. Her birinin raporun hangi bölümüne malzeme olacağını yanına yaz (örneğin Gün 1 → §2 son paragraf, Gün 3 → §3.2).

### Jüri soruları

- J1 Kronecker ikamesi nedir? Bir örnekle anlatır mısın?
- J2 Neden 22 bit? Neden 21 değil?
- J3 Bu sınırı siz mi buldunuz, yeni bir şey mi?
- J4 Merkezlenmiş gösterimin kazancı tam olarak nedir?
- J5 Yönteminiz ML-KEM'i hızlandırıyor mu?
- J6 10.000 denemede sıfır hata gördünüz; yönteminiz kesin doğru mu?
- J7 Olasılık modeliniz ne işe yarıyor, nerede tutmadı?
- J8 H4 bir güvenlik açığı mı?
- J9 ML-KEM'in güvenli olduğunu siz mi gösterdiniz?
- J10 Bu çalışmada yapay zekâyı nasıl kullandınız?
- J11 Bu sonuç gerçek hayatta kimin işine yarar?

### Kendi cümlenle yaz

Projenin tamamını 6–8 cümlede, ilk kez duyan birine anlatır gibi yaz. Bu metin 18 Aralık'tan sonra yazacağın Özet'in ham hâli olacak. Kontrol: Her cümlenin arkasında durabiliyor musun? Durulamayan cümleyi sil.

## Cevap anahtarı

Soruları kendin çözmeden buraya bakma. Cevabın farklıysa önce kendi hesabını tekrar kontrol et, sonra bana sor. "Kendi cümlenle yaz" görevlerinin cevabı yok; onları her günün içindeki kontrol sorusuyla değerlendir.

### Gün 1

- **Elle 1:** (2x + 1)(x + 3) = 2x² + 7x + 3. x = 10: 200 + 70 + 3 = 273 = 21 × 13.
- **Elle 2:** 201 × 104 = 20904 → 2 | 09 | 04 → 2x² + 9x + 4.
- **Elle 3:** 302 × 201 = 60702 → 6 | 07 | 02 → 6x² + 7x + 2.
- **Elle 4:** 10203 × 101 = 1030503 → 1 | 03 | 05 | 03 → x³ + 3x² + 5x + 3.
- **Elle 5:** (2x + 3)(x + 4) = 2x² + 11x + 12. 11 ve 12, 10'dan büyük; elde oluştuğu için 322'nin basamakları (3, 2, 2) katsayılarla aynı değil.
- **S1.1:** Bütün katsayılar (1, 5, 6) 10'dan küçüktü, elde oluşmadı.
- **S1.2:** Polinomlarda x yerine büyük bir taban koyup tek bir sayı çarpımı yapmak ve sonucu dilimlere ayırarak çarpımın katsayılarını okumak.
- **S1.3:** a polinomunda x yerine B tabanı konunca elde edilen tek büyük sayı.
- **S1.4:** Bilgisayar ikilik çalışır; 2^ℓ tabanında her dilim tam ℓ bitlik bir parçadır ve kesmesi çok kolaydır.

### Gün 2

- **Elle 1:** 16 × 19 = 304; gerçek katsayılar 1, 15, 54 olduğu için okunamaz (elde). Taban 100: 106 × 109 = 11554 → 1 | 15 | 54 → x² + 15x + 54.
- **Elle 2:** 199 × 104 = 20696. 96 ≥ 50 → −4; (20696 + 4) / 100 = 207 → 7; (207 − 7) / 100 = 2 → 2. Sonuç 2x² + 7x − 4.
- **Elle 3:** 7 ≥ 5 → 7 − 10 = −3; (37 + 3) / 10 = 4. Yani 37 = 4·10 − 3.
- **Elle 4:** x² katsayısı af + be + cd, üç çarpımın toplamı; her biri en fazla 81, toplam en fazla 243. Taban en az 244. Bu, Teorem 1'in küçük kopyası: terim sayısı × en büyük tek çarpım.
- **Python sürprizi:** Taban 100'de dengeli okuma −50…49'u tutar; 56 sığmaz ve −44 diye okunur. Dengeli okumada taban, en büyük katsayının iki katından büyük olmalı. İkilikte bu "bir bit fazla" demek.
- **S2.1:** Tabanı aşan katsayı fazlasını bir üst basamağa aktarır; orada başka bir katsayıyla toplanır ve ikisi karışır.
- **S2.2:** En büyük katsayı 162 (99 × 99'da 9·9 + 9·9). 163 her zaman büyüktür; 162 tabanında 99 × 99'un ortadaki katsayısı bir dilime sığmaz.
- **S2.3:** −50'den 49'a kadar.
- **S2.4:** 94 ≥ 50; 94 = 100 − 6, yani katsayı −6 ve üst basamaktan 1 ödünç alınmış.

### Gün 3

- **Elle 1:** 7 = 111 → 3; 16 = 10000 → 5; 100 = 1100100 → 7; 1000 = 1111101000 → 10.
- **Elle 2:** 3·4·2 = 24; bitlen(24) = 5, ℓ_min = 6. 5 bitlik dengeli dilim −16…15'i tutar; bütün a = 4, bütün s = 2 seçilince ortadaki 24 sığmaz.
- **Elle 3:** 1664·3 = 4992; 4992·256 = 1.277.952; 1.048.576 ≤ 1.277.952 < 2.097.152.
- **Elle 4:** 2.555.904; 2^21 = 2.097.152 ile 2^22 = 4.194.304 arasında; bitlen 22, ℓ_min = 23.
- **Elle 5:** 5632 ve 8192 bit; 1 − 5632/8192 = 0,3125, yaklaşık %31 küçülme.
- **Python sorusu:** Taşan katsayı yanlış okununca ödünç de yanlış olur ve hata yanındaki dilimlere yayılır.
- **S3.1:** Dengeli dilimde bir bit işarete gider; büyüklük için ℓ − 1 bit kalır.
- **S3.2:** n = bir katsayıda toplanabilecek en fazla terim (256); A = büyük polinomun katsayı sınırı (1664); η = gizli polinomun katsayı sınırı (3 ya da 2).
- **S3.3:** i + j = k olan çiftlerde i'yi seçince j belli olur; i en fazla 256 farklı değer alır.
- **S3.4:** 851.968, 2^19 ile 2^20 arasında; bitlen 20, +1 = 21.
- **S3.5:** Çarpımlar toplanıp bir kez açılınca 23 bit gerekir; 24 bit = 3 bayt, bilgisayarda bayt bayt hızlı açılır.
- **S3.6:** 32'den 23'e inişin sebebi küçük s'yi kullanmak; merkezlemenin kendi katkısı 23'ten 22'ye, 1 bit.

### Gün 4

- **Elle 1:** −1, −1629, 1664, −1329.
- **Elle 2:** x⁴ + x³ + x² + x = x³ + x² + x − 1.
- **Elle 3:** v = 81 + 1 + 0 = 82; w = 82 − 78 = 4; 0'a yakın, m = 0.
- **Elle 4:** Gürültü (e·r + e₂ − s·e₁) büyür ve mesaj yanlış okunabilir. Kronecker'de η büyür, n·A·η büyür, daha çok bit gerekir.
- **Python sorusu:** s = 30 ile m = 0 için w = 32 (49'a daha yakın) ve m = 1 için w = 81 (0'a daha yakın) çıkar; iki bit de yanlış çözülür.
- **S4.1:** q = 3329'da merkezlenmiş gösterim −1664…1664; 1664 = (3329 − 1)/2.
- **S4.2:** Gizli polinomun katsayılarının en büyük mutlak değeri; ML-KEM-512'de 3.
- **S4.3:** Büyük × küçük polinom çarpımları (a·s, a·r, b·r, s·u); standartta bunlar NTT ile yapılır.
- **S4.4:** Bir sayıyı 0…q − 1 yerine sıfıra en yakın temsilcisiyle yazmak.
- **S4.5:** Hayır. NIST standardına ve kaynaklara dayanıyorsun.

### Gün 5

- **Elle 1:** ‖s‖₁ = 3. a = [0, 5, −5, 5]. c_3 = 0·0 + 5·1 + (−5)·(−1) + 5·1 = 15 = 5·3.
- **Elle 2:** ℓ = 18: 131.072 / 1664 = 78,8 → 79. ℓ = 19: 262.144 / 1664 = 157,5 → 158. ℓ = 21: 1.048.576 / 1664 = 630,2 → 631. Tablo 13 ile aynı.
- **Elle 3:** 19 bitte 300 ≥ 158, bozulur. 20 bitte 300 < 316, bozulmaz.
- **Elle 4:** Eşik 1261, ‖s‖₁ en fazla 256·3 = 768; 768 < 1261.
- **S5.1:** Yeterli: o genişlik her girdide doğru (Teorem 1). En küçük: bir eksiği en az bir girdide bozulur (Önerme 1). İkisi birlikte 22'nin en küçük yeterli genişlik olduğunu gösterir.
- **S5.2:** Rastgele girdide katsayılar ±19.000 civarında, sınır 1,28 milyon; rastgele girdi sınıra yaklaşmaz.
- **S5.3:** s'nin katsayılarının mutlak değerleri toplamı.
- **S5.4:** Hayır. Girdi s bilinerek kuruldu; ML-KEM'in kapsül açmadaki kontrolü elle kurulmuş metni reddeder; bilgi sızması için ölçülmemiş bir yan kanal gerekir.

### Gün 6

- **Elle 1:** 0,0301; model 0,0306 aralığın içinde.
- **Elle 2:** Yaklaşık 1,74 kat.
- **Elle 3:** Yaklaşık 1,32; Kronecker yolu %32 daha yavaş.
- **Elle 4:** %95 güvenle oran 3/1000'in (%0,3) altında; daha fazlasını söylemez.
- **Elle 5:** 10 kez. Hayır, bu kadar sapma şansla olabilir.
- **Python sorusu:** 70.000 civarı 17 bit, işaretle 18 bit; raporla uyumlu. Sınır 21 bit, işaretle 22.
- **S6.1:** Nadir bir hata az sayıda denemede hiç görülmeyebilir; sıfır hata sadece oranın üst sınırını verir. Ayrıca rastgele girdi sınıra yakın değil.
- **S6.2:** Ölçülen orana bakarak gerçek oranın büyük ihtimalle (%95) bulunduğu aralık.
- **S6.3:** Seyrek hatada (oran 0,15'in altı) 8/8 aralıkta; sık hatada (0,7'nin üstü) 6/6'da 0,3–1,6 yüzde puan fazla tahmin.
- **S6.4:** Paketleme ve açma kazancı yutuyor; standartla aynı çıktı için ek NTT dönüşümleri de var.
- **S6.5:** Pozitif ve negatif terimler birbirini götürür; toplam çan eğrisine benzer, uçlar çok nadirdir.

### Jüri soruları: iyi cevapta olması gerekenler

- **J1:** Sayı = polinom fikri, x yerine taban, tek çarpım, dilimlere ayırma; somut bir örnek (102 × 103).
- **J2:** 256 terim × 4992 = 1.277.952; 2^20 ile 2^21 arasında; işaret biti; 21 bitte bozulan somut girdi (bütün a = 1664, bütün s = 3).
- **J3:** Fikir eski (Kronecker 1882; Albrecht ve ark. 2019 benzer bir sınır verdi). Katkı: FIPS 203 sayılarıyla tam hesap, bir bit eksiğinde karşı örnek, deneylerle sınama, H4 eşiği. "İlk biz bulduk" deme.
- **J4:** 32 → 22 görünür ama adil karşılaştırmada 23 → 22, yani 1 bit; kazancın çoğu s'nin küçüklüğünden.
- **J5:** Hayır. Büyük sayı çarpımı 2,05 kat hızlandı, ama uçtan uca standart yol daha hızlı; ölçümler Python'da; RSA çarpıcılı donanımda ölçülmedi.
- **J6:** Sıfır hata yalnızca oranın üst sınırı; doğruluk ispattan, en kötü girdi testinden ve NIST test vektörlerinden geliyor.
- **J7:** Tipik durum ile en kötü durum arasındaki 4–5 biti açıklıyor; geçiş bölgesini doğru buluyor; sık hatada biraz fazla tahmin ediyor; olası sebep dilimlerin bağımsız sayılması.
- **J8:** Hayır, çarpım düzeyinde bir gözlem; girdi s bilinerek kuruldu; kapsül açma kontrolü var; sızıntı ölçülmedi. Asıl mesaj: genişlik ispatla seçilmeli.
- **J9:** Hayır; NIST standardı ve kaynaklar.
- **J10:** Dürüst ve somut ol: neyi AI ile yaptın, neyi kendin yaptın ve denetledin. Raporun "Yapay zekâ kullanımı" paragrafında yazanla söylediğin aynı olmalı. En güçlü kanıt, matematiği o an kendin anlatabilmen.
- **J11:** NTT donanımı olmayıp RSA için büyük sayı çarpıcısı olan cihazlar (örneğin akıllı kartlar; Albrecht ve ark., Bos ve ark.); en kötü girdi testi bu tür uygulamaları yazanlar için. Bu cihazlarda ölçüm yapılmadığını da söyle.

