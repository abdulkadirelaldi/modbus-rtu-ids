"""P0-4: Bekçi (Pi 4) uç ölçümleri. Pi'de çalışır:

    .venv/bin/python kurulum/p0_4_olcum.py

Ölçer:
  1) ONNX çıkarım süresi (pencere başına, saf model.run), ort/p50/p95/p99, ≥1000 pencere.
  2) Canlı işlem gecikmesi (CanliCozumleyici.ekle: öznitelik+ölçek+ONNX+karar), ort/p95.
  3) Hat hızı: G3 çerçeveleri arası medyan aralık -> gerçek çerçeve/sn ve pencere süresi.
  4) Uçtan uca alarm gecikmesi: her saldırı atağının ilk çerçevesinden ilk KIRMIZI (saldiri)
     kararına kadar, gerçek t_ns zaman damgalarıyla; ≥20 atak; "1 sn" hedefi tutuyor mu.

Gerçek model (models/gercek/*) ve gerçek test gecesi G3 kullanılır.
"""
from __future__ import annotations

import csv
import time
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(KOK))

from gateway.canli import CanliCozumleyici
from model.ozellik import PENCERE, satir_ozellikleri

G3 = KOK / "data/labeled_gercek/G3.csv"
ONNX = KOK / "models/gercek/model.onnx"
OLCEK = KOK / "models/gercek/olcek.npz"


def yuzdelik(a, q):
    return float(np.percentile(a, q)) if len(a) else float("nan")


def main():
    rows = list(csv.DictReader(open(G3)))
    print(f"G3 cerceve: {len(rows)}")

    # --- 4 hazirlik: saldiri cerceveleri (etiket, _etkilenmis ekini at) ---
    def saldiri_mi(r):
        e = r.get("etiket", "normal")
        taban = e[:-len("_etkilenmis")] if e.endswith("_etkilenmis") else e
        return taban != "normal"
    atak_bayrak = [saldiri_mi(r) for r in rows]
    t_ns = [int(r["t_ns"]) for r in rows]

    # --- 2 + 4: canli cozumleyiciyi besle, her kararin suresini ve durumunu kaydet ---
    c = CanliCozumleyici(str(ONNX), str(OLCEK))
    print(f"normal_onyargi (esik): {c.normal_onyargi}")
    islem_ms = []
    durum_idx = {}   # frame_idx -> durum  (pencere o cerceve ile biter)
    for i, r in enumerate(rows):
        t0 = time.perf_counter()
        k = c.ekle(r)
        dt = (time.perf_counter() - t0) * 1000.0
        if k is not None:
            islem_ms.append(dt)
            durum_idx[i] = k["durum"]
    islem_ms = np.array(islem_ms)

    # --- 1: saf ONNX suresi (tek pencereyi tekrar tekrar calistir) ---
    X = satir_ozellikleri(rows[:PENCERE])
    z = np.load(OLCEK, allow_pickle=True)
    ort, std = z["ort"].astype(np.float32), z["std"].astype(np.float32)
    Xs = ((X - ort) / std).astype(np.float32)[None]
    import onnxruntime as ort_rt
    sess = ort_rt.InferenceSession(str(ONNX), providers=["CPUExecutionProvider"])
    giris = sess.get_inputs()[0].name
    for _ in range(50):
        sess.run(None, {giris: Xs})        # isinma
    saf = []
    for _ in range(2000):
        t0 = time.perf_counter()
        sess.run(None, {giris: Xs})
        saf.append((time.perf_counter() - t0) * 1000.0)
    saf = np.array(saf)

    # --- 3: hat hizi ---
    df = np.diff(np.array(t_ns, dtype=np.int64)) / 1e6   # ms
    df = df[(df > 0) & (df < 1e6)]
    medyan_ms = float(np.median(df)) if len(df) else float("nan")
    fps = 1000.0 / medyan_ms if medyan_ms > 0 else float("nan")
    pencere_sn = PENCERE * medyan_ms / 1000.0

    # --- 4: atak epizotlari + ilk kirmizi gecikmesi ---
    # ardisik saldiri cerceveleri bir epizot (<=10 cerceve bosluga izin ver)
    epizotlar = []
    i = 0
    N = len(rows)
    while i < N:
        if atak_bayrak[i]:
            bas = i
            son = i
            j = i + 1
            bosluk = 0
            while j < N and bosluk <= 10:
                if atak_bayrak[j]:
                    son = j; bosluk = 0
                else:
                    bosluk += 1
                j += 1
            epizotlar.append((bas, son))
            i = son + 1
        else:
            i += 1
    gecikmeler = []
    kacirilan = 0
    for (bas, son) in epizotlar:
        # bas'tan itibaren pencere o cerceveyle biterse (idx>=bas) ilk 'saldiri'
        bulundu = None
        for idx in range(bas, min(son + PENCERE, N)):
            if durum_idx.get(idx) == "saldiri":
                bulundu = idx
                break
        if bulundu is not None:
            gecikmeler.append((t_ns[bulundu] - t_ns[bas]) / 1e6)   # ms
        else:
            kacirilan += 1
    gecikmeler = np.array(gecikmeler)

    print("\n=== 1) ONNX cikarim suresi (Pi 4, saf model.run, 2000 tekrar) ===")
    print(f"  ort {saf.mean():.3f} ms | p50 {yuzdelik(saf,50):.3f} | p95 {yuzdelik(saf,95):.3f} | p99 {yuzdelik(saf,99):.3f}")
    print(f"\n=== 2) Canli islem gecikmesi (oznitelik+olcek+ONNX+karar), {len(islem_ms)} pencere ===")
    print(f"  ort {islem_ms.mean():.3f} ms | p50 {yuzdelik(islem_ms,50):.3f} | p95 {yuzdelik(islem_ms,95):.3f} | p99 {yuzdelik(islem_ms,99):.3f}")
    print(f"\n=== 3) Hat hizi (G3 gercek zaman damgalari) ===")
    print(f"  medyan cerceve araligi {medyan_ms:.2f} ms -> ~{fps:.0f} cerceve/sn | 64'luk pencere suresi ~{pencere_sn:.2f} sn")
    print(f"\n=== 4) Uctan uca alarm gecikmesi (atak ilk cercevesi -> ilk KIRMIZI) ===")
    print(f"  atak epizodu: {len(epizotlar)} | olculen {len(gecikmeler)} | kacirilan {kacirilan}")
    if len(gecikmeler):
        print(f"  ort {gecikmeler.mean():.1f} ms | medyan {yuzdelik(gecikmeler,50):.1f} ms | p95 {yuzdelik(gecikmeler,95):.1f} ms")
        print(f"  <=1000 ms (1 sn hedefi) tutan: {(gecikmeler<=1000).mean()*100:.0f}%")
        print(f"  <=500 ms: {(gecikmeler<=500).mean()*100:.0f}%")


if __name__ == "__main__":
    main()
