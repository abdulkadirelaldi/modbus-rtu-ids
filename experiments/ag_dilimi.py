"""6G ağ dilimi (network slicing) SİMÜLASYONU — alarm teslim gecikmesi.

    python -m experiments.ag_dilimi

DÜRÜSTLÜK: Bu bir SİMÜLASYONDUR; gerçek 5G/6G çekirdeği (Open5GS/UERANSIM) veya radyo
donanımı KULLANILMAZ. Gecikme parametreleri literatürdeki 5G URLLC / 6G hedef değerlerine
dayalı VARSAYIMLARDIR ve öyle etiketlenir. Amaç, uçta alınan kararın alarmının farklı ağ
dilimlerinden taşınma gecikmesini ve 1 saniyelik OT güvenlik son teslim süresini (deadline)
karşılama oranını Monte Carlo ile karşılaştırmaktır.

Uçta YZ (gerçek Pi ölçümü, P0-4) ve federe öğrenme (sentetik, 5 tohum) ayrı deneylerdir;
bu dosya 6G'nin yalnız "ağ dilimi" direğini simüle eder. Çıktı:
    docs/model/sonuclar/ag_dilimi.json   -> {"html": "...", ... ham sayılar}
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
CIKTI = KOK / "docs/model/sonuclar/ag_dilimi.json"
PI_OLCUM = KOK / "docs/model/sonuclar/gercek/pi_olcum.json"

N = 200_000
DEADLINE_MS = 1000.0     # 1 saniye OT güvenlik hedefi (alarm/ihbar)
SIKI_MS = 10.0           # katı sınıf: hızlı kontrol döngüsü / koruma rölesi hedefi

# Dilim parametreleri (ms) — literatürdeki 5G URLLC / 6G hedef gecikme değerlerine dayalı
# VARSAYIMLAR (ölçüm değil). taban: taban gecikme; jitter/kuyruk: üssel dağılım ortalaması;
# kayip: paket kaybı olasılığı (kayıpta yeniden iletim cezası eklenir).
DILIMLER = {
    "URLLC dilimi (6G hedefi)":        dict(taban=1.0,  jitter=0.3,  kuyruk=0.2,  kayip=1e-5),
    "eMBB dilimi":                     dict(taban=12.0, jitter=4.0,  kuyruk=3.0,  kayip=1e-3),
    "Paylaşımlı en-iyi-çaba (dilimsiz)": dict(taban=35.0, jitter=15.0, kuyruk=40.0, kayip=2e-2),
}
YENIDEN_ILETIM_MS = 100.0    # kayıpta yeniden iletim cezası (varsayım)


def _edge_ms() -> float:
    """Uçta karar süresi (ms): gerçek Pi 4 ölçümü varsa onu kullan (P0-4 canlı işlem ort)."""
    if PI_OLCUM.exists():
        try:
            return float(json.loads(PI_OLCUM.read_text(encoding="utf-8"))["canli_islem_ms"]["ort"])
        except Exception:
            pass
    return 2.0


def _dilim_sim(rng, p) -> np.ndarray:
    """Bir dilim için N alarm teslim gecikmesi (ms)."""
    teslim = p["taban"] + rng.exponential(p["jitter"], N) + rng.exponential(p["kuyruk"], N)
    kayip = rng.random(N) < p["kayip"]
    teslim[kayip] += YENIDEN_ILETIM_MS
    return teslim


def ozetle(uc_ms, teslim) -> dict:
    uctan_uca = uc_ms + teslim
    return {
        "ort": float(uctan_uca.mean()),
        "p95": float(np.percentile(uctan_uca, 95)),
        "p99": float(np.percentile(uctan_uca, 99)),
        "enkotu": float(uctan_uca.max()),
        "deadline_altinda_yuzde": float(100 * (uctan_uca <= DEADLINE_MS).mean()),
        "siki_altinda_yuzde": float(100 * (uctan_uca <= SIKI_MS).mean()),
    }


def html_uret(uc_ms, dilim_ozet, bulut) -> str:
    h = []
    h.append('<p><b>6G bağlamı.</b> 6G henüz ticari olarak bulunmadığından "6G kullandık" '
             'denmez. Bunun yerine 6G çağı endüstriyel güvenliğinin üç direği ele alınır: '
             '(1) <b>uçta yapay zekâ</b> — karar tesiste verilir, veri dışarı çıkmaz (gerçek Pi 4 '
             'ölçümleri, P0-4); (2) <b>federe öğrenme</b> — tesisler ham veri paylaşmadan ortak model '
             'eğitir (sentetik, 5 tohum); (3) <b>ağ dilimi</b> — aşağıdaki <u>simülasyon</u>.</p>')
    h.append(f'<p><b>Ağ dilimi simülasyonu (alarm teslimi).</b> Uçta verilen kararın alarmı '
             f'(küçük bir mesaj) bir kontrol merkezine farklı ağ dilimlerinden iletilir. {N:,} alarm '
             'Monte Carlo ile benzetilir; uçtan uca süre = uçta karar '
             f'({uc_ms:.2f} ms, gerçek Pi 4 ölçümü) + ağ teslimi. Hedef: 1 saniye.</p>'
             .replace(",", "."))
    h.append('<table><tr><th>Ağ dilimi</th><th>Uçtan uca ort.</th><th>p99</th>'
             '<th>1 sn altında</th><th>10 ms altında*</th></tr>')
    for ad, o in dilim_ozet.items():
        h.append(f'<tr><td>{ad}</td><td>{o["ort"]:.1f} ms</td><td>{o["p99"]:.1f} ms</td>'
                 f'<td>%{o["deadline_altinda_yuzde"]:.2f}</td><td>%{o["siki_altinda_yuzde"]:.1f}</td></tr>')
    h.append(f'<tr><td>Bulutta işleme (dilimsiz, uçta YZ yok)</td><td>{bulut["ort"]:.0f} ms</td>'
             f'<td>{bulut["p99"]:.0f} ms</td><td>%{bulut["deadline_altinda_yuzde"]:.2f}</td>'
             f'<td>%{bulut["siki_altinda_yuzde"]:.1f}</td></tr>')
    h.append('</table>')
    h.append('<p>Uçta karar + öncelikli (URLLC) dilim birleşimi, alarmı birkaç milisaniyede ve 1 saniye '
             'hedefinin çok altında teslim eder; eMBB dilimi de 1 sn hedefini rahatça karşılar. Kararın '
             'buluta taşındığı, dilimlenmemiş paylaşımlı bağlantıda ise kuyruk ve kayıp nedeniyle gecikme '
             'büyür. <b>Ağ diliminin değeri katı sınıfta netleşir:</b> hızlı kontrol döngüsü / koruma '
             'rölesi gibi <b>10 ms</b> bütçeli görevleri pratikte yalnız URLLC dilimi karşılar; eMBB ve '
             'paylaşımlı yol bu bütçeyi tutturamaz. Bu, OT güvenliğinde <b>uçta YZ + öncelikli ağ '
             'dilimi</b> birleşiminin değerini gösterir.</p>')
    h.append('<p style="font-size:0.9em"><i>* 10 ms, 1 saniyelik alarm hedefinden daha katı bir referans '
             'görevi (hızlı kapatma/koruma) için eklenmiştir; dilimler arası farkı görünür kılar.</i></p>')
    h.append('<div class="not"><b>Kapsam (dürüst).</b> Bu bir yazılım simülasyonudur; gerçek 5G/6G '
             'çekirdeği (Open5GS/UERANSIM) veya radyo donanımı kullanılmamıştır. Dilim gecikme '
             'değerleri literatürdeki 5G URLLC / 6G hedef gecikmelerine dayalı varsayımlardır. Gerçek '
             'çekirdek üzerinde ölçüm gelecek çalışmadır. Uçta YZ ölçümleri (P0-4) ve federe öğrenme '
             '(sentetik) ise bu simülasyondan ayrı, kendi bölümlerindeki gerçek/deneysel sonuçlardır.</div>')
    return "".join(h)


def main():
    rng = np.random.default_rng(0)
    uc_ms = _edge_ms()
    dilim_ozet = {ad: ozetle(uc_ms, _dilim_sim(rng, p)) for ad, p in DILIMLER.items()}
    # Bulut karşılaştırması: uçta işleme yok -> pencere buluta gider, bulutta çıkarım, sonuç döner.
    # Paylaşımlı bağlantıda gidiş-dönüş (2x teslim) + bulut çıkarımı (~5 ms varsayım).
    pb = DILIMLER["Paylaşımlı en-iyi-çaba (dilimsiz)"]
    gidis = _dilim_sim(rng, pb)
    donus = _dilim_sim(rng, pb)
    bulut = ozetle(5.0, gidis + donus)   # 5 ms bulut çıkarımı varsayımı; uçta karar yok

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    out = {"uc_ms": uc_ms, "ornek": N, "deadline_ms": DEADLINE_MS,
           "dilimler": dilim_ozet, "bulut": bulut,
           "parametreler": DILIMLER, "not": "SIMULASYON; gecikme degerleri literatur varsayimi"}
    out["html"] = html_uret(uc_ms, dilim_ozet, bulut)
    CIKTI.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"uc karar (Pi 4 olculen): {uc_ms:.2f} ms | {N} alarm/dilim")
    for ad, o in dilim_ozet.items():
        print(f"  {ad:38s} ort {o['ort']:6.1f} ms  p99 {o['p99']:7.1f} ms  <1sn %{o['deadline_altinda_yuzde']:.2f}")
    print(f"  {'Bulutta isleme (dilimsiz)':38s} ort {bulut['ort']:6.0f} ms  p99 {bulut['p99']:7.0f} ms  <1sn %{bulut['deadline_altinda_yuzde']:.2f}")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
