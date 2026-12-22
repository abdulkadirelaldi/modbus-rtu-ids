"""Eğitilmiş modeli ONNX'e çevirir (Pi 5'te onnxruntime ile çalıştırmak için).

    python -m model.disa_aktar

models/model.pt -> models/model.onnx. Çıktıyı onnxruntime ile torch'a karşı
doğrular (aynı mı). Ölçekleyici (olcek.npz) Pi'de öznitelik çıkarımından sonra
uygulanır; ONNX'e dahil değildir (ham öznitelik girer).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch

from model.agir import SaldiriTespit
from model.ozellik import OZELLIK_SAYISI, PENCERE


def main():
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("--kok", type=Path, default=Path("models"),
                   help="model.pt/olcek.npz klasörü (gerçek için models/gercek)")
    kok = a.parse_args().kok
    model = SaldiriTespit()
    model.load_state_dict(torch.load(kok / "model.pt", map_location="cpu"))
    model.eval()

    ornek = torch.randn(1, PENCERE, OZELLIK_SAYISI)
    onnx_yol = kok / "model.onnx"
    torch.onnx.export(
        model, ornek, str(onnx_yol),
        input_names=["pencere"], output_names=["puan"],
        dynamic_axes={"pencere": {0: "toplu"}, "puan": {0: "toplu"}},
        opset_version=17,
        dynamo=False,          # eski TorchScript aktarıcı (onnxscript gerektirmez)
    )
    print(f"ONNX kaydedildi -> {onnx_yol}")

    # Doğrulama: onnxruntime çıktısı torch ile eşleşiyor mu?
    try:
        import onnxruntime as ort
        oturum = ort.InferenceSession(str(onnx_yol), providers=["CPUExecutionProvider"])
        test = torch.randn(4, PENCERE, OZELLIK_SAYISI)
        with torch.no_grad():
            t = model(test).numpy()
        o = oturum.run(None, {"pencere": test.numpy()})[0]
        fark = float(np.abs(t - o).max())
        print(f"torch vs onnx en buyuk fark: {fark:.2e}", "(OK)" if fark < 1e-4 else "(FARKLI!)")
    except ImportError:
        print("onnxruntime yok, dogrulama atlandi")


if __name__ == "__main__":
    main()
