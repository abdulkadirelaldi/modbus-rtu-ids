"""Bayt akışını Modbus RTU çerçevelerine böler.

Kural 3,5 karakterlik sessizliktir. Ama işletim sistemi baytları gecikmeli ve
parça parça teslim edebilir; yalnız sessizliğe güvenirsek sağlam çerçeveyi ikiye
böleriz. Bu yüzden iki bilgi birlikte kullanılır: beklenen uzunluk + CRC çerçeveyi
bulur, uzun sessizlik ise bozuk kalıntıyı kapatır.
"""
from __future__ import annotations

from dataclasses import dataclass

from ortak.modbus_rtu import crc_gecerli_mi

OKUMA = (1, 2, 3, 4)


@dataclass
class Cerceve:
    t_ns: int            # ilk baytın alındığı an (duvar saati)
    ham: bytes
    crc_ok: bool
    yon: str             # istek | cevap | bozuk
    bosluk_us: int       # önceki çerçevenin sonundan bu yana geçen süre

    @property
    def adres(self) -> int:
        return self.ham[0] if self.ham else -1

    @property
    def fc(self) -> int:
        return self.ham[1] if len(self.ham) > 1 else -1


def aday_uzunluklar(b: bytes) -> list[int]:
    """Bu baytlarla başlayan bir çerçevenin olası toplam uzunlukları."""
    if len(b) < 2:
        return []
    fc = b[1]
    if fc & 0x80:
        return [5]
    if fc in OKUMA:
        return [8] + ([5 + b[2]] if len(b) > 2 and 0 < b[2] <= 250 else [])
    if fc in (5, 6, 8):
        return [8]
    if fc in (15, 16):
        return [8] + ([9 + b[6]] if len(b) > 6 and 0 < b[6] <= 246 else [])
    return []


class Cozucu:
    def __init__(self, sessizlik_s: float = 0.020):
        # Gerçek t3.5 19200 baud'da 2 ms. Tampon gecikmesini tolere etmek için
        # kalıntıyı kapatma eşiği daha geniş tutulur.
        self.sessizlik_ns = int(sessizlik_s * 1e9)
        self._b: list[tuple[int, int]] = []       # (bayt, t_ns)
        self._son_cerceve_ns = 0
        self._bekleyen: tuple[int, int] | None = None

    def besle(self, veri: bytes, t_ns: int) -> list[Cerceve]:
        cikan = self.sessizlik(t_ns)
        self._b += [(x, t_ns) for x in veri]
        return cikan + self._coz(son=False)

    def sessizlik(self, t_ns: int) -> list[Cerceve]:
        """Veri gelmediğinde de çağır: uzun sessizlik varsa kalıntıyı kapatır."""
        if self._b and t_ns - self._b[-1][1] >= self.sessizlik_ns:
            return self._coz(son=True)
        return []

    def _bul(self, b: bytes) -> int:
        for n in aday_uzunluklar(b):
            if n <= len(b) and crc_gecerli_mi(b[:n]):
                return n
        return 0

    def _coz(self, son: bool) -> list[Cerceve]:
        cikan: list[Cerceve] = []
        while len(self._b) >= 4 or (son and self._b):
            b = bytes(x for x, _ in self._b)
            n = self._bul(b)
            if n:
                cikan.append(self._kes(n, True))
                continue
            # Çerçeve henüz tamamlanmamış olabilir; sessizlik gelmeden karar verme.
            bekle = not son and max(aday_uzunluklar(b), default=0) > len(b)
            # Başta çöp olabilir: içeride sağlam çerçeve var mı?
            kayma = next((i for i in range(1, len(b) - 3) if self._bul(b[i:])), 0)
            if kayma and not bekle:
                cikan.append(self._kes(kayma, False))
                continue
            if son or len(b) > 256:
                cikan.append(self._kes(len(b), False))
                continue
            break
        return cikan

    def _kes(self, n: int, ok: bool) -> Cerceve:
        parca, self._b = self._b[:n], self._b[n:]
        ham, t = bytes(x for x, _ in parca), parca[0][1]
        bosluk = (t - self._son_cerceve_ns) // 1000 if self._son_cerceve_ns else 0
        self._son_cerceve_ns = parca[-1][1]
        return Cerceve(t, ham, ok, self._yon(ham) if ok else "bozuk", max(0, bosluk))

    def _yon(self, ham: bytes) -> str:
        adres, fc = ham[0], ham[1]
        if fc & 0x80:
            self._bekleyen = None
            return "cevap"
        if fc in OKUMA:
            cevap = len(ham) == 5 + ham[2]
        elif fc in (15, 16):
            cevap = len(ham) == 8 and self._bekleyen == (adres, fc)
        else:                                     # 05/06/08: cevap isteğin aynısıdır
            cevap = self._bekleyen == (adres, fc)
        self._bekleyen = None if cevap else (adres, fc)
        return "cevap" if cevap else "istek"
