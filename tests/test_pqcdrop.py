"""PQC-Drop uçtan uca entegrasyon ve MITM kimlik doğrulama testleri."""

import os
import socket
import threading
import time

import pytest

from pqc.parametreler import ML_KEM_512, ML_KEM_768
from pqc.pqcdrop import (
    KimlikDogrulamaHatasi,
    dosya_al,
    dosya_gonder,
    el_sikis_alici,
    el_sikis_gonderici,
    recv_bytes,
    send_bytes,
)


def _bos_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_pqcdrop_handshake():
    """Alıcı ve gönderici arasında ML-KEM Kronecker el sıkışması, anahtar ve SAS eşleşmesi."""
    s_alici, s_gonderici = socket.socketpair()
    sonuc = {}

    def alici_thread():
        k, _, sas = el_sikis_alici(s_alici, ML_KEM_768, "isaretli24-bayt-negmod")
        sonuc["alici"] = (k, sas)

    t = threading.Thread(target=alici_thread)
    t.start()

    k_gond, _, sas_gond = el_sikis_gonderici(s_gonderici, ML_KEM_768, "isaretli24-bayt-negmod")
    t.join(timeout=5)
    s_alici.close()
    s_gonderici.close()

    k_alici, sas_alici = sonuc["alici"]
    assert k_alici == k_gond
    assert len(k_alici) == 32
    assert sas_alici == sas_gond
    assert len(sas_alici) == 6 and sas_alici.isdigit()


def test_pqcdrop_dosya_aktarimi(tmp_path):
    """Tam dosya aktarımı, SAS eşleşmesi ve SHA-256 doğrulama testi."""
    gonderilen_dosya = tmp_path / "deneme_veri.bin"
    icerik = os.urandom(256 * 1024)  # 256 KB
    gonderilen_dosya.write_bytes(icerik)

    alici_dizin = tmp_path / "alici_gelen"
    alici_dizin.mkdir()

    port = _bos_port()
    gorulen_sas = {}

    def alici_onay(kod: str) -> bool:
        gorulen_sas["alici"] = kod
        return True

    def gonderici_onay(kod: str) -> bool:
        gorulen_sas["gonderici"] = kod
        return True

    t = threading.Thread(
        target=lambda: dosya_al(
            port=port,
            kayit_dizini=str(alici_dizin),
            param_adi="ML-KEM-512",
            onay_cb=alici_onay,
        ),
        daemon=True,
    )
    t.start()
    time.sleep(0.2)

    dosya_gonder(
        str(gonderilen_dosya),
        "127.0.0.1",
        port=port,
        param_adi="ML-KEM-512",
        onay_cb=gonderici_onay,
    )
    t.join(timeout=5)

    alinan_dosya = alici_dizin / "deneme_veri.bin"
    assert alinan_dosya.is_file()
    assert alinan_dosya.read_bytes() == icerik
    assert gorulen_sas["alici"] == gorulen_sas["gonderici"]


def test_pqcdrop_mitm_ek_degistirme_sas_farkli_ve_reddedilir():
    """Aktif MITM açık anahtarı (ek) değiştirdiğinde SAS kodları uyuşmaz ve bağlantı reddedilir."""
    alici_sok, saldirgan_a = socket.socketpair()
    gonderici_sok, saldirgan_g = socket.socketpair()

    sas_kodlari: dict[str, str] = {}
    hatalar: dict[str, Exception] = {}
    bariyer = threading.Barrier(2)

    def kullanici_onayi(rol: str):
        def _cb(kod: str) -> bool:
            sas_kodlari[rol] = kod
            bariyer.wait(timeout=5)
            # Gerçek kullanıcı iki ekrandaki SAS kodunu karşılaştırır
            return sas_kodlari["alici"] == sas_kodlari["gonderici"]

        return _cb

    def calistir(rol: str, fn):
        try:
            fn()
        except (KimlikDogrulamaHatasi, OSError) as exc:
            hatalar[rol] = exc

    ipler = [
        threading.Thread(
            target=calistir,
            args=("alici", lambda: el_sikis_alici(alici_sok, ML_KEM_512, "isaretli24-bayt-negmod", kullanici_onayi("alici"))),
        ),
        threading.Thread(
            target=calistir,
            args=("saldirgan_a", lambda: el_sikis_gonderici(saldirgan_a, ML_KEM_512, "isaretli24-bayt-negmod")),
        ),
        threading.Thread(
            target=calistir,
            args=("gonderici", lambda: el_sikis_gonderici(gonderici_sok, ML_KEM_512, "isaretli24-bayt-negmod", kullanici_onayi("gonderici"))),
        ),
        threading.Thread(
            target=calistir,
            args=("saldirgan_g", lambda: el_sikis_alici(saldirgan_g, ML_KEM_512, "isaretli24-bayt-negmod")),
        ),
    ]
    for ip in ipler:
        ip.start()
    for ip in ipler:
        ip.join(timeout=8)

    for s in (alici_sok, saldirgan_a, gonderici_sok, saldirgan_g):
        s.close()

    assert sas_kodlari["alici"] != sas_kodlari["gonderici"]
    assert isinstance(hatalar.get("alici"), KimlikDogrulamaHatasi)
    assert isinstance(hatalar.get("gonderici"), KimlikDogrulamaHatasi)


def test_pqcdrop_mitm_taahhut_manipulasyonu_reddedilir():
    """Saldırgan N_R değerini taahhütten farklı gönderirse gönderici bağlantıyı otomatik reddeder."""
    sahte_alici, gonderici_sok = socket.socketpair()

    from pqc import mlkem
    from pqc.kpke_kronecker import KroneckerPKE
    from pqc.kronecker import VARYANT

    def saldirgan_sunucu():
        pke = KroneckerPKE(VARYANT["isaretli24-bayt-negmod"])
        ek, _ = mlkem.keygen(ML_KEM_512, pke=pke)
        send_bytes(sahte_alici, ek)
        send_bytes(sahte_alici, b"\xaa" * 32)  # Sahte taahhüt
        _c = recv_bytes(sahte_alici)
        send_bytes(sahte_alici, b"\xbb" * 32)  # Taahhütle uyuşmayan N_R
        karar = recv_bytes(sahte_alici)
        assert karar == b"SAS_REJECT"

    t = threading.Thread(target=saldirgan_sunucu)
    t.start()

    with pytest.raises(KimlikDogrulamaHatasi, match="Taahhüt"):
        el_sikis_gonderici(gonderici_sok, ML_KEM_512, "isaretli24-bayt-negmod")

    t.join(timeout=5)
    sahte_alici.close()
    gonderici_sok.close()


def test_pqcdrop_tek_taraf_reddi_diger_tarafi_durdurur():
    """Alıcı SAS'ı reddettiğinde gönderici de KimlikDogrulamaHatasi ile durdurulur."""
    s_alici, s_gonderici = socket.socketpair()
    alici_hatasi = []

    def alici_thread():
        try:
            el_sikis_alici(s_alici, ML_KEM_512, "isaretli24-bayt-negmod", onay_cb=lambda _k: False)
        except (KimlikDogrulamaHatasi, OSError) as exc:
            alici_hatasi.append(exc)

    t = threading.Thread(target=alici_thread)
    t.start()

    with pytest.raises(KimlikDogrulamaHatasi):
        el_sikis_gonderici(s_gonderici, ML_KEM_512, "isaretli24-bayt-negmod", onay_cb=lambda _k: True)

    t.join(timeout=5)
    s_alici.close()
    s_gonderici.close()
    assert len(alici_hatasi) == 1 and isinstance(alici_hatasi[0], KimlikDogrulamaHatasi)


def test_pqcdrop_sahte_sas_onay_enjeksiyonu_reddedilir():
    """Ağdaki saldırgan düz 'SAS_OK' veya yansıtılmış etiket enjekte ederse gönderici reddeder."""
    import hashlib

    from pqc import mlkem
    from pqc.kpke_kronecker import KroneckerPKE
    from pqc.kronecker import VARYANT

    sahte_alici, gonderici_sok = socket.socketpair()

    def yansitan_saldirgan():
        pke = KroneckerPKE(VARYANT["isaretli24-bayt-negmod"])
        ek, _ = mlkem.keygen(ML_KEM_512, pke=pke)
        n_r = b"\x11" * 32
        send_bytes(sahte_alici, ek)
        send_bytes(sahte_alici, hashlib.sha256(n_r).digest())
        _c = recv_bytes(sahte_alici)
        send_bytes(sahte_alici, n_r)
        # Göndericinin kendi HMAC etiketini geri yansıtmayı dene (rol ayrıştırması engellemeli)
        gonderici_etiketi = recv_bytes(sahte_alici)
        send_bytes(sahte_alici, gonderici_etiketi)

    t = threading.Thread(target=yansitan_saldirgan)
    t.start()

    with pytest.raises(KimlikDogrulamaHatasi):
        el_sikis_gonderici(gonderici_sok, ML_KEM_512, "isaretli24-bayt-negmod", onay_cb=lambda _k: True)

    t.join(timeout=5)
    sahte_alici.close()
    gonderici_sok.close()
