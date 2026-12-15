"""CNN-BiGRU-dikkat modeli: Modbus RTU trafiğinde saldırı tespiti.

Mimari (girdi: pencere, 64 çerçeve, 12 öznitelik):
    1) 1B CNN  : zaman ekseninde yerel örüntüler (sel patlaması, ani boşluk)
    2) BiGRU   : ileri+geri bağlam (replay/kayma gibi uzun ilişkiler)
    3) Dikkat  : 64 adımdan önemli olanları tartar -> tek bağlam vektörü
    4) Sınıf   : tam bağlı katman -> {normal, C1, C2, C3, C4, S2}

Tasarım hedefi: <100k parametre (Pi 5'te hafif, ONNX'e çevrilebilir). Gerçek
parametre ~25k. "Neden böyle": CNN yerel, GRU sıralı, dikkat yorumlanabilirlik
(hangi çerçeve alarmı tetikledi) sağlar -> panelde gerekçe gösterebiliriz.
"""
from __future__ import annotations

import torch
import torch.nn as nn

from model.ozellik import OZELLIK_SAYISI, PENCERE, SINIFLAR


class Dikkat(nn.Module):
    """Zaman adımları üzerinde ağırlıklı toplam (ek açıklanabilirlik verir)."""

    def __init__(self, boyut: int):
        super().__init__()
        self.puan = nn.Linear(boyut, 1)

    def forward(self, h):                       # h: (B, T, boyut)
        a = torch.softmax(self.puan(h).squeeze(-1), dim=1)   # (B, T)
        baglam = torch.bmm(a.unsqueeze(1), h).squeeze(1)      # (B, boyut)
        return baglam, a


class SaldiriTespit(nn.Module):
    def __init__(self, ozellik=OZELLIK_SAYISI, sinif=len(SINIFLAR),
                 cnn=32, gru=32):
        super().__init__()
        # CNN zaman ekseninde çalışır -> (B, ozellik, T) ister
        self.cnn = nn.Sequential(
            nn.Conv1d(ozellik, cnn, 3, padding=1), nn.BatchNorm1d(cnn), nn.ReLU(),
            nn.Conv1d(cnn, cnn, 3, padding=1), nn.BatchNorm1d(cnn), nn.ReLU(),
        )
        self.gru = nn.GRU(cnn, gru, batch_first=True, bidirectional=True)
        self.dikkat = Dikkat(2 * gru)
        self.sinif = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(2 * gru, sinif),
        )

    def forward(self, x, dikkat_dondur=False):   # x: (B, T=64, ozellik=12)
        h = self.cnn(x.transpose(1, 2)).transpose(1, 2)   # (B, T, cnn)
        h, _ = self.gru(h)                                # (B, T, 2*gru)
        baglam, agirlik = self.dikkat(h)                  # (B, 2*gru)
        cikti = self.sinif(baglam)                        # (B, sinif)
        if dikkat_dondur:
            return cikti, agirlik
        return cikti


def parametre_say(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


if __name__ == "__main__":
    m = SaldiriTespit()
    x = torch.randn(4, PENCERE, OZELLIK_SAYISI)
    y = m(x)
    print("cikti:", tuple(y.shape), "| parametre:", parametre_say(m))
