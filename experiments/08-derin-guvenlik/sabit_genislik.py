"""Sabit genişlikli paketleme prototipi (E8a için). Uygulamaya bağlı değildir; yalnızca deney içindir.

Sorun: paket(s) = Σ s_i·2^(iℓ) tamsayısının uzunluğu, s'in en üstteki sıfır katsayı sayısına göre kısalır.
CPython tamsayıları baştaki sıfır basamakları tutmaz (normalizasyon), bu yüzden çarpma ve mod alma süresi
bu uzunluğa bağlı olur.

Fikir ("nöbetçi bit"): T = 2^(nℓ+1) eklenir. |paket(s)| < 2^(nℓ) olduğundan paket(s) + T her zaman
(2^(nℓ), 3·2^(nℓ)) aralığındadır, yani basamak sayısı gizli s'ten bağımsızdır.
M = 2^(nℓ) + 1 modunda 2^(nℓ) ≡ −1 olduğundan U·T ≡ −2U olur; düzeltme yalnızca açık U'ya bağlıdır:
    U·paket(s) ≡ U·(paket(s) + T) + 2U   (mod M)
"""

from dataclasses import dataclass

from pqc.kronecker import Varyant, merkezle
from pqc.parametreler import N


@dataclass(frozen=True)
class SabitGenislikVaryant(Varyant):
    """Yalnızca isaretli + bayt + negasiklik_mod (PQC-Drop'un 'isaretli24-bayt-negmod' motoru) için."""

    def __post_init__(self):
        super().__post_init__()
        if not (self.isaretli and self.bayt and self.negasiklik_mod and not self.modul_toplami):
            raise ValueError("prototip yalnızca isaretli/bayt/negmod varyantını destekler")

    def ic_carpim(self, buyuk, kucuk, eta):
        l = self.l
        M = (1 << (N * l)) + 1
        T = 1 << (N * l + 1)
        buyuk = [[merkezle(x) for x in f] for f in buyuk]
        kucuk = [[merkezle(x) for x in f] for f in kucuk]
        if any(abs(x) > eta for f in kucuk for x in f):
            raise ValueError("küçük polinomun katsayısı [−η, η] dışında")
        genislik = l // 8
        sapma = (1 << (l - 1)) - 1
        # Sabit: T − sapma·(1 + 2^ℓ + 2^(2ℓ) + …). Ara sonuçta da kısa tamsayı oluşmasın diye
        # gizli baytlar doğrudan bu sabite eklenir: S = ham(s + sapma) + K = paket(s) + T.
        K = T - sapma * (((1 << (l * N)) - 1) // ((1 << l) - 1))
        birikim = 0
        for b, s in zip(buyuk, kucuk):
            U = self._paketle(b)  # açık (şifreli metinden gelir)
            ham = b"".join((c + sapma).to_bytes(genislik, "little") for c in s)
            S = int.from_bytes(ham, "little") + K  # gizli; basamak sayısı sabit
            birikim += (U * S + 2 * U) % M
        return self._coz(birikim)
