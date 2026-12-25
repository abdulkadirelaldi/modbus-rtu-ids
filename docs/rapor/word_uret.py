# -*- coding: utf-8 -*-
"""Bitirme raporunu resmi Samsun Universitesi sablonuna gore Word (.docx) olarak uretir.

    python docs/rapor/word_uret.py

Icerik kaynagi docs/rapor/rapor.html (olustur.py ciktisi). Bu uretec yalniz BICIMI
(kilavuz kurallari) ve ON/SON SAYFALARI ekler; govde icerigini HTML'den ayristirir.

Kilavuz kurallari (Bitirme-Projesi-Yazim-Kilavuzu):
  - A4; kenar sol 3 cm, diger 2,5 cm (dis kapak haric)
  - Times New Roman 12 pt; tablo/sekil/alinti 10 pt; 1,5 satir; paragraf once/sonra 6 nk
  - Govde iki yana yasli, ilk satir 1 cm girinti; basliklar sola yasli, kalin
  - Sayfa no alt orta: Ic kapak/Onay/Bildirim gizli Romen; Onsoz (IV)'ten itibaren gorunur
    Romen; Giris'ten itibaren Arap (ilk sayfa gizli)
  - Ozet/Abstract/Icindekiler/listeler/Kaynakca/Ozgecmis tek satir araligi
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

KOK = Path(__file__).resolve().parents[2]
HTML = KOK / "docs/rapor/rapor.html"
CIKTI = KOK / "docs/rapor/Bitirme_Projesi_Raporu.docx"

# --- Proje kunyesi ---
OGRENCI = "Abdulkadir ELALDI"
DANISMAN = "Doç. Dr. Muammer TÜRKOĞLU"
UNIVERSITE = "SAMSUN ÜNİVERSİTESİ"
FAKULTE = "MÜHENDİSLİK VE DOĞA BİLİMLERİ FAKÜLTESİ"
BOLUM = "Yazılım Mühendisliği"
AY_YIL = "Aralık 2026"
AY_YIL_EN = "December 2026"
TARIH_UZUN = "Aralık 2026"
BASLIK_EN = ("A Deep-Learning-Based, Edge-Deployed Modbus RTU Intrusion Detection "
             "Gateway for Hybrid SCADA/IIoT Networks")
KEYW_EN = ("Modbus RTU, RS-485, SCADA security, intrusion detection system, deep learning, "
           "edge AI, ablation, federated learning")

PT12 = Pt(12)
PT10 = Pt(10)
FONT = "Times New Roman"


def tr_buyuk(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


# ============================ BICIM / STIL ============================

def stilleri_kur(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = PT12
    pf = normal.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    # Dogu Avrupa/latin fontu da ayarla
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(a), FONT)

    def baslik(ad, girinti_cm, boyut=12):
        st = doc.styles[ad]
        st.font.name = FONT
        st.font.size = Pt(boyut)
        st.font.bold = True
        st.font.color.rgb = None
        pf = st.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        pf.left_indent = Cm(girinti_cm)
        pf.first_line_indent = Cm(0)
        pf.keep_with_next = True
        rpr = st.element.get_or_add_rPr()
        rf = rpr.get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(a), FONT)
        # rengi siyaha sabitle (Heading mavi gelmesin)
        col = OxmlElement("w:color"); col.set(qn("w:val"), "000000")
        rpr.append(col)

    baslik("Heading 1", 0.0)
    baslik("Heading 2", 0.5)
    baslik("Heading 3", 1.0)

    # Govde stili (ilk satir 1 cm girinti, iki yana yasli)
    if "Govde" not in [s.name for s in doc.styles]:
        from docx.enum.style import WD_STYLE_TYPE
        gv = doc.styles.add_style("Govde", WD_STYLE_TYPE.PARAGRAPH)
        gv.base_style = doc.styles["Normal"]
        pf = gv.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Cm(1)
        pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)


def kenarlari_kur(section):
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)


# ============================ SAYFA NO / BOLUM ============================

def _sectPr(section):
    return section._sectPr


def sayfa_no_formati(section, fmt=None, start=None):
    """sectPr'a w:pgNumType ekler (fmt='upperRoman'|'decimal', start=int)."""
    sp = _sectPr(section)
    for el in sp.findall(qn("w:pgNumType")):
        sp.remove(el)
    pg = OxmlElement("w:pgNumType")
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    sp.append(pg)


def _page_field_paragrafi(footer):
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.font.name = FONT
    run.font.size = PT12
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = "PAGE"
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(i); run._r.append(e)
    return p


def footer_temizle(footer):
    footer.is_linked_to_previous = False
    for p in list(footer.paragraphs):
        p._element.getparent().remove(p._element)
    footer.add_paragraph()


def sayfa_no_goster(section, ilk_gizli=False):
    section.footer.is_linked_to_previous = False
    _page_field_paragrafi(section.footer)
    if ilk_gizli:
        section.different_first_page_header_footer = True
        footer_temizle(section.first_page_footer)


def sayfa_no_gizle(section):
    section.footer.is_linked_to_previous = False
    footer_temizle(section.footer)


# ============================ YARDIMCI PARAGRAF ============================

def orta(doc, metin, boyut=12, kalin=False, bosluk_once=0, bosluk_sonra=0, buyuk_harf=False,
         sayfa_basi=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(bosluk_once)
    p.paragraph_format.space_after = Pt(bosluk_sonra)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if sayfa_basi:
        p.paragraph_format.page_break_before = True
    r = p.add_run(tr_buyuk(metin) if buyuk_harf else metin)
    r.font.name = FONT
    r.font.size = Pt(boyut)
    r.font.bold = kalin
    return p


def bos(doc, n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.first_line_indent = Cm(0)


def govde(doc, metin, tek_satir=False, hizasiz=False):
    p = doc.add_paragraph(style="Govde")
    if tek_satir:
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if hizasiz:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(metin)
    r.font.name = FONT
    r.font.size = PT12
    return p


def sayfa_sonu(doc):
    doc.add_page_break()


# ============================ ON SAYFALAR ============================

def oku_html():
    s = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")
    baslik = s.find("h1").get_text(" ", strip=True)
    ozet_p = s.find_all("p", class_="ozet")
    # ozet: ilk p; anahtar: 2. p; abstract: 3. p; keywords: 4. p (varsa)
    ozet = ozet_p[0].get_text(" ", strip=True) if len(ozet_p) > 0 else ""
    anahtar = ozet_p[1].get_text(" ", strip=True) if len(ozet_p) > 1 else ""
    abs = ozet_p[2].get_text(" ", strip=True) if len(ozet_p) > 2 else ""
    keyw = ozet_p[3].get_text(" ", strip=True) if len(ozet_p) > 3 else ""
    return s, baslik, ozet, anahtar, abs, keyw


def dis_kapak(doc, baslik):
    bos(doc, 2)
    orta(doc, UNIVERSITE, 14, True)
    orta(doc, FAKULTE, 14, True)
    bos(doc, 4)
    orta(doc, tr_buyuk(baslik), 14, True, bosluk_sonra=6)
    bos(doc, 4)
    orta(doc, OGRENCI, 12, True)
    bos(doc, 1)
    orta(doc, "BİTİRME PROJESİ", 12, True)
    bos(doc, 2)
    orta(doc, f"{BOLUM} Bölümü", 12, True)
    bos(doc, 2)
    orta(doc, f"Danışman: {DANISMAN}", 12, True)
    bos(doc, 6)
    orta(doc, AY_YIL, 12, True)


def ic_kapak(doc, baslik):
    bos(doc, 2)
    orta(doc, UNIVERSITE, 14, True)
    orta(doc, FAKULTE, 14, True)
    bos(doc, 4)
    orta(doc, tr_buyuk(baslik), 14, True, bosluk_sonra=6)
    bos(doc, 4)
    orta(doc, OGRENCI, 12, True)
    bos(doc, 1)
    orta(doc, "BİTİRME PROJESİ", 12, True)
    bos(doc, 2)
    orta(doc, f"{BOLUM} Bölümü", 12, True)
    bos(doc, 2)
    orta(doc, f"Danışman: {DANISMAN}", 12, True)
    bos(doc, 6)
    orta(doc, AY_YIL, 12, True)


def onay_sayfasi(doc, baslik):
    bos(doc, 2)
    orta(doc, "BİTİRME PROJESİ ONAYI", 12, True, bosluk_sonra=12)
    govde(doc, f"{OGRENCI}’nın “{baslik}” başlıklı bitirme projesi 25/12/2026 tarihinde "
               "aşağıdaki jüri tarafından değerlendirilerek Samsun Üniversitesi Mühendislik ve Doğa Bilimleri Fakültesi "
               "Eğitim-Öğretim ve Sınav Yönetmeliği’nin ilgili maddeleri uyarınca, "
               f"{BOLUM} Bölümünde Bitirme Projesi olarak kabul edilmiştir.")
    bos(doc, 1)
    tab = doc.add_table(rows=1, cols=3)
    tab.style = "Table Grid"
    hdr = tab.rows[0].cells
    for c, t in zip(hdr, ["Jüri Üyeleri", "Unvanı Adı Soyadı", "İmza"]):
        c.paragraphs[0].add_run(t).bold = True
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    satirlar = [
        ("Üye (Danışman)", DANISMAN, ""),
        ("Üye", "", ""),
        ("Üye", "", ""),
    ]
    for rol, ad, imza in satirlar:
        row = tab.add_row().cells
        row[0].text = rol
        row[1].text = ad if ad else "……………………………………"
        row[2].text = "……………………"
    bos(doc, 3)
    orta(doc, "……………………………………", 12)
    orta(doc, "(Unvanı, Adı ve SOYADI)", 12)
    orta(doc, "Bölüm Başkanı", 12)


def bildirim_sayfasi(doc):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("25/12/2026"); r.font.name = FONT; r.font.size = PT12
    bos(doc, 1)
    orta(doc, "ETİK İLKE VE KURALLARA UYGUNLUK BEYANNAMESİ", 12, True, bosluk_sonra=12)
    govde(doc, "Bu bitirme projesinin bana ait, özgün bir çalışma olduğunu; çalışmamın hazırlık, "
               "veri toplama, analiz ve bilgilerin sunumu olmak üzere tüm aşamalarında bilimsel etik "
               "ilke ve kurallara uygun davrandığımı; bu çalışma kapsamında elde edilen tüm veri ve "
               "bilgiler için kaynak gösterdiğimi ve bu kaynaklara kaynakçada yer verdiğimi; bu "
               "çalışmanın Samsun Üniversitesi tarafından kullanılan “bilimsel intihal tespit "
               "programı”yla tarandığını ve hiçbir şekilde “intihal içermediğini” beyan ederim. "
               "Herhangi bir zamanda, çalışmamla ilgili yaptığım bu beyana aykırı bir durumun "
               "saptanması durumunda, ortaya çıkacak tüm ahlaki ve hukuki sonuçları kabul ettiğimi "
               "bildiririm.")
    bos(doc, 4)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    for t in ["……………………", "(İmza)", OGRENCI]:
        pp = doc.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        pp.paragraph_format.first_line_indent = Cm(0)
        pp.paragraph_format.space_after = Pt(0)
        rr = pp.add_run(t); rr.font.name = FONT; rr.font.size = PT12


def onsoz(doc):
    orta(doc, "ÖNSÖZ", 12, True, bosluk_sonra=12)
    govde(doc, "Bu bitirme projesinde, endüstriyel tesislerde yaygın kullanılan ancak güvenlik "
               "önlemi içermeyen Modbus RTU protokolü için, hattı yalnızca dinleyen ve çıkarımı tesis "
               "içinde yapan, derin öğrenme tabanlı bir saldırı tespit ağ geçidi gerçek donanım "
               "üzerinde tasarlanmış ve sınanmıştır. Çalışma boyunca gerçek bir test düzeneği kurulmuş, "
               "saldırılar üretilmiş ve sonuçlar bağımsız bir gece kaydı üzerinde değerlendirilmiştir.")
    govde(doc, "Projenin her aşamasındaki yönlendirmeleri, bilimsel bakış açısı ve değerli geri "
               "bildirimleri için danışmanım Doç. Dr. Muammer Türkoğlu’na içtenlikle teşekkür ederim. "
               "Ayrıca eğitimim boyunca desteklerini esirgemeyen aileme teşekkürü bir borç bilirim.")
    bos(doc, 2)
    # tarih (sol) ve ad (sag)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(TARIH_UZUN); r.font.name = FONT; r.font.size = PT12
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.first_line_indent = Cm(0)
    r2 = p2.add_run(OGRENCI); r2.font.name = FONT; r2.font.size = PT12


def icindekiler_toc(doc):
    orta(doc, "İÇİNDEKİLER", 12, True, bosluk_sonra=12, sayfa_basi=True)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "İçindekiler tablosu Word’de güncellenecektir (F9)."
    r2 = OxmlElement("w:r"); r2.append(t)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(instr); run._r.append(sep)
    p._p.append(r2);
    run2 = p.add_run(); run2._r.append(e)


def ozet_sayfasi(doc, baslik, ozet, anahtar):
    orta(doc, "ÖZET", 12, True, bosluk_sonra=6, sayfa_basi=True)
    orta(doc, tr_buyuk(baslik), 12, True, bosluk_sonra=6)
    orta(doc, OGRENCI, 12)
    orta(doc, f"{BOLUM} Bölümü", 12)
    orta(doc, f"Samsun Üniversitesi, Mühendislik ve Doğa Bilimleri Fakültesi, {AY_YIL}", 12)
    orta(doc, f"Danışman: {DANISMAN}", 12, bosluk_sonra=12)
    govde(doc, ozet, tek_satir=True)
    bos(doc, 1)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    anah = anahtar.split(":", 1)[-1].strip() if ":" in anahtar else anahtar
    r = p.add_run("Anahtar Kelimeler: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(anah); r2.font.name = FONT; r2.font.size = PT12


def abstract_sayfasi(doc, baslik, abs_metin, keyw):
    orta(doc, "ABSTRACT", 12, True, bosluk_sonra=6, sayfa_basi=True)
    orta(doc, BASLIK_EN, 12, True, bosluk_sonra=6)
    orta(doc, OGRENCI, 12)
    orta(doc, "Department of Software Engineering", 12)
    orta(doc, f"Samsun University, Faculty of Engineering, {AY_YIL_EN}", 12)
    orta(doc, f"Supervisor: {DANISMAN}", 12, bosluk_sonra=12)
    govde(doc, abs_metin, tek_satir=True)
    bos(doc, 1)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    kw = keyw.split(":", 1)[-1].strip() if (keyw and ":" in keyw) else (keyw or KEYW_EN)
    if not kw.strip():
        kw = KEYW_EN
    r = p.add_run("Keywords: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(kw); r2.font.name = FONT; r2.font.size = PT12


def liste_toc(doc, baslik, etiket):
    """Tablolar/Sekiller listesi: resim yazisi TOC alani."""
    orta(doc, baslik, 12, True, bosluk_sonra=12, sayfa_basi=True)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = f'TOC \\h \\z \\c "{etiket}"'
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "(Word’de güncellenecek)"
    r2 = OxmlElement("w:r"); r2.append(t)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(instr); run._r.append(sep)
    p._p.append(r2)
    run2 = p.add_run(); run2._r.append(e)


# ============================ GOVDE AYRISTIRMA ============================

ICERIK_CM = 15.5  # 21 - 3 - 2.5

# Metin ici [n] -> APA (yazar, yil) donusumu
KAYNAK_APA = {
    1: "Modbus Organization, 2012", 2: "Modbus Organization, 2006",
    3: "TIA/EIA-485-A", 4: "ICS Test Düzenekleri Araştırması, 2021",
    5: "Morris vd., t.y.", 6: "ONNX Runtime, t.y.", 7: "pymodbus, t.y.",
    8: "Ochiai vd., 2023", 9: "Polat vd., 2022",
    10: "Fernández Belenguer vd., 2022", 11: "Oyucu vd., 2024",
}


def apa_degistir(metin: str) -> str:
    def rep(m):
        nums = [int(x) for x in re.findall(r"\d+", m.group(1))]
        parts = [KAYNAK_APA.get(n, f"[{n}]") for n in nums]
        return "(" + "; ".join(parts) + ")"
    return re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", rep, metin)


def _run(p, metin, boyut=12, kalin=False, italik=False, mono=False, ust=False):
    if not metin:
        return
    r = p.add_run(metin)
    r.font.name = "Consolas" if mono else FONT
    r.font.size = Pt(boyut - 1 if mono else boyut)
    r.bold = kalin
    r.italic = italik
    if ust:
        r.font.superscript = True


def inline_ekle(p, el, boyut=12):
    for ch in el.children:
        if isinstance(ch, NavigableString):
            _run(p, apa_degistir(str(ch)), boyut)
        elif ch.name in ("b", "strong"):
            _run(p, apa_degistir(ch.get_text()), boyut, kalin=True)
        elif ch.name in ("i", "em"):
            _run(p, apa_degistir(ch.get_text()), boyut, italik=True)
        elif ch.name == "code":
            _run(p, ch.get_text(), boyut, mono=True)
        elif ch.name == "sup":
            _run(p, ch.get_text(), boyut, ust=True)
        elif ch.name == "br":
            p.add_run().add_break()
        else:
            _run(p, apa_degistir(ch.get_text(" ", strip=False)), boyut)


def emit_paragraf(doc, el):
    p = doc.add_paragraph(style="Govde")
    inline_ekle(p, el, 12)
    if not p.runs:
        p._p.getparent().remove(p._p)


def emit_not(doc, el):
    p = doc.add_paragraph(style="Govde")
    inline_ekle(p, el, 12)
    if not p.runs:
        p._p.getparent().remove(p._p)


def emit_liste(doc, el, numarali):
    stil = "List Number" if numarali else "List Bullet"
    for li in el.find_all("li", recursive=False):
        p = doc.add_paragraph(style=stil)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        inline_ekle(p, li, 12)


def _seq_field(p, ad):
    run = p.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve")
    i.text = f" SEQ {ad} \\* ARABIC "
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "1"
    tr = OxmlElement("w:r"); tr.append(t)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(i); run._r.append(sep)
    p._p.append(tr)
    run2 = p.add_run(); run2._r.append(e)


def seq_caption(doc, etiket, aciklama):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(6); pf.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{etiket} "); r.bold = True; r.font.name = FONT; r.font.size = PT10
    _seq_field(p, etiket)
    r2 = p.add_run(". "); r2.bold = True; r2.font.name = FONT; r2.font.size = PT10
    if aciklama:
        r3 = p.add_run(aciklama); r3.font.name = FONT; r3.font.size = PT10


def _hucre_yaz(cell, el):
    cell.text = ""
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    kalin = (el.name == "th") or (el.find("b") is not None and len(el.find_all(True)) == 1)
    r = p.add_run(el.get_text(" ", strip=True))
    r.font.name = FONT; r.font.size = PT10; r.bold = kalin


def _tablo_onbaslik(el):
    """Tablonun hemen oncesindeki paragrafin BASINDAKI kalin ara-basligi dondurur.
    Sadece paragraf basindaki (lead-in) kalini kabul eder; cumle ici vurguyu dislar."""
    prev = el.find_previous_sibling()
    if prev is None or getattr(prev, "name", None) != "p":
        return None
    b = prev.find(["b", "strong"])
    if b is None:
        return None
    kalin = b.get_text(" ", strip=True).strip()
    tam = prev.get_text(" ", strip=True).strip()
    # kalin, paragrafin basinda mi? (lead-in etiketi) yoksa cumle ici vurgu mu?
    if not tam.startswith(kalin):
        return None
    t = kalin.strip().rstrip(".:—– ").strip()
    if 3 <= len(t) <= 95:
        return t
    return None


def emit_tablo(doc, el, ctx):
    trs = el.find_all("tr")
    if not trs:
        return
    def huc(tr):
        return tr.find_all(["th", "td"], recursive=False)
    ncols = max(sum(int(c.get("colspan", 1)) for c in huc(tr)) for tr in trs)
    if ncols == 0:
        return
    baslik = ctx
    if baslik and "gerçek donanım" in baslik:  # sec 12: cok tablo ayni basligi tasiyor
        onek = _tablo_onbaslik(el)
        if onek:
            baslik = onek
    seq_caption(doc, "Tablo", baslik)
    satir_sayisi = len(trs)
    tbl = doc.add_table(rows=satir_sayisi, cols=ncols)
    tbl.style = "Table Grid"
    tbl.alignment = 1  # center
    tbl.autofit = False
    # Grid tabanli yerlesim: rowspan + colspan dogru hizalanir
    dolu = [[False] * ncols for _ in range(satir_sayisi)]
    birlesmeler = []  # (r1, c1, r2, c2)
    for r, tr in enumerate(trs):
        ccur = 0
        for c in huc(tr):
            while ccur < ncols and dolu[r][ccur]:
                ccur += 1
            if ccur >= ncols:
                break
            cspan = min(int(c.get("colspan", 1)), ncols - ccur)
            rspan = min(int(c.get("rowspan", 1)), satir_sayisi - r)
            _hucre_yaz(tbl.cell(r, ccur), c)
            for rr in range(r, r + rspan):
                for cc in range(ccur, ccur + cspan):
                    dolu[rr][cc] = True
            if rspan > 1 or cspan > 1:
                birlesmeler.append((r, ccur, r + rspan - 1, ccur + cspan - 1))
            ccur += cspan
    for (r1, c1, r2, c2) in birlesmeler:
        try:
            ana = tbl.cell(r1, c1)
            ana.merge(tbl.cell(r2, c2))
            for p in ana.paragraphs[1:]:  # dikey birlesmeden kalan bos paragraflar
                if not p.text.strip():
                    p._element.getparent().remove(p._element)
        except Exception:
            pass
    # ilk satir tamamen basliksa sayfalar arasinda tekrarlat
    ilk = huc(trs[0])
    if ilk and all(c.name == "th" for c in ilk):
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true")
        trPr.append(th)
    w = Cm(ICERIK_CM / ncols)
    for row in tbl.rows:
        for cell in row.cells:
            cell.width = w
    # tablodan sonra kucuk bosluk
    bp = doc.add_paragraph(); bp.paragraph_format.space_after = Pt(0)
    bp.paragraph_format.space_before = Pt(0); bp.paragraph_format.first_line_indent = Cm(0)


def _svg_png(svg_markup) -> Path | None:
    """SVG'yi Chrome/Edge ile PNG'ye cevirir; docs/rapor/mimari.png dondurur."""
    hedef = KOK / "docs/rapor/mimari.png"
    if hedef.exists():
        return hedef
    sp = BeautifulSoup(svg_markup, "html.parser").find("svg")
    w = sp.get("width"); h = sp.get("height")
    vb = sp.get("viewBox")
    if (not w or not h) and vb:
        parcalar = vb.replace(",", " ").split()
        if len(parcalar) == 4:
            w, h = parcalar[2], parcalar[3]
    try:
        gw = int(float(re.sub(r"[^0-9.]", "", str(w or 900))))
        gh = int(float(re.sub(r"[^0-9.]", "", str(h or 600))))
    except ValueError:
        gw, gh = 900, 600
    html = (f'<!doctype html><html><head><meta charset="utf-8">'
            f'<style>html,body{{margin:0;padding:0;background:#fff}}</style></head>'
            f'<body>{svg_markup}</body></html>')
    tmp = Path(tempfile.gettempdir()) / "mimari_svg.html"
    tmp.write_text(html, encoding="utf-8")
    tarayicilar = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for tr in tarayicilar:
        if not Path(tr).exists():
            continue
        try:
            subprocess.run([tr, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--screenshot={hedef}", f"--window-size={gw+20},{gh+20}",
                            "--default-background-color=FFFFFFFF", tmp.as_uri()],
                           timeout=60, capture_output=True)
            if hedef.exists():
                return hedef
        except Exception:
            continue
    return None


def emit_sekil(doc, fig):
    img = fig.find("img")
    svg = fig.find("svg")
    cap = fig.find("figcaption")
    png = None
    if img and img.get("src"):
        png = (KOK / "docs/rapor" / img["src"]).resolve()
        if not png.exists():
            png = None
    elif svg:
        png = _svg_png(str(svg))
    if png and png.exists():
        from docx.shared import Emu
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(0)
        run = p.add_run()
        try:
            run.add_picture(str(png), width=Cm(min(14, ICERIK_CM)))
        except Exception:
            _run(p, "[Görsel eklenemedi]", 10)
    else:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _run(p, "[Şekil görseli raporun HTML/PDF sürümündedir]", 10, italik=True)
    aciklama = cap.get_text(" ", strip=True) if cap else ""
    aciklama = re.sub(r"^Şekil\s*\d+\s*[—–-]\s*", "", aciklama)
    seq_caption(doc, "Şekil", aciklama)


def oge_isle(doc, e, ctx):
    n = e.name
    cls = e.get("class") or []
    if n == "h2":
        tam = e.get_text(" ", strip=True)
        ctx["baslik"] = re.sub(r"^\d+(\.\d+)*\.?\s*", "", tam)
        doc.add_heading(tam, level=1)
    elif n == "h3":
        tam = e.get_text(" ", strip=True)
        ctx["baslik"] = re.sub(r"^\d+(\.\d+)*\.?\s*", "", tam)
        doc.add_heading(tam, level=2)
    elif n == "p":
        if "ozet" in cls:
            return
        emit_paragraf(doc, e)
    elif n in ("ul", "ol"):
        emit_liste(doc, e, numarali=(n == "ol"))
    elif n == "table":
        if "icindekiler" in cls:
            return
        emit_tablo(doc, e, ctx.get("baslik", ""))
    elif n == "figure":
        emit_sekil(doc, e)
    elif n == "div":
        if "not" in cls:
            emit_not(doc, e)
        elif "uyari" in cls or "kapak" in cls:
            return
        else:
            for ch in e.children:
                if getattr(ch, "name", None):
                    oge_isle(doc, ch, ctx)


def ust_duzey(s):
    body = s.body if s.body else s
    return [c for c in body.children if getattr(c, "name", None)]


def govde_isle(doc, s):
    ogeler = ust_duzey(s)

    def idx(onek):
        for i, e in enumerate(ogeler):
            if e.name == "h2" and e.get_text(" ", strip=True).startswith(onek):
                return i
        return None

    bas = idx("1. Giriş")
    son = idx("Kaynak")
    ctx = {"baslik": "Giriş"}
    for e in ogeler[bas:son]:
        oge_isle(doc, e, ctx)


# ====================== SON SAYFALAR ======================

KAYNAKLAR_APA = [
    "Fernández Belenguer, J. L., Navaridas, J. ve Pascual, J. A. (2022). A review of "
    "federated learning in intrusion detection systems for IoT. arXiv:2204.12443.",
    "ICS Test Düzenekleri Araştırması. (2021). A survey on industrial control system "
    "testbeds and datasets for security research. arXiv:2102.05631.",
    "Modbus Organization. (2006). MODBUS over serial line specification and implementation "
    "guide (V1.02).",
    "Modbus Organization. (2012). MODBUS application protocol specification (V1.1b3).",
    "Morris, T. ve ark. (t.y.). Industrial control system cyber-attack datasets: gas "
    "pipeline and water tank testbeds. Mississippi State University.",
    "Ochiai, H. ve ark. (2023). Modbus/RS-485 attack detection on communication signals "
    "with machine learning. IEEE Communications Magazine. "
    "https://doi.org/10.1109/MCOM.002.2200553",
    "ONNX Runtime. (t.y.). ONNX Runtime documentation: on-device inference and "
    "quantization. https://onnxruntime.ai",
    "Oyucu, A., Polat, H., Türkoğlu, M., Polat, O., Aksöz, E. ve Ağdaş, M. T. (2024). "
    "Ensemble learning framework for DDoS detection in SDN-based SCADA systems. Sensors, "
    "24(1), 155.",
    "Polat, H., Türkoğlu, M., Polat, O. ve Şengür, A. (2022). A novel approach for accurate "
    "detection of the DDoS attacks in SDN-based SCADA systems based on deep recurrent "
    "neural networks (LSTM/GRU). Expert Systems with Applications, 197, 116748.",
    "pymodbus ve pyserial. (t.y.). Proje belgeleri. https://pymodbus.readthedocs.io",
    "TIA/EIA-485-A. (t.y.). Electrical characteristics of generators and receivers for use "
    "in balanced digital multipoint systems. Telecommunications Industry Association.",
]


def _ortala_baslik(doc, metin):
    h = doc.add_heading(metin, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return h


def kaynakca(doc):
    doc.add_page_break()
    _ortala_baslik(doc, "KAYNAKÇA")
    for k in KAYNAKLAR_APA:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(1)
        pf.first_line_indent = Cm(-1)  # asılı girinti (APA)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(0); pf.space_after = Pt(6)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(k); r.font.name = FONT; r.font.size = PT12


def ekler(doc, s):
    doc.add_page_break()
    _ortala_baslik(doc, "EKLER")
    ogeler = ust_duzey(s)
    bas = None
    for i, e in enumerate(ogeler):
        if e.name == "h2" and e.get_text(" ", strip=True).startswith("Ek A"):
            bas = i
            break
    if bas is None:
        return
    ctx = {"baslik": "Ekler"}
    for e in ogeler[bas:]:
        if e.name == "h2":
            tam = e.get_text(" ", strip=True)
            ctx["baslik"] = re.sub(r"^Ek\s+\S+\s*[—–-]\s*", "", tam)
            doc.add_heading(tam, level=2)
        else:
            oge_isle(doc, e, ctx)


def _ozg_satir(doc, etiket, deger):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0); pf.space_after = Pt(6)
    r = p.add_run(f"{etiket}\t: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(deger); r2.font.name = FONT; r2.font.size = PT12


def ozgecmis(doc):
    doc.add_page_break()
    _ortala_baslik(doc, "ÖZGEÇMİŞ")
    _ozg_satir(doc, "Adı Soyadı", "Abdulkadir Elaldı")
    _ozg_satir(doc, "Yabancı Dil", "İngilizce")
    _ozg_satir(doc, "Doğum Yeri ve Yılı", "………………………… / ……………")
    _ozg_satir(doc, "E-Posta", "……………………………………")
    bos(doc, 1)
    govde(doc, "Abdulkadir Elaldı, lisans öğrenimini Samsun Üniversitesi Mühendislik ve Doğa "
               "Bilimleri Fakültesi Yazılım Mühendisliği Bölümü’nde sürdürmektedir. Bu bitirme "
               "projesinde endüstriyel kontrol sistemleri güvenliği, Modbus RTU protokolü, "
               "derin öğrenme ve uçta yapay zekâ konuları üzerine çalışmıştır.",
          tek_satir=True)

def main():
    s, baslik, ozet, anahtar, abs_metin, keyw = oku_html()

    doc = Document()
    stilleri_kur(doc)

    # --- BOLUM A: Dis kapak (numarasiz) ---
    secA = doc.sections[0]
    kenarlari_kur(secA)
    sayfa_no_gizle(secA)
    dis_kapak(doc, baslik)

    # --- BOLUM B: Ic kapak + Onay + Bildirim (gizli Romen I-III) ---
    secB = doc.add_section(WD_SECTION.NEW_PAGE)
    kenarlari_kur(secB)
    sayfa_no_formati(secB, "upperRoman", 1)
    sayfa_no_gizle(secB)
    ic_kapak(doc, baslik)
    sayfa_sonu(doc)
    onay_sayfasi(doc, baslik)
    sayfa_sonu(doc)
    bildirim_sayfasi(doc)

    # --- BOLUM C: Onsoz..Listeler (gorunur Romen IV+) ---
    secC = doc.add_section(WD_SECTION.NEW_PAGE)
    kenarlari_kur(secC)
    sayfa_no_formati(secC, "upperRoman", 4)
    sayfa_no_goster(secC)
    onsoz(doc)
    icindekiler_toc(doc)
    ozet_sayfasi(doc, baslik, ozet, anahtar)
    abstract_sayfasi(doc, baslik, abs_metin, keyw)
    liste_toc(doc, "TABLOLAR LİSTESİ", "Tablo")
    liste_toc(doc, "ŞEKİLLER LİSTESİ", "Şekil")

    # --- BOLUM D: Govde (Arap 1+, ilk sayfa gizli) ---
    secD = doc.add_section(WD_SECTION.NEW_PAGE)
    kenarlari_kur(secD)
    sayfa_no_formati(secD, "decimal", 1)
    sayfa_no_goster(secD, ilk_gizli=True)
    govde_isle(doc, s)
    kaynakca(doc)
    ekler(doc, s)
    ozgecmis(doc)

    doc.save(str(CIKTI))
    print(f"Word uretildi -> {CIKTI}")
    print(f"Baslik: {baslik}")
    print(f"Bolum sayisi: {len(doc.sections)}")


if __name__ == "__main__":
    main()
