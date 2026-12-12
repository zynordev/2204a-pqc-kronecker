"""E8a — Zamanlama yan kanalı: paketlenen gizli tamsayının uzunluğu ve süreye etkisi.

Soru: Kronecker yolunda paket(s)'in uzunluğu gizli s'e bağlı mı, bu süreye yansıyor mu, ne kadar?
Karşılaştırma: standart NTT yolu ve sabit genişlikli prototip (sabit_genislik.py).

A1  Gerçek ML-KEM-768 anahtarlarında paket(s)'in basamak sayısı dağılımı (gözlenebilir bilgi ne kadar?)
A2  Tek terim çarpım + mod alma süresi, baştaki sıfır katsayı sayısına göre (mevcut / sabit genişlik)
A3  NTT yolundaki Python işlemlerinin de değere bağlı olduğu (negatif sayıda % örneği)
A4  Tam kapsül açma (Decaps) süresi: "baştaki sıfır yok" ve "çok" anahtar grupları, üç motor

Ölçümler aynı süreç içinde (yerel), çöp toplayıcı kapalı, sınıflar her turda karışık sırayla ölçülür.
Kullanım: PYTHONPATH=src python experiments/08-derin-guvenlik/e8a_zamanlama.py
"""

import gc
import math
import pathlib
import platform
import random
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sabit_genislik import SabitGenislikVaryant

from pqc import kpke, mlkem
from pqc.kodlama import byte_decode
from pqc.kpke_kronecker import KroneckerPKE
from pqc.kronecker import VARYANT, merkezle
from pqc.ntt import ntt_ters
from pqc.parametreler import ML_KEM_768, N, Q

TOHUM = 20261212
P = ML_KEM_768
MEVCUT = VARYANT["isaretli24-bayt-negmod"]  # PQC-Drop'un varsayılan motoru
SABIT = SabitGenislikVaryant("sabit24-bayt-negmod", l=24, isaretli=True, bayt=True, negasiklik_mod=True)


def basamak(x: int) -> int:
    """CPython'un tuttuğu 30 bitlik basamak sayısı (baştaki sıfırlar atılmış hâliyle)."""
    return max(1, (abs(x).bit_length() + 29) // 30)


def bastaki_sifir(s: list[int]) -> int:
    z = 0
    while z < N and s[N - 1 - z] == 0:
        z += 1
    return z


def gizli_s(dk: bytes, k: int) -> list[list[int]]:
    return [[merkezle(x) for x in ntt_ters(byte_decode(dk[384 * j : 384 * (j + 1)], 12))] for j in range(k)]


def anahtar(rng: random.Random):
    return mlkem.keygen_internal(rng.randbytes(32), rng.randbytes(32), P)


def ortanca_fark_ga(a, b, rng, tekrar=2000):
    """medyan(a) − medyan(b) ve bootstrap %95 güven aralığı (ns)."""
    a, b = np.asarray(a), np.asarray(b)
    g = np.random.default_rng(rng.randrange(1 << 30))
    f = [np.median(g.choice(a, a.size)) - np.median(g.choice(b, b.size)) for _ in range(tekrar)]
    return float(np.median(a) - np.median(b)), float(np.percentile(f, 2.5)), float(np.percentile(f, 97.5))


def a1(rng):
    print("\n== A1: Gerçek anahtarlarda paket(s) uzunluğu (ML-KEM-768, 500 anahtar × 3 polinom)")
    sifirlar, basamaklar = Counter(), Counter()
    for _ in range(500):
        _, dk = anahtar(rng)
        for s in gizli_s(dk, P.k):
            sifirlar[bastaki_sifir(s)] += 1
            basamaklar[basamak(MEVCUT._paketle(s))] += 1
    top = sum(basamaklar.values())
    H = -sum(c / top * math.log2(c / top) for c in basamaklar.values())
    print("  baştaki sıfır katsayı sayısı:", dict(sorted(sifirlar.items())))
    print("  paket(s) basamak sayısı     :", dict(sorted(basamaklar.items())))
    print(
        f"  basamak sayısının entropisi : {H:.2f} bit / polinom  (ML-KEM-768'de en çok ≈ {3 * H:.1f} bit / anahtar)"
    )
    print(
        f"  sabit genişlikte basamak    : {basamak(SABIT_paket_ornek(0))} ve {basamak(SABIT_paket_ornek(8))}"
        " (0 ve 8 baştaki sıfır)"
    )


def SABIT_paket_ornek(lz: int) -> int:
    s = [1] * N
    for i in range(lz):
        s[N - 1 - i] = 0
    return MEVCUT._paketle(s) + (1 << (N * 24 + 1))


def s_uret(rng, lz):
    s = [rng.choice([-2, -1, 0, 0, 0, 1, 1, 2]) for _ in range(N)]  # yaklaşık CBD(2)
    for i in range(lz):
        s[N - 1 - i] = 0
    s[N - 1 - lz] = rng.choice([-2, -1, 1, 2])
    return s


def a2(rng, tur=3000):
    print("\n== A2: Tek terim çarpım + mod alma süresi (ns, medyan) — baştaki sıfır sayısına göre")
    siniflar = [0, 1, 2, 3, 4, 6, 8]
    U = [[rng.randrange(Q) for _ in range(N)]]
    ornek = {lz: [[[x % Q for x in s_uret(rng, lz)]] for _ in range(16)] for lz in siniflar}
    sonuc = {}
    for v in (MEVCUT, SABIT):
        t = {lz: [] for lz in siniflar}
        gc.disable()
        for r in range(tur):
            sira = siniflar[:]
            rng.shuffle(sira)
            for lz in sira:
                s = ornek[lz][r % 16]
                t0 = time.perf_counter_ns()
                v.ic_carpim(U, s, 2)
                t[lz].append(time.perf_counter_ns() - t0)
        gc.enable()
        med = {lz: float(np.median(t[lz])) for lz in siniflar}
        egim = np.polyfit(siniflar, [med[lz] for lz in siniflar], 1)[0]
        fark = ortanca_fark_ga(t[0], t[4], rng)
        print(f"  {v.ad:24s} medyanlar: " + ", ".join(f"{lz}:{med[lz] / 1000:.1f}µs" for lz in siniflar))
        print(
            f"  {'':24s} eğim ≈ {egim:+.0f} ns / sıfır katsayı;  0'a karşı 4 sıfır farkı = {fark[0]:+.0f} ns"
            f" (%95 GA {fark[1]:+.0f} … {fark[2]:+.0f})"
        )
        sonuc[v.ad] = (med, egim, fark)
    return sonuc


def a3(rng, tur=200000):
    print("\n== A3: NTT yolunda da Python işlemleri değere bağlı: (a − b) % q, sonuç işaretine göre")
    pozitif = [(rng.randrange(1665, Q), rng.randrange(0, 1664)) for _ in range(64)]
    negatif = [(b, a) for a, b in pozitif]
    t = {"pozitif": [], "negatif": []}
    gc.disable()
    for r in range(tur):
        for ad, liste in (
            (("pozitif", pozitif), ("negatif", negatif))
            if r % 2
            else (
                ("negatif", negatif),
                ("pozitif", pozitif),
            )
        ):
            a, b = liste[r % 64]
            t0 = time.perf_counter_ns()
            (a - b) % Q
            t[ad].append(time.perf_counter_ns() - t0)
    gc.enable()
    fark = ortanca_fark_ga(t["negatif"], t["pozitif"], rng, 500)
    print(
        f"  medyan: a−b ≥ 0 → {np.median(t['pozitif']):.0f} ns, a−b < 0 → {np.median(t['negatif']):.0f} ns; "
        f"fark {fark[0]:+.0f} ns (%95 GA {fark[1]:+.0f} … {fark[2]:+.0f})"
    )
    print("  (perf_counter_ns çözünürlüğü ve çağrı yükü bu ölçeğe yakındır; sonuç kaba bir göstergedir.)")
    return fark


def a4(rng, anahtar_sayisi=8, tur=120):
    print("\n== A4: Tam Decaps süresi (ML-KEM-768): toplam baştaki sıfır = 0 ve ≥ 4 olan anahtarlar")
    gruplar = {"sifir_yok": [], "cok_sifir": []}
    denenen = 0
    while min(len(g) for g in gruplar.values()) < anahtar_sayisi:
        ek, dk = anahtar(rng)
        denenen += 1
        z = sum(bastaki_sifir(s) for s in gizli_s(dk, P.k))
        g = "sifir_yok" if z == 0 else "cok_sifir" if z >= 4 else None
        if g and len(gruplar[g]) < anahtar_sayisi:
            _K, c = mlkem.encaps_internal(ek, rng.randbytes(32), P)
            gruplar[g].append((dk, c))
    print(f"  {denenen} anahtar üretildi, her gruptan {anahtar_sayisi} anahtar seçildi")
    motorlar = {"NTT (standart)": kpke, MEVCUT.ad: KroneckerPKE(MEVCUT), SABIT.ad: KroneckerPKE(SABIT)}
    sonuc = {}
    for ad, pke in motorlar.items():
        t = {"sifir_yok": [], "cok_sifir": []}
        gc.disable()
        for r in range(tur):
            isler = [(g, i) for g in gruplar for i in range(anahtar_sayisi)]
            rng.shuffle(isler)
            for g, i in isler:
                dk, c = gruplar[g][i]
                t0 = time.perf_counter_ns()
                mlkem.decaps_internal(dk, c, P, pke)
                t[g].append(time.perf_counter_ns() - t0)
        gc.enable()
        fark = ortanca_fark_ga(t["sifir_yok"], t["cok_sifir"], rng, 1000)
        iqr = float(np.subtract(*np.percentile(t["sifir_yok"], [75, 25])))
        print(
            f"  {ad:24s} medyan {np.median(t['sifir_yok']) / 1e6:.3f} ms; fark (sıfır yok − çok sıfır) = "
            f"{fark[0] / 1000:+.2f} µs (%95 GA {fark[1] / 1000:+.2f} … {fark[2] / 1000:+.2f}); "
            f"tek ölçüm saçılımı (ÇAA) {iqr / 1000:.0f} µs"
        )
        sonuc[ad] = (fark, iqr)
    return sonuc


def main():
    rng = random.Random(TOHUM)
    print(
        f"# tohum={TOHUM} python={platform.python_version()} makine={platform.machine()} {platform.processor()}"
    )
    a1(rng)
    a2(rng)
    a3(rng)
    a4(rng)


if __name__ == "__main__":
    main()
