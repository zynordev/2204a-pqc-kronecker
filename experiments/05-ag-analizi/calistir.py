"""HTTP ve PQC-Drop deney akışlarını yerel döngüde karşılaştırır.

Sayımlar uygulamanın gönderdiği ve aldığı baytlardan alınır. İsteğe bağlı PCAP
dışa aktarımı için Ethernet/IP/TCP başlıkları sonradan oluşturulur.
"""

import argparse
import csv
import math
import pathlib
import socket
import struct
import threading
import time
from collections import Counter

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from pqc import mlkem
from pqc.kpke_kronecker import KroneckerPKE
from pqc.kronecker import VARYANT
from pqc.parametreler import PARAMETRELER


class PCAPWriter:
    """Uygulama baytlarını üretilmiş başlıklarla PCAP biçiminde yazar."""

    def __init__(self, dosya_yolu: pathlib.Path):
        self.dosya_yolu = dosya_yolu
        self.f = open(dosya_yolu, "wb")  # noqa: SIM115
        # Global Header: magic (0xa1b2c3d4), ver 2.4, tz 0, sigfigs 0, snaplen 65535, linktype 1 (Ethernet)
        self.f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))

    def paket_yaz(
        self,
        src_ip: str,
        dst_ip: str,
        src_port: int,
        dst_port: int,
        payload: bytes,
        seq: int = 1000,
        ack: int = 2000,
    ):
        if not payload:
            return
        # Ethernet Header (14 bayt)
        eth = b"\x02\x00\x00\x00\x00\x02\x02\x00\x00\x00\x00\x01\x08\x00"

        # IPv4 Header (20 bayt)
        tot_len = 20 + 20 + len(payload)
        ip_src = b"".join(bytes([int(x)]) for x in src_ip.split("."))
        ip_dst = b"".join(bytes([int(x)]) for x in dst_ip.split("."))
        ip_hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, tot_len, 0x1234, 0x4000, 64, 6, 0, ip_src, ip_dst)

        # TCP Header (20 bayt)
        tcp_hdr = struct.pack("!HHIIBBHHH", src_port, dst_port, seq, ack, 0x50, 0x18, 64240, 0, 0)

        raw_paket = eth + ip_hdr + tcp_hdr + payload
        t = time.time()
        sec = int(t)
        usec = int((t - sec) * 1e6)
        pkt_hdr = struct.pack("<IIII", sec, usec, len(raw_paket), len(raw_paket))
        self.f.write(pkt_hdr + raw_paket)
        self.f.flush()

    def kapat(self):
        self.f.close()


def shannon_entropisi(veri: bytes) -> float:
    """Verinin Shannon entropisini hesaplar (bit / bayt, maks: 8.0)."""
    if not veri:
        return 0.0
    uzunluk = len(veri)
    sayimlar = Counter(veri)
    entropi = 0.0
    for sayi in sayimlar.values():
        p = sayi / uzunluk
        entropi -= p * math.log2(p)
    return entropi


def recv_exact(sock: socket.socket, n: int) -> bytes:
    parcalar = []
    kalan = n
    while kalan > 0:
        veri = sock.recv(kalan)
        if not veri:
            raise ConnectionError("Soket beklenmedik şekilde kapandı.")
        parcalar.append(veri)
        kalan -= len(veri)
    return b"".join(parcalar)


# -------------------------------------------------------------
# 1. Gerçek HTTP Soket Aktarımı (Port 8081)
# -------------------------------------------------------------
def calistir_gercek_http(payload: bytes, pcap: PCAPWriter) -> tuple[int, bytes, float]:
    sunucu = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sunucu.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sunucu.bind(("127.0.0.1", 8081))
    sunucu.listen(1)

    toplam_gecen = []
    istek_baslik = f"POST /yukle HTTP/1.1\r\nHost: 127.0.0.1:8081\r\nContent-Length: {len(payload)}\r\n\r\n".encode()
    toplam_beklenen = len(istek_baslik) + len(payload)

    def sunucu_thread():
        istemci_sock, _ = sunucu.accept()
        alinan = recv_exact(istemci_sock, toplam_beklenen)
        pcap.paket_yaz("127.0.0.1", "127.0.0.1", 55001, 8081, alinan)
        toplam_gecen.append(alinan)
        yanit = b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK"
        istemci_sock.sendall(yanit)
        pcap.paket_yaz("127.0.0.1", "127.0.0.1", 8081, 55001, yanit)
        toplam_gecen.append(yanit)
        istemci_sock.close()

    th = threading.Thread(target=sunucu_thread, daemon=True)
    th.start()

    time.sleep(0.05)
    t0 = time.perf_counter()
    istemci = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    istemci.connect(("127.0.0.1", 8081))

    istek = istek_baslik + payload
    istemci.sendall(istek)
    _ = istemci.recv(1024)
    sure_ms = (time.perf_counter() - t0) * 1000
    istemci.close()
    sunucu.close()
    th.join(timeout=2.0)

    tum_veri = b"".join(toplam_gecen)
    return len(tum_veri), tum_veri, sure_ms


# -------------------------------------------------------------
# 3. Gerçek PQC-Drop Soket Aktarımı (Port 8766)
# -------------------------------------------------------------
def calistir_gercek_pqcdrop(payload: bytes, pcap: PCAPWriter) -> tuple[int, bytes, float]:
    p = PARAMETRELER["ML-KEM-768"]
    pke = KroneckerPKE(VARYANT["isaretli24-bayt-negmod"])

    sunucu = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sunucu.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sunucu.bind(("127.0.0.1", 8766))
    sunucu.listen(1)

    toplam_pqc_baytlari = []

    def sunucu_pqc_thread():
        sock, _ = sunucu.accept()
        # 1. keygen
        ek, dk = mlkem.keygen(p, pke=pke)
        # 4 bayt uzunluk + ek
        paket_ek = struct.pack(">I", len(ek)) + ek
        sock.sendall(paket_ek)
        pcap.paket_yaz("127.0.0.1", "127.0.0.1", 8766, 55003, paket_ek)
        toplam_pqc_baytlari.append(paket_ek)

        # 2. c al
        len_c = struct.unpack(">I", recv_exact(sock, 4))[0]
        c = recv_exact(sock, len_c)
        pcap.paket_yaz("127.0.0.1", "127.0.0.1", 55003, 8766, struct.pack(">I", len_c) + c)
        toplam_pqc_baytlari.append(struct.pack(">I", len_c) + c)

        # 3. decaps
        K = mlkem.decaps(dk, c, p, pke=pke)
        _aes = AESGCM(K)

        # 4. Şifreli parçaları al
        alinan = b""
        while len(alinan) < len(payload):
            len_chunk = struct.unpack(">I", recv_exact(sock, 4))[0]
            ct = recv_exact(sock, len_chunk)
            pcap.paket_yaz("127.0.0.1", "127.0.0.1", 55003, 8766, struct.pack(">I", len_chunk) + ct)
            toplam_pqc_baytlari.append(struct.pack(">I", len_chunk) + ct)
            alinan += ct

        sock.sendall(b"OK")
        sock.close()

    th = threading.Thread(target=sunucu_pqc_thread, daemon=True)
    th.start()

    time.sleep(0.05)
    t0 = time.perf_counter()
    istemci = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    istemci.connect(("127.0.0.1", 8766))

    # 1. ek al
    len_ek = struct.unpack(">I", recv_exact(istemci, 4))[0]
    ek = recv_exact(istemci, len_ek)

    # 2. encaps
    K, c = mlkem.encaps(ek, p, pke=pke)
    paket_c = struct.pack(">I", len(c)) + c
    istemci.sendall(paket_c)

    # 3. AES-GCM şifreleme ve akış
    aes = AESGCM(K)
    nonce = b"PQCDROP_NC01"
    ct_payload = aes.encrypt(nonce, payload, None)
    paket_payload = struct.pack(">I", len(ct_payload)) + ct_payload
    istemci.sendall(paket_payload)

    _ = istemci.recv(2)
    sure_ms = (time.perf_counter() - t0) * 1000
    istemci.close()
    sunucu.close()
    th.join(timeout=1.0)

    tum_veri = b"".join(toplam_pqc_baytlari)
    return len(tum_veri), tum_veri, sure_ms


def calistir_deney(cikis: pathlib.Path):
    cikis.mkdir(parents=True, exist_ok=True)
    test_yuk = (
        b"TUBITAK-2204-A-KUANTUM-POST-QUANTUM-KRIPTO-GERCEK-AG-DENEYI-" * 300
    )[:16384]
    aranacak_kelime = b"TUBITAK-2204-A"
    sonuclar = []
    akislar = (
        ("Düz HTTP", "http_yeniden_olusturulmus.pcap", 0, calistir_gercek_http),
        ("PQC-Drop deney akışı", "pqcdrop_yeniden_olusturulmus.pcap", 1184, calistir_gercek_pqcdrop),
    )
    for protokol, dosya, anahtar_bayt, aktar in akislar:
        pcap = PCAPWriter(cikis / dosya)
        try:
            boyut, kaydedilen, _ = aktar(test_yuk, pcap)
        finally:
            pcap.kapat()
        sonuclar.append({
            "Protokol": protokol,
            "Uygulama_Bayt": boyut,
            "Shannon_Entropisi": round(shannon_entropisi(kaydedilen), 3),
            "Aranan_Metin": "bulundu" if aranacak_kelime in kaydedilen else "bulunamadı",
            "Acik_Anahtar_Bayt": anahtar_bayt,
            "Yeniden_Olusturulmus_PCAP": dosya,
        })

    with (cikis / "veri.csv").open("w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=list(sonuclar[0]))
        yazici.writeheader()
        yazici.writerows(sonuclar)


if __name__ == "__main__":
    argumanlar = argparse.ArgumentParser(description=__doc__)
    argumanlar.add_argument("--cikis", type=pathlib.Path, required=True, help="Ölçüm çıktılarının dizini")
    calistir_deney(argumanlar.parse_args().cikis)
