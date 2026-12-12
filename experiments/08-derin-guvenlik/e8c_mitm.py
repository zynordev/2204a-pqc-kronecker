"""E8c — PQC-Drop el sıkışmasında araya giren saldırgan (MITM) gösterimi ve önerilen düzeltme.

Ağ yerine aynı bilgisayarda socketpair kullanılır; Alıcı ve Gönderici, PQC-Drop'un GERÇEK
el sıkışma fonksiyonlarını (pqc.pqcdrop.el_sikis_alici / el_sikis_gonderici) çalıştırır.
Saldırgan iki ayrı el sıkışma yapar: Göndericiye "alıcı", Alıcıya "gönderici" gibi davranır.

C1  Mevcut protokol: saldırgan metadata'yı (dosya adı, boyut, özet) okur, değiştirir; Alıcı fark etmez.
C2  Öneri: kısa doğrulama kodu (SAS). Her iki taraf SHA-256(ek ‖ c ‖ N_R)'den 6 haneli bir kod hesaplar ve
    ekranda gösterir; kullanıcılar kodları karşılaştırır. Saldırgan varsa iki el sıkışmanın ek ve c'leri
    farklıdır, kodlar tutmaz.

Kullanım: PYTHONPATH=src python experiments/08-derin-guvenlik/e8c_mitm.py
"""

import hashlib
import json
import secrets
import socket
import threading

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from pqc import mlkem, pqcdrop
from pqc.kpke_kronecker import KroneckerPKE
from pqc.kronecker import VARYANT
from pqc.parametreler import PARAMETRELER

P = PARAMETRELER[pqcdrop.VARSAYILAN_PARAM]
MOTOR = pqcdrop.VARSAYILAN_MOTOR
NONCE_META = b"METADATA_NC0"  # pqcdrop.py'deki ile aynı


def paralel(*isler):
    sonuc = [None] * len(isler)

    def calis(i, f):
        sonuc[i] = f()

    ipler = [threading.Thread(target=calis, args=(i, f)) for i, f in enumerate(isler)]
    for t in ipler:
        t.start()
    for t in ipler:
        t.join()
    return sonuc


def c1():
    print("== C1: Mevcut PQC-Drop el sıkışması, araya giren saldırganla")
    alici_sok, saldirgan_a = socket.socketpair()  # Alıcı ↔ Saldırgan
    gonderici_sok, saldirgan_g = socket.socketpair()  # Gönderici ↔ Saldırgan

    k_alici, k_sald_a, k_gond, k_sald_g = paralel(
        lambda: pqcdrop.el_sikis_alici(alici_sok, P, MOTOR)[0],
        lambda: pqcdrop.el_sikis_gonderici(saldirgan_a, P, MOTOR)[0],  # saldırgan, alıcıya "gönderici"
        lambda: pqcdrop.el_sikis_gonderici(gonderici_sok, P, MOTOR)[0],
        lambda: pqcdrop.el_sikis_alici(saldirgan_g, P, MOTOR)[0],  # saldırgan, göndericiye "alıcı"
    )
    print(f"  Gönderici–Saldırgan anahtarı ortak mı? {k_gond == k_sald_g}")
    print(f"  Saldırgan–Alıcı anahtarı ortak mı?     {k_alici == k_sald_a}")
    print(f"  Gönderici ile Alıcı aynı anahtarı mı kullanıyor? {k_gond == k_alici}")

    # Gönderici metadata'yı pqcdrop.py'deki gibi şifreler.
    meta = {"ad": "odev.pdf", "boyut": 1234, "sha256": hashlib.sha256(b"gercek dosya").hexdigest()}
    pqcdrop.send_bytes(gonderici_sok, AESGCM(k_gond).encrypt(NONCE_META, json.dumps(meta).encode(), None))

    # Saldırgan çözer, okur, değiştirir, Alıcının anahtarıyla yeniden şifreler.
    ele = json.loads(AESGCM(k_sald_g).decrypt(NONCE_META, pqcdrop.recv_bytes(saldirgan_g), None))
    print(f"  Saldırganın okuduğu metadata: {ele}")
    ele["ad"] = "odev_degistirildi.pdf"
    ele["sha256"] = hashlib.sha256(b"sahte dosya").hexdigest()
    pqcdrop.send_bytes(saldirgan_a, AESGCM(k_sald_a).encrypt(NONCE_META, json.dumps(ele).encode(), None))

    # Alıcı, pqcdrop.py'deki gibi çözer: etiket geçerli, uyarı yok.
    alinan = json.loads(AESGCM(k_alici).decrypt(NONCE_META, pqcdrop.recv_bytes(alici_sok), None))
    print(f"  Alıcının kabul ettiği metadata: {alinan}  (AES-GCM etiketi geçerli, uyarı yok)")
    for s in (alici_sok, saldirgan_a, gonderici_sok, saldirgan_g):
        s.close()


# --- C2: önerilen kısa doğrulama kodu (SAS), taahhütlü (commitment) ---
#
# Neden taahhüt? Saf SAS = H(ek ‖ c) zayıftır: saldırgan Alıcıya karşı "gönderici" olduğu için c'yi
# kendisi seçer ve Göndericinin kodunu gördükten sonra ~10⁶ Encaps deneyerek aynı kodu tutturabilir.
# Bunu önlemek için Alıcı, ek ile birlikte rastgele bir N_R'nin özetini (taahhüt) gönderir; c'yi aldıktan
# SONRA N_R'yi açıklar. c seçilirken N_R bilinmediğinden kod önceden tutturulamaz (ZRTP / Bluetooth
# sayısal karşılaştırma ile aynı fikir).


def sas(ek: bytes, c: bytes, n_r: bytes) -> str:
    """El sıkışma dökümünden 6 haneli kod. Kullanıcılar iki ekrandaki kodu karşılaştırır."""
    ozet = hashlib.sha256(b"PQC-Drop SAS v1" + ek + c + n_r).digest()
    return f"{int.from_bytes(ozet[:4], 'big') % 10**6:06d}"


def alici_sas(sock):
    pke = KroneckerPKE(VARYANT[MOTOR])
    ek, dk = mlkem.keygen(P, pke=pke)
    n_r = secrets.token_bytes(32)
    pqcdrop.send_bytes(sock, ek)
    pqcdrop.send_bytes(sock, hashlib.sha256(n_r).digest())  # taahhüt
    c = pqcdrop.recv_bytes(sock)
    pqcdrop.send_bytes(sock, n_r)  # açıklama: c alındıktan sonra
    mlkem.decaps(dk, c, P, pke=pke)
    return sas(ek, c, n_r)


def gonderici_sas(sock):
    pke = KroneckerPKE(VARYANT[MOTOR])
    ek = pqcdrop.recv_bytes(sock)
    taahhut = pqcdrop.recv_bytes(sock)
    _K, c = mlkem.encaps(ek, P, pke=pke)
    pqcdrop.send_bytes(sock, c)
    n_r = pqcdrop.recv_bytes(sock)
    if hashlib.sha256(n_r).digest() != taahhut:
        raise ValueError("taahhüt tutmuyor: el sıkışma reddedildi")
    return sas(ek, c, n_r)


def c2():
    print("\n== C2: Önerilen düzeltme — kısa doğrulama kodu (SAS)")
    a, g = socket.socketpair()
    kod_a, kod_g = paralel(lambda: alici_sas(a), lambda: gonderici_sas(g))
    print(
        f"  Saldırgan yok : Alıcı ekranı {kod_a}, Gönderici ekranı {kod_g} → {'TUTUYOR' if kod_a == kod_g else 'TUTMUYOR'}"
    )
    a.close(), g.close()

    alici_sok, saldirgan_a = socket.socketpair()
    gonderici_sok, saldirgan_g = socket.socketpair()
    kod_a, _, kod_g, _ = paralel(
        lambda: alici_sas(alici_sok),
        lambda: gonderici_sas(saldirgan_a),
        lambda: gonderici_sas(gonderici_sok),
        lambda: alici_sas(saldirgan_g),
    )
    print(
        f"  Saldırgan var : Alıcı ekranı {kod_a}, Gönderici ekranı {kod_g} → {'TUTUYOR' if kod_a == kod_g else 'TUTMUYOR'}"
    )
    print(
        "  (Saldırganın iki kodu tutturma şansı yaklaşık 10⁻⁶; kullanıcı kodları gerçekten karşılaştırmalıdır.)"
    )
    for s in (alici_sok, saldirgan_a, gonderici_sok, saldirgan_g):
        s.close()


if __name__ == "__main__":
    c1()
    c2()
