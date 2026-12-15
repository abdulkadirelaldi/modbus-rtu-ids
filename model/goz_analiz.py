"""Elektriksel göz analizi — "ilk ölçüm": ileticiler parmak izinden ayrılıyor mu?

Her göz paketinin diferansiyel sinyalinden (A-B) elektriksel öznitelikler çıkarır
(genlik, kenar dikliği/yükselme, gürültü, geçiş sayısı). Hipotez: gerçek merkez ile
saldırganın sürücü devresi farklı olduğundan bu öznitelikler ayrışır.

Gerçek veri (goz.bin) yoksa sentetik iki ileticiyle boru hattını kendisi doğrular:
    python -m model.goz_analiz
"""
from __future__ import annotations

import numpy as np

from gateway.goz import GozPaketi


def ozellikler(pk: GozPaketi) -> np.ndarray:
    """Bir paketten 5 elektriksel öznitelik (iletici parmak izi)."""
    d = pk.A.astype(np.float64) - pk.B.astype(np.float64)   # diferansiyel
    genlik = np.percentile(d, 95) - np.percentile(d, 5)
    yuksek = d[d > np.median(d)]
    dusuk = d[d <= np.median(d)]
    gurultu = float(np.std(yuksek)) if len(yuksek) else 0.0
    egim = float(np.max(np.abs(np.diff(d)))) if len(d) > 1 else 0.0   # kenar dikliği
    esik = (yuksek.mean() + dusuk.mean()) / 2 if len(dusuk) else 0
    gecis = int(np.sum(np.diff((d > esik).astype(int)) != 0))         # bit geçişleri
    return np.array([genlik, gurultu, egim, gecis, float(np.ptp(d))])


def ayristirilabilirlik(paketler: list[GozPaketi], etiket: np.ndarray) -> float:
    """İletici etiketlerine göre doğrusal sınıflandırıcı doğruluğu (5-kat CV)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline

    X = np.array([ozellikler(p) for p in paketler])
    boru = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
    k = min(5, int(np.bincount(etiket).min()))
    return float(cross_val_score(boru, X, etiket, cv=max(k, 2)).mean())


def _sentetik_iletici(n_paket, taban, genlik, yukselme, gurultu, tohum):
    """Bir iletici tipinin paketleri: farklı sürücü -> farklı dalga karakteri."""
    r = np.random.RandomState(tohum)
    paketler = []
    for s in range(n_paket):
        m = 64
        bit = r.randint(0, 2, 8).repeat(m // 8)           # 8 bitlik kare dalga
        # yükselme süresi: kenarları yumuşat (sürücü imzası)
        cekirdek = np.ones(max(yukselme, 1)) / max(yukselme, 1)
        yumusak = np.convolve(bit * genlik, cekirdek, mode="same")
        d = taban + yumusak + r.normal(0, gurultu, m)
        A = np.clip(2048 + d / 2, 0, 4095).astype("u2")
        B = np.clip(2048 - d / 2, 0, 4095).astype("u2")
        paketler.append(GozPaketi(s, s * 1000, 1, A, B))
    return paketler


def main():
    from pathlib import Path

    kayit = Path("data/raw")
    binler = list(kayit.glob("*/goz.bin"))
    if binler:
        print(f"gerçek veri bulundu: {binler[0]} (eşleştirme için model/goz_analiz genişletilecek)")
        # Gerçek veride etiket, çerçeve adresinden/zaman damgasından türetilir (Faz 2).

    print("=== Sentetik ilk ölçüm (boru hattı doğrulaması) ===")
    # Gerçek merkez: temiz, hızlı kenar, düşük gürültü
    merkez = _sentetik_iletici(60, taban=0, genlik=600, yukselme=2, gurultu=8, tohum=1)
    # Saldırgan: farklı modül -> daha yavaş kenar, farklı genlik, daha gürültülü
    saldirgan = _sentetik_iletici(60, taban=20, genlik=520, yukselme=6, gurultu=18, tohum=2)

    paketler = merkez + saldirgan
    etiket = np.array([0] * len(merkez) + [1] * len(saldirgan))
    dogruluk = ayristirilabilirlik(paketler, etiket)
    print(f"İletici ayırt etme (merkez vs saldırgan) doğruluğu: {dogruluk:.3f}")

    om = ozellikler(merkez[0]); os_ = ozellikler(saldirgan[0])
    ad = ["genlik", "gurultu", "egim", "gecis", "ptp"]
    print("örnek öznitelik (merkez / saldırgan):")
    for i, a in enumerate(ad):
        print(f"  {a:8s}: {om[i]:8.1f} / {os_[i]:8.1f}")
    print("\nNot: gerçek kartlarla ölçülünce bu doğruluk rapora 'ilk bulgu' olarak girer.")


if __name__ == "__main__":
    main()
