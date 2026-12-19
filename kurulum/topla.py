"""Kayıt oturumu bitince: Pi 5 (bekçi) ve Pi 4 (saldırgan) kayıtlarını toplar, saat farkını
ölçer, etiketler, kalite raporu verir. Windows, Mac ve Linux'ta çalışır (ssh/scp yeter).
Gerçek veri AYRI klasöre gider: data/raw_gercek, data/labeled_gercek.

    python -m kurulum.topla G1 --kullanici kadir
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


def saat_farki(hedef, tekrar=10):
    """Uzak saat − bu bilgisayar (ms). Tek ssh oturumunda ping-pong; en kısa turu kullanır."""
    p = subprocess.Popen(["ssh", hedef, "while read x; do date +%s%N; done"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    olcum = []
    for i in range(tekrar + 1):
        t0 = time.time_ns()
        p.stdin.write("x\n")
        p.stdin.flush()
        satir = p.stdout.readline()
        t1 = time.time_ns()
        if not satir:
            sys.exit(f"[X] {hedef} cevap vermedi: önce 'ssh {hedef}' elle çalışıyor mu bak")
        if i:  # ilk tur bağlantı kurma süresini içerir
            olcum.append((t1 - t0, int(satir) - (t0 + t1) // 2))
    p.stdin.close()
    p.wait()
    tur, fark = min(olcum)
    return fark / 1e6, tur / 1e6


def main():
    a = argparse.ArgumentParser()
    a.add_argument("gece", choices=["G1", "G2", "G3"])
    a.add_argument("--kullanici", required=True, help="Pi'lerdeki kullanıcı adı")
    a.add_argument("--bekci", default="bekci.local")
    a.add_argument("--saldirgan", default="saldirgan.local")
    n = a.parse_args()
    os.chdir(KOK)
    bekci, saldirgan = f"{n.kullanici}@{n.bekci}", f"{n.kullanici}@{n.saldirgan}"
    ham, etiketli = Path("data/raw_gercek") / n.gece, Path("data/labeled_gercek")
    ham.mkdir(parents=True, exist_ok=True)
    etiketli.mkdir(parents=True, exist_ok=True)

    print("== saat farkı")
    farklar = []
    for h in (bekci, saldirgan):
        f, tur = saat_farki(h)
        farklar.append(f)
        print(f"  {h}: {f:+.1f} ms (gidiş-dönüş {tur:.0f} ms)")
    ara = farklar[1] - farklar[0]
    print(f"  Pi 4 − Pi 5: {ara:+.1f} ms → "
          + ("uygun" if abs(ara) <= 20 else "BÜYÜK: iki Pi'de 'sudo timedatectl set-ntp true'"))

    print("== dosyalar")
    uzak = f"modbus-rtu-ids/data/raw/{n.gece}"
    subprocess.run(["scp", "-q", f"{bekci}:{uzak}/rs485.csv", str(ham)], check=True)
    subprocess.run(["scp", "-q", f"{saldirgan}:{uzak}/saldiri_log.jsonl", str(ham)], check=True)

    print("== etiketleme", flush=True)
    subprocess.run([sys.executable, "-m", "saldiri.etiketle", "--gece", str(ham),
                    "--cikti", str(etiketli)], check=True)
    print("== kalite", flush=True)
    sys.exit(subprocess.run([sys.executable, "-m", "saldiri.kalite", "--gece", str(ham),
                             "--etiketli", str(etiketli / f"{n.gece}.csv")]).returncode)


if __name__ == "__main__":
    main()
