/*
 * TÜBİTAK 2204-A — Deney E7: ESP32'nin donanım büyük sayı çarpıcısı ile Kronecker ikamesi
 * ==========================================================================================
 *
 * NE ÖLÇÜYORUZ?
 *   ML-KEM'deki gibi 256 katsayılı iki polinomu (mod q = 3329, X^256 = -1) iki yolla çarpıyoruz:
 *
 *   (a) Okul yöntemi: her katsayıyı her katsayıyla tek tek çarp (256 x 256 = 65.536 çarpma).
 *
 *   (b) Kronecker ikamesi: polinomda X yerine 2^24 koy. Böylece her polinom TEK bir büyük
 *       tamsayı olur (256 katsayı x 24 bit = 6144 bitlik sayı). İki büyük sayıyı BİR kere
 *       çarp, sonucu tekrar 24 bitlik dilimlere böl, dilimler çarpım polinomunun katsayılarıdır.
 *       Büyük sayı çarpımını ESP32'nin içindeki RSA donanım çarpıcısı yapar (mbedtls kütüphanesi
 *       üzerinden). Soru şu: bu donanım çarpıcı, Kronecker yolunu okul yönteminden hızlı yapar mı?
 *
 * NEDEN 24 BİT?
 *   Teorem 1: katsayılar sıfır etrafında ([-1664, 1664] ve [-η, η]) tutulursa en az
 *   bitlen(256 * 1664 * 3) + 1 = 22 bit yeter. 24 seçtik çünkü 24 bit = tam 3 bayt; paketleme
 *   ve açma bayt bayt yapılabiliyor, bit kaydırmaya gerek kalmıyor.
 *
 * NE YAZDIRIYOR?
 *   1) Doğruluk: 100 rastgele girdi + 3 en kötü durum girdisi. Her birinde iki yöntemin
 *      256 katsayısı birebir aynı mı?
 *   2) Süre (100 tekrar ortalaması): okul yöntemi, Kronecker'in toplamı, ve Kronecker'in
 *      parçaları ayrı ayrı (paketleme / yalnız büyük sayı çarpımı / açma + mod q).
 *
 * Kart: ESP32-D0WD-V3, Arduino IDE ile yüklenir. Seri Monitör hızı 115200.
 */

#include <Arduino.h>
#include "sdkconfig.h"           // CONFIG_MBEDTLS_HARDWARE_MPI ayarını okumak için
#include "mbedtls/bignum.h"      // büyük tamsayı (MPI) işlemleri
#include "soc/rtc_cntl_reg.h"    // düşük voltaj sıfırlamasını kapatmak için (E6 ile aynı)

// ---------------- Parametreler ----------------
#define N        256     // katsayı sayısı (ML-KEM)
#define Q        3329    // modül (ML-KEM)
#define A_MAX    1664    // büyük polinomun katsayıları [-1664, 1664] aralığında: (q-1)/2
#define ETA      3       // küçük (gizli) polinomun katsayıları [-3, 3] (ML-KEM-512, en kötü durum)
#define L        24      // dilim genişliği (bit). Teori en az 22 diyor.
#define BAYT     (L / 8) // bir dilim kaç bayt: 3
#define CPU_MHZ  80      // E6 ile aynı saat hızı (karşılaştırılabilir olsun diye)
#define TEKRAR   100     // süre ölçümünde kaç kez tekrar edilecek
#define DOGRULAMA_SAYISI 100  // kaç rastgele girdiyle doğruluk denenecek

// ---------------- Diziler ----------------
int16_t a[N];            // büyük polinom
int16_t s[N];            // küçük (gizli) polinom
int16_t sonuc_okul[N];   // okul yönteminin sonucu (0..3328)
int16_t sonuc_kron[N];   // Kronecker yönteminin sonucu (0..3328)

// Paketleme için bayt tamponları. Her katsayı 3 bayt yer kaplar.
// Negatif katsayıları kolay paketlemek için polinomu ikiye ayırıyoruz:
//   "artı" sayısı: yalnız pozitif katsayılar, "eksi" sayısı: negatiflerin mutlak değerleri.
//   Polinomun sayısı = artı - eksi.
uint8_t arti_bayt[N * BAYT];
uint8_t eksi_bayt[N * BAYT];
uint8_t carpim_bayt[2 * N * BAYT];  // çarpım sayısı en fazla 2 x 6144 bit = 1536 bayt
int32_t c[2 * N];                   // açılmış çarpım katsayıları (511 tane + sonda bir 0)

// mbedtls büyük sayı değişkenleri (bir kere hazırlanıp hep yeniden kullanılır)
mbedtls_mpi ARTI, EKSI, A_SAYI, S_SAYI, C_SAYI;

int mbedtls_hata = 0;  // mbedtls bir hata döndürürse burada saklanır

// Çevrim sayılarını toplamak için (her parça ayrı)
struct Sureler {
  uint64_t paketleme;
  uint64_t carpma;
  uint64_t acma;
  uint64_t toplam;
};

// Bir tamsayıyı 0..q-1 aralığına getir (negatif sayılar için de doğru çalışır)
static inline int16_t mod_q(int32_t x) {
  int32_t r = x % Q;
  if (r < 0) r += Q;
  return (int16_t)r;
}

// =====================================================================
// (a) OKUL YÖNTEMİ
// =====================================================================
void okul_yontemi(const int16_t *x, const int16_t *y, int16_t *sonuc) {
  int32_t ara[2 * N] = {0};  // 511 ara katsayı (+1 boş)
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
      ara[i + j] += (int32_t)x[i] * y[j];
    }
  }
  // X^256 = -1 olduğu için k+256. katsayı k. katsayıdan çıkarılır
  for (int k = 0; k < N; k++) {
    sonuc[k] = mod_q(ara[k] - ara[k + N]);
  }
}

// =====================================================================
// (b) KRONECKER + DONANIM MPI
// =====================================================================

// Polinomu büyük sayıya çevir: sayı = f[0] + f[1]*2^24 + f[2]*2^48 + ...
// Her katsayı 3 bayta yazılır (küçük bayt önce: "little endian").
void paketle(const int16_t *f, mbedtls_mpi *sayi) {
  for (int i = 0; i < N; i++) {
    int32_t v = f[i];
    uint32_t arti = (v > 0) ? v : 0;
    uint32_t eksi = (v < 0) ? -v : 0;
    arti_bayt[BAYT * i + 0] = arti & 0xFF;
    arti_bayt[BAYT * i + 1] = (arti >> 8) & 0xFF;
    arti_bayt[BAYT * i + 2] = (arti >> 16) & 0xFF;
    eksi_bayt[BAYT * i + 0] = eksi & 0xFF;
    eksi_bayt[BAYT * i + 1] = (eksi >> 8) & 0xFF;
    eksi_bayt[BAYT * i + 2] = (eksi >> 16) & 0xFF;
  }
  mbedtls_hata |= mbedtls_mpi_read_binary_le(&ARTI, arti_bayt, sizeof(arti_bayt));
  mbedtls_hata |= mbedtls_mpi_read_binary_le(&EKSI, eksi_bayt, sizeof(eksi_bayt));
  mbedtls_hata |= mbedtls_mpi_sub_mpi(sayi, &ARTI, &EKSI);  // sayi = artı - eksi
}

// Çarpım sayısını 24 bitlik dilimlere böl (Lemma 1'deki açma algoritması).
// Dilim 2^23'ten büyükse aslında negatif bir katsayıdır: 2^24 çıkar ve bir sonraki dilime
// 1 "elde" ekle (çünkü o negatif sayı, bir üst dilimden 1 ödünç almıştı).
void ac(const mbedtls_mpi *sayi) {
  int negatif = (mbedtls_mpi_cmp_int(sayi, 0) < 0);  // sayının işareti
  // mbedtls sayının mutlak değerini yazar
  mbedtls_hata |= mbedtls_mpi_write_binary_le(sayi, carpim_bayt, sizeof(carpim_bayt));

  const int32_t YARIM = 1L << (L - 1);  // 2^23
  const int32_t TAM = 1L << L;          // 2^24
  int32_t elde = 0;
  for (int k = 0; k < 2 * N - 1; k++) {
    int32_t d = (int32_t)carpim_bayt[BAYT * k]
              | ((int32_t)carpim_bayt[BAYT * k + 1] << 8)
              | ((int32_t)carpim_bayt[BAYT * k + 2] << 16);
    d += elde;
    if (d >= YARIM) {
      d -= TAM;
      elde = 1;
    } else {
      elde = 0;
    }
    c[k] = negatif ? -d : d;  // mutlak değeri açtık; sayı negatifse işareti geri koy
  }
  c[2 * N - 1] = 0;
}

void kronecker_carp(const int16_t *x, const int16_t *y, int16_t *sonuc, Sureler *t) {
  uint32_t t0 = ESP.getCycleCount();

  // 1) Paketleme: iki polinom -> iki büyük sayı
  paketle(x, &A_SAYI);
  paketle(y, &S_SAYI);
  uint32_t t1 = ESP.getCycleCount();

  // 2) TEK büyük sayı çarpımı (donanım açıksa RSA çarpıcısında yapılır)
  mbedtls_hata |= mbedtls_mpi_mul_mpi(&C_SAYI, &A_SAYI, &S_SAYI);
  uint32_t t2 = ESP.getCycleCount();

  // 3) Açma: büyük sayı -> 511 katsayı, sonra X^256 = -1 ve mod q
  ac(&C_SAYI);
  for (int k = 0; k < N; k++) {
    sonuc[k] = mod_q(c[k] - c[k + N]);
  }
  uint32_t t3 = ESP.getCycleCount();

  if (t != NULL) {
    t->paketleme += (uint32_t)(t1 - t0);
    t->carpma    += (uint32_t)(t2 - t1);
    t->acma      += (uint32_t)(t3 - t2);
    t->toplam    += (uint32_t)(t3 - t0);
  }
}

// =====================================================================
// Yardımcılar
// =====================================================================
void rastgele_girdi() {
  for (int i = 0; i < N; i++) {
    a[i] = (int16_t)random(-A_MAX, A_MAX + 1);  // [-1664, 1664]
    s[i] = (int16_t)random(-ETA, ETA + 1);      // [-3, 3]
  }
}

void sabit_girdi(int16_t a_degeri, int16_t s_degeri) {
  for (int i = 0; i < N; i++) {
    a[i] = a_degeri;
    s[i] = s_degeri;
  }
}

// İki yöntemi aynı girdide çalıştır, sonuçlar aynı mı?
bool ayni_mi() {
  okul_yontemi(a, s, sonuc_okul);
  kronecker_carp(a, s, sonuc_kron, NULL);
  for (int i = 0; i < N; i++) {
    if (sonuc_okul[i] != sonuc_kron[i]) return false;
  }
  return true;
}

float cevrim_to_us(float cevrim) {
  return cevrim / (float)getCpuFrequencyMhz();
}

// =====================================================================
void setup() {
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);  // E6'daki gibi: USB beslemede sıfırlanmasın
  setCpuFrequencyMhz(CPU_MHZ);

  Serial.begin(115200);
  delay(2000);

  Serial.println();
  Serial.println("==========================================================");
  Serial.println(" TUBITAK 2204-A  E7: Kronecker + ESP32 donanim MPI carpimi");
  Serial.println("==========================================================");
  Serial.printf("CPU frekansi      : %u MHz\n", (unsigned)getCpuFrequencyMhz());
  Serial.printf("Parametreler      : n=%d, q=%d, eta=%d, l=%d bit, tekrar=%d\n", N, Q, ETA, L, TEKRAR);
#ifdef CONFIG_MBEDTLS_HARDWARE_MPI
  Serial.println("Donanim MPI       : ACIK (CONFIG_MBEDTLS_HARDWARE_MPI)");
#else
  Serial.println("Donanim MPI       : KAPALI (yazilim mbedtls kullaniliyor!)");
#endif

  mbedtls_mpi_init(&ARTI);
  mbedtls_mpi_init(&EKSI);
  mbedtls_mpi_init(&A_SAYI);
  mbedtls_mpi_init(&S_SAYI);
  mbedtls_mpi_init(&C_SAYI);

  randomSeed(2204);  // her çalıştırmada aynı rastgele girdiler gelsin

  // ---------------- 1) DOĞRULUK ----------------
  int dogru = 0;
  for (int d = 0; d < DOGRULAMA_SAYISI; d++) {
    rastgele_girdi();
    if (ayni_mi()) dogru++;
  }
  // En kötü durumlar: katsayıların hepsi sınırda (Teorem 1'deki en büyük toplam)
  int kotu_dogru = 0;
  sabit_girdi(A_MAX, ETA);    if (ayni_mi()) kotu_dogru++;   // en büyük pozitif katsayılar
  sabit_girdi(A_MAX, -ETA);   if (ayni_mi()) kotu_dogru++;   // en büyük negatif katsayılar
  sabit_girdi(-A_MAX, -ETA);  if (ayni_mi()) kotu_dogru++;   // iki negatif çarpılınca pozitif

  Serial.println("------------------------ DOGRULUK ------------------------");
  Serial.printf("Rastgele girdi    : %d / %d esit\n", dogru, DOGRULAMA_SAYISI);
  Serial.printf("En kotu durum     : %d / 3 esit\n", kotu_dogru);
  Serial.printf("mbedtls hatasi    : %s\n", mbedtls_hata == 0 ? "yok" : "VAR!");

  // ---------------- 2) SÜRE ----------------
  rastgele_girdi();
  // Isınma: ilk çağrıda mbedtls bellek ayırır, bunu ölçüme katmıyoruz
  okul_yontemi(a, s, sonuc_okul);
  kronecker_carp(a, s, sonuc_kron, NULL);

  Serial.printf("Sayi boyutlari    : A=%u bit, S=%u bit, carpim=%u bit\n",
                (unsigned)mbedtls_mpi_bitlen(&A_SAYI), (unsigned)mbedtls_mpi_bitlen(&S_SAYI),
                (unsigned)mbedtls_mpi_bitlen(&C_SAYI));

  uint64_t okul_toplam = 0;
  for (int r = 0; r < TEKRAR; r++) {
    uint32_t t0 = ESP.getCycleCount();
    okul_yontemi(a, s, sonuc_okul);
    uint32_t t1 = ESP.getCycleCount();
    okul_toplam += (uint32_t)(t1 - t0);
  }

  Sureler k = {0, 0, 0, 0};
  for (int r = 0; r < TEKRAR; r++) {
    kronecker_carp(a, s, sonuc_kron, &k);
  }

  float okul   = (float)okul_toplam / TEKRAR;
  float paket  = (float)k.paketleme / TEKRAR;
  float carpma = (float)k.carpma / TEKRAR;
  float acma   = (float)k.acma / TEKRAR;
  float kron   = (float)k.toplam / TEKRAR;

  Serial.println("---------------- SURE (100 tekrar ortalamasi) ------------");
  Serial.printf("(a) Okul yontemi            : %10.0f cevrim  %9.1f us\n", okul, cevrim_to_us(okul));
  Serial.printf("(b) Kronecker TOPLAM        : %10.0f cevrim  %9.1f us\n", kron, cevrim_to_us(kron));
  Serial.printf("    - paketleme (2 polinom) : %10.0f cevrim  %9.1f us\n", paket, cevrim_to_us(paket));
  Serial.printf("    - yalniz MPI carpimi    : %10.0f cevrim  %9.1f us\n", carpma, cevrim_to_us(carpma));
  Serial.printf("    - acma + mod q          : %10.0f cevrim  %9.1f us\n", acma, cevrim_to_us(acma));
  Serial.println("----------------------------------------------------------");
  Serial.printf("Hiz orani (okul / Kronecker toplam) : %.2fx\n", okul / kron);
  Serial.printf("Hiz orani (okul / yalniz carpma)    : %.2fx\n", okul / carpma);
  Serial.println("(1'den buyukse Kronecker daha hizli, kucukse okul yontemi daha hizli)");
  Serial.println("----------------------------------------------------------");
  // Tabloya kolay kopyalamak için tek satır (cevrim sayıları)
  Serial.printf("CSV,%u,%d,%.0f,%.0f,%.0f,%.0f,%.0f,%d,%d\n", (unsigned)getCpuFrequencyMhz(), L,
                okul, kron, paket, carpma, acma, dogru, kotu_dogru);
  Serial.println("==========================================================");
}

void loop() {
  delay(5000);
}
