// -*- coding: utf-8 -*-
// Bitirme Projesi savunma sunumunu (.pptx) uretir.
// Calistirma:  npm install pptxgenjs   &&   node docs/sunum/olustur_sunum.js
// Tum sayilar docs/model/sonuclar/gercek/ icindeki gercek olcumlerden gelir (uydurma yok).
// Gorseller: gercek donanim fotograflari + mimari diyagram + modern panel + SAMU logosu.

const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.333 x 7.5 inch
pres.author = "Abdulkadir Elaldi";
pres.company = "Samsun Universitesi";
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

const IMGDIR = "C:/projeler/modbus-rtu-ids/docs";
const IMG = {
  logo:        IMGDIR + "/poster/samu_logo_beyaz.png",
  mimari:      IMGDIR + "/rapor/mimari.png",
  panelSald:   IMGDIR + "/panel/panel_saldiri.png",
  panelNormal: IMGDIR + "/panel/panel_normal.png",
  pi4:         IMGDIR + "/sergi/video/img/pi4.jpg",
  esp32:       IMGDIR + "/sergi/video/img/esp32.jpg",
  f401:        IMGDIR + "/sergi/video/img/f401.jpg",
  l152:        IMGDIR + "/sergi/video/img/l152.jpg",
  max485:      IMGDIR + "/sergi/video/img/max485_cipler.jpg",
  trafik:      IMGDIR + "/sergi/video/img/trafik.jpg",
};

// ---------- Master (duzen) ----------
pres.defineSlideMaster({
  title: "LIGHT",
  background: { color: P.white },
  objects: [
    { text: { text: "Modbus RTU Saldiri Tespit Ag Gecidi  ·  Bitirme Projesi Savunmasi  ·  Abdulkadir Elaldi",
      options: { x: MX, y: 7.06, w: 10.5, h: 0.3, fontFace: BODY, fontSize: 9, color: P.muted, align: "left", valign: "middle" } } },
  ],
  slideNumber: { x: 12.5, y: 7.06, w: 0.5, h: 0.3, fontFace: BODY, fontSize: 9, color: P.muted, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: P.navyDeep } });

// ---------- Bolumler ----------
["Kapak", "Giriş", "Yöntem", "Sonuçlar", "Jüri Yanıtları", "Kapanış", "Ek"].forEach((t) => pres.addSection({ title: t }));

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
      fontFace: BODY, fontSize: 13, bold: !!it.strong, color: it.strong ? P.navy : P.body, isTextBox: true, margin: 0 });
    const bx = o.x + o.labelW + 0.12;
    // iz
    s.addShape(pres.ShapeType.roundRect, { x: bx, y: ry + (o.rowH - thick) / 2, w: barAreaW, h: thick,
      rectRadius: 0.03, fill: { color: "EEF3F7" }, line: { type: "none" } });
    const bw = Math.max(0.06, (it.value / o.maxVal) * barAreaW);
    s.addShape(pres.ShapeType.roundRect, { x: bx, y: ry + (o.rowH - thick) / 2, w: bw, h: thick,
      rectRadius: 0.03, fill: { color: it.color }, line: { type: "none" } });
    s.addText(o.fmt ? o.fmt(it.value) : it.value.toFixed(3),
      { x: bx + barAreaW + 0.06, y: ry, w: 0.85, h: o.rowH, align: "left", valign: "middle",
        fontFace: BODY, fontSize: 13, bold: true, color: it.color, isTextBox: true, margin: 0 });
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
  s.addText("Mühendislik ve Doğa Bilimleri Fakültesi  ·  Yazılım Mühendisliği Bölümü",
    { x: 1, y: 2.78, w: W - 2, h: 0.32, align: "center", fontFace: BODY, fontSize: 12.5, color: P.tealLt, isTextBox: true });
  s.addText("Hibrit SCADA/IIoT Ağları için Uçta Çalışan,\nDerin Öğrenme Tabanlı Modbus RTU Saldırı Tespit Ağ Geçidi",
    { x: 1.0, y: 3.35, w: W - 2.0, h: 1.5, align: "center", valign: "middle",
      fontFace: HEAD, fontSize: 28, bold: true, color: P.white, lineSpacingMultiple: 1.04, isTextBox: true });
  // motif
  [P.red, P.amberFill, P.teal].forEach((c, i) =>
    s.addShape(pres.ShapeType.ellipse, { x: W / 2 - 0.55 + i * 0.42, y: 5.0, w: 0.26, h: 0.26, fill: { color: c }, line: { type: "none" } }));
  s.addText("Bitirme Projesi Savunması", { x: 1, y: 5.45, w: W - 2, h: 0.32, align: "center",
    fontFace: BODY, fontSize: 14, bold: true, color: P.amberFill, charSpacing: 1, isTextBox: true });
  s.addText([
    { text: "Abdulkadir ELALDI", options: { fontSize: 18, bold: true, color: P.white, breakLine: true } },
    { text: "Danışman: Doç. Dr. Muammer TÜRKOĞLU", options: { fontSize: 13.5, color: P.tealLt, breakLine: true } },
  ], { x: 1, y: 5.85, w: W - 2, h: 0.8, align: "center", valign: "top", fontFace: BODY, isTextBox: true, paraSpaceAfter: 4 });
  s.addText("25 Aralık 2026  ·  Samsun", { x: 1, y: 6.75, w: W - 2, h: 0.3, align: "center",
    fontFace: BODY, fontSize: 11.5, color: "9FB4C6", isTextBox: true });
  s.addNotes("Acilis (~30 sn): Iyi gunler. Modbus RTU tabanli SCADA/IIoT aglari icin, hatta hic yazmadan calisan, " +
    "derin ogrenme tabanli bir saldiri tespit ag gecidi gelistirdim. Bu proje 23 Aralik sergisinde 3.luk odulu aldi. " +
    "Bugun gercek donanimda elde ettigim sonuclari ve juri geri bildirimlerine verdigim yanitlari sunacagim.");
})();

// ===================================================================
// S2 — PROBLEM
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Giriş" });
  header(s, "GİRİŞ", "Problem: Modbus RTU'da kimlik doğrulama yok");
  // sol: anlatim
  const items = [
    ["Kimlik doğrulama / şifreleme yok.", "RS-485 hattına erişen herkes sahte komut gönderebilir; protokol bunu ayırt edemez."],
    ["Protokolü değiştiremeyiz.", "Çalışan bir tesiste protokolü değiştirmek pratik değil → saldırıyı hattı dinleyerek yakalamak gerekir."],
    ["Hedef: pasif, uçta, gerçek zamanlı.", "Hatta hiç yazmayan, düşük maliyetli bir cihazda saldırıyı 1 saniyenin altında tespit etmek."],
  ];
  let y = 1.75;
  items.forEach((it, i) => {
    card(s, MX, y, 7.2, 1.45, P.card, { shadow: true });
    s.addShape(pres.ShapeType.ellipse, { x: MX + 0.28, y: y + 0.28, w: 0.5, h: 0.5, fill: { color: P.navy }, line: { type: "none" } });
    s.addText(String(i + 1), { x: MX + 0.28, y: y + 0.28, w: 0.5, h: 0.5, align: "center", valign: "middle",
      fontFace: HEAD, fontSize: 18, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText([
      { text: it[0] + "\n", options: { fontSize: 15, bold: true, color: P.navy } },
      { text: it[1], options: { fontSize: 12.5, color: P.body } },
    ], { x: MX + 1.0, y: y + 0.12, w: 6.0, h: 1.2, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
    y += 1.62;
  });
  // sag: arastirma sorulari karti
  card(s, 8.1, 1.75, 4.68, 4.93, P.navy, { radius: 0.1 });
  s.addText("ARAŞTIRMA SORULARI", { x: 8.45, y: 2.05, w: 4.1, h: 0.35, fontFace: BODY, fontSize: 12.5, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const q = [
    "Hatta pasif bağlı küçük bir cihaz, saldırıları düşük yanlış alarmla yakalayabilir mi?",
    "İçerik, zamanlama, süreç fiziği ve elektriksel iz tespite ne katar?",
    "Model saldırıyı mı, yoksa saldırganın cihazını mı öğreniyor?",
  ];
  let qy = 2.6;
  q.forEach((t) => {
    s.addText("?", { x: 8.45, y: qy, w: 0.4, h: 0.4, fontFace: HEAD, fontSize: 20, bold: true, color: P.amberFill, isTextBox: true, margin: 0 });
    s.addText(t, { x: 8.95, y: qy - 0.02, w: 3.6, h: 1.1, fontFace: BODY, fontSize: 13.5, color: P.white, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.04 });
    qy += 1.25;
  });
  s.addNotes("Problem (~45 sn): Modbus RTU'da kimlik dogrulama ve sifreleme yoktur; hatta erisen herkes sahte komut " +
    "gonderebilir. Calisan bir tesiste protokolu degistirmek pratik olmadigindan, cozumu hatti pasif dinleyip saldiriyi " +
    "yakalamakta aradim. Uc arastirma sorum sagda: dusuk yanlis alarm mumkun mu, hangi kanit ne katiyor, model saldiriyi mi " +
    "yoksa cihazi mi ogreniyor. Bu son soru juri icin onemliydi, sonunda doneceğim.");
})();

// ===================================================================
// S3 — AMAC VE KATKILAR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Giriş" });
  header(s, "AMAÇ VE KATKILAR", "Dört temel katkı");
  const cards = [
    ["01", "Gerçek RS-485 test düzeneği", "3 STM32 slave + 2 Raspberry Pi + ESP32. Simülasyon değil, çalışan donanım.", P.navy],
    ["02", "Öğrenci üretimi etiketli veri seti", "14 saldırı ailesi, 3 oturum, otomatik etiketleme, kalite denetimli.", P.teal],
    ["03", "Çok-kanıtlı hafif model", "CNN–BiGRU–dikkat (~17 bin parametre); 4 kanıt türü birlikte.", P.amber],
    ["04", "Uçta gerçek-zamanlı tespit", "Raspberry Pi 4 + ONNX; <1 sn alarm. Tesis verisi dışarı çıkmaz.", P.red],
  ];
  const cw = 5.95, ch = 2.18, gx = 0.33, gy = 0.32;
  const xs = [MX, MX + cw + gx], ys = [1.75, 1.75 + ch + gy];
  cards.forEach((c, i) => {
    const x = xs[i % 2], yy = ys[Math.floor(i / 2)];
    card(s, x, yy, cw, ch, P.card, { shadow: true });
    s.addText(c[0], { x: x + 0.35, y: yy + 0.22, w: 1.1, h: 0.7, fontFace: HEAD, fontSize: 32, bold: true, color: c[3], isTextBox: true, margin: 0 });
    s.addText(c[1], { x: x + 1.5, y: yy + 0.28, w: cw - 1.75, h: 0.6, fontFace: HEAD, fontSize: 16.5, bold: true, color: P.navy, valign: "middle", isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    s.addText(c[2], { x: x + 1.5, y: yy + 0.98, w: cw - 1.8, h: 1.0, fontFace: BODY, fontSize: 13, color: P.body, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });
  });
  s.addNotes("Katkilar (~45 sn): Dort katki. Bir: gercek RS-485 donanim duzenegi, simulasyon degil. Iki: veriyi kendim " +
    "urettim - 14 saldiri ailesi, otomatik etiketli. Uc: dort farkli kaniti birlestiren hafif bir model, 17 bin parametre. " +
    "Dort: model uc cihazda, Raspberry Pi 4'te gercek zamanli calisiyor ve tesis verisi disari cikmiyor. Bu dort madde ayni " +
    "zamanda juri geri bildirimlerinin de cerçevesi.");
})();

// ===================================================================
// S4 — SISTEM MIMARISI
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "SİSTEM MİMARİSİ", "Gerçek donanım — hatta yazmayan dinleyici");
  card(s, MX, 1.7, 7.75, 5.1, P.white, { line: { color: P.line, width: 1 }, radius: 0.06 });
  s.addImage({ path: IMG.mimari, x: MX + 0.15, y: 1.85, w: 7.45, h: 4.8, sizing: { type: "contain", w: 7.45, h: 4.8 } });
  // sag spesifikasyon karti
  const bx = 8.5, bw = 4.28;
  card(s, bx, 1.7, bw, 5.1, P.card, { radius: 0.09 });
  const rows = [
    ["Veri yolu", "RS-485 · Modbus RTU · 19200 8E1"],
    ["Bekçi (IDS)", "Gönderme ucu donanımsal kapalı (DE=RE=GND) → hatta hiçbir zaman yazmaz"],
    ["Slave'ler", "S1 sıcaklık, S2 pompa (F401RE), S3 tank (L152RE)"],
    ["Kablosuz yol", "ESP32 · MQTT: 2. ölçüm kanalı (K3 çapraz-kontrol)"],
    ["Saldırgan", "Raspberry Pi 4: 14 saldırı ailesini hatta üretir"],
    ["Alarm", "Fiziksel trafik ışığı + canlı izleme paneli"],
  ];
  let ry = 1.95;
  rows.forEach((r) => {
    s.addText(r[0].toUpperCase(), { x: bx + 0.3, y: ry, w: bw - 0.6, h: 0.26, fontFace: BODY, fontSize: 10.5, bold: true, color: P.teal, charSpacing: 1, isTextBox: true, margin: 0 });
    s.addText(r[1], { x: bx + 0.3, y: ry + 0.26, w: bw - 0.6, h: 0.5, fontFace: BODY, fontSize: 12.5, color: P.body, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    ry += 0.8;
  });
  s.addNotes("Mimari (~1 dk): Soldaki diyagram kurulan gercek duzenek. Tek bir RS-485 hatti; uzerinde SCADA master, uc " +
    "STM32 slave, saldirgan Pi ve bekci Pi var. Kritik nokta: bekcinin gonderme ucu DONANIMSAL olarak kapali (DE=RE=GND), " +
    "yani hatta fiziksel olarak hic yazamaz - guvenli bir dinleyici. ESP32'ler pompa ve tank sinyalini MQTT ile ikinci bir " +
    "kanaldan okur. Saldirgan Pi 14 saldiri ailesini gercek hatta enjekte eder. " +
    "Olasi soru: 'G071 ve Pi 5 nerede?' - G071'in USB'si arizalandi, yerine ikinci F401RE kondu; bu sayede elektriksel-iz " +
    "karsilastirmasi iki islemci ailesi (F4, L1) uzerinden yapilabiliyor.");
})();

// ===================================================================
// S5 — GERCEK DONANIM (foto galeri)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "GERÇEK DONANIM", "Laboratuvar değil — çalışan bileşenler");
  const tiles = [
    [IMG.pi4, "Raspberry Pi 4", "Bekçi (IDS) & Saldırgan"],
    [IMG.f401, "NUCLEO-F401RE", "Slave S1 · S2"],
    [IMG.l152, "NUCLEO-L152RE", "Slave S3 (farklı işlemci ailesi)"],
    [IMG.esp32, "ESP32", "Kablosuz 2. ölçüm (MQTT)"],
    [IMG.max485, "MAX485", "RS-485 hat sürücüsü"],
    [IMG.trafik, "Trafik ışığı", "Fiziksel alarm göstergesi"],
  ];
  const tw = 3.75, th = 1.95, gx = 0.29;
  const xs = [MX, MX + tw + gx, MX + 2 * (tw + gx)];
  const ys = [1.75, 4.25];
  tiles.forEach((t, i) => {
    const x = xs[i % 3], yy = ys[Math.floor(i / 3)];
    s.addShape(pres.ShapeType.roundRect, { x, y: yy, w: tw, h: th, rectRadius: 0.08, fill: { color: P.card2 }, line: { color: P.line, width: 1 } });
    s.addImage({ path: t[0], x: x + 0.12, y: yy + 0.12, w: tw - 0.24, h: th - 0.24, sizing: { type: "cover", w: tw - 0.24, h: th - 0.24 } });
    s.addText([
      { text: t[1] + "  ", options: { bold: true, color: P.navy, fontSize: 13 } },
      { text: t[2], options: { color: P.muted, fontSize: 11 } },
    ], { x, y: yy + th + 0.04, w: tw, h: 0.3, align: "center", valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
  });
  s.addNotes("Gercek donanim (~30 sn): Bunlar duzenekteki gercek bilesenlerin fotograflari. Pi 4 hem bekci hem saldirgan " +
    "rolunde; uc NUCLEO karti slave sureclerini kosuyor; ESP32 kablosuz ikinci olcum yolu; MAX485 hat surucusu; ve sagda " +
    "fiziksel trafik isigi - alarm aninda kirmizi yanar. Yani sonuclar simulasyondan degil, calisan donanimdan.");
})();

// ===================================================================
// S6 — VERI SETI (juri #2)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "VERİ SETİ", "Veriyi öğrenci nasıl üretti");
  // sol: nasil
  card(s, MX, 1.75, 6.6, 4.95, P.card, { radius: 0.09, shadow: true });
  s.addText("ÜRETİM VE ETİKETLEME", { x: MX + 0.3, y: 2.0, w: 6.0, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: P.teal, charSpacing: 1.5, isTextBox: true });
  const how = [
    "Saldırgan Pi, çalışan RS-485 hattına 14 saldırı ailesini gerçek zamanlı enjekte eder.",
    "Her çerçeve saldırganın kaydıyla eşleştirilip OTOMATİK etiketlenir (el ile değil).",
    "Saldırgan zararsız trafik de gönderir → model \"bu cihaz konuşuyorsa saldırıdır\" kestirmesini öğrenemez.",
    "Kalite denetimi: hatta eşleşme tam, bozuk çerçeve < %1, en uzun sessizlik < 1 sn.",
    "Sentetik sonuçlar gerçek sonuçlardan ayrı tutulur.",
  ];
  s.addText(how.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 10, color: P.body, fontSize: 13.5 } })),
    { x: MX + 0.3, y: 2.4, w: 6.0, h: 4.1, fontFace: BODY, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  // sag: oturumlar + sayilar
  const bx = 7.5, bw = 5.28;
  const sess = [["G1", "yoğun", "eğitim", P.navy], ["G2", "sakin", "eğitim", P.navy], ["G3", "müdahale", "TEST — hiç görülmedi", P.red]];
  let sy = 1.75;
  sess.forEach((o) => {
    card(s, bx, sy, bw, 0.92, P.white, { line: { color: o[3], width: 1.25 }, radius: 0.08 });
    s.addText(o[0], { x: bx + 0.25, y: sy + 0.12, w: 1.0, h: 0.68, align: "center", valign: "middle", fontFace: HEAD, fontSize: 26, bold: true, color: o[3], isTextBox: true, margin: 0 });
    s.addText([
      { text: o[1] + "\n", options: { fontSize: 14, bold: true, color: P.navy } },
      { text: o[2], options: { fontSize: 12, color: o[3] === P.red ? P.red : P.muted } },
    ], { x: bx + 1.4, y: sy + 0.1, w: bw - 1.6, h: 0.72, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
    sy += 1.02;
  });
  // pencere sayilari
  card(s, bx, 4.85, bw, 0.95, P.navy, { radius: 0.08 });
  const cnts = [["7.043", "eğitim"], ["1.761", "doğrulama"], ["1.438", "test"]];
  cnts.forEach((c, i) => {
    const cx = bx + 0.15 + i * (bw / 3);
    s.addText([{ text: c[0] + "\n", options: { fontSize: 20, bold: true, color: P.white } }, { text: c[1] + " penceresi", options: { fontSize: 10.5, color: P.tealLt } }],
      { x: cx, y: 4.95, w: bw / 3 - 0.1, h: 0.75, align: "center", valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
  });
  s.addText("14 saldırı ailesi · 3 katman: Ağ/protokol (7) · Fiziksel/sensör (5) · Gizli/birleşik (2)",
    { x: bx, y: 5.95, w: bw, h: 0.7, fontFace: BODY, fontSize: 12.5, bold: true, color: P.body, valign: "top", align: "center", isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });
  s.addNotes("Veri seti (~1 dk) - JURI ICIN KRITIK: Veriyi ben urettim. Saldirgan Pi, 14 saldiri ailesini calisan hatta " +
    "gercek zamanli gonderiyor; her cerceve saldirganin kendi kaydiyla eslesip OTOMATIK etiketleniyor, el ile degil. " +
    "Onemli tasarim: saldirgan zararsiz trafik de gonderiyor ki model 'bu cihaz konusuyorsa saldiridir' kestirmesini " +
    "ogrenemesin. Uc oturum var: G1 ve G2 egitim, G3 ise bir test gecesi ve modele hic gosterilmedi. Kalite denetimi " +
    "yaptim: bozuk cerceve %1'in altinda. Toplam ~10 bin pencere. " +
    "Olasi soru 'nasil dogruladin etiketleri?' - saldirgan log'u yer gercegidir; ayrica hat eslesmesini denetledim.");
})();

// ===================================================================
// S7 — MODEL
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Yöntem" });
  header(s, "MODEL", "CNN–BiGRU–dikkat ve dört kanıt");
  // boru hatti 1..5
  const steps = ["Dinle", "Çöz", "Öznitelik", "Model", "Karar"];
  const sub = ["pasif MAX485", "çerçeve + CRC", "12 × 64 pencere", "CNN–BiGRU–dikkat", "ışık + panel"];
  const pw = 2.36, pgap = 0.12;
  steps.forEach((t, i) => {
    const x = MX + i * (pw + pgap);
    const on = i === 3;
    card(s, x, 1.75, pw, 1.05, on ? P.navy : P.card, { radius: 0.08, line: on ? { type: "none" } : { color: P.line, width: 1 } });
    s.addText([{ text: (i + 1) + "  " + t + "\n", options: { fontSize: 14.5, bold: true, color: on ? P.white : P.navy } },
      { text: sub[i], options: { fontSize: 10.5, color: on ? P.tealLt : P.muted } }],
      { x: x + 0.1, y: 1.82, w: pw - 0.2, h: 0.9, align: "center", valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  // sol: model olcekleri
  card(s, MX, 3.15, 5.0, 3.55, P.card, { radius: 0.09 });
  s.addText("MODEL", { x: MX + 0.3, y: 3.4, w: 4.4, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: P.teal, charSpacing: 2, isTextBox: true });
  const facts = [
    ["~17 bin parametre", "17.212 — hedef < 100 bin (hafif, uçta çalışır)"],
    ["15 sınıf", "14 saldırı + normal"],
    ["64 çerçevelik pencere", "çerçeve başına 12 öznitelik"],
    ["ONNX", "Raspberry Pi 4'te internetsiz çalışır"],
  ];
  let fy = 3.78;
  facts.forEach((f) => {
    s.addText([{ text: f[0] + "  —  ", options: { bold: true, color: P.navy, fontSize: 13.5 } }, { text: f[1], options: { color: P.body, fontSize: 12.5 } }],
      { x: MX + 0.3, y: fy, w: 4.4, h: 0.65, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
    fy += 0.69;
  });
  // sag: dort kanit
  const bx = 5.85, bw = 6.93;
  s.addText("DÖRT KANIT TÜRÜ", { x: bx, y: 3.15, w: bw, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: P.teal, charSpacing: 2, isTextBox: true });
  const ev = [
    ["K1", "İçerik", "adres, fonksiyon kodu, CRC", P.navy],
    ["K2", "Zamanlama", "hat sessizliği, ritim", P.teal],
    ["K3", "Süreç fiziği", "register değer/değişim · ESP32 çapraz-kontrol", P.amberFill],
    ["K4", "Elektriksel iz", "vericinin sinyal biçimi (F407 · gelecek)", P.red],
  ];
  let ey = 3.55;
  ev.forEach((e) => {
    card(s, bx, ey, bw, 0.72, P.white, { line: { color: P.line, width: 1 }, radius: 0.07 });
    s.addShape(pres.ShapeType.roundRect, { x: bx, y: ey, w: 0.9, h: 0.72, rectRadius: 0.07, fill: { color: e[3] }, line: { type: "none" } });
    s.addText(e[0], { x: bx, y: ey, w: 0.9, h: 0.72, align: "center", valign: "middle", fontFace: HEAD, fontSize: 19, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText([{ text: e[1] + "  ", options: { bold: true, color: P.navy, fontSize: 14 } }, { text: "— " + e[2], options: { color: P.body, fontSize: 12 } }],
      { x: bx + 1.1, y: ey, w: bw - 1.3, h: 0.72, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0 });
    ey += 0.78;
  });
  s.addNotes("Model (~1 dk): Boru hatti besli: dinle, coz, oznitelik cikar, model, karar. Model CNN-BiGRU-dikkat; sadece " +
    "17 bin parametre, cok hafif, bu yuzden Pi'de calisabiliyor. 15 sinif, 14 saldiri + normal. En onemlisi sagdaki dort " +
    "kanit turu: K1 icerik (adres, fonksiyon kodu, CRC), K2 zamanlama, K3 surec fizigi (register degerleri ve ESP32 capraz " +
    "kontrolu), K4 elektriksel iz. Model bu dort kaniti birlikte degerlendiriyor - katkinin asil yeni yani bu birlesim.");
})();

// ===================================================================
// S8 — SONUCLAR
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "SONUÇLAR", "G3 — görülmemiş gece (test)");
  const stats = [
    ["0.952", "İkili tespit F1", "asıl IDS ölçütü", P.teal],
    ["0.761", "Makro-F1", "15 sınıf · en katı", P.navy],
    ["0.156", "Yanlış alarm", "normal → saldırı", P.amber],
    ["%95", "alarm < 1 sn", "uçta, Pi 4 ölçümü", P.teal],
  ];
  const tw = 2.95, tg = 0.12;
  stats.forEach((st, i) => {
    const x = MX + i * (tw + tg);
    card(s, x, 1.7, tw, 1.5, P.card, { shadow: true, radius: 0.09 });
    s.addText(st[0], { x: x + 0.1, y: 1.78, w: tw - 0.2, h: 0.7, align: "center", valign: "middle", fontFace: HEAD, fontSize: 36, bold: true, color: st[3], isTextBox: true, margin: 0 });
    s.addText([{ text: st[1] + "\n", options: { bold: true, fontSize: 12.5, color: P.navy } }, { text: st[2], options: { fontSize: 10.5, color: P.muted } }],
      { x: x + 0.1, y: 2.5, w: tw - 0.2, h: 0.6, align: "center", valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.0 });
  });
  // sol alt: karsilastirma cubuklari
  s.addText("Makro-F1 — model karşılaştırması (G3)", { x: MX, y: 3.6, w: 7.2, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true, color: P.navy, isTextBox: true, margin: 0 });
  hbars(s, {
    x: MX, y: 4.15, w: 7.3, labelW: 2.55, rowH: 0.52, gap: 0.17, maxVal: 0.8,
    items: [
      { label: "CNN–BiGRU–dikkat", value: 0.761, color: P.teal, strong: true },
      { label: "RandomForest", value: 0.667, color: P.slate },
      { label: "XGBoost", value: 0.612, color: P.slate },
      { label: "Kural tabanı", value: 0.592, color: P.slate },
    ],
  });
  // sag: durust not
  card(s, 8.1, 3.6, 4.68, 3.1, P.navy, { radius: 0.1 });
  s.addText("DÜRÜST OKUMA", { x: 8.4, y: 3.85, w: 4.1, h: 0.3, fontFace: BODY, fontSize: 11.5, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  s.addText([
    { text: "Derin model, görülmemiş gecede tüm klasik yöntemleri geçer.\n\n", options: { fontSize: 13.5, color: P.white } },
    { text: "İkili tespitte RandomForest ile başa baş (0.944 ≈ 0.944); ", options: { fontSize: 13, color: P.white } },
    { text: "çok-sınıflı alt-tür ayrımında ise açık önde ", options: { fontSize: 13, color: P.white } },
    { text: "(0.761 vs 0.667).", options: { fontSize: 13, bold: true, color: P.amberFill } },
  ], { x: 8.4, y: 4.2, w: 4.08, h: 2.3, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Sonuclar (~1 dk): Buradaki tum sayilar G3'ten, yani modelin hic gormedigi test gecesinden. Dort anahtar sayi: " +
    "ikili tespit F1 0.952 - bir IDS'in asil olcutu budur. Makro-F1 0.761 - en kati olcut, 15 sinifi birbirinden ayirma. " +
    "Yanlis alarm 0.156. Ve alarmlarin %95'i 1 saniyenin altinda, uc cihazda olculdu. Alttaki grafik klasik yontemlerle " +
    "karsilastirma: derin model Makro-F1'de hepsini geciyor. Durust olmak gerekirse ikili tespitte RandomForest ile basa " +
    "basiz; ama cok-sinifli ayrimda acik ondeyiz - bir sonraki slaytta bunu aciklayacagim.");
})();

// ===================================================================
// S9 — CANLI TESPIT / MODERN PANEL (juri #6)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Sonuçlar" });
  header(s, "CANLI TESPİT", "Modern izleme paneli");
  card(s, MX, 1.7, 8.55, 5.4, P.navyDeep, { radius: 0.06 });
  // panel 1200x750 => oran 1.6
  s.addImage({ path: IMG.panelSald, x: MX + 0.12, y: 1.82, w: 8.31, h: 5.16, sizing: { type: "contain", w: 8.31, h: 5.16 } });
  const bx = 9.35, bw = 3.43;
  const pts = [
    ["Trafik ışığı", "Kırmızı = saldırı, yeşil = normal — operatör anında görür.", P.red],
    ["Canlı tesis durumu", "Sıcaklık, pompa akımı, tank seviyesi + model olasılıkları.", P.teal],
    ["Son kararlar", "Her çerçeve için sınıf ve güven; kayıtlı trafikle oynatma.", P.navy],
    ["Jüri geri bildirimi", "Panel sadeleştirilip modernleştirildi (koyu tema, kart düzeni).", P.amber],
  ];
  let py = 1.72;
  pts.forEach((p) => {
    s.addShape(pres.ShapeType.ellipse, { x: bx, y: py + 0.06, w: 0.18, h: 0.18, fill: { color: p[2] }, line: { type: "none" } });
    s.addText([{ text: p[0] + "\n", options: { bold: true, fontSize: 13.5, color: P.navy } }, { text: p[1], options: { fontSize: 12, color: P.body } }],
      { x: bx + 0.32, y: py - 0.04, w: bw - 0.32, h: 1.15, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });
    py += 1.33;
  });
  s.addNotes("Canli panel (~40 sn) - JURI #6 YANITI: Juri panelin fazla 'yapay zeka urunu' gorundugunu soylemisti. Paneli " +
    "sadelestirip modernlestirdim: koyu tema, kart duzeni, net tipografi. Solda gercek gorunum - saldiri aninda kirmizi " +
    "isik yanar, tesis durumu, model olasiliklari ve son kararlar canli listelenir. Fiziksel trafik isigi da ayni anda " +
    "kirmizi yanar, yani operator ekrana bakmasa bile gorur.");
})();

// ===================================================================
// S10 — DOGRULUGUN SAVUNMASI (juri #1)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Jüri Yanıtları" });
  header(s, "DOĞRULUĞUN SAVUNMASI", "\"Doğruluk düşük\" geri bildirimine yanıt");
  card(s, MX, 1.7, CW, 1.25, P.navy, { radius: 0.09 });
  s.addText([
    { text: "Bir IDS'in asıl ölçütü ikili tespittir (saldırı var/yok): F1 = 0.952. ", options: { fontSize: 15, bold: true, color: P.white } },
    { text: "Makro-F1 (0.761) 14 alt-türü birbirinden ayırmanın güçlüğünü yansıtır ve tespit başarısını olduğundan düşük gösterir.", options: { fontSize: 14, color: P.tealLt } },
  ], { x: MX + 0.35, y: 1.82, w: CW - 0.7, h: 1.0, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.04 });

  // tablo: esik oncesi/sonrasi
  const head = ["G3 testi", "İkili F1", "Doğruluk", "Makro-F1", "Yanlış alarm", "Normal duyarlılık"];
  const colW = [2.6, 1.75, 1.7, 1.75, 1.95, 2.48];
  const mk = (t, o) => ({ text: t, options: Object.assign({ fontFace: BODY, fontSize: 13, align: "center", valign: "middle", margin: 3 }, o || {}) });
  const rows = [
    head.map((t, i) => mk(t, { fill: { color: P.navy }, color: P.white, bold: true, align: i === 0 ? "left" : "center" })),
    [mk("Eşiksiz", { align: "left", color: P.body }), mk("0.938"), mk("0.768"), mk("0.756"), mk("0.365", { color: P.red, bold: true }), mk("0.635")],
    [mk("Eşik (b=0.75)", { align: "left", bold: true, color: P.navy }), mk("0.952", { bold: true }), mk("0.796", { bold: true }), mk("0.761", { bold: true }), mk("0.156", { color: P.teal, bold: true }), mk("0.844", { bold: true })],
  ];
  // satir zemini
  rows[1].forEach((c) => (c.options.fill = { color: P.white }));
  rows[2].forEach((c) => (c.options.fill = { color: P.card2 }));
  s.addTable(rows, { x: MX + 0.25, y: 3.35, w: colW.reduce((a, b) => a + b, 0), colW, rowH: 0.52, border: { type: "solid", color: P.line, pt: 1 }, align: "center", valign: "middle" });

  s.addText([
    { text: "Yanlış alarm yarıdan fazla düştü (0.365 → 0.156). ", options: { bold: true, color: P.teal, fontSize: 13.5 } },
    { text: "Karar eşiği YALNIZ G1+G2 doğrulamasında seçildi; G3 testi bu eşikle yalnızca bir kez ölçüldü (eşik seçiminde G3 kullanılmadı).", options: { color: P.body, fontSize: 13 } },
  ], { x: MX + 0.25, y: 5.5, w: CW - 0.5, h: 1.0, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Dogruluk savunmasi (~1 dk) - JURI #1 YANITI: Juri 'dogruluk dusuk' demisti. Yanitim: bir saldiri tespit " +
    "sisteminin asil olcutu ikili tespittir - saldiri var mi yok mu - ve orada F1 0.952. Makro-F1'in 0.761 olmasi 14 alt " +
    "turu BIRBIRINDEN ayirmanin zorlugundandir; tespit basarisini olumsuz gosterir. Ayrica yanlis alarmi dusurdum: tablodaki " +
    "gibi esiksizde %36,5 iken, yalnizca dogrulama verisiyle sectigim bir karar esigiyle %15,6'ya indi, yakalamadan cok az " +
    "odun vererek. Kritik: esigi G3 ile secmedim, G3'u sadece bir kez olctum. " +
    "Olasi soru 'neden makro dusuk kaliyor?' - bazi nadir alt turlerde (S6 gibi) ornek az; ekte sinif bazli tablo var.");
})();

// ===================================================================
// S11 — ABLASYON (durust/kesin cerceve)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Jüri Yanıtları" });
  header(s, "KANIT ABLASYONU", "Hangi kanıt ne kadar önemli? (gerçek veri, 3 tohum)");
  s.addText("Makro-F1 (G3) — kanıt çıkarıldığında", { x: MX, y: 1.75, w: 6.6, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true, color: P.navy, isTextBox: true, margin: 0 });
  hbars(s, {
    x: MX, y: 2.3, w: 6.7, labelW: 2.1, rowH: 0.58, gap: 0.2, maxVal: 0.78,
    items: [
      { label: "Tam model", value: 0.746, color: P.teal, strong: true },
      { label: "− K1 içerik", value: 0.730, color: P.slate },
      { label: "− K2 zamanlama", value: 0.718, color: P.amberFill },
      { label: "− K3 süreç fiziği", value: 0.734, color: P.slate },
    ],
  });
  s.addText("Makro-F1'de en belirgin düşüş K2 (zamanlama)", { x: MX, y: 5.5, w: 6.7, h: 0.3, fontFace: BODY, fontSize: 11.5, italic: true, color: P.amber, isTextBox: true, margin: 0 });

  // sag: yanlis alarm karti
  const bx = 7.6, bw = 5.18;
  card(s, bx, 1.75, bw, 3.75, P.card, { radius: 0.09, shadow: true });
  s.addText("YANLIŞ ALARM (tam → kanıt yok)", { x: bx + 0.3, y: 2.0, w: bw - 0.6, h: 0.3, fontFace: BODY, fontSize: 11.5, bold: true, color: P.teal, charSpacing: 1, isTextBox: true });
  const fa = [["Tam model", "0.217", P.teal], ["− K1 içerik", "0.331", P.red], ["− K2 zamanlama", "0.268", P.body], ["− K3 süreç fiziği", "0.348", P.red]];
  let fy = 2.45;
  fa.forEach((r) => {
    s.addText(r[0], { x: bx + 0.3, y: fy, w: 3.2, h: 0.42, fontFace: BODY, fontSize: 13.5, bold: r[0] === "Tam model", color: P.body, valign: "middle", isTextBox: true, margin: 0 });
    s.addText(r[1], { x: bx + bw - 1.5, y: fy, w: 1.2, h: 0.42, align: "right", fontFace: BODY, fontSize: 14, bold: true, color: r[2], valign: "middle", isTextBox: true, margin: 0 });
    fy += 0.5;
  });
  s.addText("K4 (elektriksel iz) bu gerçek kayıtlarda yok → ölçülemedi (sentetik veride ayrı incelendi).",
    { x: bx + 0.3, y: 4.5, w: bw - 0.6, h: 0.9, fontFace: BODY, fontSize: 12, italic: true, color: P.muted, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });

  // alt durust ozet
  card(s, MX, 5.95, CW, 0.82, P.navy, { radius: 0.08 });
  s.addText([
    { text: "Her kanıt katkı sağlar. ", options: { bold: true, color: P.amberFill, fontSize: 13.5 } },
    { text: "Makro-F1'de en belirgin düşüş K2'de; yanlış alarmı en çok bastıran kanıtlar K3 (register) ve K1 (içerik). Farklar küçük ve kısmen tohum gürültüsü içindedir.", options: { color: P.white, fontSize: 13 } },
  ], { x: MX + 0.35, y: 6.02, w: CW - 0.7, h: 0.68, valign: "middle", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  s.addNotes("Ablasyon (~1 dk): Her kaniti tek tek cikarip modeli yeniden egittim, uc tohumla. Durust tablo soyle: " +
    "Makro-F1'de en belirgin dusus zamanlama (K2) kanitinda. Yanlis alarmi ise en cok register degeri (K3) ve icerik (K1) " +
    "bastiriyor - cikarilinca yanlis alarm 0.217'den 0.35'e dogru yukseliyor. Yani her kanit ise yariyor; farklar kucuk ve " +
    "kismen tohumlar arasi degiskenlik icinde. K4 elektriksel iz bu gercek kayitlarda olmadigi icin olculemedi; onu sentetik " +
    "veride ayri inceledim. NOT: Raporda eski bir cumle 'K1 en belirleyici' diyordu; gercek veriyle bunu tabloyla tutarli " +
    "hale getirdim - bu da bilimsel durustluk acisindan onemliydi.");
})();

// ===================================================================
// S12 — JURI YANIT MATRISI (#7 + ozet)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Jüri Yanıtları" });
  header(s, "JÜRİ GERİ BİLDİRİMLERİ", "Her maddeye verilen yanıt");
  const data = [
    ["Doğruluk düşük", "İkili tespit F1 = 0.952; Makro-F1 alt-tür ayrımını yansıtır. Yanlış alarm 0.365 → 0.156."],
    ["Veriyi öğrenci mi üretti?", "Evet: 14 saldırı ailesi, saldırgan Pi ile üretilip otomatik etiketlendi, kalite denetimli."],
    ["Kablosuz IoT atağı", "ESP32 · MQTT kanalı; K3 çapraz-kontrol — bir sonraki slaytta."],
    ["6G nerede kullanıldı?", "Uçta yapay zekâ + federe öğrenme deneyleri; radyo/ağ dilimi kapsam dışı (dürüst)."],
    ["Elektriksel iz nerede?", "F407 ile tasarlandı; gerçek kayıtlarda yok, sentetikte ölçüldü (gelecek iş)."],
    ["Panel çok \"AI\" görünüyor", "Panel modernleştirildi: koyu tema, kart düzeni (önceki slayt)."],
    ["Rapor tutarlılığı", "Sunum = teslim edilen rapor; ablasyon ifadesi veriyle tutarlı hâle getirildi."],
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
  s.addNotes("Juri yanit matrisi (~1 dk): Jurinin yedi geri bildirimini tek tabloda topladim ve her birine ne yaptigimi " +
    "yazdim. Dogruluk, veri uretimi, kablosuz atak, 6G, elektriksel iz, panel ve rapor tutarliligi. Bircogunu ayri " +
    "slaytlarda gosterdim; teknik olan uc tanesini - kablosuz, elektriksel, 6G - siradaki slaytta biraz acacagim. " +
    "Onemli: sundugum her sey teslim ettigim raporla ayni; tutarsiz bir ifadeyi de veriyle uyumlu hale getirdim.");
})();

// ===================================================================
// S13 — TEKNIK DERINLIK (kablosuz / elektriksel / 6G)
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Jüri Yanıtları" });
  header(s, "TEKNİK DERİNLİK", "Kablosuz IoT · Elektriksel iz · 6G");
  const cols = [
    ["Kablosuz IoT atağı", P.teal, [
      "ESP32'ler pompa/tank sinyalini MQTT ile 2. kanaldan yayar.",
      "Bu kanal, hattaki register değerinin çapraz-kontrolüdür (K3).",
      "Kablosuz yol da tehdit yüzeyi: sahte/eksik yayın tespite dahil.",
    ]],
    ["Elektriksel iz", P.red, [
      "K4: vericinin sinyal biçimi (STM32F407 ile tasarlandı).",
      "Gerçek kayıtlarda ölçülemedi → dürüstçe gelecek iş.",
      "Sentetikte: ham iz verilince model saldırganın CİHAZINI ezberliyor → ayrı beyaz liste olarak önerildi.",
    ]],
    ["6G bağlamı", P.navy, [
      "6G'nin iki temel fikri: uçta yapay zekâ + ham veri paylaşmadan federe öğrenme.",
      "İkisi de çalışan deneylerle gösterildi (Pi'de çıkarım; federe ≈ merkezî).",
      "Radyo katmanı / ağ dilimi kapsam dışı (dürüst sınır).",
    ]],
  ];
  const cw = 3.95, gx = 0.24;
  cols.forEach((c, i) => {
    const x = MX + i * (cw + gx);
    card(s, x, 1.75, cw, 4.95, P.card, { radius: 0.09, shadow: true });
    s.addShape(pres.ShapeType.roundRect, { x, y: 1.75, w: cw, h: 0.62, rectRadius: 0.09, fill: { color: c[1] }, line: { type: "none" } });
    s.addText(c[0], { x: x + 0.1, y: 1.75, w: cw - 0.2, h: 0.62, align: "center", valign: "middle", fontFace: HEAD, fontSize: 16, bold: true, color: P.white, isTextBox: true, margin: 0 });
    s.addText(c[2].map((t) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: true, paraSpaceAfter: 12, color: P.body, fontSize: 13 } })),
      { x: x + 0.28, y: 2.6, w: cw - 0.5, h: 3.9, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });
  });
  s.addNotes("Teknik derinlik (~1 dk) - JURI #3,#4,#5: Uc teknik madde. Kablosuz: ESP32'ler pompa ve tank sinyalini MQTT " +
    "ile ikinci bir kanaldan yayar; bu hattaki register degerinin capraz kontroludur ve kablosuz yolun kendisi de bir tehdit " +
    "yuzeyidir. Elektriksel iz: K4 kaniti F407 ile tasarlandi ama gercek kayitlarda olculemedi, bunu durustce gelecek is " +
    "olarak birakiyorum; sentetikte gorduk ki ham iz verilince model saldirganin cihazini ezberliyor, bu yuzden ayri bir " +
    "beyaz liste olarak oneriyorum. 6G: 6G'nin iki temel fikrini - ucta yapay zeka ve federe ogrenme - calisan deneylerle " +
    "gosterdim; radyo katmani kapsam disi, bunu da acikca soyluyorum.");
})();

// ===================================================================
// S14 — SONUC VE GELECEK
// ===================================================================
(function () {
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Kapanış" });
  header(s, "SONUÇ VE GELECEK", "Ne başardık, sırada ne var");
  card(s, MX, 1.75, 6.15, 4.95, P.card, { radius: 0.09, shadow: true });
  s.addText("BAŞARILANLAR", { x: MX + 0.3, y: 2.0, w: 5.5, h: 0.3, fontFace: BODY, fontSize: 12.5, bold: true, color: P.teal, charSpacing: 2, isTextBox: true });
  const done = [
    "Hatta yazmayan, düşük maliyetli uç cihaz saldırıyı gerçek hatta yakalıyor.",
    "İkili tespit F1 0.952; Makro-F1 0.761 ile klasik yöntemleri geçiyor.",
    "Alarmların %95'i < 1 sn; tesis verisi tesis dışına çıkmıyor.",
    "En belirleyici kanıtlar içerik ve register değeri (yanlış alarmı bastırır).",
  ];
  s.addText(done.map((t) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: true, paraSpaceAfter: 13, color: P.body, fontSize: 13.5 } })),
    { x: MX + 0.3, y: 2.45, w: 5.5, h: 4.0, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });

  const bx = 7.0, bw = 5.78;
  card(s, bx, 1.75, bw, 4.95, P.navy, { radius: 0.09 });
  s.addText("GELECEK ÇALIŞMALAR", { x: bx + 0.35, y: 2.0, w: bw - 0.7, h: 0.3, fontFace: BODY, fontSize: 12.5, bold: true, color: P.tealLt, charSpacing: 2, isTextBox: true });
  const next = [
    "Gerçek elektriksel iz (K4) eşlenik donanımda ölçümü.",
    "Gerçek hatta yanlış alarmı daha da düşürmek.",
    "Kablosuz kanalı (ESP32) modele tam entegre etmek.",
    "6G URLLC gecikme bütçesiyle uçtan uca değerlendirme.",
    "Yerel bir dil modeliyle (ör. Ollama) operatör açıklamaları.",
  ];
  s.addText(next.map((t) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: true, paraSpaceAfter: 12, color: P.white, fontSize: 13.5 } })),
    { x: bx + 0.35, y: 2.45, w: bw - 0.7, h: 4.0, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.03 });
  s.addNotes("Sonuc (~45 sn): Ozetle, hatta yazmayan dusuk maliyetli bir uc cihaz, gercek hatta saldirilari yuksek ikili " +
    "basariyla ve dusuk gecikmeyle yakaliyor; en belirleyici kanitlar icerik ve register degeri. Gelecekte gercek " +
    "elektriksel izi eslenik donanimda olcmek, yanlis alarmi daha da dusurmek, kablosuz kanali tam entegre etmek ve 6G " +
    "gecikme butcesiyle degerlendirmek istiyorum.");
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
        mk(r[1].toFixed(3), { fill: { color: i % 2 ? P.card2 : P.white }, color: low ? P.red : P.body, bold: low })]);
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
    ["0.74 ms", "ONNX çıkarım", "pencere başına (p95 0.82)", P.teal],
    ["1.99 ms", "Canlı işlem", "öznitelik+ölçek+ONNX+karar (p95 4.25)", P.navy],
    ["242 ms", "Alarm gecikmesi", "atak → kırmızı (p95 882)", P.amber],
    ["42 / 0", "Atak / kaçırılan", "%95 < 1 sn, %93 < 0.5 sn", P.teal],
  ];
  const tw = 2.95, tg = 0.12;
  stats.forEach((st, i) => {
    const x = MX + i * (tw + tg);
    card(s, x, 1.9, tw, 1.85, P.card, { shadow: true, radius: 0.09 });
    s.addText(st[0], { x: x + 0.1, y: 2.0, w: tw - 0.2, h: 0.7, align: "center", valign: "middle", fontFace: HEAD, fontSize: 28, bold: true, color: st[3], isTextBox: true, margin: 0 });
    s.addText([{ text: st[1] + "\n", options: { bold: true, fontSize: 13, color: P.navy } }, { text: st[2], options: { fontSize: 11, color: P.muted } }],
      { x: x + 0.12, y: 2.72, w: tw - 0.24, h: 0.9, align: "center", valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.02 });
  });
  s.addText("Hat hızı ~39 çerçeve/sn; 64'lük pencere ~1.65 sn. Donanım: Raspberry Pi 4 Model B Rev 1.5, 4 çekirdek, CPUExecutionProvider. Ölçüm gerçek test gecesi (G3) gerçek ONNX modeliyle yapıldı.",
    { x: MX, y: 4.2, w: CW, h: 1.0, fontFace: BODY, fontSize: 13, color: P.body, valign: "top", isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Ek A2 (soru gelirse): Uc olcumleri. ONNX cikarim pencere basina 0.74 ms; tum canli yol 2 ms civari. Atak ilk " +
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
    ["CNN–BiGRU–dikkat", "0.944 ± 0.006", "0.217 ± 0.117", true],
    ["RandomForest", "0.944 ± 0.002", "0.261 ± 0.003", false],
    ["XGBoost", "0.911 ± 0.004", "0.071 ± 0.015", false],
    ["Kural tabanı", "0.641", "0.039", false],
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
    { text: "XGBoost yanlış alarmı en düşük tutar ama ikili F1 daha düşüktür; kural tabanı güvenlidir ama çok kaçırır. Çok-sınıflı ayrımda derin model açık önde (Makro-F1 0.761 vs 0.667 vs 0.612).", options: { color: P.body, fontSize: 13 } },
  ], { x: MX + 1.0, y: 5.4, w: 10.3, h: 1.0, valign: "top", fontFace: BODY, isTextBox: true, margin: 0, lineSpacingMultiple: 1.05 });
  s.addNotes("Ek A3 (soru gelirse): Ikili tespitte derin model RandomForest ile basa bas, her ikisi 0.944. XGBoost yanlis " +
    "alarmi en dusuk tutuyor ama ikili F1'i dusuk. Asil fark cok-sinifli ayrimda ortaya cikiyor - orada derin model acik " +
    "onde. Yani derin modeli secmemin gerekcesi alt-tur ayrimi ve kanit birlesimi.");
})();

// ---------- yaz ----------
pres.writeFile({ fileName: "C:/projeler/modbus-rtu-ids/docs/sunum/Bitirme_Sunum.pptx" })
  .then((f) => console.log("YAZILDI:", f))
  .catch((e) => { console.error("HATA:", e); process.exit(1); });
