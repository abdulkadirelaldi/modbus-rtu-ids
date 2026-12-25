// -*- coding: utf-8 -*-
// Bitirme Projesi savunma sunumunu (.pptx) uretir.
// Calistirma:  npm install pptxgenjs   &&   node docs/sunum/olustur_sunum.js
// Tum sayilar docs/model/sonuclar/gercek/ icindeki gercek olcumlerden gelir (uydurma yok).
// Gorseller: gercek donanim fotograflari + mimari diyagram + modern panel + SAMU logosu.

const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.333 x 7.5 inch
pres.author = "Abdulkadir Elaldı";
pres.company = "Samsun Üniversitesi";
pres.title = "Bitirme Projesi Savunmasi";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

// ---------- Palet (poster kurumsal renkleriyle uyumlu) ----------
const P = {
  navy:     "1C4C7C",   // SAMU kurumsal lacivert (birincil)
  navyDeep: "15314C",   // koyu slayt zemini
  ink:      "1A2430",   // koyu metin
  body:     "33475B",   // govde metin
  muted:    "6A7B8A",   // ikincil metin
  teal:     "1E8E7E",   // guvenli / marka vurgu
  tealLt:   "8FD0C6",
  red:      "C0392B",   // saldiri / alarm
  amber:    "B8791A",   // uyari metin
  amberFill:"E8A33D",
  slate:    "5B6B7A",
  line:     "D8E1E9",
  card:     "F1F6FA",
  card2:    "E8F0F6",
  white:    "FFFFFF",
};
const HEAD = "Cambria", BODY = "Calibri";
const W = 13.333, H = 7.5, MX = 0.55, CW = W - 2 * MX;

const path = require("path");
const IMGDIR = path.join(__dirname, "..");
const IMG = {
  logo:        IMGDIR + "/poster/samu_logo_beyaz.png",
  mimari:      path.join(__dirname, "mimari_kirp.png"),
  demoGif:     IMGDIR + "/sergi/panel_demo.gif",
  panelSald:   IMGDIR + "/panel/panel_saldiri.png",
  panelNormal: IMGDIR + "/panel/panel_normal.png",
  pi4:         IMGDIR + "/sergi/video/img/pi4.jpg",
  esp32:       IMGDIR + "/sergi/video/img/esp32.jpg",
  f401:        IMGDIR + "/sergi/video/img/f401.jpg",
  l152:        IMGDIR + "/sergi/video/img/l152.jpg",
  max485:      IMGDIR + "/sergi/video/img/max485_cipler.jpg",
  trafik:      IMGDIR + "/sergi/video/img/trafik.jpg",
};

// Coklu metin parcalarinda "\n" yerine paragraf sonu kullan ve hizalamayi her paragrafa tasi
// (aksi halde ilk satir ortalanmiyor / bos paragraf olusuyor).
const _addSlide = pres.addSlide.bind(pres);
pres.addSlide = function (o) {
  const sl = _addSlide(o);
  const at = sl.addText.bind(sl);
  sl.addText = function (t, opt) {
    if (Array.isArray(t)) {
      t = t.map((r) => {
        const o2 = Object.assign({}, r.options || {});
        let tx = r.text;
        if (typeof tx === "string" && tx.endsWith("\n")) { tx = tx.slice(0, -1); o2.breakLine = true; }
        if (opt && opt.align && !o2.align) o2.align = opt.align;
        return { text: tx, options: o2 };
      });
    }
    return at(t, opt);
  };
  return sl;
};

// ---------- Master (duzen) ----------
pres.defineSlideMaster({
  title: "LIGHT",
  background: { color: P.white },
  objects: [
    { text: { text: "Modbus RTU Saldırı Tespit Ağ Geçidi  ·  YZM401 Bitirme Projesi II  ·  Abdulkadir Elaldı",
      options: { x: MX, y: 7.06, w: 10.5, h: 0.3, fontFace: BODY, fontSize: 11, color: P.muted, align: "left", valign: "middle" } } },
  ],
  slideNumber: { x: 12.3, y: 7.06, w: 0.7, h: 0.3, fontFace: BODY, fontSize: 11, color: P.muted, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: P.navyDeep } });

// ---------- Bolumler ----------
["Kapak", "Giriş", "Yöntem", "Sonuçlar", "Kapanış", "Ek"].forEach((t) => pres.addSection({ title: t }));

// ---------- Yardimcilar ----------
function sh() { return { type: "outer", color: "9FB2C0", blur: 7, offset: 2, angle: 90, opacity: 0.32 }; }

function header(s, kicker, title) {
  s.addText(kicker, { x: MX, y: 0.40, w: CW, h: 0.3, fontFace: BODY, fontSize: 12.5, bold: true,
    color: P.teal, charSpacing: 3, isTextBox: true, margin: 0, valign: "bottom" });
  s.addText(title, { x: MX, y: 0.72, w: CW, h: 0.74, fontFace: HEAD, fontSize: 27, bold: true,
    color: P.navy, isTextBox: true, margin: 0, valign: "top" });
}

function card(s, x, y, w, h, fill, opts) {
  opts = opts || {};
  s.addShape(pres.ShapeType.roundRect, {
    x, y, w, h, rectRadius: opts.radius != null ? opts.radius : 0.09,
    fill: { color: fill }, line: opts.line || { type: "none" },
    shadow: opts.shadow ? sh() : undefined,
  });
}

// Yatay cubuk grafik (ozel sekiller - tam kontrol, vurgu dahil)
function hbars(s, o) {
  const barAreaW = o.w - o.labelW - 0.12 - 0.85;
  const thick = o.rowH * 0.6;
  o.items.forEach((it, i) => {
    const ry = o.y + i * (o.rowH + o.gap);
    s.addText(it.label, { x: o.x, y: ry, w: o.labelW, h: o.rowH, align: "right", valign: "middle",
      fontFace: BODY, fontSize: 15.5, bold: !!it.strong, color: it.strong ? P.navy : P.body, isTextBox: true, margin: 0 });
    const bx = o.x + o.labelW + 0.12;
    // iz
    s.addShape(pres.ShapeType.roundRect, { x: bx, y: ry + (o.rowH - thick) / 2, w: barAreaW, h: thick,
      rectRadius: 0.03, fill: { color: "EEF3F7" }, line: { type: "none" } });
    const bw = Math.max(0.06, (it.value / o.maxVal) * barAreaW);
    s.addShape(pres.ShapeType.roundRect, { x: bx, y: ry + (o.rowH - thick) / 2, w: bw, h: thick,
      rectRadius: 0.03, fill: { color: it.color }, line: { type: "none" } });
    s.addText(o.fmt ? o.fmt(it.value) : it.value.toFixed(3).replace(".", ","),
      { x: bx + barAreaW + 0.06, y: ry, w: 0.85, h: o.rowH, align: "left", valign: "middle",
        fontFace: BODY, fontSize: 15.5, bold: true, color: it.color, isTextBox: true, margin: 0 });
  });
}

// ===================================================================
// S1 — KAPAK
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Kapak" });
  // ince ust band degil; motif: trafik isigi uc nokta
  s.addImage({ path: IMG.logo, x: W / 2 - 0.85, y: 0.55, w: 1.7, h: 1.7, sizing: { type: "contain", w: 1.7, h: 1.7 } });
  s.addText("SAMSUN ÜNİVERSİTESİ", { x: 1, y: 2.42, w: W - 2, h: 0.35, align: "center",
    fontFace: BODY, fontSize: 15, bold: true, color: P.white, charSpacing: 2, isTextBox: true });
  s.addText("Bilgisayar ve Bilişim Bilimleri Fakültesi  ·  Yazılım Mühendisliği Bölümü",
    { x: 1, y: 2.78, w: W - 2, h: 0.32, align: "center", fontFace: BODY, fontSize: 14, color: P.tealLt, isTextBox: true });
  s.addText("Hibrit SCADA/IIoT Ağları için Uçta Çalışan,\nDerin Öğrenme Tabanlı Modbus RTU Saldırı Tespit Ağ Geçidi",
    { x: 1.0, y: 3.35, w: W - 2.0, h: 1.5, align: "center", valign: "middle",
      fontFace: HEAD, fontSize: 28, bold: true, color: P.white, lineSpacingMultiple: 1.04, isTextBox: true });
  // motif
  [P.red, P.amberFill, P.teal].forEach((c, i) =>
    s.addShape(pres.ShapeType.ellipse, { x: W / 2 - 0.55 + i * 0.42, y: 5.0, w: 0.26, h: 0.26, fill: { color: c }, line: { type: "none" } }));
  s.addText("YZM401 Bitirme Projesi II  ·  Savunma  ·  2026–2027 Güz", { x: 1, y: 5.42, w: W - 2, h: 0.34, align: "center",
    fontFace: BODY, fontSize: 15, bold: true, color: P.amberFill, charSpacing: 1, isTextBox: true });
  s.addText([
    { text: "Abdulkadir ELALDI  ·  231118077", options: { fontSize: 19, bold: true, color: P.white, breakLine: true } },
    { text: "Danışman: Doç. Dr. Muammer TÜRKOĞLU", options: { fontSize: 15, color: P.tealLt, breakLine: true } },
  ], { x: 1, y: 5.82, w: W - 2, h: 0.85, align: "center", valign: "top", fontFace: BODY, isTextBox: true, paraSpaceAfter: 4 });
  s.addText("25 Aralık 2026  ·  Samsun", { x: 1, y: 6.78, w: W - 2, h: 0.3, align: "center",
    fontFace: BODY, fontSize: 13, color: "9FB4C6", isTextBox: true });
  s.addNotes("Acilis (~30 sn): Iyi gunler. Modbus RTU tabanli SCADA/IIoT aglari icin, hatta hic yazmadan calisan, " +
    "derin ogrenme tabanli bir saldiri tespit ag gecidi gelistirdim. Bu proje 23 Aralik sergisinde 3.luk odulu aldi. " +
    "Bugun gercek donanimda kurdugum duzenegi, kendi urettigim veri setini ve gercek sonuclari sunacagim.");
})();

// ===================================================================
// S2 — PROBLEM
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Giriş" });
  header(s, "GİRİŞ", "Problem: Modbus RTU'da kimlik doğrulama yok");
  const items = [
    ["Kimlik doğrulama, şifreleme, imza yok.", "RS-485 hattına erişen her cihaz sahte komut gönderebilir; protokol bunu ayırt edemez."],
    ["Protokol değiştirilemez.", "Çalışan tesiste eski cihazları değiştirmek pahalı → hattı dinleyerek saldırıyı yakalamak gerekir."],
    ["Hedef: pasif, uçta, hızlı.", "Hatta hiç yazmayan düşük maliyetli bir cihazla saldırıyı yerinde ve 1 saniye içinde bildirmek."],
  ];
  let y = 1.7;
  items.forEach((it, i) => {
    card(s, MX, y, 7.3, 1.55, P.card, { shadow: true });
    s.addShape(pres.ShapeType.ellipse, { x: MX + 0.25, y: y + 0.5, w: 0.55, h: 0.55, fill: { color: P.navy }, line: { type: "none" } });
    s.addText(String(i + 1), { x: MX + 0.25, y: y + 0.5, w: 0.55, h: 0.55, align: "center", valign: "middle",
      fontFace: HEAD, fontSize: 19, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText([
      { text: it[0] + "\n", options: { fontSize: 18, bold: true, color: P.navy } },
      { text: it[1], options: { fontSize: 15.5, color: P.body } },
    ], { x: MX + 1.0, y: y + 0.08, w: 6.15, h: 1.4, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    y += 1.7;
  });
  card(s, 8.1, 1.7, 4.68, 4.95, P.navy, { radius: 0.1 });
  s.addText("ARAŞTIRMA SORULARI", { x: 8.4, y: 1.95, w: 4.1, h: 0.35, fontFace: BODY, fontSize: 14, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const q = [
    "Hatta pasif bağlı küçük bir cihaz saldırıları düşük yanlış alarmla yakalayabilir mi?",
    "İçerik, zamanlama ve süreç fiziği kanıtları tespite ne katıyor?",
    "Model saldırıyı mı, yoksa saldırganın cihazını mı öğreniyor?",
  ];
  let qy = 2.5;
  q.forEach((t) => {
    s.addText("?", { x: 8.4, y: qy, w: 0.4, h: 0.45, fontFace: HEAD, fontSize: 22, bold: true, color: P.amberFill, isTextBox: true, margin: 0 });
    s.addText(t, { x: 8.9, y: qy - 0.02, w: 3.7, h: 1.25, fontFace: BODY, fontSize: 16, color: P.white, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    qy += 1.35;
  });
  s.addNotes("Problem (~45 sn): Modbus RTU'da kimlik dogrulama ve sifreleme yoktur; hatta erisen herkes sahte komut " +
    "gonderebilir. Calisan bir tesiste protokolu degistirmek pratik olmadigindan, cozumu hatti pasif dinleyip saldiriyi " +
    "yakalamakta aradim. Uc arastirma sorum sagda: dusuk yanlis alarm mumkun mu, hangi kanit ne katiyor, model saldiriyi mi " +
    "yoksa cihazi mi ogreniyor.");
})();

// ===================================================================
// S3 — AMAC VE KATKILAR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Giriş" });
  header(s, "AMAÇ VE KATKILAR", "Dört temel katkı");
  const cards = [
    ["01", "Gerçek RS-485 test düzeneği", "3 STM32 slave (C ile kendi slave yazılımım) + saldırgan Pi 4 + bekçi Pi 4 + 2 ESP32.", P.navy],
    ["02", "Kendi ürettiğim gerçek veri seti", "3 gece, ≈93,6 bin çerçeve, 14 saldırı ailesi; otomatik etiketli, kalite denetimli.", P.teal],
    ["03", "Hafif model, kanıtlar ayrı ayrı sınandı", "CNN–BiGRU–dikkat, 18.128 parametre. Gerçek veride 3 kanıt (içerik, zamanlama, register) ablasyonla ölçüldü.", P.amber],
    ["04", "Uçta gerçek zamanlı tespit", "Pi 4 + ONNX: pencere başına 0,74 ms; alarmların %95'i 1 sn içinde. Veri tesisten çıkmaz.", P.red],
  ];
  const cw = 5.95, ch = 2.22, gx = 0.33, gy = 0.3;
  const xs = [MX, MX + cw + gx], ys = [1.7, 1.7 + ch + gy];
  cards.forEach((c, i) => {
    const x = xs[i % 2], yy = ys[Math.floor(i / 2)];
    card(s, x, yy, cw, ch, P.card, { shadow: true });
    s.addText(c[0], { x: x + 0.3, y: yy + 0.2, w: 1.0, h: 0.7, fontFace: HEAD, fontSize: 32, bold: true, color: c[3], isTextBox: true, margin: 0 });
    s.addText(c[1], { x: x + 1.35, y: yy + 0.22, w: cw - 1.55, h: 0.62, fontFace: HEAD, fontSize: 18, bold: true, color: P.navy, valign: "middle", isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    s.addText(c[2], { x: x + 1.35, y: yy + 0.9, w: cw - 1.6, h: 1.2, fontFace: BODY, fontSize: 15.5, color: P.body, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  s.addNotes("Katkilar (~45 sn): Dort katki. Bir: gercek RS-485 donanim duzenegi, slave yazilimini C ile kendim yazdim. " +
    "Iki: veri setini kendim urettim - uc gece, yaklasik 94 bin cerceve, 14 saldiri ailesi, otomatik etiketli. " +
    "Uc: 18 bin parametrelik hafif bir model; gercek veride uc kanit turunu tek tek cikarip katkilarini olctum. " +
    "Dort: model uc cihazda, Raspberry Pi 4'te 1 milisaniyenin altinda calisiyor ve tesis verisi disari cikmiyor.");
})();

// ===================================================================
// S3b — ILGILI CALISMALAR VE FARK
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Giriş" });
  header(s, "İLGİLİ ÇALIŞMALAR", "Literatürde ne var, bu çalışmanın farkı ne?");
  const refs = [
    ["Morris ve Gao (2014)", "Modbus kullanan iki laboratuvar düzeneğinden 28 saldırılı ICS veri setleri; saldırı sınıflandırmasının temeli."],
    ["Conti vd. (2021)", "ICS test düzenekleri ve veri setleri derlemesi: çoğu Ethernet tabanlı, test yöntemi standart değil."],
    ["Ochiai vd. (2023)", "RS-485 haberleşme sinyalinden makine öğrenmesiyle Modbus saldırı tespiti (XGBoost, 1D-CNN)."],
    ["Polat vd. (2022); Oyucu vd. (2024)", "SDN tabanlı SCADA'da LSTM/GRU ve topluluk öğrenmesiyle DDoS tespiti (danışman grubu)."],
  ];
  let y = 1.7;
  refs.forEach((r) => {
    card(s, MX, y, 7.0, 1.17, P.card, { radius: 0.08 });
    s.addText([{ text: r[0] + "\n", options: { bold: true, color: P.navy, fontSize: 16 } }, { text: r[1], options: { color: P.body, fontSize: 14.5 } }],
      { x: MX + 0.25, y: y + 0.06, w: 6.55, h: 1.05, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    y += 1.27;
  });
  const bx = 7.85, bw = 4.93;
  card(s, bx, 1.7, bw, 4.98, P.navy, { radius: 0.1 });
  s.addText("BU ÇALIŞMANIN FARKI", { x: bx + 0.3, y: 1.92, w: bw - 0.6, h: 0.35, fontFace: BODY, fontSize: 14, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const diff = [
    "Gerçek RS-485 düzeneği ve kendi ürettiğim gerçek veri",
    "Donanımsal olarak yazamayan uç cihaz (DE=RE=GND)",
    "Gece bazlı test: G3 hiç görülmedi",
    "Kanıt ablasyonu + cihaz kısayolu testi",
    "Pi 4 üzerinde ölçülmüş gecikme",
  ];
  s.addText(diff.map((t) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 9, color: P.white, fontSize: 16 } })),
    { x: bx + 0.3, y: 2.4, w: bw - 0.55, h: 3.5, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  s.addText("Tek tek bileşenler literatürde var; \"ilk\" iddiası yok. Katkı, bunların gerçek donanımda birlikte sınanması.",
    { x: bx + 0.3, y: 5.75, w: bw - 0.55, h: 0.8, fontFace: BODY, fontSize: 13, italic: true, color: P.amberFill, valign: "top", isTextBox: true, margin: 0 });
  s.addNotes("Ilgili calismalar (~45 sn): Morris ve Gao'nun Modbus veri setleri bu alanin klasigi; saldiri siniflarim bu " +
    "cizgiyi izliyor. Conti ve arkadaslarinin derlemesi, test duzeneklerinin cogunun Ethernet tabanli oldugunu ve yontemin " +
    "standart olmadigini soyluyor. Ochiai ve arkadaslari RS-485 sinyalinden ML ile tespit yapmis - yani RS-485 tespiti yeni " +
    "degil. Danismanimin grubu SCADA'da LSTM/GRU ile DDoS tespiti calismis. Benim farkim: gercek duzenek ve gercek veri, " +
    "donanimsal yazamayan uc cihaz, gorulmemis gece testi ve kanitlarin tek tek sinanmasi. 'Ilk' demiyorum.");
})();

// ===================================================================
// S4 — SISTEM MIMARISI
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "SİSTEM MİMARİSİ", "Gerçek donanım — hatta yazmayan dinleyici");
  card(s, MX, 1.6, CW, 4.25, P.white, { line: { color: P.line, width: 1 }, radius: 0.06 });
  s.addImage({ path: IMG.mimari, x: MX + 0.12, y: 1.68, w: CW - 0.24, h: 4.09, sizing: { type: "contain", w: CW - 0.24, h: 4.09 } });
  const chips = [
    ["VERİ YOLU", "RS-485 · Modbus RTU · 19200 8E1"],
    ["BEKÇİ (IDS)", "DE=RE=GND → donanım olarak hatta yazamaz"],
    ["SALDIRGAN", "Ayrı Pi 4: 14 saldırı ailesi + masum trafik"],
    ["KABLOSUZ (ESP32·MQTT)", "Ayrı kural katmanı; modele girmez"],
  ];
  const cw2 = (CW - 3 * 0.15) / 4;
  chips.forEach((c, i) => {
    const x = MX + i * (cw2 + 0.15);
    card(s, x, 6.0, cw2, 0.95, P.card, { radius: 0.08 });
    s.addText([{ text: c[0] + "\n", options: { bold: true, color: P.teal, fontSize: 12.5 } }, { text: c[1], options: { color: P.body, fontSize: 14 } }],
      { x: x + 0.15, y: 6.03, w: cw2 - 0.3, h: 0.9, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  s.addNotes("Mimari (~1 dk): Diyagram kurulan gercek duzenek. Tek RS-485 hatti; uzerinde SCADA master (dizustu), uc " +
    "STM32 slave, saldirgan Pi ve bekci Pi var. Kritik nokta: bekcinin MAX485 gonderme ucu DONANIMSAL olarak kapali (DE=RE=GND), " +
    "yani hatta fiziksel olarak hic yazamaz. Kesikli kirmizi ok: saldirganin trafigi de hattan bekciye ulasir. ESP32'ler pompa " +
    "ve tank durumunu MQTT ile ikinci bir kanaldan bildirir; bu kanal modele girmez, ayri bir kural katmanidir. STM32F407 " +
    "elektriksel olcer gelecek calisma. Olasi soru 'G071 ve Pi 5 nerede?' - G071'in USB'si arizalandi, yerine ikinci F401RE; " +
    "Pi 5 acilmadi, bekci Pi 4'te. Ileride elektriksel-iz karsilastirmasi icin iki islemci ailesi (F4, L1) hazir.");
})();

// ===================================================================
// S5 — GERCEK DONANIM (foto galeri)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "GERÇEK DONANIM", "Kurulan düzeneğin bileşenleri");
  const tiles = [
    [IMG.pi4, "Raspberry Pi 4 ×2", "Bekçi ve saldırgan"],
    [IMG.f401, "NUCLEO-F401RE ×2", "S1 sıcaklık · S2 pompa"],
    [IMG.l152, "NUCLEO-L152RE", "S3 tank (farklı aile)"],
    [IMG.esp32, "ESP32 ×2", "Akış ve seviye (MQTT)"],
    [IMG.max485, "MAX485 ×4", "RS-485 hat sürücüsü"],
    [IMG.trafik, "Trafik ışığı", "Fiziksel alarm"],
  ];
  const tw = 3.75, th = 1.9, gx = 0.29;
  const xs = [MX, MX + tw + gx, MX + 2 * (tw + gx)];
  const ys = [1.65, 4.25];
  tiles.forEach((t, i) => {
    const x = xs[i % 3], yy = ys[Math.floor(i / 3)];
    s.addShape(pres.ShapeType.roundRect, { x, y: yy, w: tw, h: th, rectRadius: 0.08, fill: { color: P.card2 }, line: { color: P.line, width: 1 } });
    s.addImage({ path: t[0], x: x + 0.12, y: yy + 0.12, w: tw - 0.24, h: th - 0.24, sizing: { type: "cover", w: tw - 0.24, h: th - 0.24 } });
    s.addText([
      { text: t[1] + "\n", options: { bold: true, color: P.navy, fontSize: 15, align: "center" } },
      { text: t[2], options: { color: P.muted, fontSize: 13.5 } },
    ], { x, y: yy + th + 0.03, w: tw, h: 0.6, align: "center", valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 0.95 });
  });
  s.addNotes("Gercek donanim (~30 sn): Duzenekteki gercek bilesenler. Iki Pi 4: biri bekci, biri saldirgan. Uc NUCLEO " +
    "karti slave; slave yazilimini C ile kendim yazdim, surec fizigi kartin icinde hesaplaniyor. ESP32'ler kablosuz ikinci " +
    "kanal; MAX485 hat surucusu; trafik isigi fiziksel alarm. Hat testinde uc slave'de de 200/200 dogru cevap, ort. 13,3 ms.");
})();

// ===================================================================
// S5b — DUZENEK CALISIRKEN (video + iki kare)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "GERÇEK DÜZENEK", "Kurulan düzenek çalışırken");
  const vx = MX, vy = 1.65, vw = 7.75, vh = vw * 352 / 624;
  s.addShape(pres.ShapeType.roundRect, { x: vx - 0.06, y: vy - 0.06, w: vw + 0.12, h: vh + 0.12, rectRadius: 0.06, fill: { color: P.navy }, line: { type: "none" } });
  const fs = require("fs");
  const kapak = "image/png;base64," + fs.readFileSync(path.join(__dirname, "duzenek_normal.png")).toString("base64");
  s.addMedia({ type: "video", path: path.join(__dirname, "duzenek_calisirken.mp4"), x: vx, y: vy, w: vw, h: vh, cover: kapak });
  s.addText("Video (24 sn): normal trafik → saldırı başlar → bekçinin ışığı yeşilden kırmızıya döner. Tıklayınca oynar.",
    { x: vx, y: vy + vh + 0.12, w: vw, h: 0.62, fontFace: BODY, fontSize: 14, color: P.muted, valign: "top", isTextBox: true, margin: 0 });
  const rcx = MX + vw + 0.35, rcw = CW - vw - 0.35, rh = 2.12, rw = rh * 624 / 352, rx = rcx + (rcw - rw) / 2;
  [[path.join(__dirname, "duzenek_normal.png"), "Normal trafik: yeşil", P.teal],
   [path.join(__dirname, "duzenek_saldiri.png"), "Saldırı anında: kırmızı", P.red]].forEach((t, i) => {
    const yy = 1.65 + i * (rh + 0.5);
    s.addImage({ path: t[0], x: rx, y: yy, w: rw, h: rh });
    s.addText(t[1], { x: rcx, y: yy + rh + 0.04, w: rcw, h: 0.38, fontFace: BODY, fontSize: 15, bold: true, color: t[2], align: "center", isTextBox: true, margin: 0 });
  });
  s.addNotes("Duzenek calisirken (~30 sn): Bu, kurdugum duzenegin calisirken cekilmis gercek goruntusu. Ortada breadboard " +
    "uzerinde dort MAX485 ve RS-485 hatti, sagda NUCLEO slave kartlari, solda bekci Pi ve trafik isigi. Normal trafikte isik " +
    "yesil; saldiri araci hatta saldiri gonderdiginde bekci bunu yakalayip kirmiziya donuyor.");
})();

// ===================================================================
// S6 — VERI SETI
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "VERİ SETİ", "Üretim ve otomatik etiketleme");
  card(s, MX, 1.7, 6.6, 5.0, P.card, { radius: 0.09, shadow: true });
  s.addText("NASIL ÜRETİLDİ", { x: MX + 0.3, y: 1.9, w: 6.0, h: 0.3, fontFace: BODY, fontSize: 13, bold: true, color: P.teal, charSpacing: 1.5, isTextBox: true });
  const how = [
    "Saldırgan Pi, çalışan hatta 14 saldırı ailesini enjekte eder ve gönderdiğini kaydeder.",
    "Bekçinin kaydı ile eşleşme: aynı baytlar + en fazla 60 ms fark → OTOMATİK etiket.",
    "Saldırgan masum trafik de gönderir → model cihazı değil saldırıyı öğrenir.",
    "Kalite: 14/14 aile eşleşti, bozuk çerçeve < %1, en uzun sessizlik < 1 sn.",
    "Saldırılar yalnız kendi izole test hattımda yapıldı.",
  ];
  s.addText(how.map((t) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 9, color: P.body, fontSize: 15.5 } })),
    { x: MX + 0.3, y: 2.3, w: 6.05, h: 4.3, fontFace: BODY, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  const bx = 7.45, bw = 5.33;
  const sess = [["G1", "yoğun · 47.281 çerçeve", "eğitim", P.navy], ["G2", "sakin · 23.265 çerçeve", "eğitim", P.navy], ["G3", "müdahale · 23.056 çerçeve", "TEST — hiç görülmedi", P.red]];
  let sy = 1.7;
  sess.forEach((o) => {
    card(s, bx, sy, bw, 0.95, P.white, { line: { color: o[3], width: 1.25 }, radius: 0.08 });
    s.addText(o[0], { x: bx + 0.2, y: sy + 0.12, w: 0.95, h: 0.7, align: "center", valign: "middle", fontFace: HEAD, fontSize: 26, bold: true, color: o[3], isTextBox: true, margin: 0 });
    s.addText([
      { text: o[1] + "\n", options: { fontSize: 15.5, bold: true, color: P.navy } },
      { text: o[2], options: { fontSize: 14, color: o[3] === P.red ? P.red : P.muted } },
    ], { x: bx + 1.25, y: sy + 0.08, w: bw - 1.4, h: 0.8, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
    sy += 1.05;
  });
  card(s, bx, 4.9, bw, 1.0, P.navy, { radius: 0.08 });
  const cnts = [["7.043", "eğitim"], ["1.761", "doğrulama"], ["1.438", "test"]];
  cnts.forEach((c, i) => {
    const cx = bx + 0.1 + i * (bw / 3);
    s.addText([{ text: c[0] + "\n", options: { fontSize: 21, bold: true, color: P.white, align: "center" } }, { text: c[1] + " penceresi", options: { fontSize: 12.5, color: P.tealLt } }],
      { x: cx, y: 4.97, w: bw / 3 - 0.15, h: 0.85, align: "center", valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
  });
  s.addText("Toplam ≈93,6 bin gerçek çerçeve · pencere = 64 çerçeve (≈1,65 sn)",
    { x: bx, y: 6.02, w: bw, h: 0.65, fontFace: BODY, fontSize: 14.5, bold: true, color: P.body, valign: "middle", align: "center", isTextBox: true, margin: 0 });
  s.addNotes("Veri seti (~1 dk) - KRITIK: Hazir bir RS-485 saldiri veri seti olmadigi icin veriyi ben urettim. Saldirgan Pi " +
    "14 saldiri ailesini calisan hatta gonderiyor ve gonderdigi her cerceveyi kaydediyor; bekcinin gordugu cerceve ayni baytlar " +
    "ve en fazla 60 ms farkla eslesirse otomatik etiketleniyor, el ile degil. Iki Pi'nin saati NTP ile esit. Saldirgan zararsiz " +
    "trafik de gonderiyor ki model cihazi ezberlemesin. Uc gece: G1 yogun ve G2 sakin egitim; G3 'mudahale' gecesi - master'in " +
    "elle mudahale senaryosu - modele hic gosterilmedi. Neden gece bazli: pencereler ortusuyor, rastgele bolunse ayni anin " +
    "komsu pencereleri hem egitime hem teste duser, skor sisirilir.");
})();

// ===================================================================
// S6b — SALDIRI KATALOGU
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "TEHDİT MODELİ", "14 saldırı ailesi, 3 katman");
  const cols = [
    ["Ağ / protokol (7)", P.navy, [["C1", "Sel (DoS)"], ["C2", "Sahte komut (FC05/06/16)"], ["C3", "Tekrar oynatma"], ["C4", "Sahte cevap"], ["C5", "Keşif / tarama"], ["C6", "Biçimsiz çerçeve"], ["C7", "Yayın (adres 0) istismarı"]]],
    ["Fiziksel / sensör (5)", P.amber, [["S2", "Yavaş kayma"], ["S4", "Ani sıçrama"], ["S5", "Donma"], ["S6", "Sabit sapma"], ["S7", "Salınım"]]],
    ["Gizli / birleşik (2)", P.red, [["X1", "Düşük-hızlı gizli komut"], ["X2", "Koordineli çok noktalı"]]],
  ];
  const cw = 3.95, gx = 0.19;
  cols.forEach((c, i) => {
    const x = MX + i * (cw + gx);
    card(s, x, 1.7, cw, 4.15, P.card, { radius: 0.09 });
    s.addShape(pres.ShapeType.roundRect, { x, y: 1.7, w: cw, h: 0.6, rectRadius: 0.09, fill: { color: c[1] }, line: { type: "none" } });
    s.addText(c[0], { x: x + 0.1, y: 1.7, w: cw - 0.2, h: 0.6, align: "center", valign: "middle", fontFace: HEAD, fontSize: 17, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText(c[2].map((r) => ({ text: r[0] + "  " + r[1], options: { breakLine: true, paraSpaceAfter: 7, color: P.body, fontSize: 16 } })),
      { x: x + 0.3, y: 2.45, w: cw - 0.5, h: 3.3, valign: "top", fontFace: BODY, isTextBox: true, margin: 0 });
  });
  card(s, MX, 6.0, CW, 0.82, P.navy, { radius: 0.08 });
  s.addText([
    { text: "Varsayım: ", options: { bold: true, color: P.amberFill, fontSize: 14.5 } },
    { text: "saldırgan hatta fiziksel erişim sağlamış, protokolü ve register haritasını biliyor. + N0: saldırgandan masum trafik (etiket normal).", options: { color: P.white, fontSize: 14.5 } },
  ], { x: MX + 0.3, y: 6.04, w: CW - 0.6, h: 0.74, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
  s.addNotes("Tehdit modeli (~40 sn): Saldirgan panoya kucuk bir cihaz takmis, protokolu biliyor. Uc katman: ag/protokol " +
    "saldirilari (sel, sahte komut, tekrar oynatma...), fiziksel saldirilar - mesaj kusursuz ama deger yalan (yavas kayma, " +
    "sicrama, donma, sapma, salinim) - ve gizli saldirilar. En zorlari fiziksel ve gizli olanlar. Kodlar katalogdaki " +
    "numaralandirmadan geliyor.");
})();

// ===================================================================
// S7 — MODEL
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "MODEL", "CNN–BiGRU–dikkat: neden bu katmanlar?");
  const layers = [
    ["Girdi", "64 çerçeve × 12 öznitelik (≈1,65 sn pencere)", P.slate],
    ["CNN (2×Conv1d, 32)", "kısa desenler: sel patlaması, ani boşluk", P.navy],
    ["BiGRU (32+32)", "pencereyi baştan ve sondan okur: tekrar oynatma, yavaş kayma", P.teal],
    ["Dikkat", "önemli çerçeveleri tartar → hangi çerçeve alarmı tetikledi", P.amber],
    ["Çıkış", "15 sınıf (14 saldırı + normal) · 18.128 parametre · ONNX", P.red],
  ];
  let ly = 1.65;
  layers.forEach((l, i) => {
    card(s, MX, ly, 7.2, 0.86, P.white, { line: { color: P.line, width: 1 }, radius: 0.07 });
    s.addShape(pres.ShapeType.roundRect, { x: MX, y: ly, w: 2.45, h: 0.86, rectRadius: 0.07, fill: { color: l[2] }, line: { type: "none" } });
    s.addText(l[0], { x: MX + 0.08, y: ly, w: 2.3, h: 0.86, align: "center", valign: "middle", fontFace: BODY, fontSize: 15, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText(l[1], { x: MX + 2.6, y: ly, w: 4.5, h: 0.86, valign: "middle", fontFace: BODY, fontSize: 14.5, color: P.body, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    if (i < layers.length - 1) s.addText("▼", { x: MX + 1.05, y: ly + 0.83, w: 0.4, h: 0.18, align: "center", fontSize: 9, color: P.muted, isTextBox: true, margin: 0 });
    ly += 1.0;
  });
  const bx = 8.0, bw = 4.78;
  card(s, bx, 1.65, bw, 3.05, P.navy, { radius: 0.09 });
  s.addText("NEDEN?", { x: bx + 0.3, y: 1.82, w: bw - 0.6, h: 0.32, fontFace: BODY, fontSize: 13.5, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const why = [
    "GRU: LSTM'den az parametre (3 kapı) → Pi'de hafif",
    "Transformer: az veri + küçük cihaz için ağır",
    "Gece bazlı bölme: örtüşen pencerelerden sızıntı yok",
  ];
  s.addText(why.map((t) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 8, color: P.white, fontSize: 15 } })),
    { x: bx + 0.3, y: 2.2, w: bw - 0.55, h: 2.4, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  card(s, bx, 4.85, bw, 1.95, P.card, { radius: 0.09 });
  s.addText("KANITLAR (gerçek modelde)", { x: bx + 0.3, y: 4.97, w: bw - 0.6, h: 0.3, fontFace: BODY, fontSize: 13, bold: true, color: P.teal, charSpacing: 1, isTextBox: true });
  s.addText([
    { text: "K1 içerik · K2 zamanlama · K3 register değeri\n", options: { bold: true, color: P.navy, fontSize: 15 } },
    { text: "K4 elektriksel iz: tasarlandı, ölçülmedi (gelecek). ESP32 kanalı ayrı kural katmanı.", options: { color: P.body, fontSize: 14 } },
  ], { x: bx + 0.3, y: 5.3, w: bw - 0.55, h: 1.4, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  s.addNotes("Model (~1 dk): Girdi son 64 cerceve, cerceve basina 12 sayi. CNN kisa desenleri yakalar: sel, ani bosluk. " +
    "Cift yonlu GRU pencereyi bastan ve sondan okur: tekrar oynatma ve yavas kayma gibi uzun iliskiler. Dikkat katmani hangi " +
    "cercevenin onemli oldugunu tartar; alarmin gerekcesi buradan cikarilabilir. Toplam 18.128 parametre, ONNX ile Pi'de " +
    "calisiyor. GRU'yu LSTM'e tercih ettim cunku daha az parametreli; Transformer bu veri ve cihaz icin agir. Gercek modelde " +
    "uc kanit var: icerik, zamanlama, register degeri. Elektriksel iz tasarlandi ama olculmedi; ESP32 kanali modele girmiyor, " +
    "ayri bir kural katmani.");
})();

// ===================================================================
// S8 — SONUCLAR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "SONUÇLAR", "G3 — modelin hiç görmediği gece (gerçek veri)");
  const stats = [
    ["%95,5", "Saldırı yakalama", "ikili duyarlılık", P.teal],
    ["0,761", "Makro-F1", "15 sınıf · en katı ölçüt", P.navy],
    ["0,156", "Yanlış alarm", "normal → saldırı (pencere)", P.amber],
    ["42/42", "Atakta alarm", "%95'i < 1 sn · ort. 242 ms", P.teal],
  ];
  const tw = 2.95, tg = 0.12;
  stats.forEach((st, i) => {
    const x = MX + i * (tw + tg);
    card(s, x, 1.65, tw, 1.6, P.card, { shadow: true, radius: 0.09 });
    s.addText(st[0], { x: x + 0.1, y: 1.72, w: tw - 0.2, h: 0.72, align: "center", valign: "middle", fontFace: HEAD, fontSize: 36, bold: true, color: st[3], isTextBox: true, margin: 0 });
    s.addText([{ text: st[1] + "\n", options: { bold: true, fontSize: 15, color: P.navy, align: "center" } }, { text: st[2], options: { fontSize: 13, color: P.muted } }],
      { x: x + 0.1, y: 2.45, w: tw - 0.2, h: 0.75, align: "center", valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  s.addText("Makro-F1 — model karşılaştırması (G3)", { x: MX, y: 3.5, w: 7.2, h: 0.4, fontFace: HEAD, fontSize: 17, bold: true, color: P.navy, isTextBox: true, margin: 0 });
  hbars(s, {
    x: MX, y: 4.05, w: 7.3, labelW: 2.65, rowH: 0.6, gap: 0.2, maxVal: 0.8,
    items: [
      { label: "CNN–BiGRU–dikkat", value: 0.761, color: P.teal, strong: true },
      { label: "RandomForest", value: 0.667, color: P.slate },
      { label: "XGBoost", value: 0.612, color: P.slate },
    ],
  });
  s.addText("Kural tabanı yalnız var/yok kararı verir → Makro-F1 ile kıyaslanmaz (Ek A3).",
    { x: MX, y: 6.4, w: 7.3, h: 0.4, fontFace: BODY, fontSize: 13, italic: true, color: P.muted, isTextBox: true, margin: 0 });
  card(s, 8.1, 3.5, 4.68, 3.3, P.navy, { radius: 0.1 });
  s.addText("NASIL OKUNMALI", { x: 8.4, y: 3.68, w: 4.1, h: 0.32, fontFace: BODY, fontSize: 13.5, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  s.addText([
    { text: "Makro-F1'de tüm tabanları geçer.\n", options: { fontSize: 16, bold: true, color: P.white } },
    { text: "İkili tespitte RF ile başa baş (0,944 ≈ 0,944); XGBoost daha az yanlış alarm verir (0,071). ", options: { fontSize: 14.5, color: P.white } },
    { text: "Farkım alt-tür ayrımında ve açıklanabilirlikte.", options: { fontSize: 14.5, bold: true, color: P.amberFill } },
  ], { x: 8.4, y: 4.05, w: 4.1, h: 2.65, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  s.addNotes("Sonuclar (~1 dk): Tum sayilar G3'ten, modelin hic gormedigi test gecesinden; ana model, tek olcum. Saldiri " +
    "pencerelerinin %95,5'i yakalaniyor. Makro-F1 0,761 - 15 sinifi birbirinden ayirma, en kati olcut. Yanlis alarm 0,156. " +
    "Demo olcumunde 42 atagin hepsinde alarm, %95'i 1 saniyenin altinda. Grafik: derin model Makro-F1'de RF ve XGBoost'u " +
    "geciyor. Durust olmak gerekirse ikili tespitte RF ile basa basiz (0,944 - uc tohum ortalamasi) ve XGBoost daha az " +
    "yanlis alarm veriyor; derin modelin farki alt-tur ayriminda.");
})();

// ===================================================================
// S9 — PANEL / DEMO
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "CANLI PANEL", "G3 kaydının Pi 4'te gerçek modelle oynatılması");
  card(s, MX, 1.65, 8.55, 5.15, P.navyDeep, { radius: 0.06 });
  s.addImage({ path: IMG.demoGif, x: MX + 0.12, y: 1.77, w: 8.31, h: 4.91, sizing: { type: "contain", w: 8.31, h: 4.91 } });
  const bx = 9.35, bw = 3.43;
  const pts = [
    ["Trafik ışığı", "Kırmızı saldırı, sarı kararsız, yeşil normal; fiziksel ışık da yanar.", P.red],
    ["Tesis durumu", "Sıcaklık, pompa akımı, tank seviyesi ve model olasılıkları.", P.teal],
    ["Son kararlar", "Her pencere için sınıf ve güven.", P.navy],
    ["Dürüst not", "Kayıtlı G3 gecesi gerçek zaman damgalarıyla oynatılır; kod yolu canlı ile aynı.", P.amber],
  ];
  let py = 1.7;
  pts.forEach((p) => {
    s.addShape(pres.ShapeType.ellipse, { x: bx, y: py + 0.08, w: 0.2, h: 0.2, fill: { color: p[2] }, line: { type: "none" } });
    s.addText([{ text: p[0] + "\n", options: { bold: true, fontSize: 15.5, color: P.navy } }, { text: p[1], options: { fontSize: 14, color: P.body } }],
      { x: bx + 0.32, y: py - 0.02, w: bw - 0.32, h: 1.2, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    py += 1.28;
  });
  s.addNotes("Panel (~40 sn): Bu, G3 gecesinin kaydinin Pi 4 uzerinde gercek modelle, gercek zaman damgalariyla oynatilmasi. " +
    "Saldiri aninda isik kirmizi olur, fiziksel trafik isigi da ayni anda yanar; operator ekrana bakmasa bile gorur. " +
    "Soru gelirse: 'Bu canli mi?' - kayittan oynatma; ama dinleme sonrasi kod yolu canli calismayla ayni.");
})();

// ===================================================================
// S10 — IKILI VE COK SINIFLI OLCUT
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "TESPİT BAŞARISI", "İkili ve çok sınıflı ölçüt · karar eşiğinin etkisi");
  card(s, MX, 1.65, CW, 1.2, P.navy, { radius: 0.09 });
  s.addText([
    { text: "Saldırı pencerelerinin %95,5'i yakalandı, %4,5'i kaçtı. ", options: { fontSize: 17, bold: true, color: P.white } },
    { text: "Hataların %79'u yalnız alt-tür karışması (çoğu aynı katmanda, ör. S4↔S5). Makro-F1 bu yüzden ikili F1'den düşük.", options: { fontSize: 15, color: P.tealLt } },
  ], { x: MX + 0.35, y: 1.7, w: CW - 0.7, h: 1.1, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  const head = ["G3 testi", "İkili F1", "Makro-F1", "Saldırı yakalama", "Yanlış alarm", "Normal duyarlılık"];
  const colW = [2.4, 1.7, 1.75, 2.25, 1.95, 2.18];
  const mk = (t, o) => ({ text: t, options: Object.assign({ fontFace: BODY, fontSize: 16, align: "center", valign: "middle", margin: 3 }, o || {}) });
  const rows = [
    head.map((t, i) => mk(t, { fill: { color: P.navy }, color: P.white, bold: true, fontSize: 14.5, align: i === 0 ? "left" : "center" })),
    [mk("Eşiksiz", { align: "left", color: P.body }), mk("0,938"), mk("0,756"), mk("0,991"), mk("0,365", { color: P.red, bold: true }), mk("0,635")],
    [mk("Eşik (b = 0,75)", { align: "left", bold: true, color: P.navy }), mk("0,952", { bold: true }), mk("0,761", { bold: true }), mk("0,955", { bold: true }), mk("0,156", { color: P.teal, bold: true }), mk("0,844", { bold: true })],
  ];
  rows[1].forEach((c) => (c.options.fill = { color: P.white }));
  rows[2].forEach((c) => (c.options.fill = { color: P.card2 }));
  s.addTable(rows, { x: MX, y: 3.15, w: colW.reduce((a, b) => a + b, 0), colW, rowH: 0.62, border: { type: "solid", color: P.line, pt: 1 }, align: "center", valign: "middle" });
  s.addText([
    { text: "Takas: yanlış alarm 0,365 → 0,156, yakalama 0,991 → 0,955. ", options: { bold: true, color: P.teal, fontSize: 15.5 } },
    { text: "Eşik YALNIZ G1+G2 doğrulamasında seçildi; G3 bu eşikle bir kez ölçüldü.", options: { color: P.body, fontSize: 15.5 } },
  ], { x: MX, y: 5.2, w: CW, h: 0.75, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  s.addText("Test seti: 1.079 saldırı + 359 normal pencere → ikili F1 tek başına yeterli değil; yanlış alarm ve Makro-F1 ayrıca verildi.",
    { x: MX, y: 6.05, w: CW, h: 0.7, valign: "top", fontFace: BODY, fontSize: 14, italic: true, color: P.muted, isTextBox: true, margin: 0 });
  s.addNotes("Tespit basarisi (~1 dk): Saldiri pencerelerinin %95,5'i yakalaniyor, sadece %4,5'i normal saniliyor. Hatalarin " +
    "%79'u sadece alt-tur karismasi; model 'saldiri var' diyor ama alt turu sasiriyor. Esiksiz modelde yanlis alarm %36,5'ti; " +
    "yalnizca dogrulama verisiyle sectigim bir karar esigiyle %15,6'ya indi, bedeli yakalamanin 0,991'den 0,955'e dusmesi. " +
    "Esigi G3 ile secmedim. Ayrica test setinin cogu saldiri penceresi oldugu icin yalniz ikili F1'e bakmak yaniltir; " +
    "her seye saldiri diyen bir model bile ikili F1'de yaklasik 0,86 alirdi. Bu yuzden yanlis alarm ve Makro-F1'i de veriyorum.");
})();

// ===================================================================
// S11 — ABLASYON
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "KANIT ABLASYONU", "Hangi kanıt ne kazandırıyor? (gerçek veri, 3 tohum ort.)");
  s.addText("Makro-F1 (G3) — kanıt çıkarıldığında", { x: MX, y: 1.7, w: 6.8, h: 0.4, fontFace: HEAD, fontSize: 17, bold: true, color: P.navy, isTextBox: true, margin: 0 });
  hbars(s, {
    x: MX, y: 2.25, w: 6.8, labelW: 2.35, rowH: 0.62, gap: 0.2, maxVal: 0.78,
    items: [
      { label: "Tam model", value: 0.746, color: P.teal, strong: true },
      { label: "− K1 içerik", value: 0.730, color: P.slate },
      { label: "− K2 zamanlama", value: 0.718, color: P.amberFill },
      { label: "− K3 register", value: 0.734, color: P.slate },
    ],
  });
  s.addText("Tam model 0,746 = 3 tohum ortalaması (ana model tek ölçüm: 0,761).",
    { x: MX, y: 5.6, w: 6.8, h: 0.35, fontFace: BODY, fontSize: 13, italic: true, color: P.muted, isTextBox: true, margin: 0 });
  const bx = 7.6, bw = 5.18;
  card(s, bx, 1.7, bw, 3.95, P.card, { radius: 0.09, shadow: true });
  s.addText("YANLIŞ ALARM (kanıt çıkarılınca)", { x: bx + 0.3, y: 1.9, w: bw - 0.6, h: 0.32, fontFace: BODY, fontSize: 13.5, bold: true, color: P.teal, charSpacing: 1, isTextBox: true });
  const fa = [["Tam model", "0,217", P.teal], ["− K1 içerik", "0,331", P.red], ["− K2 zamanlama", "0,268", P.body], ["− K3 register", "0,348", P.red]];
  let fy = 2.35;
  fa.forEach((r) => {
    s.addText(r[0], { x: bx + 0.3, y: fy, w: 3.2, h: 0.48, fontFace: BODY, fontSize: 16, bold: r[0] === "Tam model", color: P.body, valign: "middle", isTextBox: true, margin: 0 });
    s.addText(r[1], { x: bx + bw - 1.5, y: fy, w: 1.2, h: 0.48, align: "right", fontFace: BODY, fontSize: 17, bold: true, color: r[2], valign: "middle", isTextBox: true, margin: 0 });
    fy += 0.55;
  });
  s.addText("K4 (elektriksel iz) bu kayıtlarda yok → ölçülemedi; yalnız sentetikte incelendi.",
    { x: bx + 0.3, y: 4.6, w: bw - 0.6, h: 0.9, fontFace: BODY, fontSize: 14, italic: true, color: P.muted, valign: "top", isTextBox: true, margin: 0 });
  card(s, MX, 6.05, CW, 0.78, P.navy, { radius: 0.08 });
  s.addText([
    { text: "Her kanıt katkı verir: ", options: { bold: true, color: P.amberFill, fontSize: 15 } },
    { text: "zamanlama Makro-F1'i, içerik ve register yanlış alarmı en çok etkiler. Farklar küçük, kısmen tohum gürültüsü.", options: { color: P.white, fontSize: 15 } },
  ], { x: MX + 0.35, y: 6.08, w: CW - 0.7, h: 0.72, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
  s.addNotes("Ablasyon (~1 dk): Her kaniti tek tek cikarip modeli sifirdan, uc tohumla yeniden egittim. Makro-F1'de en " +
    "belirgin dusus zamanlama kanitinda. Yanlis alarmi en cok register degeri ve icerik bastiriyor: cikarilinca 0,217'den " +
    "0,35'e dogru cikiyor. Farklar kucuk ve kismen tohumlar arasi degiskenlik icinde. Not: sentetik veride en belirleyici " +
    "kanit icerikti; gercek veride tablo biraz farkli - bunu raporda ayri ayri veriyorum. Elektriksel iz gercek kayitlarda yok.");
})();

// ===================================================================
// S13 — KABLOSUZ / ELEKTRIKSEL / 6G
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "EK KANALLAR", "Kablosuz kanal · elektriksel iz · 6G bağlamı");
  const cols = [
    ["Kablosuz (ESP32·MQTT)", P.teal, [
      "Pompa akışı ve tank seviyesi Modbus'tan bağımsız 2. kanaldan.",
      "Kural: pompa kapalıyken akış varsa → saldırı.",
      "Gerçek donanım (24 Ara): sahte akış yayını 12/12 yakalandı, 0 yanlış alarm, ilk alarm ~281 ms.",
      "Modele girmez; ayrı kural katmanı.",
    ]],
    ["Elektriksel iz (K4)", P.red, [
      "STM32F407 ile hat gerilimini örnekleme tasarlandı.",
      "Firmware derlendi, karta yüklenmedi; gerçek ölçüm yok.",
      "Sentetikte: ham iz verilince model cihazı ezberledi (0,539 → 0,288).",
      "Öneri: modele değil, ayrı beyaz liste.",
    ]],
    ["6G bağlamı", P.navy, [
      "\"6G kullandım\" demiyorum.",
      "Uçta YZ: gerçek Pi 4 ölçümü.",
      "Federe öğrenme: sentetik veri, 5 tohum (0,551 ≈ 0,542).",
      "Ağ dilimi: yalnız yazılım simülasyonu; gerçek 5G/6G çekirdeği yok.",
    ]],
  ];
  const cw = 3.95, gx = 0.19;
  cols.forEach((c, i) => {
    const x = MX + i * (cw + gx);
    card(s, x, 1.65, cw, 5.15, P.card, { radius: 0.09, shadow: true });
    s.addShape(pres.ShapeType.roundRect, { x, y: 1.65, w: cw, h: 0.62, rectRadius: 0.09, fill: { color: c[1] }, line: { type: "none" } });
    s.addText(c[0], { x: x + 0.1, y: 1.65, w: cw - 0.2, h: 0.62, align: "center", valign: "middle", fontFace: HEAD, fontSize: 17, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText(c[2].map((t) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 9, color: P.body, fontSize: 15 } })),
      { x: x + 0.25, y: 2.45, w: cw - 0.45, h: 4.25, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  s.addNotes("Ek kanallar (~1 dk): Kablosuz: ESP32'ler pompa akisini ve tank seviyesini MQTT ile ayri bir kanaldan bildiriyor. " +
    "24 Aralik'ta gercek donanimda sahte akis yayini denedim: 12 sahte yayinin hepsi yakalandi, yanlis alarm yok. Bu katman " +
    "kural tabanli ve modele girmiyor; seviye kurallari yazilim senaryolarinda sinandi. Elektriksel iz: F407 firmware'i " +
    "derlendi ama karta yuklenmedi, olcum yok; sentetikte ham iz modeli cihaz ezberine itti, bu yuzden ayri beyaz liste " +
    "oneriyorum. 6G: '6G kullandim' demiyorum; uc YZ gercek olcum, federe sentetik veri, ag dilimi yalniz simulasyon.");
})();

// ===================================================================
// S13b — SINIRLILIKLAR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Kapanış" });
  header(s, "SINIRLILIKLAR", "Sonuçları okurken bilinmesi gerekenler");
  const lim = [
    ["Ölçek", "Tek hat, 3 slave, 3 gece; laboratuvar ölçeğinde gerçek donanım."],
    ["Yanlış alarm", "Hâlâ %15,6 (3 tohumda 0,217 ± 0,117); sahada düşürülmeli."],
    ["Zor alt-türler", "Sahte cevap türlerinde duyarlılık düşük: S6 %21, C4 %46, S4 %47."],
    ["Zamanlama", "Pi'nin UART'ı istek+cevabı birlikte teslim ediyor → slave dönüş süresi ölçülemedi."],
    ["Kapsam", "K4 ölçülmedi; ESP32 kanalı modelde değil; IPS (engelleme) yok."],
    ["Donanım değişikliği", "Pi 5 açılmadı → bekçi Pi 4; G071 arızalandı → ikinci F401RE."],
  ];
  const cw = 5.95, gx = 0.33;
  lim.forEach((l, i) => {
    const x = MX + (i % 2) * (cw + gx), y = 1.7 + Math.floor(i / 2) * 1.68;
    card(s, x, y, cw, 1.52, P.card, { radius: 0.09 });
    s.addShape(pres.ShapeType.rect, { x, y, w: 0.1, h: 1.52, fill: { color: i < 3 ? P.amberFill : P.slate }, line: { type: "none" } });
    s.addText([{ text: l[0] + "\n", options: { bold: true, color: P.navy, fontSize: 17 } }, { text: l[1], options: { color: P.body, fontSize: 15.5 } }],
      { x: x + 0.35, y: y + 0.08, w: cw - 0.55, h: 1.36, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  s.addNotes("Sinirliliklar (~40 sn): Durust olmak icin sinirlari da soyleyeyim. Laboratuvar olceginde tek hat ve uc gece. " +
    "Yanlis alarm hala yuksek, sahada dusurulmeli - ardisik pencere oylamasi bir yol. Sahte cevap alt turleri zor. Pi'nin " +
    "seri portu yuzunden slave donus suresini olcemedim. Elektriksel iz olculmedi. Ve planla farklar: Pi 5 acilmadi, G071 arizalandi.");
})();

// ===================================================================
// S14 — SONUC VE GELECEK
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Kapanış" });
  header(s, "SONUÇ VE GELECEK", "Ne başarıldı, sırada ne var");
  card(s, MX, 1.7, 6.15, 5.05, P.card, { radius: 0.09, shadow: true });
  s.addText("BAŞARILANLAR", { x: MX + 0.3, y: 1.9, w: 5.5, h: 0.32, fontFace: BODY, fontSize: 14, bold: true, color: P.teal, charSpacing: 2, isTextBox: true });
  const done = [
    "Hatta yazamayan, düşük maliyetli uç cihaz saldırıyı gerçek hatta yakalıyor.",
    "Görülmemiş gecede yakalama %95,5; Makro-F1 0,761 ile tabanları geçiyor.",
    "Alarmların %95'i 1 sn içinde; veri tesisten çıkmıyor.",
    "Gerçek veride her kanıt katkı veriyor (ablasyon).",
  ];
  s.addText(done.map((t) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: true, paraSpaceAfter: 12, color: P.body, fontSize: 16 } })),
    { x: MX + 0.3, y: 2.35, w: 5.6, h: 4.25, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  const bx = 7.0, bw = 5.78;
  card(s, bx, 1.7, bw, 5.05, P.navy, { radius: 0.09 });
  s.addText("GELECEK ÇALIŞMALAR", { x: bx + 0.35, y: 1.9, w: bw - 0.7, h: 0.32, fontFace: BODY, fontSize: 14, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const next = [
    "F407 ile gerçek elektriksel iz ölçümü (beyaz liste).",
    "Ardışık pencere oylamasıyla yanlış alarmı düşürmek.",
    "Kablosuz kanalı modele kanıt olarak eklemek.",
    "Gerçek 5G çekirdeğinde (Open5GS) alarm taşıma.",
    "Yerel dil modeliyle (Ollama) operatöre açıklama.",
  ];
  s.addText(next.map((t) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: true, paraSpaceAfter: 11, color: P.white, fontSize: 16 } })),
    { x: bx + 0.35, y: 2.35, w: bw - 0.7, h: 4.25, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  s.addNotes("Sonuc (~45 sn): Hatta yazamayan dusuk maliyetli bir uc cihaz, gercek hatta ve hic gormedigi bir gecede " +
    "saldirilarin %95,5'ini yakaladi; alarmlarin %95'i bir saniyenin altinda ve veri tesisten cikmiyor. Gelecekte F407 ile " +
    "gercek elektriksel izi olcmek, yanlis alarmi ardisik pencere oylamasiyla dusurmek ve kablosuz kanali modele katmak istiyorum.");
})();

// ===================================================================
// S14b — KAYNAKCA
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Kapanış" });
  header(s, "KAYNAKÇA", "Başlıca kaynaklar");
  const refs = [
    "Conti, M., Donadel, D. ve Turrin, F. (2021). A survey on industrial control system testbeds and datasets for security research. IEEE Communications Surveys & Tutorials, 23(4), 2248–2294.",
    "Fernández Belenguer, J. L., Navaridas, J. ve Pascual, J. A. (2022). A review of federated learning in intrusion detection systems for IoT. arXiv:2204.12443.",
    "Modbus Organization. (2006, 2012). MODBUS over serial line specification (V1.02); MODBUS application protocol specification (V1.1b3).",
    "Morris, T. ve Gao, W. (2014). Industrial control system traffic data sets for intrusion detection research. Critical Infrastructure Protection VIII (s. 65–78). Springer.",
    "Ochiai, H., Hossain, M. D., Chirupphapa, P., Kadobayashi, Y. ve Esaki, H. (2023). Modbus/RS-485 attack detection on communication signals with machine learning. IEEE Communications Magazine, 61(6), 43–49.",
    "Oyucu, A., Polat, H., Türkoğlu, M. vd. (2024). Ensemble learning framework for DDoS detection in SDN-based SCADA systems. Sensors, 24(1), 155.",
    "Polat, H., Türkoğlu, M., Polat, O. ve Şengür, A. (2022). A novel approach for accurate detection of the DDoS attacks in SDN-based SCADA systems based on deep recurrent neural networks. Expert Systems with Applications, 197, 116748.",
  ];
  s.addText(refs.map((t) => ({ text: t, options: { breakLine: true, paraSpaceAfter: 8, color: P.body, fontSize: 13.5, indentLevel: 0 } })),
    { x: MX, y: 1.65, w: CW, h: 5.2, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  s.addNotes("Kaynakca (gecerken): Kullandigim baslica kaynaklar; raporda tam liste var.");
})();

// ===================================================================
// S15 — TESEKKUR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Kapanış" });
  [P.red, P.amberFill, P.teal].forEach((c, i) =>
    s.addShape(pres.ShapeType.ellipse, { x: W / 2 - 0.55 + i * 0.42, y: 2.35, w: 0.3, h: 0.3, fill: { color: c }, line: { type: "none" } }));
  s.addText("Teşekkür ederim", { x: 1, y: 2.95, w: W - 2, h: 0.9, align: "center", fontFace: HEAD, fontSize: 40, bold: true, color: P.white, isTextBox: true });
  s.addText("Sorularınızı almaktan memnuniyet duyarım.", { x: 1, y: 3.95, w: W - 2, h: 0.4, align: "center", fontFace: BODY, fontSize: 15, color: P.tealLt, isTextBox: true });
  s.addText([
    { text: "Abdulkadir ELALDI", options: { fontSize: 14, bold: true, color: P.white, breakLine: true } },
    { text: "Danışman: Doç. Dr. Muammer TÜRKOĞLU", options: { fontSize: 12.5, color: "9FB4C6", breakLine: true } },
  ], { x: 1, y: 4.75, w: W - 2, h: 0.9, align: "center", valign: "top", fontFace: BODY, isTextBox: true, paraSpaceAfter: 4 });
  s.addNotes("Kapanis: Tesekkur ederim; sorularinizi bekliyorum. (Ek slaytlar hazir: sinif bazli duyarlilik, uc olcumleri, " +
    "ikili karsilastirma - soru gelirse gosterilebilir.)");
})();

// ===================================================================
// EK A1 — SINIF BAZLI DUYARLILIK
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Ek" });
  header(s, "EK A1", "Sınıf bazlı duyarlılık (G3)");
  const rec = [["normal", 0.844], ["C1", 1.0], ["C2", 0.841], ["C3", 0.74], ["C4", 0.457], ["C5", 0.917], ["C6", 1.0], ["C7", 0.919], ["S2", 0.856], ["S4", 0.468], ["S5", 0.725], ["S6", 0.207], ["S7", 0.919], ["X1", 0.621], ["X2", 0.930]];
  const mk = (t, o) => ({ text: t, options: Object.assign({ fontFace: BODY, fontSize: 12, align: "center", valign: "middle", margin: 2 }, o || {}) });
  // 2 tablo yan yana (8 + 7)
  const half = [rec.slice(0, 8), rec.slice(8)];
  half.forEach((part, k) => {
    const rows = [[mk("Sınıf", { fill: { color: P.navy }, color: P.white, bold: true }), mk("Duyarlılık", { fill: { color: P.navy }, color: P.white, bold: true })]];
    part.forEach((r, i) => {
      const low = r[1] < 0.5;
      rows.push([mk(r[0], { fill: { color: i % 2 ? P.card2 : P.white }, color: P.body, bold: true }),
        mk(r[1].toFixed(3).replace(".", ","), { fill: { color: i % 2 ? P.card2 : P.white }, color: low ? P.red : P.body, bold: low })]);
    });
    s.addTable(rows, { x: MX + k * 6.3, y: 1.8, w: 5.4, colW: [2.9, 2.5], rowH: 0.42, border: { type: "solid", color: P.line, pt: 1 }, valign: "middle" });
  });
  s.addText("Kırmızı: duyarlılığın düşük kaldığı nadir/gizli alt-türler (ör. S6, C4, S4) — Makro-F1'i aşağı çeken sınıflar.",
    { x: MX, y: 6.4, w: CW, h: 0.4, fontFace: BODY, fontSize: 12, italic: true, color: P.muted, isTextBox: true, margin: 0 });
  s.addNotes("Ek A1 (soru gelirse): Sinif bazli duyarlilik. Cogu sinif yuksek; birkac nadir/gizli alt tur (S6, C4, S4) dusuk " +
    "kaliyor ve Makro-F1'i asagi cekiyor. Bunlar normale benzemek uzere tasarlanmis zor saldirilar; ikili tespitte yine " +
    "yakalaniyorlar.");
})();

// ===================================================================
// EK A2 — UC OLCUMLERI
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Ek" });
  header(s, "EK A2", "Uç (edge) ölçümleri — Raspberry Pi 4, G3 gecesi");
  const stats = [
    ["0,74 ms", "ONNX çıkarım", "pencere başına (p95 0,82)", P.teal],
    ["1,99 ms", "Canlı işlem", "öznitelik+ölçek+ONNX+karar (p95 4,25)", P.navy],
    ["242 ms", "Alarm gecikmesi", "atak → kırmızı (p95 882)", P.amber],
    ["42 / 0", "Atak / kaçırılan", "%95 < 1 sn, %93 < 0,5 sn", P.teal],
  ];
  const tw = 2.95, tg = 0.12;
  stats.forEach((st, i) => {
    const x = MX + i * (tw + tg);
    card(s, x, 1.9, tw, 1.85, P.card, { shadow: true, radius: 0.09 });
    s.addText(st[0], { x: x + 0.1, y: 2.0, w: tw - 0.2, h: 0.7, align: "center", valign: "middle", fontFace: HEAD, fontSize: 28, bold: true, color: st[3], isTextBox: true, margin: 0 });
    s.addText([{ text: st[1] + "\n", options: { bold: true, fontSize: 14, color: P.navy, align: "center" } }, { text: st[2], options: { fontSize: 12.5, color: P.muted } }],
      { x: x + 0.12, y: 2.72, w: tw - 0.24, h: 0.9, align: "center", valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  });
  s.addText("Hat hızı ≈39 çerçeve/sn; 64'lük pencere ≈1,65 sn. Donanım: Raspberry Pi 4 Model B Rev 1.5, 4 çekirdek, CPUExecutionProvider. Ölçüm: kayıtlı G3 gecesi Pi 4 üzerinde gerçek ONNX modeliyle, gerçek zaman damgalarıyla oynatıldı.",
    { x: MX, y: 4.2, w: CW, h: 1.0, fontFace: BODY, fontSize: 13, color: P.body, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Ek A2 (soru gelirse): Uc olcumleri. ONNX cikarim pencere basina 0,74 ms; tum canli yol 2 ms civari. Atak ilk " +
    "cercevesinden ilk kirmizi karara kadar ortalama 242 ms; 42 atagin hepsi yakalandi, %95'i 1 saniyenin altinda. Hepsi " +
    "gercek test gecesinde, gercek model ile olculdu.");
})();

// ===================================================================
// EK A3 — IKILI KARSILASTIRMA
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Ek" });
  header(s, "EK A3", "İkili tespit karşılaştırması (gerçek veri, 3 tohum)");
  const head = ["Yöntem", "İkili F1 ↑", "Yanlış alarm ↓"];
  const mk = (t, o) => ({ text: t, options: Object.assign({ fontFace: BODY, fontSize: 14, align: "center", valign: "middle", margin: 4 }, o || {}) });
  const d = [
    ["CNN–BiGRU–dikkat", "0,944 ± 0,006", "0,217 ± 0,117", true],
    ["RandomForest", "0,944 ± 0,002", "0,261 ± 0,003", false],
    ["XGBoost", "0,911 ± 0,004", "0,071 ± 0,015", false],
    ["Kural tabanı", "0,641", "0,039", false],
  ];
  const rows = [head.map((t, i) => mk(t, { fill: { color: P.navy }, color: P.white, bold: true, align: i === 0 ? "left" : "center" }))];
  d.forEach((r, i) => {
    rows.push([
      mk(r[0], { align: "left", bold: r[3], color: r[3] ? P.navy : P.body, fill: { color: r[3] ? P.card2 : (i % 2 ? P.card2 : P.white) } }),
      mk(r[1], { bold: r[3], fill: { color: r[3] ? P.card2 : (i % 2 ? P.card2 : P.white) } }),
      mk(r[2], { fill: { color: r[3] ? P.card2 : (i % 2 ? P.card2 : P.white) } }),
    ]);
  });
  s.addTable(rows, { x: MX + 1.0, y: 1.95, w: 10.3, colW: [4.3, 3.0, 3.0], rowH: 0.62, border: { type: "solid", color: P.line, pt: 1 }, valign: "middle" });
  s.addText([
    { text: "İkili tespitte CNN ≈ RandomForest. ", options: { bold: true, color: P.teal, fontSize: 13.5 } },
    { text: "XGBoost yanlış alarmı en düşük tutar ama ikili F1 daha düşüktür; kural tabanı güvenlidir ama çok kaçırır. Çok-sınıflı ayrımda derin model açık önde (Makro-F1 0,761 vs 0,667 vs 0,612).", options: { color: P.body, fontSize: 13 } },
  ], { x: MX + 1.0, y: 5.4, w: 10.3, h: 1.0, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Ek A3 (soru gelirse): Ikili tespitte derin model RandomForest ile basa bas, her ikisi 0,944. XGBoost yanlis " +
    "alarmi en dusuk tutuyor ama ikili F1'i dusuk. Asil fark cok-sinifli ayrimda ortaya cikiyor - orada derin model acik " +
    "onde. Yani derin modeli secmemin gerekcesi alt-tur ayrimi ve kanit birlesimi.");
})();

// ===================================================================
// EK A4 — SERGI GERI BILDIRIMLERI
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Ek" });
  header(s, "EK A4", "Sergi geri bildirimleri ve yapılanlar");
  const data = [
    ["Başarı düşük mü?", "İkili tespit F1 0,952, yakalama %95,5; Makro-F1 alt-tür ayrımını yansıtır. Yanlış alarm 0,365 → 0,156."],
    ["Veriyi kendin mi ürettin?", "Evet: 3 gece gerçek hatta, 14 saldırı ailesi, otomatik etiket, kalite denetimi."],
    ["Kablosuz IoT saldırısı?", "Sahte MQTT yayını gerçek donanımda denendi: 12/12 yakalandı, 0 yanlış alarm."],
    ["6G nerede?", "Uçta YZ gerçek ölçüm; federe öğrenme sentetik; ağ dilimi yalnız yazılım simülasyonu."],
    ["Elektriksel iz?", "F407 firmware derlendi, ölçüm yapılmadı; sentetik bulgu → ayrı beyaz liste önerisi."],
    ["Panel tasarımı", "Panel sadeleştirildi: açık tema, kart düzeni, tam ekrana sığan yerleşim."],
    ["Rapor tutarlılığı", "Rapor ve sunum aynı sayıları kullanır; sentetik ve gerçek sonuçlar ayrı verilir."],
  ];
  const colW = [3.55, 8.68];
  const mk = (t, o) => ({ text: t, options: Object.assign({ fontFace: BODY, fontSize: 12.5, valign: "middle", margin: 4 }, o || {}) });
  const rows = [[mk("Geri bildirim", { fill: { color: P.navy }, color: P.white, bold: true }), mk("Ne yapıldı / yanıt", { fill: { color: P.navy }, color: P.white, bold: true })]];
  data.forEach((d, i) => {
    rows.push([
      mk(d[0], { bold: true, color: P.navy, fill: { color: i % 2 ? P.card2 : P.white } }),
      mk(d[1], { color: P.body, fill: { color: i % 2 ? P.card2 : P.white } }),
    ]);
  });
  s.addTable(rows, { x: MX, y: 1.75, w: colW[0] + colW[1], colW, rowH: 0.63, border: { type: "solid", color: P.line, pt: 1 }, valign: "middle" });
  s.addNotes("Ek A4 (soru gelirse): Sergide aldigim geri bildirimler ve her birine yaptiklarim.");
})();

// ---------- yaz ----------
pres.writeFile({ fileName: path.join(__dirname, "Bitirme_Sunum.pptx") })
  .then((f) => console.log("YAZILDI:", f))
  .catch((e) => { console.error("HATA:", e); process.exit(1); });
