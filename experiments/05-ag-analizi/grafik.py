"""E5 uygulama baytlarının entropisini ve açık anahtar boyutunu çizer."""

import argparse
import csv
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DIZIN = pathlib.Path(__file__).parent


def ciz_grafikler(cikis: pathlib.Path = DIZIN):
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["font.size"] = 10

    # veri.csv'den dinamik veri okuma
    csv_yolu = cikis / "veri.csv"
    if not csv_yolu.is_file():
        raise FileNotFoundError(f"{csv_yolu} bulunamadı! Önce calistir.py çalıştırılmalıdır.")

    protokoller = []
    entropiler = []
    boyutlar = []

    with open(csv_yolu, "r", encoding="utf-8") as f:
        okuyucu = csv.DictReader(f)
        for satir in okuyucu:
            protokoller.append(satir["Protokol"].replace(" ", "\n"))
            entropiler.append(float(satir["Shannon_Entropisi"]))
            boyutlar.append(int(satir["Acik_Anahtar_Bayt"]))

    renkler = ["#d9534f", "#2e7d32"]

    # -------------------------------------------------------------
    # Grafik 1: Entropi ve Açık Anahtar Boyutu
    # -------------------------------------------------------------
    _fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Entropi (Eşit 16 KB Örneklem)
    ax1.bar(protokoller, entropiler, color=renkler, width=0.5, edgecolor="black", alpha=0.85)
    ax1.axhline(8.0, color="gray", linestyle="--", alpha=0.7, label="Maksimum (8.0)")
    ax1.set_ylabel("Shannon Entropisi (bit / bayt)")
    ax1.set_title("A. Yerel döngüde Shannon entropisi (16 KB)", fontweight="bold")
    ax1.set_ylim(0, 9.0)
    for i, v in enumerate(entropiler):
        ax1.text(i, v + 0.15, f"{v:.3f}", ha="center", fontweight="bold")
    ax1.legend(loc="lower right")

    # Açık Anahtar Boyutu
    b_renkler = ["#777777", "#1b5e20"]
    ax2.bar(protokoller, boyutlar, color=b_renkler, width=0.5, edgecolor="black", alpha=0.85)
    ax2.set_ylabel("Açık Anahtar Boyutu (Bayt)")
    ax2.set_title("B. Açık anahtar boyutu", fontweight="bold")
    for i, v in enumerate(boyutlar):
        ax2.text(i, v + (30 if v > 0 else 10), f"{v} B", ha="center", fontweight="bold")
    ax2.set_ylim(0, 1400)

    plt.tight_layout()
    cikis1 = cikis / "grafik_entropi_ve_boyut.png"
    plt.savefig(cikis1, dpi=300)
    plt.close()
    print(f"✓ Grafik 1 dinamik olarak üretildi: {cikis1}")


if __name__ == "__main__":
    argumanlar = argparse.ArgumentParser(description=__doc__)
    argumanlar.add_argument("--cikis", type=pathlib.Path, default=DIZIN, help="Ölçüm çıktılarının dizini")
    ciz_grafikler(argumanlar.parse_args().cikis)
