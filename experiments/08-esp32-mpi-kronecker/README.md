# E7 (opsiyonel) — Kronecker ikamesi + ESP32 donanım büyük sayı çarpıcısı

**Soru:** ESP32'nin içindeki RSA donanım çarpıcısı (mbedtls `mbedtls_mpi_mul_mpi`, donanım
hızlandırma açık), Kronecker yolunu okul yönteminden hızlı yapar mı?

E6 (`07-esp32-donanim`) büyük tamsayı paketlemesi yapmıyordu; aynı okul yöntemini iki farklı
sırayla hesaplıyordu. Bu deney gerçek Kronecker ikamesini kartta ölçer:

| Ölçülen | Açıklama |
|---|---|
| (a) Okul yöntemi | 256 × 256 katsayı çarpımı, X²⁵⁶ = −1, mod q |
| (b) Kronecker toplam | paketleme + tek büyük sayı çarpımı + açma + mod q |
| ↳ paketleme | iki polinom → iki 6144 bitlik sayı (her katsayı 3 bayt) |
| ↳ yalnız MPI çarpımı | `mbedtls_mpi_mul_mpi`, ESP32 RSA donanımında |
| ↳ açma + mod q | 511 dilim (Lemma 1 algoritması), X²⁵⁶ = −1, mod q |

Parametreler: n = 256, q = 3329, büyük polinom [−1664, 1664], küçük polinom [−3, 3] (η = 3,
en kötü durum), ℓ = 24 bit (Teorem 1'in alt sınırı 22; 24 bayt hizalı olduğu için seçildi),
80 MHz (E6 ile aynı), 100 tekrar ortalaması.

Doğruluk: 100 rastgele girdi + 3 en kötü durum girdisinde (bütün katsayılar sınırda) iki yöntemin
256 katsayısı karşılaştırılır.

## Kart üzerinde çalıştırma (Arduino IDE)

E6'yı yüklediğin Arduino IDE ve ESP32 kart paketi yeterli. Kod, ESP32 Arduino çekirdeği 3.3.13
ile derlenip denendi (yer: %21 flash, %9 RAM).

1. Bu dalı bilgisayarına al. Depo klasöründe terminalde:
   ```
   git fetch origin
   git checkout claude/project-thread-7usmge
   ```
   (Git kullanmıyorsan: GitHub'da bu dalı seç → **Code → Download ZIP**.)
2. Arduino IDE → **Dosya → Aç** →
   `experiments/08-esp32-mpi-kronecker/esp32_mpi_kronecker/esp32_mpi_kronecker.ino`
3. **Araçlar → Kart → esp32 → ESP32 Dev Module**
4. Kartı USB ile tak. **Araçlar → Port** → kartın portu (Windows'ta `COM3` gibi, Linux'ta `/dev/ttyUSB0`).
5. **Yükle** (sağ ok düğmesi). Alt pencerede `Connecting....` yazıp takılırsa kart üzerindeki
   **BOOT** tuşunu basılı tut, yükleme başlayınca bırak.
6. **Araçlar → Seri Monitör**, sağ üstte hızı **115200 baud** yap.
7. Kartta **EN** (veya RST) tuşuna bir kez bas. Birkaç saniye içinde sonuç tablosu gelir.
   Tamamını kopyalayıp `sonuc.md` dosyasına (veya sohbete) yapıştır.

### Komut satırıyla (isteğe bağlı, arduino-cli)

```
arduino-cli compile -b esp32:esp32:esp32 experiments/08-esp32-mpi-kronecker/esp32_mpi_kronecker
arduino-cli upload  -b esp32:esp32:esp32 -p COM3 experiments/08-esp32-mpi-kronecker/esp32_mpi_kronecker
arduino-cli monitor -p COM3 -c baudrate=115200
```

## Çıktıyı okuma

- `Donanim MPI : ACIK` olmalı. `KAPALI` yazarsa çarpım yazılımla yapılmıştır, sonuç donanım
  hakkında bir şey söylemez.
- `Rastgele girdi : 100 / 100` ve `En kotu durum : 3 / 3` olmalı; değilse süreler geçersizdir.
- `Hiz orani` 1'den büyükse Kronecker daha hızlı, küçükse okul yöntemi daha hızlı.
  İki oran var: toplam (paketleme ve açma dahil, asıl adil karşılaştırma) ve yalnız çarpma.
- `CSV,...` satırı tablo için: MHz, ℓ, okul, Kronecker toplam, paketleme, çarpma, açma (çevrim),
  doğru rastgele sayısı, doğru en kötü durum sayısı.

## Bilinen sınırlar

- ESP32'nin RSA donanımı tek seferde en fazla 4096 bitlik sayılarla çalışır. Bizim sayılar
  6144 bit olduğundan mbedtls çarpımı otomatik olarak parçalara bölüp donanımda birkaç kez yapar.
  Bu, ölçülen sürenin içindedir.
- Süre, işlemci çevrim sayacıyla ölçülür; enerji ve gerçek bellek kullanımı ölçülmez.
- Okul yöntemi sade C'dir (E6 ile aynı); NTT ile karşılaştırma bu deneyin kapsamı dışındadır.
