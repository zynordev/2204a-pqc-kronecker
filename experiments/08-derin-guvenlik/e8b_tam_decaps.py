"""E8b — H4'ü tam ML-KEM.Decaps üzerinde sınama (FO dönüşümü ve örtük reddetme ile).

Soru: Dar ℓ'de çarpım taşarsa Decaps'ın çıktısı ne olur? Dışarıdan gözlenebilir bir "kehanet" (oracle) var mı?

B1  E4'teki elle kurulmuş şifreli metin (s'in işaretleri bilinerek, 10 bit sıkıştırmadan geçen uç değerler).
    Dar ℓ ve doğru ℓ ile Decaps çalıştırılır; iç mesaj m' ve dönen anahtar karşılaştırılır.
B2  Dürüst şifreli metinler (standart Encaps ile). Dar ℓ'de Decaps'ın yanlış anahtar döndürme oranı.
    Ek olarak "hata artırma" (failure boosting): saldırgan çok sayıda dürüst şifreli metin üretip
    yalnızca ‖u‖₂ büyük olanları gönderirse hata oranı artar mı?

Kullanım: PYTHONPATH=src python experiments/08-derin-guvenlik/e8b_tam_decaps.py
"""

import platform
import random

from pqc import kpke, mlkem
from pqc.kodlama import byte_decode, byte_encode, decompress
from pqc.kpke_kronecker import KroneckerPKE
from pqc.kronecker import Varyant, merkezle
from pqc.ntt import ntt, ntt_ters
from pqc.ozetler import J
from pqc.parametreler import ML_KEM_512, ML_KEM_768, N, Q

TOHUM = 20261213


class KusurluKroneckerPKE(KroneckerPKE):
    """Deney amaçlı: genişlik kontrolünü kapatır (E4'teki ile aynı)."""

    def _kontrol(self, p):
        pass


def dar(l: int) -> KusurluKroneckerPKE:
    # PQC-Drop motoruyla aynı yapı (işaretli, X^n+1 indirgemesi tamsayıda), yalnızca ℓ farklı.
    return KusurluKroneckerPKE(Varyant(f"isaretli{l}-negmod", l=l, isaretli=True, negasiklik_mod=True))


def s_coz(dk_pke: bytes, k: int):
    return [ntt_ters(byte_decode(dk_pke[384 * j : 384 * (j + 1)], 12)) for j in range(k)]


def s0_buyut(dk: bytes, hedef: int, rng) -> bytes:
    """E4.2'deki gibi: s0'ın normunu yapay olarak hedefe çıkarır (gerçek anahtarlarda bu normlar oluşmaz)."""
    s0 = [merkezle(x) for x in s_coz(dk, 1)[0]]
    mevcut = sum(abs(x) for x in s0)
    adaylar = [i for i in range(N) if abs(s0[i]) < 3]
    rng.shuffle(adaylar)
    for i in adaylar:
        if mevcut >= hedef:
            break
        mevcut += 3 - abs(s0[i])
        s0[i] = 3 if s0[i] >= 0 else -3
    return byte_encode(ntt([x % Q for x in s0]), 12) + dk[384:]


def b1(rng, anahtar_sayisi=40):
    p = ML_KEM_512
    print("\n== B1: Elle kurulmuş şifreli metin, tam Decaps (ML-KEM-512)")
    print(
        "   ℓ  | anahtar | iç m' bozuldu | Decaps çıktısı = J(z‖c) (sahte) | dar ℓ çıktısı = doğru ℓ çıktısı"
    )
    satirlar = []
    for l in (18, 19, 20, 22):
        say = {"anahtar": 0, "m_bozuk": 0, "sahte": 0, "ayni": 0}
        for i in range(anahtar_sayisi):
            _ek, dk = mlkem.keygen_internal(rng.randbytes(32), rng.randbytes(32), p)
            dk_pke = dk[: 384 * p.k]
            if i % 2:  # yarısı eşiğin (ℓ=20 için ‖s0‖₁ ≥ 316) üstüne yapay olarak çıkarılır
                dk_pke = s0_buyut(dk_pke, 340, rng)
                dk = dk_pke + dk[384 * p.k :]
            s0 = [merkezle(x) for x in s_coz(dk_pke, 1)[0]]
            # E4.2'deki girdi: y=511 → +1661, y=512 → −1664; işaretler s0'a göre seçilir.
            y0 = [511 if s0[N - 1 - j] >= 0 else 512 for j in range(N)]
            c1 = byte_encode(y0, p.du) + byte_encode([0] * N, p.du)
            c = c1 + byte_encode([0] * N, p.dv)
            z = dk[768 * p.k + 64 :]
            m_dogru = kpke.decrypt(dk_pke, c, p)
            m_dar = dar(l).decrypt(dk_pke, c, p)
            K_dogru = mlkem.decaps_internal(dk, c, p, kpke)
            K_dar = mlkem.decaps_internal(dk, c, p, dar(l))
            say["anahtar"] += 1
            say["m_bozuk"] += m_dar != m_dogru
            say["sahte"] += K_dar == J(z + c)
            say["ayni"] += K_dar == K_dogru
        print(f"  {l:3d} | {say['anahtar']:7d} | {say['m_bozuk']:13d} | {say['sahte']:31d} | {say['ayni']:d}")
        satirlar.append((l, say))
    return satirlar


def u_norm2(c: bytes, p) -> int:
    toplam = 0
    for j in range(p.k):
        parca = byte_decode(c[32 * p.du * j : 32 * p.du * (j + 1)], p.du)
        toplam += sum(merkezle(decompress(x, p.du)) ** 2 for x in parca)
    return toplam


def b2(rng, p, genislikler, anahtar_sayisi=10, sorgu=60, havuz_kat=15):
    print(f"\n== B2: Dürüst şifreli metinlerle Decaps hata oranı ({p.ad})")
    print(
        f"   ℓ  | rastgele seçilmiş c: hatalı / toplam | ‖u‖₂ en büyük %{100 / havuz_kat:.0f}'ten seçilmiş c: hatalı / toplam"
    )
    rast = {l: [0, 0] for l in genislikler}
    secili = {l: [0, 0] for l in genislikler}
    for _ in range(anahtar_sayisi):
        ek, dk = mlkem.keygen_internal(rng.randbytes(32), rng.randbytes(32), p)
        havuz = [mlkem.encaps_internal(ek, rng.randbytes(32), p) for _ in range(sorgu * havuz_kat)]
        rastgele = havuz[:sorgu]
        buyuk = sorted(havuz, key=lambda Kc: u_norm2(Kc[1], p), reverse=True)[:sorgu]
        for l in genislikler:
            pke = dar(l)
            for kume, sayac in ((rastgele, rast[l]), (buyuk, secili[l])):
                for K, c in kume:
                    sayac[0] += mlkem.decaps_internal(dk, c, p, pke) != K
                    sayac[1] += 1
    for l in genislikler:
        print(
            f"  {l:3d} | {rast[l][0]:6d} / {rast[l][1]:<6d}                     | {secili[l][0]:6d} / {secili[l][1]}"
        )
    return rast, secili


def main():
    rng = random.Random(TOHUM)
    print(f"# tohum={TOHUM} python={platform.python_version()} makine={platform.machine()}")
    b1(rng)
    b2(rng, ML_KEM_512, (14, 15, 16, 17, 18, 22))
    b2(rng, ML_KEM_768, (14, 15, 16, 17, 21), anahtar_sayisi=6)


if __name__ == "__main__":
    main()
