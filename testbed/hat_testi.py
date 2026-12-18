"""Kurulum günü hat testi: her slave'e ham Modbus sorgusu yollar, ne olduğunu TEŞHİSLE söyler.

master.py'den farkı: pymodbus kullanmaz, hattan gelen HAM baytları görür. Böylece
"cevap yok" / "yankı" / "CRC bozuk" / "parite ayarı yanlış" ayrımı yapılabilir.

    Windows (HP):  python -m testbed.hat_testi --port COM5
    Tek kart:      python -m testbed.hat_testi --port COM5 --adres 2 --tekrar 50
    Mac sanal hat: python -m testbed.hat_testi --port /tmp/hat/master

Çıkış kodu 0 = tüm slave'ler sağlam.
"""
from __future__ import annotations

import argparse
import struct
import sys
import time

import serial

from ortak import harita as H
from ortak.modbus_rtu import cerceve_olustur, crc_gecerli_mi

KART = {1: "S1 sıcaklık (G071RB)", 2: "S2 pompa (F401RE)", 3: "S3 tank (L152RE)"}
OLCEK = {1: ("sıcaklık", 10, "°C"), 2: ("akım", 100, "A"), 3: ("seviye", 10, "%")}


def sorgu(s: serial.Serial, adres: int) -> tuple[str, bytes, float]:
    """FC04 IR0'dan 1 register okur. Döner: (durum, ham cevap, gecikme ms)."""
    istek = cerceve_olustur(adres, 0x04, struct.pack(">HH", 0, 1))
    s.reset_input_buffer()
    t0 = time.perf_counter()
    s.write(istek)
    s.flush()
    beklenen = 7                          # adr fc n hi lo crc crc
    ham = b""
    son = time.perf_counter()
    while time.perf_counter() - t0 < 0.3:
        parca = s.read(s.in_waiting or 1)
        if parca:
            ham += parca
            son = time.perf_counter()
            if len(ham) >= beklenen + (len(istek) if ham.startswith(istek) else 0):
                break
        elif ham and time.perf_counter() - son > 0.02:
            break
    ms = (time.perf_counter() - t0) * 1000

    if ham.startswith(istek):             # adaptör kendi gönderdiğini de duyuyorsa
        ham = ham[len(istek):]
        if not ham:
            return "yanki", istek, ms
    if not ham:
        return "sessiz", ham, ms
    if not crc_gecerli_mi(ham):
        return "crc", ham, ms
    if ham[0] != adres:
        return "baska_adres", ham, ms
    if ham[1] & 0x80:
        return "istisna", ham, ms
    return "tamam", ham, ms


TESHIS = {
    "sessiz": [
        "Kart güçlü mü, kod yüklü mü? (her sorguda yeşil LED kısa yanıp sönmeli)",
        "LED yanıp sönüyor ama cevap yok -> DE (PA8/D7) MAX485 pin 2+3'e bağlı mı?",
        "LED hiç yanmıyor -> A/B ters olabilir; ya da RO->PA10 (D2) kablosu yok",
        "Ortak GND: Waveshare GND'si breadboard GND rayına bağlı mı?",
    ],
    "crc": [
        "Bayt geliyor ama bozuk: parite/baud uyuşmuyor ya da hat gürültülü",
        "Termination iki uçta mı (2×270 Ω paralel)? Bias dirençleri takılı mı?",
        "Aynı adreste iki cihaz cevap veriyor olabilir (slave_sim açık kaldı mı?)",
    ],
    "yanki": [
        "Yalnızca kendi sorgumuz geri geliyor: slave cevap vermiyor (bkz. sessiz)",
    ],
    "baska_adres": ["Başka bir slave cevap verdi: kartlara doğru KART=s1/s2/s3 yüklendi mi?"],
    "istisna": ["Slave yaşıyor ama istisna döndü: register haritası (ortak/harita.py) uyuşmuyor"],
}


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--port", required=True)
    a.add_argument("--adres", type=int, nargs="*", default=[1, 2, 3])
    a.add_argument("--tekrar", type=int, default=10, help="her slave'e kaç sorgu")
    a.add_argument("--ham", action="store_true", help="her cevabı hex yaz")
    o = a.parse_args()

    try:
        s = serial.Serial(o.port, H.BAUD, bytesize=8, parity=serial.PARITY_EVEN,
                          stopbits=1, timeout=0.02)
    except serial.SerialException as e:
        print(f"Port açılamadı: {e}\n  Windows: Aygıt Yöneticisi -> Bağlantı noktaları (COM ve LPT)")
        return 2

    print(f"Hat testi  {o.port}  {H.BAUD} 8E1  ({o.tekrar} sorgu/slave)\n")
    hepsi_tamam = True
    for adr in o.adres:
        sayac: dict[str, int] = {}
        gecikmeler, degerler, ornek = [], [], b""
        for _ in range(o.tekrar):
            durum, ham, ms = sorgu(s, adr)
            sayac[durum] = sayac.get(durum, 0) + 1
            if durum == "tamam":
                gecikmeler.append(ms)
                degerler.append(struct.unpack(">H", ham[3:5])[0])
            elif not ornek:
                ornek = ham
            if o.ham:
                print(f"  [{adr}] {durum:<11} {ms:6.1f} ms  {ham.hex(' ')}")
            time.sleep(0.05)

        ok = sayac.get("tamam", 0)
        isaret = "✅" if ok == o.tekrar else ("⚠️ " if ok else "❌")
        print(f"{isaret} Adres {adr} — {KART.get(adr, '?')}: {ok}/{o.tekrar} doğru cevap")
        if gecikmeler:
            ad, bol, birim = OLCEK.get(adr, ("IR0", 1, ""))
            print(f"     cevap süresi ort {sum(gecikmeler)/len(gecikmeler):.1f} ms, "
                  f"{ad} son değer {degerler[-1]/bol:g} {birim}")
        for durum, n in sayac.items():
            if durum == "tamam":
                continue
            hepsi_tamam = False
            print(f"     {durum}: {n} kez" + (f"  (örnek: {ornek.hex(' ')})" if ornek else ""))
            for ipucu in TESHIS.get(durum, []):
                print(f"       → {ipucu}")
        if ok != o.tekrar:
            hepsi_tamam = False
    s.close()
    print("\nSONUÇ:", "hat sağlam, master'a geçilebilir." if hepsi_tamam
          else "sorun var, yukarıdaki ipuçlarını sırayla dene.")
    return 0 if hepsi_tamam else 1


if __name__ == "__main__":
    sys.exit(main())
