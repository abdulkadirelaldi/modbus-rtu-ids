"""Canlı çözümleyici: akan Modbus çerçevelerini modelin kararına çevirir.

Son 64 çerçeveyi tamponlar; her yeni çerçevede öznitelik çıkarır, ölçekler,
ONNX modelini çalıştırır ve bir karar sözlüğü döndürür:
    {t_ns, durum, sinif, guven, puanlar, tesis, son}
durum: 'normal' (yeşil) · 'supheli' (sarı, model emin değil) · 'saldiri' (kırmızı)

Hem gerçek hatta (seri) hem tekrar (CSV) kaynağıyla çalışır; panel bunu besler.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
import onnxruntime as ort

from model.ozellik import OZELLIK_SAYISI, PENCERE, satir_ozellikleri

SUPHE_ESIK = 0.60     # en yüksek olasılık bunun altındaysa: şüphe (sarı)


def _softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - x.max())
    return e / e.sum()


class CanliCozumleyici:
    def __init__(self, model_yol="models/model.onnx", olcek_yol="models/olcek.npz"):
        self.oturum = ort.InferenceSession(str(model_yol),
                                           providers=["CPUExecutionProvider"])
        z = np.load(olcek_yol, allow_pickle=True)
        self.ort_ = z["ort"].astype(np.float32)
        self.std = z["std"].astype(np.float32)
        self.siniflar = [str(s) for s in z["siniflar"]]
        self.normal_idx = self.siniflar.index("normal") if "normal" in self.siniflar else 0
        # P0-1 karar eşiği: normal sınıfına önyargı (G1+G2 doğrulamasında seçildi).
        # esik.json yoksa 0 -> davranış değişmez. Yanlış alarmı düşürür.
        self.normal_onyargi = 0.0
        esik_yol = Path(model_yol).parent / "esik.json"
        if esik_yol.exists():
            try:
                self.normal_onyargi = float(json.loads(esik_yol.read_text(encoding="utf-8")).get("normal_bias", 0.0))
            except Exception:
                self.normal_onyargi = 0.0
        self.tampon: deque[dict] = deque(maxlen=PENCERE)
        self.tesis = {"sicaklik": None, "akim": None, "seviye": None}

    def _tesis_guncelle(self, c: dict) -> None:
        """Cevap çerçevesinden register değerini çözüp tesis göstergelerine yaz."""
        if c["yon"] != "cevap" or int(c["fc"]) != 4:
            return
        ham = c["ham"]
        if len(ham) < 10:            # [adr][04][bayt][hi][lo]... en az 5 bayt = 10 hex
            return
        deger = int(ham[6:10], 16)
        adr = int(c["adres"])
        if adr == 1:
            self.tesis["sicaklik"] = round(deger / 10, 1)
        elif adr == 2:
            self.tesis["akim"] = round(deger / 100, 2)
        elif adr == 3:
            self.tesis["seviye"] = round(deger / 10, 1)

    def ekle(self, c: dict) -> dict | None:
        """Çerçeve ekler. 64 dolduysa karar sözlüğü, değilse None döndürür."""
        self.tampon.append(c)
        self._tesis_guncelle(c)
        if len(self.tampon) < PENCERE:
            return None

        X = satir_ozellikleri(list(self.tampon))            # (64,12)
        X = ((X - self.ort_) / self.std).astype(np.float32)[None]  # (1,64,12)
        puan = self.oturum.run(None, {"pencere": X})[0][0].copy()
        if self.normal_onyargi:
            puan[self.normal_idx] += self.normal_onyargi   # P0-1 karar eşiği
        olasilik = _softmax(puan)
        idx = int(olasilik.argmax())
        sinif = self.siniflar[idx]
        guven = float(olasilik[idx])

        if sinif == "normal":
            durum = "normal"
        elif guven < SUPHE_ESIK:
            durum = "supheli"
        else:
            durum = "saldiri"

        return {
            "t_ns": int(c["t_ns"]),
            "durum": durum,
            "sinif": sinif,
            "guven": round(guven, 3),
            "puanlar": {self.siniflar[i]: round(float(olasilik[i]), 3)
                        for i in range(len(self.siniflar))},
            "tesis": dict(self.tesis),
            "son": {"yon": c["yon"], "adres": int(c["adres"]),
                    "fc": int(c["fc"]), "crc_ok": int(c["crc_ok"])},
        }


def cerceve_dict(c) -> dict:
    """ortak.cozucu.Cerceve -> çözümleyicinin beklediği sözlük (CSV ile aynı tip)."""
    return {"t_ns": str(c.t_ns), "yon": c.yon, "adres": str(c.adres),
            "fc": str(c.fc), "ham": c.ham.hex(), "crc_ok": str(int(c.crc_ok)),
            "bosluk_us": str(c.bosluk_us)}
