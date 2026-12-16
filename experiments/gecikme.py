"""6G deneyi 2 — Uç (edge) çıkarım gecikmesi: yerelde çalıştırmak vs buluta göndermek.

6G'nin "yapay zekâ ağın ucunda" fikrini sayıyla gösterir. Model ONNX ile yerinde
(Raspberry Pi 5 / bu makinede) çalışır; kararı vermek için veriyi buluta göndermek
gerekmez. Bu betik:
  1) Tek pencerelik çıkarım gecikmesini ölçer (ortalama / p50 / p95 / p99).
  2) Aynı kararı "buluta gönder-işle-dön" ile kıyaslar (ağ gidiş-dönüşü varsayımlı).
Sonuç: uçta tespit, 1 sn hedefinin çok altında kalır ve ham veri cihazdan çıkmaz.

    python -m experiments.gecikme --n 500

Not: buluta yönelik ağ gidiş-dönüşü (RTT) değerleri VARSAYIMDIR ve açıkça öyle
etiketlenmiştir; çıkarım süresi gerçek ölçümdür.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort

# Varsayımlı ağ gidiş-dönüşü + bulut işleme (tek yön serileştirme dahil), ms.
# Kaynak: tipik mobil ağ RTT aralıkları; rapor bunları varsayım olarak sunar.
SENARYO_RTT = {"bulut (iyi 5G)": 25.0, "bulut (tipik 4G)": 55.0}
BULUT_ISLEME = 3.0     # bulutta çıkarım + kuyruk (varsayım, ms)


def olc(oturum, n: int, isinma: int = 50) -> np.ndarray:
    ad = oturum.get_inputs()[0].name
    x = np.random.randn(1, 64, 12).astype(np.float32)
    for _ in range(isinma):
        oturum.run(None, {ad: x})
    sureler = np.empty(n)
    for i in range(n):
        x = np.random.randn(1, 64, 12).astype(np.float32)
        t = time.perf_counter()
        oturum.run(None, {ad: x})
        sureler[i] = (time.perf_counter() - t) * 1000.0     # ms
    return sureler


def grafik(ucta: float, senaryolar: dict, yol: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    etiket = ["uçta (yerel)"] + list(senaryolar)
    deger = [ucta] + list(senaryolar.values())
    renk = ["#23804a"] + ["#b3302c"] * len(senaryolar)
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    cub = ax.bar(etiket, deger, color=renk)
    ax.set_ylabel("Tek karar gecikmesi (ms, düşük = iyi)")
    ax.set_title("Uçta çıkarım vs buluta gönderme")
    for c, d in zip(cub, deger):
        ax.text(c.get_x() + c.get_width() / 2, c.get_height() + max(deger) * 0.01,
                f"{d:.1f}", ha="center", fontsize=9)
    fig.tight_layout()
    yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, dpi=140)
    print(f"grafik -> {yol}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--model", type=Path, default=Path("models/model.onnx"))
    a.add_argument("--n", type=int, default=500)
    a.add_argument("--grafik", type=Path, default=Path("docs/model/gecikme.png"))
    p = a.parse_args()

    if not p.model.exists():
        raise SystemExit(f"model yok: {p.model} (once: python -m model.disa_aktar)")

    oturum = ort.InferenceSession(str(p.model), providers=["CPUExecutionProvider"])
    s = olc(oturum, p.n)
    ucta = float(np.mean(s))
    print(f"Çıkarım cihazı: CPU ({ort.__version__}) | {p.n} ölçüm\n")
    print("=== UÇTA (yerel) çıkarım gecikmesi, ms ===")
    print(f"  ortalama {np.mean(s):.3f} | p50 {np.percentile(s,50):.3f} | "
          f"p95 {np.percentile(s,95):.3f} | p99 {np.percentile(s,99):.3f}")
    print(f"  saniyede ~{1000.0/ucta:.0f} pencere işlenebilir")

    senaryolar = {ad: ucta + BULUT_ISLEME + rtt for ad, rtt in SENARYO_RTT.items()}
    print("\n=== BULUTA gönder-işle-dön (ağ RTT varsayımlı) ===")
    for ad, v in senaryolar.items():
        print(f"  {ad:18s}: {v:.1f} ms  (uçtan ~{v/ucta:.0f}x yavaş)")

    print(f"\n1 sn (1000 ms) alarm hedefi: uçta {1000/ucta:.0f}x marj var; "
          f"ham veri cihazdan çıkmaz (gizlilik).")
    print("Not: bu makine Pi 5'ten hızlıdır; Pi üzerinde aynı betik gerçek uç sayısını verir.")
    grafik(ucta, senaryolar, p.grafik)


if __name__ == "__main__":
    main()
