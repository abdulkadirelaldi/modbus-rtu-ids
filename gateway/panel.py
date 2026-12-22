"""Bekçi paneli: canlı saldırı tespitini web ekranında + trafik ışığında gösterir.

Tekrar (demo, donanımsız):
    python -m gateway.panel --kaynak tekrar --dosya data/labeled/G3.csv --fps 25
Gerçek hat (Pi 5):
    python -m gateway.panel --kaynak seri --port /dev/ttyAMA0

Ekran: http://<pi-ip>:8000  (sergide dizüstünün tarayıcısından açılır)
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import time
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from gateway.canli import CanliCozumleyici, cerceve_dict
from gateway.trafik import TrafikIsigi

AYAR = {"kaynak": "tekrar", "dosya": "data/labeled_gercek/G3.csv", "port": None, "fps": 25.0,
        "model": "models/gercek/model.onnx", "olcek": "models/gercek/olcek.npz"}
STATIK = Path(__file__).parent / "panel_statik" / "index.html"

app = FastAPI()
_baglantilar: set[WebSocket] = set()
_coz: CanliCozumleyici | None = None
_isik = TrafikIsigi()


async def _yayinla(mesaj: dict) -> None:
    for ws in list(_baglantilar):
        try:
            await ws.send_json(mesaj)
        except Exception:
            _baglantilar.discard(ws)


async def _karar_isle(k: dict) -> None:
    if k is None:
        return
    _isik.ayarla(k["durum"])
    await _yayinla(k)


async def _besle_tekrar() -> None:
    """CSV'yi döngüde oynatır (demo sonsuz sürer)."""
    gecikme = 1.0 / max(AYAR["fps"], 1.0)
    rows = list(csv.DictReader(open(AYAR["dosya"])))
    while True:
        for r in rows:
            await _karar_isle(_coz.ekle(r))
            await asyncio.sleep(gecikme)
        await asyncio.sleep(1.0)      # tur arası kısa duraklama


async def _besle_seri() -> None:
    """Gerçek hattan pasif okur (dinle.py ile aynı; hiçbir şey yazmaz)."""
    import serial
    from ortak import harita as H
    from ortak.cozucu import Cozucu
    coz = Cozucu()
    s = serial.Serial(AYAR["port"], H.BAUD, parity=H.PARITE, timeout=0.002)
    s.reset_input_buffer()
    try:
        while True:
            veri = await asyncio.to_thread(s.read, 256)
            t = time.time_ns()
            cerceveler = coz.besle(veri, t) if veri else coz.sessizlik(t)
            for c in cerceveler:
                await _karar_isle(_coz.ekle(cerceve_dict(c)))
            if not veri:
                await asyncio.sleep(0.001)
    finally:
        s.close()


@app.on_event("startup")
async def basla():
    global _coz
    _coz = CanliCozumleyici(AYAR["model"], AYAR["olcek"])
    besleyici = _besle_seri if AYAR["kaynak"] == "seri" else _besle_tekrar
    asyncio.create_task(besleyici())


@app.get("/")
async def kok():
    return HTMLResponse(STATIK.read_text(encoding="utf-8"))


@app.websocket("/ws")
async def ws(soket: WebSocket):
    await soket.accept()
    _baglantilar.add(soket)
    try:
        while True:
            await soket.receive_text()     # istemciden gelen (yoksa bekler)
    except WebSocketDisconnect:
        _baglantilar.discard(soket)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--kaynak", choices=["tekrar", "seri"], default="tekrar")
    a.add_argument("--dosya", default="data/labeled_gercek/G3.csv", help="tekrar için CSV")
    a.add_argument("--port", help="seri için port (ör. /dev/ttyAMA0)")
    a.add_argument("--fps", type=float, default=25.0, help="tekrar hızı")
    a.add_argument("--model", default="models/gercek/model.onnx", help="ONNX model")
    a.add_argument("--olcek", default="models/gercek/olcek.npz", help="ölçekleyici")
    a.add_argument("--host", default="0.0.0.0")
    a.add_argument("--http", type=int, default=8000)
    p = a.parse_args()
    AYAR.update(kaynak=p.kaynak, dosya=p.dosya, port=p.port, fps=p.fps,
                model=p.model, olcek=p.olcek)
    if p.kaynak == "seri" and not p.port:
        a.error("--kaynak seri için --port gerekli")

    import uvicorn
    uvicorn.run(app, host=p.host, port=p.http, log_level="warning")


if __name__ == "__main__":
    main()
