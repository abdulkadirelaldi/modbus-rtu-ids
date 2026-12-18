"""Kayıt oturumu kalite raporu: etiketli gece gerçekten kullanılabilir mi?

Kontroller:
  * saldırı logundaki her aile, dinleyici kaydında en az bir TAM eşleşen çerçeveyle görünüyor mu
    (görünmüyorsa: saat kayması, kablo, ya da saldırgan hatta yazamıyor)
  * masum (N0) çerçeveler normal etiketli ve verici = saldirgan_cihaz mı
  * bozuk (CRC) çerçeve oranı makul mü (sel saldırısı dışında %5'in altı beklenir)
  * kayıtta boşluk (dinleyici kesintisi) var mı

    python -m saldiri.kalite --gece data/raw/G1 --etiketli data/labeled_gercek/G1.csv
Çıkış kodu 0 = kullanılabilir.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

AILELER = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "S2", "S4", "S5", "S6", "S7", "X1", "X2"]


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--gece", type=Path, required=True)
    a.add_argument("--etiketli", type=Path, required=True)
    p = a.parse_args()

    log = [json.loads(x) for x in (p.gece / "saldiri_log.jsonl").read_text().splitlines() if x.strip()]
    gonderilen = {}
    for k in log:
        if k["olay"] == "cerceve":
            gonderilen[k["tur"]] = gonderilen.get(k["tur"], 0) + 1
    satir = list(csv.DictReader(open(p.etiketli, newline="")))
    sorun = []

    print(f"{p.etiketli.name}: {len(satir)} çerçeve")
    sure = (int(satir[-1]["t_ns"]) - int(satir[0]["t_ns"])) / 1e9
    print(f"  süre {sure/60:.1f} dk")

    tam = {}
    for s in satir:
        tam[s["etiket"]] = tam.get(s["etiket"], 0) + 1
    print("\n  aile  gönderilen  hatta tam eşleşen")
    for f in AILELER:
        g, t = gonderilen.get(f, 0), tam.get(f, 0)
        isaret = "✅" if t > 0 else ("—" if g == 0 else "❌")
        print(f"  {isaret} {f:4s} {g:8d}  {t:8d}")
        if g and not t:
            sorun.append(f"{f}: {g} çerçeve gönderildi, hiçbiri hatta eşleşmedi")

    n0 = [s for s in satir if s.get("verici") == "saldirgan_cihaz" and s["etiket"] == "normal"]
    print(f"\n  masum N0: gönderilen {gonderilen.get('N0', 0)}, hatta normal+saldırgan_cihaz {len(n0)}")
    if gonderilen.get("N0") and not n0:
        sorun.append("N0 masum trafik hatta görünmüyor")

    sel_disi = [s for s in satir if not s["etiket"].startswith("C1")]
    bozuk = sum(1 for s in sel_disi if s["crc_ok"] == "0") / max(len(sel_disi), 1)
    print(f"  bozuk çerçeve oranı (sel dışı): {bozuk:.1%}")
    if bozuk > 0.05:
        sorun.append(f"bozuk oranı yüksek ({bozuk:.1%}): termination/bias/GND kontrol et")

    bosluk = max((int(b["t_ns"]) - int(a_["t_ns"])) / 1e9 for a_, b in zip(satir, satir[1:]))
    print(f"  en uzun sessizlik: {bosluk:.1f} s")
    if bosluk > 5:
        sorun.append(f"kayıtta {bosluk:.0f} s boşluk: dinleyici ya da master durmuş olabilir")

    print("\nSONUÇ:", "kullanılabilir ✅" if not sorun else "SORUNLU ❌")
    for x in sorun:
        print("  -", x)
    return 0 if not sorun else 1


if __name__ == "__main__":
    sys.exit(main())
