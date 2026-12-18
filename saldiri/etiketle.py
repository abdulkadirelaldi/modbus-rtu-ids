"""Sabah çalışır: dinleyici kaydını (rs485.csv) saldırı loguyla (saldiri_log.jsonl) eşleştirir.

İki seviyeli etiket:
  - mesaj: her çerçeve bir saldırı olayının [başlangıç-ε, bitiş+ε] aralığına ve
    (tam eşleşme için) saldırganın gönderdiği bayta göre etiketlenir.
  - pencere: sabit uzunluklu kayan pencere; içinde saldırı çerçevesi varsa pencere o türle.

    python -m saldiri.etiketle --gece data/raw/G1 --cikti data/labeled
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

EPS_NS = 60_000_000          # 60 ms: saldırı anı ile dinleyici damgası arası tolerans
MASUM = {"N0"}               # saldırgan cihazın masum trafiği: olay penceresi açmaz, etiketi normal


def olaylari_oku(jsonl: Path) -> list[dict]:
    olaylar, acik = [], {}
    for satir in jsonl.read_text().splitlines():
        if not satir.strip():
            continue
        k = json.loads(satir)
        if k.get("tur") in MASUM:
            continue
        if k["olay"] == "baslangic":
            acik[k["tur"]] = k["t_ns"]
        elif k["olay"] == "bitis" and k["tur"] in acik:
            olaylar.append({"tur": k["tur"], "bas": acik.pop(k["tur"]) - EPS_NS, "bit": k["t_ns"] + EPS_NS})
    for tur, bas in acik.items():                    # kapanmamış (Ctrl+C) olayı da say
        olaylar.append({"tur": tur, "bas": bas - EPS_NS, "bit": 1 << 62})
    return olaylar


def gonderilen_oku(jsonl: Path) -> dict[str, list[int]]:
    """ham bayt (hex) -> saldırının gönderdiği anlar; tam bayt eşleşmesi için."""
    d: dict[str, list[int]] = {}
    for satir in jsonl.read_text().splitlines():
        if not satir.strip():
            continue
        k = json.loads(satir)
        if k["olay"] == "cerceve":
            d.setdefault(k["ham"], []).append(k["t_ns"])
    return d


def etiketle(t_ns: int, ham: str, olaylar: list[dict], gonderilen: dict[str, list[int]]) -> str:
    anlar = gonderilen.get(ham, [])
    tam = any(abs(t_ns - a) <= EPS_NS for a in anlar)
    for o in olaylar:
        if o["bas"] <= t_ns <= o["bit"]:
            return o["tur"] if tam else o["tur"] + "_etkilenmis"
    return "normal"


def verici(t_ns: int, ham: str, yon: str, gonderilen: dict[str, list[int]]) -> str:
    """Çerçeveyi fiziksel olarak kim gönderdi? (elektriksel göz kanıtının doğrusu)
    Saldırgan cihazın her gönderimi (saldırı ya da masum) logda; gerisi yöne göre."""
    if any(abs(t_ns - a) <= EPS_NS for a in gonderilen.get(ham, [])):
        return "saldirgan_cihaz"
    return "master" if yon == "istek" else "slave"


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--gece", type=Path, required=True, help="data/raw/G1")
    a.add_argument("--cikti", type=Path, required=True, help="data/labeled")
    a.add_argument("--pencere", type=int, default=64)
    p = a.parse_args()
    olaylar = olaylari_oku(p.gece / "saldiri_log.jsonl")
    gonderilen = gonderilen_oku(p.gece / "saldiri_log.jsonl")
    p.cikti.mkdir(parents=True, exist_ok=True)

    satirlar = list(csv.DictReader(open(p.gece / "rs485.csv")))
    sayac: dict[str, int] = {}
    with open(p.cikti / f"{p.gece.name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_ns", "yon", "adres", "fc", "ham", "crc_ok", "bosluk_us", "etiket", "pencere_etiket", "verici"])
        etiketler = [etiketle(int(s["t_ns"]), s["ham"], olaylar, gonderilen) for s in satirlar]
        for i, s in enumerate(satirlar):
            pen = etiketler[i:i + p.pencere]
            saldiri = next((e for e in pen if e != "normal" and not e.endswith("_etkilenmis")), "")
            pencere_et = saldiri or ("normal" if all(e == "normal" for e in pen) else "etkilenmis")
            w.writerow([s["t_ns"], s["yon"], s["adres"], s["fc"], s["ham"], s["crc_ok"],
                        s["bosluk_us"], etiketler[i], pencere_et,
                        verici(int(s["t_ns"]), s["ham"], s["yon"], gonderilen)])
            sayac[etiketler[i]] = sayac.get(etiketler[i], 0) + 1

    print(f"{len(satirlar)} cerceve etiketlendi -> {p.cikti / (p.gece.name + '.csv')}")
    for k in sorted(sayac):
        print(f"  {k:20s} {sayac[k]}")


if __name__ == "__main__":
    main()
