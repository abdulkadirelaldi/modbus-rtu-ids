"""Jüri + danışman geri bildirimleri ve plan→gerçekleşen tabloları (rapor bölümü).

    python -m docs.rapor.plan_feedback

Jürinin 7. isteği (rapor–geri bildirim uyumu) ve danışmanın "plan→gerçekleşen" beklentisi
için üç tablo üretir: (1) sergi jürisi geri bildirimleri → yapılanlar, (2) danışmanın
18 Aralık istekleri → durum, (3) ilerleme raporundaki plan → gerçekleşen (ve nedeni).
İçerik kürlenmiş ve bu oturumdaki doğrulanmış sonuçlara dayanır (sayı uydurulmaz).
Çıktı: docs/model/sonuclar/plan_feedback.json -> {"html": "..."}
"""
from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "docs/model/sonuclar/plan_feedback.json"

# (geri bildirim, yapılan)
JURI = [
    ("Doğruluk düşük, artırın",
     "Tam metrik seti verildi: <b>ikili tespit F1 0,95</b>, doğruluk 0,80 (makro-F1 0,76 en katı 15-sınıf "
     "alt-tür ölçütü). Karışıklık analizi: saldırıların <b>%95,5'i yakalanıyor</b>, yalnız %4,5'i kaçıyor; "
     "yanlış sınıflamaların %79'u sadece alt-tür karışması (çoğu aynı katman). Ayrıca beş eğitim reçetesi "
     "doğrulamada denendi; kazanan görülmemiş gecede mevcut modeli geçmedi (dürüst non-transfer, model korundu)."),
    ("Veri setini gerçekten siz mi oluşturdunuz, nasıl?",
     "Veri künyesi eklendi: üç gece gerçek RS-485 hattında toplanan <b>93.602 çerçeve</b>, 14/14 saldırı "
     "ailesi, altı adımlı üretim/etiketleme hattı; G1+G2 eğitim, G3 görülmemiş test."),
    ("Kablosuz IoT'de ne tür saldırılar, nasıl?",
     "Üç saldırı türü (akis_sabit, seviye_dondur, seviye_kaydir) + fizik çapraz-kontrolü belgelendi; "
     "<b>gerçek donanımda uçtan uca doğrulandı</b> (gerçek broker + ESP32 + saldırı aracı): akis_sabit "
     "saldırısında 12/12 sahte yayın yakalandı, 0 yanlış alarm, ~281 ms."),
    ("6G'yi tam olarak nerede, nasıl kullandınız?",
     "Dürüst çerçeve: '6G kullandık' denmez. Üç direk: uçta YZ (gerçek Pi 4 ölçümü), federe öğrenme "
     "(sentetik, 5 tohum), ağ dilimi (<b>yazılım simülasyonu</b>: URLLC 10 ms bütçesini yalnız kendi "
     "karşılar). Gerçek 5G/6G çekirdeği (Open5GS/UERANSIM) gelecek çalışma."),
    ("Elektriksel iz nerede?",
     "Yöntem + dürüst durum: F407 firmware derlendi (henüz yüklenmedi), Pi alıcısı 6/6 test geçiyor, "
     "gerilim-bölücü tasarım notu (yüksek-empedanslı kΩ gerekir) eklendi. Gerçek ölçüm gelecek çalışma."),
    ("Panel tasarımı beğenilmedi, daha modern olsun",
     "Panel yeniden tasarlandı: açık arka plan üzerine lacivert/mavi gradyan, gerçekçi trafik ışığı, "
     "canlı göstergeler ve olay akışı; tam ekrana sığar (kaydırmasız)."),
    ("Rapor, gönderilen rapor ve geri bildirimlerle tutarlı olsun",
     "Bu bölüm eklendi: jüri ve danışman geri bildirimleri → yapılanlar ve ilerleme raporundaki "
     "plan → gerçekleşen tabloları, farkların nedenleriyle."),
]

# (danışman isteği, durum)
HOCA = [
    ("Gece bazlı eğitim/test ayrımı (sızıntısız)", "✅ G1+G2 eğitim, G3 görülmemiş gece test."),
    ("Sentetik ve gerçek sonuçlar ayrı", "✅ Rapor iki ayrı bölüm (11: sentetik, 12: gerçek donanım)."),
    ("Katkıyı net yaz, önceki çalışmaları an, 'ilk' deme", "✅ Katkı paragrafı; Ochiai, Polat/Türkoğlu, "
     "Belenguer anıldı; fark 'dört kanıtı birlikte sınamak' diye çerçevelendi."),
    ("Her kanıtı çıkarıp düşüşü gösteren ablasyon tablosu", "✅ Gerçek veride K1/K2/K3 ablasyonu "
     "(K4 'ölçülmedi — F407 yok'); sentetik ablasyon ayrı."),
    ("Saldırgan cihazdan normal (masum) trafik", "✅ N0 masum trafik normal etiketiyle dahil."),
    ("Yerel çalışma = gizlilik", "✅ Çıkarım uçta, veri tesisten çıkmaz; federede ham veri paylaşılmaz."),
    ("Dil modeli eklenirse yerel (Ollama)", "✅ Gelecek çalışma olarak yerel model belirtildi."),
    ("Federe sonucunu farklı tohumlarla tekrarla", "✅ 5 tohum: <b>federe ≈ merkezî</b> — danışmanın "
     "şüphesi doğrulandı (önceki federe>merkezî sonucu N0 sızıntısından kaynaklanıyormuş)."),
]

# (ilerleme raporundaki plan, gerçekleşen + neden)
PLAN = [
    ("Üç işlemci ailesi (S1 = G071)", "İki aile: S1 G071 arızalandı → F401RE ile değiştirildi. Raporda açıklandı."),
    ("Bekçi Pi 5, Pi 5'te gecikme ölçümü", "Pi 4 kullanıldı (Pi 5 açılmadı); uç gecikme ölçümleri Pi 4'te yapıldı."),
    ("ESP32 bağımsız fiziksel akış/seviye sensörü", "ESP32 ikinci bağımsız kanal olarak MQTT'ye yayın yapar; "
     "bağımsız fiziksel sensör değil, modele kanıt olarak girmez (kural tabanlı çapraz-kontrol)."),
    ("F407 elektriksel göz 'bitti'", "Dürüstçe düzeltildi: yöntem hazır (firmware derlendi, alıcı test edildi), "
     "gerçek ölçüm gelecek çalışma."),
    ("Sentetik makro-F1 0,83; federe 0,88 > merkezî 0,80", "Geçersiz sayılar düzeltildi: N0 master "
     "sorgularının kopyasıydı, tekrar-oynatmayla karışıyordu. 5 tohumla yeniden: federe ≈ merkezî."),
    ("6G ayrı bölüm", "Uçta YZ + federe öğrenme yapıldı; ağ dilimi yazılım simülasyonu eklendi; "
     "gerçek 5G/6G çekirdeği gelecek çalışma."),
    ("Sahte MQTT saldırısı (söz verildi)", "<b>Gerçek donanımda denendi ve yakalandı</b> (bu çalışma): "
     "gerçek broker + ESP32 + saldırı aracı, akis_sabit 12/12 yakalandı."),
    ("'1 saniyede uyarı' hedefi", "Uç ölçümleri yapıldı: ONNX çıkarımı ~1 ms, uçtan uca alarm gecikmesi "
     "ölçüldü; 1 sn hedefi tutuyor."),
]


def _tablo(basliklar, satirlar):
    th = "".join(f"<th>{b}</th>" for b in basliklar)
    tr = "".join("<tr>" + "".join(f"<td>{h}</td>" for h in s) + "</tr>" for s in satirlar)
    return f"<table><tr>{th}</tr>{tr}</table>"


def html_uret() -> str:
    h = []
    h.append('<p>Bu bölüm, sergi jürisinin ve danışmanın geri bildirimlerine karşılık yapılanları ve '
             'ilerleme raporundaki planın gerçekleşen durumla farklarını, nedenleriyle birlikte, tek yerde '
             'toplar. Amaç, raporun gönderilen ilerleme raporu ve alınan geri bildirimlerle tutarlılığını '
             'açıkça göstermektir.</p>')
    h.append("<h3>Sergi jürisi geri bildirimleri → yapılanlar</h3>")
    h.append(_tablo(["Geri bildirim", "Yapılan"], JURI))
    h.append("<h3>Danışmanın 18 Aralık istekleri → durum</h3>")
    h.append(_tablo(["İstek", "Durum"], HOCA))
    h.append("<h3>İlerleme raporundaki plan → gerçekleşen</h3>")
    h.append(_tablo(["Planlanan", "Gerçekleşen (ve nedeni)"], PLAN))
    return "".join(h)


def main():
    out = {"html": html_uret(), "juri": JURI, "hoca": HOCA, "plan": PLAN}
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"plan/feedback bolumu: {len(JURI)} juri + {len(HOCA)} hoca + {len(PLAN)} plan satiri")
    print("->", CIKTI)


if __name__ == "__main__":
    main()
