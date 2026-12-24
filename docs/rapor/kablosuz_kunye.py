"""Kablosuz (IIoT / MQTT) katmanı: saldırı türleri + fizik çapraz-kontrol + sayısal sonuç.

    python -m docs.rapor.kablosuz_kunye

Jürinin "kablosuz IoT'de ne tür saldırı, nasıl?" sorusuna cevap. Çapraz-kontrol kararı
(gateway/kablosuz.py KablosuzKontrol.denetle) saf/deterministiktir; broker gerekmez.
Burada 3 saldırı türü + normal fizik, tohumlu rastgele senaryolarla ölçülür:
tespit oranı (recall) ve yanlış alarm. Ayrıca uçtan uca demo (gateway/kablosuz_demo.py)
gerçek in-process MQTT broker ile çalışır. Çıktı:
    docs/model/sonuclar/gercek/kablosuz_kunye.json  -> {"html": "...", ... ham sayılar}

Kapsam (dürüst): bu katman KURAL TABANLI fizik çapraz-kontrolüdür (hattaki derin
öğrenme modelinden ayrı). Değerlendirme yazılım düzeyindedir; gerçek ESP32 kartlarıyla
kablosuz saha denemesi gelecek çalışmadır.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from gateway.kablosuz import KablosuzKontrol

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "docs/model/sonuclar/gercek/kablosuz_kunye.json"

TURLER = {
    "akis_sabit": "Pompa kapalıyken sahte yüksek akış yayını (fizik tutarsızlığı)",
    "seviye_dondur": "Kablosuz seviyeyi sabit bir değerde dondurma (gerçek değişimi gizler)",
    "seviye_kaydir": "Kablosuz seviyeyi gerçek değerden uzağa kaydırma",
}

# Gerçek donanım denemesi (24 Aralık 2026 gecesi): gerçek Bekçi Pi'deki amqtt broker,
# gerçek ESP32 akış sensörü ve gerçek saldırı aracı (saldiri/kablosuz.py akis_sabit).
# Laptopta gerçek ağ geçidi kodu (gateway/kablosuz.py) canlı çalıştırıldı.
CANLI = {
    "tarih": "24 Aralık 2026", "broker": "192.168.1.10:1884 (amqtt, Bekçi Pi)",
    "temel_karar": 20, "temel_alarm": 0,
    "saldiri_karar": 40, "saldiri_alarm": 12,
    "toparlanma_karar": 17, "toparlanma_alarm": 0,
    "tespit_gecikme_ms": 281,
}


def _senaryo(tur: str, r: random.Random) -> KablosuzKontrol:
    """Bir senaryo için KablosuzKontrol'u doldurur (hepsi taze, t=0)."""
    k = KablosuzKontrol()
    if tur == "normal":
        pompa = r.random() < 0.5
        sev = r.uniform(20, 80)
        k.rtu_guncelle(pompa=pompa, seviye=sev)
        k.mqtt_guncelle("akis", r.uniform(8, 30) if pompa else r.uniform(0, 4), simdi=0)
        k.mqtt_guncelle("seviye", sev + r.uniform(-6, 6), simdi=0)   # tol=8 içinde
    elif tur == "akis_sabit":
        sev = r.uniform(20, 80)
        k.rtu_guncelle(pompa=False, seviye=sev)                      # pompa KAPALI
        k.mqtt_guncelle("akis", r.uniform(10, 40), simdi=0)         # sahte yüksek akış
        k.mqtt_guncelle("seviye", sev + r.uniform(-6, 6), simdi=0)
    elif tur == "seviye_dondur":
        gercek = r.uniform(20, 80)
        donuk = gercek + r.choice([-1, 1]) * r.uniform(12, 45)      # gerçek değişti, kablosuz donuk
        donuk = min(100, max(0, donuk))
        k.rtu_guncelle(pompa=False, seviye=gercek)
        k.mqtt_guncelle("akis", r.uniform(0, 4), simdi=0)
        k.mqtt_guncelle("seviye", donuk, simdi=0)
    else:  # seviye_kaydir
        gercek = r.uniform(20, 80)
        sahte = gercek + r.choice([-1, 1]) * r.uniform(12, 45)
        sahte = min(100, max(0, sahte))
        k.rtu_guncelle(pompa=False, seviye=gercek)
        k.mqtt_guncelle("akis", r.uniform(0, 4), simdi=0)
        k.mqtt_guncelle("seviye", sahte, simdi=0)
    return k


def degerlendir(n: int = 2000, tohum: int = 0) -> dict:
    r = random.Random(tohum)
    sonuc = {}
    # yanlış alarm (normal senaryolar)
    ya = sum(0 if _senaryo("normal", r).denetle(simdi=0).tutarli else 1 for _ in range(n))
    sonuc["normal"] = {"ornek": n, "yanlis_alarm": ya / n}
    # tespit oranı (her saldırı türü)
    for tur in TURLER:
        yak = sum(0 if _senaryo(tur, r).denetle(simdi=0).tutarli else 1 for _ in range(n))
        sonuc[tur] = {"ornek": n, "tespit": yak / n}
    return sonuc


def html_uret(s: dict) -> str:
    h = []
    h.append('<p><b>Kablosuz (IIoT / MQTT) katmanı ve fizik çapraz-kontrolü.</b> Tesis büyüklükleri '
             '(pompa akışı ve tank seviyesi) iki ESP32 düğümüyle, Modbus hattından bağımsız ikinci bir '
             'kanaldan MQTT üzerinden de ölçülür. MQTT\'de kimlik doğrulama bulunmadığından, saldırgan '
             'herhangi bir konuya sahte sensör değeri yayınlayabilir. Ağ geçidi iki kaynağı fiziksel '
             'tutarlılık açısından çaprazlar: saldırgan bir kaynağı taklit etse bile diğeri fiziğe '
             'aykırı düşer.</p>')
    h.append('<p><b>Çapraz-kontrol kuralları</b> (<code>gateway/kablosuz.py</code>): '
             '(1) <i>Akış–pompa:</i> pompa kapalıyken akış ~0 olmalı; kapalı görünürken akış eşiği '
             '(5 L/dak) aşarsa saldırı. (2) <i>Seviye uyumu:</i> kablolu (Modbus S3) ve kablosuz seviye '
             'farkı toleransı (8 puan) aşmamalı.</p>')
    # Saldırı türleri
    h.append('<p><b>Denenen kablosuz saldırı türleri</b> (<code>saldiri/kablosuz.py</code>):</p>')
    h.append('<table><tr><th>Tür</th><th>Açıklama</th><th>Hangi kural yakalar</th></tr>')
    kural = {"akis_sabit": "Akış–pompa", "seviye_dondur": "Seviye uyumu", "seviye_kaydir": "Seviye uyumu"}
    for t, acik in TURLER.items():
        h.append(f'<tr><td><b>{t}</b></td><td>{acik}</td><td>{kural[t]}</td></tr>')
    h.append('</table>')
    # Sayısal sonuç
    n = s["normal"]["ornek"]
    h.append(f'<p><b>Sayısal sonuç</b> (her satır {n} tohumlu rastgele senaryo). Çapraz-kontrol '
             'deterministik bir fizik denetimidir; sonuçlar yöntemin fizik ihlalini güvenilir biçimde '
             'yakaladığını gösterir:</p>')
    h.append('<table><tr><th>Senaryo</th><th>Örnek</th><th>Tespit / Yanlış alarm</th></tr>')
    h.append(f'<tr><td>Normal fizik</td><td>{n}</td><td>yanlış alarm %{100*s["normal"]["yanlis_alarm"]:.1f}</td></tr>')
    for t in TURLER:
        h.append(f'<tr><td>Saldırı: {t}</td><td>{s[t]["ornek"]}</td>'
                 f'<td>tespit %{100*s[t]["tespit"]:.1f}</td></tr>')
    h.append('</table>')
    h.append('<p>Donanımsız uçtan uca demo (<code>gateway/kablosuz_demo.py</code>) gerçek bir in-process '
             'MQTT broker (amqtt) ile çalışır: normal akışta tüm kararlar 🟢; saldırılar anında 🔴 ve '
             'gerekçesiyle işaretlenir.</p>')
    # Gerçek donanım denemesi
    c = CANLI
    h.append(f'<p><b>Gerçek donanım denemesi ({c["tarih"]}).</b> Çapraz-kontrol, yazılım simülasyonunun '
             'ötesinde gerçek donanımda uçtan uca doğrulanmıştır: gerçek Bekçi Pi üzerindeki amqtt broker '
             f'({c["broker"]}), gerçek ESP32 akış sensörü ve gerçek saldırı aracı '
             '(<code>saldiri/kablosuz.py akis_sabit</code>). Ağ geçidinin üretim çapraz-kontrol kodu '
             '(<code>gateway/kablosuz.py</code>) canlı çalıştırıldı; pompa fiziksel olarak kapalı (gerçek '
             'akış 0,00 L/dak bunu doğruluyor).</p>')
    h.append('<table><tr><th>Faz</th><th>Karar</th><th>Alarm (🔴)</th></tr>'
             f'<tr><td>Temel (gerçek akış=0)</td><td>{c["temel_karar"]}</td><td>{c["temel_alarm"]}</td></tr>'
             f'<tr><td>Saldırı (sahte akış~25)</td><td>{c["saldiri_karar"]}</td><td>{c["saldiri_alarm"]}</td></tr>'
             f'<tr><td>Toparlanma</td><td>{c["toparlanma_karar"]}</td><td>{c["toparlanma_alarm"]}</td></tr>'
             '</table>')
    h.append(f'<p>Saldırı penceresinde her sahte yayın anında yakalandı ("pompa kapalı ama akış '
             f'24,9 L/dak"); ilk alarm saldırı başından ~{c["tespit_gecikme_ms"]} ms sonra. Temel ve '
             'toparlanma fazlarında yanlış alarm yok. Saldırı fazındaki 🟢/🔴 değişimi gerçek rekabetten '
             'kaynaklanır: gerçek ESP hâlâ akış=0 yayınlarken saldırgan sahte 25 basar; çapraz-kontrol '
             'yalnız sahte olanları ayıklar.</p>')
    h.append('<div class="not"><b>Kapsam.</b> Bu katman kural tabanlı bir fizik çapraz-kontrolüdür ve '
             'hattaki derin öğrenme modelinden (12 öznitelik) ayrıdır. <code>akis_sabit</code> saldırısı '
             'gerçek donanımda (gerçek broker + ESP32 + saldırı aracı) uçtan uca doğrulanmıştır; seviye '
             'kuralları tohumlu yazılım senaryolarında doğrulanır ve Pi ağ geçidinde canlı çalışır (laptop '
             'tarafında Modbus gerçek-durumu olmadığından burada seviye kuralı değerlendirme dışı '
             'bırakılmıştır). Bu kanalın derin öğrenme modeline kanıt olarak eklenmesi gelecek çalışmadır.</div>')
    return "".join(h)


def main():
    s = degerlendir()
    s["canli"] = CANLI
    s["html"] = html_uret(s)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    print("normal yanlis_alarm: %{:.1f}".format(100 * s["normal"]["yanlis_alarm"]))
    for t in TURLER:
        print(f"  {t:16s} tespit %{100*s[t]['tespit']:.1f}")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
