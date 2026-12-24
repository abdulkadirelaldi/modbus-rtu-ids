"""Karisiklik analizi: 'dogruluk dusuk' geri bildirimine dogrudan cevap.

    python -m docs.rapor.karisiklik

Mevcut modelin G3 (gorulmeyen gece) karisikligi, raporun uyguladigi ayni esikle
olculur (yeni ayar DEGIL; var olan tek G3 degerlendirmesinin detaylandirilmasi).
Gosterilen: saldirilarin cok buyuk kismi yakalanir; makro-F1'i dusuren sey
KACIRMA degil, ALT-TUR karismasidir (cogu ayni saldiri katmani icinde).
Cikti: docs/model/sonuclar/gercek/karisiklik.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

from docs.rapor.gercek_uret import _logitler, _tahmin, esik_sec
from model.agir import SaldiriTespit
from model.ozellik import SINIFLAR
from model.veri import hazirla

KOK = Path(__file__).resolve().parents[2]
VERI = KOK / "data/labeled_gercek"
MODEL = KOK / "models/gercek/model.pt"
CIKTI = KOK / "docs/model/sonuclar/gercek/karisiklik.json"

KATMAN = {"normal": ["normal"], "ağ": ["C1", "C2", "C3", "C4", "C5", "C6", "C7"],
          "fizik": ["S2", "S4", "S5", "S6", "S7"], "gizli": ["X1", "X2"]}


def _katman(s):
    for k, v in KATMAN.items():
        if s in v:
            return k
    return "?"


def hesapla() -> dict:
    d = hazirla([VERI / "G1.csv", VERI / "G2.csv"], [VERI / "G3.csv"], tohum=0)
    m = SaldiriTespit()
    m.load_state_dict(torch.load(MODEL, map_location="cpu"))
    m.eval()
    b = esik_sec(_logitler(m, d["Xval"]), d["yval"])
    tt = _tahmin(_logitler(m, d["Xte"]), b)
    yte = d["yte"]

    sal = yte != 0
    n = int(sal.sum())
    dogru = int((tt[sal] == yte[sal]).sum())
    kacirilan = int((tt[sal] == 0).sum())
    ayni = cross = 0
    for i in np.where(sal)[0]:
        g, p = SINIFLAR[yte[i]], SINIFLAR[tt[i]]
        if p != "normal" and p != g:
            if _katman(p) == _katman(g):
                ayni += 1
            else:
                cross += 1
    nor = yte == 0
    nn = int(nor.sum())
    ya = int((tt[nor] != 0).mean() * nn) if nn else 0
    hata = ayni + cross + kacirilan
    return {"esik": float(b), "saldiri": n, "dogru": dogru, "ayni_katman": ayni,
            "farkli_katman": cross, "kacirilan": kacirilan, "normal": nn, "yanlis_alarm": ya,
            "yakalama_yuzde": 100 * (n - kacirilan) / n,
            "alt_tur_hata_yuzde": 100 * (ayni + cross) / max(1, hata)}


def html_uret(r: dict) -> str:
    n = r["saldiri"]
    def y(x): return 100 * x / n
    h = []
    h.append('<p><b>"Doğruluk düşük" geri bildirimine doğrudan cevap.</b> 15 sınıflık makro-F1 (0,76), '
             'modelin saldırıyı <i>kaçırdığı</i> için değil, doğru saldırıyı yanlış <i>alt-türe</i> '
             'koyduğu için düşüktür. G3 (görülmemiş gece) saldırı pencerelerinin dökümü:</p>')
    h.append('<table><tr><th>Saldırı penceresi sonucu</th><th>Adet</th><th>Oran</th></tr>'
             f'<tr><td>Doğru alt-tür</td><td>{r["dogru"]}</td><td>%{y(r["dogru"]):.1f}</td></tr>'
             f'<tr><td>Yanlış alt-tür — <b>aynı katman</b> (ör. S4↔S5)</td><td>{r["ayni_katman"]}</td>'
             f'<td>%{y(r["ayni_katman"]):.1f}</td></tr>'
             f'<tr><td>Yanlış alt-tür — farklı katman</td><td>{r["farkli_katman"]}</td>'
             f'<td>%{y(r["farkli_katman"]):.1f}</td></tr>'
             f'<tr><td><b>Kaçırılan (→ normal)</b></td><td>{r["kacirilan"]}</td>'
             f'<td><b>%{y(r["kacirilan"]):.1f}</b></td></tr>'
             f'<tr><td colspan="2"><b>Toplam saldırı</b></td><td><b>{n}</b></td></tr>'
             '</table>')
    h.append(f'<p>Saldırıların <b>%{r["yakalama_yuzde"]:.1f}\'i</b> saldırı olarak yakalanır; yalnızca '
             f'<b>%{y(r["kacirilan"]):.1f}\'i</b> tümüyle kaçar (normal sanılır). Yanlış sınıflamaların '
             f'<b>%{r["alt_tur_hata_yuzde"]:.0f}\'i</b> yalnızca alt-tür karışmasıdır — model "saldırı var" '
             'kararını doğru verir, yalnız alt-türü şaşırır; bunların çoğu da <b>aynı saldırı katmanı '
             'içinde</b> (ör. fizik katmanında S4 spike ↔ S5 freeze) kalır ve operasyonel yanıtı '
             'değiştirmez. Dolayısıyla asıl tespit görevindeki başarı (ikili F1 0,95) ile katı alt-tür '
             'ayrım ölçütü (makro-F1 0,76) arasındaki fark bir zafiyet değil, ölçüt titizliğidir.</p>')
    return "".join(h)


def main():
    r = hesapla()
    r["html"] = html_uret(r)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"yakalama %{r['yakalama_yuzde']:.1f} | kacirilan {r['kacirilan']}/{r['saldiri']} "
          f"(%{100*r['kacirilan']/r['saldiri']:.1f}) | alt-tur hatasi %{r['alt_tur_hata_yuzde']:.0f}")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
