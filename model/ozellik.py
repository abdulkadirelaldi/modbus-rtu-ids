"""Öznitelik çıkarımı: etiketli çerçeve kaydını (CSV) modelin girdisine çevirir.

Girdi kaydı (saldiri/etiketle.py çıktısı) sütunları:
    t_ns, yon, adres, fc, ham, crc_ok, bosluk_us, etiket, pencere_etiket

Her çerçeveden 12 sayısal öznitelik çıkarırız; sonra 64 çerçevelik kayan pencere
oluştururuz -> model girdisi (pencere, 64, 12). Pencere etiketi: içindeki saldırı
türü (yoksa 'normal'). Böylece bekçi "şu an saldırı var mı, hangisi" diye bakar.

Öznitelikler (hepsi ~[0,1] aralığına çekili, ölçekleyici sonradan ince ayar yapar):
     0 istek mi            6 boşluk (log, hat sessizliği -> zamanlama saldırıları)
     1 cevap mı            7 veri uzunluğu (yük bayt sayısı)
     2 CRC geçerli mi      8 ilk yük baytı
     3 adres (0..8)        9 ilk 16-bit register değeri
     4 fonksiyon kodu     10 değer değişimi (aynı adres+fc) -> kayma saldırısı
     5 çerçeve uzunluğu   11 boşluk değişimi -> sel/replay ritmi
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

OZELLIK_SAYISI = 12
PENCERE = 64

# Sınıf sırası sabit: normal = 0. Genişletilmiş katalog (3 katman, 14 saldırı ailesi).
#   Ağ:    C1 sel  C2 komut  C3 replay  C4 sahte cevap  C5 keşif  C6 biçimsiz  C7 yayın
#   Fizik: S2 drift  S4 spike  S5 freeze  S6 bias  S7 salınım
#   Gizli: X1 low-and-slow  X2 koordineli
SINIFLAR = ["normal", "C1", "C2", "C3", "C4", "C5", "C6", "C7",
            "S2", "S4", "S5", "S6", "S7", "X1", "X2"]
SINIF_INDEKS = {s: i for i, s in enumerate(SINIFLAR)}

# Saldırı VEKTÖRÜ (hatta nasıl geldiği): protokol düzeyinde ayırt edilebilen sınıf.
# C4 ve tüm fiziksel saldırılar (S*) aynı "sahte cevap" vektörüdür — aralarındaki
# fark yalnız enjekte edilen DEĞER örüntüsüdür; bunu fizik-kanıt katmanı ayırır.
VEKTOR = ["normal", "sel", "komut", "replay", "sahte_cevap",
          "kesif", "bicimsiz", "yayin", "low_slow", "koordineli"]
_SINIF_VEKTOR = {"normal": "normal", "C1": "sel", "C2": "komut", "C3": "replay",
                 "C4": "sahte_cevap", "C5": "kesif", "C6": "bicimsiz", "C7": "yayin",
                 "S2": "sahte_cevap", "S4": "sahte_cevap", "S5": "sahte_cevap",
                 "S6": "sahte_cevap", "S7": "sahte_cevap", "X1": "low_slow", "X2": "koordineli"}
VEKTOR_INDEKS = {v: i for i, v in enumerate(VEKTOR)}
# ince sınıf indeksi -> vektör indeksi
SINIF_VEKTOR_IDX = {i: VEKTOR_INDEKS[_SINIF_VEKTOR[s]] for i, s in enumerate(SINIFLAR)}


def _deger16(ham: str) -> int:
    """Çerçevenin ilk yük (adres+fc sonrası) 16-bitlik değeri; yoksa 0."""
    if len(ham) >= 8:
        return int(ham[4:8], 16)
    return 0


def _tanh01(x: float) -> float:
    """İşaretli değişimi [0,1]'e sıkıştır (0.5 = değişim yok)."""
    return 0.5 + 0.5 * math.tanh(x)


def satir_ozellikleri(satirlar: list[dict]) -> np.ndarray:
    """CSV satırlarını (N,12) float32 öznitelik dizisine çevirir."""
    N = len(satirlar)
    X = np.zeros((N, OZELLIK_SAYISI), dtype=np.float32)
    son_deger: dict[tuple, int] = {}   # (adres,fc) -> son değer, kayma için
    son_bosluk_log = 0.0
    for i, s in enumerate(satirlar):
        yon = s["yon"]
        adres = int(s["adres"])
        fc = int(s["fc"])
        ham = s["ham"]
        crc_ok = int(s["crc_ok"])
        bosluk = float(s["bosluk_us"])
        uzunluk = len(ham) // 2

        bosluk_log = math.log1p(max(bosluk, 0.0)) / 14.0
        deger = _deger16(ham)
        anahtar = (adres, fc)
        d_deger = deger - son_deger.get(anahtar, deger)
        son_deger[anahtar] = deger

        X[i, 0] = 1.0 if yon == "istek" else 0.0
        X[i, 1] = 1.0 if yon == "cevap" else 0.0
        X[i, 2] = float(crc_ok)
        X[i, 3] = min(adres, 8) / 8.0
        X[i, 4] = min(fc, 255) / 255.0
        X[i, 5] = min(uzunluk, 16) / 16.0
        X[i, 6] = min(bosluk_log, 1.0)
        X[i, 7] = min(max(uzunluk - 4, 0), 8) / 8.0
        X[i, 8] = (int(ham[4:6], 16) if len(ham) >= 6 else 0) / 255.0
        X[i, 9] = deger / 65535.0
        X[i, 10] = _tanh01(d_deger / 500.0)       # kayma: küçük ama sürekli
        X[i, 11] = _tanh01((bosluk_log - son_bosluk_log) * 3.0)
        son_bosluk_log = bosluk_log
    return X


def _pencere_etiketi(etiketler: list[str]) -> int:
    """Penceredeki çerçeve etiketlerinden pencere sınıfını (indeks) üretir.

    '_etkilenmis' ekini at; saldırı türü varsa onu, yoksa normal. Etkilenen
    çerçeveler de saldırı kanıtı sayılır (tespit duyarlılığı için)."""
    sayac: dict[str, int] = {}
    for e in etiketler:
        taban = e[:-len("_etkilenmis")] if e.endswith("_etkilenmis") else e
        if taban != "normal":
            sayac[taban] = sayac.get(taban, 0) + 1
    if not sayac:
        return SINIF_INDEKS["normal"]
    tur = max(sayac, key=sayac.get)
    return SINIF_INDEKS.get(tur, SINIF_INDEKS["normal"])


def pencereler(satirlar: list[dict], adim: int) -> tuple[np.ndarray, np.ndarray]:
    """Kayan pencere: (M,64,12) girdi ve (M,) etiket üretir.

    adim: kayma adımı (küçük adım = eğitimde daha çok örnek)."""
    X = satir_ozellikleri(satirlar)
    etk = [s.get("etiket", "normal") for s in satirlar]
    pX, py = [], []
    for b in range(0, len(satirlar) - PENCERE + 1, adim):
        pX.append(X[b:b + PENCERE])
        py.append(_pencere_etiketi(etk[b:b + PENCERE]))
    if not pX:
        return (np.zeros((0, PENCERE, OZELLIK_SAYISI), np.float32),
                np.zeros((0,), np.int64))
    return np.stack(pX).astype(np.float32), np.array(py, dtype=np.int64)


def csv_oku(yol: str | Path) -> list[dict]:
    with open(yol, newline="") as f:
        return list(csv.DictReader(f))
