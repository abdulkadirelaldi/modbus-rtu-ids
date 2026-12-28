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
FAKULTE = "BİLGİSAYAR VE BİLİŞİM BİLİMLERİ FAKÜLTESİ"
BOLUM = "Yazılım Mühendisliği"
AY_YIL = "Aralık 2026"
AY_YIL_EN = "December 2026"
TARIH_UZUN = "Aralık 2026"
BASLIK_EN = ("A Deep-Learning-Based, Edge-Deployed Modbus RTU Intrusion Detection "
             "Gateway for Hybrid SCADA/IIoT Networks")
KEYW_EN = "Modbus RTU, SCADA Security, Intrusion Detection System, Deep Learning, Edge AI"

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
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), FONT)
        for el in rpr.findall(qn("w:i")):
            rpr.remove(el)
        for el in rpr.findall(qn("w:color")):
            rpr.remove(el)
        # rengi siyaha sabitle (Heading mavi gelmesin)
        col = OxmlElement("w:color"); col.set(qn("w:val"), "000000")
        rpr.append(col)

    baslik("Heading 1", 0.0)
    baslik("Heading 2", 0.5)
    baslik("Heading 3", 1.0)

    # Icindekiler satir stilleri: kalin, tek satir araligi (kilavuz Ek-5)
    from docx.enum.style import WD_STYLE_TYPE
    for i, g in ((1, 0.0), (2, 0.5), (3, 1.0)):
        ad = f"TOC {i}"
        try:
            st = doc.styles[ad]
        except KeyError:
            st = doc.styles.add_style(ad, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = doc.styles["Normal"]
        st.font.name = FONT; st.font.size = PT12; st.font.bold = True
        pf = st.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(3); pf.space_after = Pt(3)
        pf.left_indent = Cm(g); pf.first_line_indent = Cm(0)
    # Resim yazisi stili: numara kalin 10 pt (alan sonucu bu bicimi alir), aciklama kalin degil
    try:
        cs = doc.styles["Caption"]
    except KeyError:
        cs = doc.styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
    cs.base_style = doc.styles["Normal"]
    cs.font.name = FONT; cs.font.size = PT10; cs.font.bold = True; cs.font.italic = False
    cs.font.color.rgb = None
    crpr = cs.element.get_or_add_rPr()
    for el in crpr.findall(qn("w:color")):
        crpr.remove(el)
    crf = crpr.get_or_add_rFonts()
    for a_ in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if crf.get(qn(a_)) is not None:
            del crf.attrib[qn(a_)]
    for a_ in ("w:ascii", "w:hAnsi", "w:cs"):
        crf.set(qn(a_), FONT)
    cs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cs.paragraph_format.first_line_indent = Cm(0)
    cs.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    try:
        st = doc.styles["table of figures"]
    except KeyError:
        st = doc.styles.add_style("table of figures", WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    st.font.name = FONT; st.font.size = PT12
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    st.paragraph_format.space_before = Pt(3); st.paragraph_format.space_after = Pt(3)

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


LOGO = KOK / "docs/rapor/samu_logo.png"


def logo(doc, cm=3.0):
    if LOGO.exists():
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_picture(str(LOGO), width=Cm(cm))


def dis_kapak(doc, baslik):
    """Kilavuz EK-1: tum ifadeler 12 punto, ortali."""
    bos(doc, 3)
    orta(doc, tr_buyuk(baslik), 12, True, bosluk_sonra=6)
    bos(doc, 3)
    orta(doc, "BİTİRME PROJESİ", 12, True)
    bos(doc, 2)
    orta(doc, OGRENCI, 12, True)
    bos(doc, 4)
    logo(doc, 3.5)
    bos(doc, 4)
    orta(doc, UNIVERSITE, 12, True)
    orta(doc, FAKULTE, 12, True)
    bos(doc, 2)
    orta(doc, "Samsun 2026", 12, True)


def ic_kapak(doc, baslik):
    """Kilavuz EK-2: logo, kurum, baslik, ogrenci, bolum, danisman, ay yil (12 punto)."""
    logo(doc, 3.0)
    bos(doc, 1)
    orta(doc, UNIVERSITE, 12, True)
    orta(doc, FAKULTE, 12, True)
    bos(doc, 4)
    orta(doc, tr_buyuk(baslik), 12, True, bosluk_sonra=6)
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
               "aşağıdaki jüri tarafından değerlendirilerek Samsun Üniversitesi Bilgisayar ve Bilişim Bilimleri Fakültesi "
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
        ("Üye", "Prof. Dr. Abdulkadir KARACI", ""),
        ("Üye", "Prof. Dr. Zafer CÖMERT", ""),
    ]
    for rol, ad, imza in satirlar:
        row = tab.add_row().cells
        row[0].text = rol
        row[1].text = ad if ad else "……………………………………"
        row[2].text = "……………………"
    tab.autofit = False
    for r_ in tab.rows:
        for c_, g_ in zip(r_.cells, (Cm(3.6), Cm(7.6), Cm(4.3))):
            c_.width = g_
    for gc_, g_ in zip(tab._tbl.tblGrid.findall(qn("w:gridCol")), (Cm(3.6), Cm(7.6), Cm(4.3))):
        gc_.set(qn("w:w"), str(int(g_.twips)))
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
    govde(doc, "Kod yazımı ve belge hazırlamada yapay zekâ asistanı (Claude) kullanılmıştır. "
               "Düzeneğin kurulumu, donanım testleri, veri kayıtları, deneylerin yürütülmesi ve "
               "sonuçların değerlendirilmesi öğrenci tarafından yapılmıştır.")
    govde(doc, "Projenin her aşamasındaki yönlendirmeleri, bilimsel bakış açısı ve değerli geri "
               "bildirimleri için danışmanım Doç. Dr. Muammer Türkoğlu’na içtenlikle teşekkür ederim. "
               "Yönlendirmeleri için Dr. Onur Polat’a, ekipman konusundaki yardımları için Araştırma "
               "Görevlisi Deniz Bora Küçük’e ve moral desteği için arkadaşım Yağmur Bekil’e teşekkür "
               "ederim. Ayrıca eğitimim boyunca desteklerini esirgemeyen aileme teşekkürü bir borç bilirim.")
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


def on_baslik(doc, metin, buyuk=True, sayfa_basi=True):
    """Icindekiler'e girmesi gereken on sayfa basligi (Heading 1, ortali)."""
    h = doc.add_heading("", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.page_break_before = sayfa_basi
    h.paragraph_format.space_after = Pt(12)
    r = h.add_run(metin); r.font.name = FONT; r.font.size = PT12; r.bold = True
    if buyuk:
        r.font.all_caps = True
    # Türkçe büyük harf dönüşümü (i -> İ) için dil etiketi
    lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "tr-TR"); lang.set(qn("w:eastAsia"), "tr-TR")
    r._r.get_or_add_rPr().append(lang)
    return h


def ozet_sayfasi(doc, baslik, ozet, anahtar):
    on_baslik(doc, "Özet")
    orta(doc, tr_buyuk(baslik), 12, True, bosluk_sonra=6)
    orta(doc, OGRENCI, 12)
    orta(doc, f"{BOLUM} Bölümü", 12)
    orta(doc, f"Samsun Üniversitesi, Bilgisayar ve Bilişim Bilimleri Fakültesi, {AY_YIL}", 12)
    orta(doc, f"Danışman: {DANISMAN}", 12, bosluk_sonra=12)
    govde(doc, ozet, tek_satir=True)
    bos(doc, 1)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    anah = anahtar.split(":", 1)[-1].strip() if ":" in anahtar else anahtar
    r = p.add_run("Anahtar Sözcükler: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(anah); r2.font.name = FONT; r2.font.size = PT12


def abstract_sayfasi(doc, baslik, abs_metin, keyw):
    on_baslik(doc, "Abstract")
    orta(doc, BASLIK_EN, 12, True, bosluk_sonra=6)
    orta(doc, OGRENCI, 12)
    orta(doc, "Department of Software Engineering", 12)
    orta(doc, f"Samsun University, Faculty of Computer and Information Sciences, {AY_YIL_EN}", 12)
    orta(doc, "Supervisor: Assoc. Prof. Dr. Muammer TÜRKOĞLU", 12, bosluk_sonra=12)
    govde(doc, abs_metin, tek_satir=True)
    bos(doc, 1)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    kw = keyw.split(":", 1)[-1].strip() if (keyw and ":" in keyw) else (keyw or KEYW_EN)
    if not kw.strip():
        kw = KEYW_EN
    r = p.add_run("Keywords: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(kw); r2.font.name = FONT; r2.font.size = PT12


KISALTMALAR = [
    ("ADC", "Analog-Digital Converter (Analog-Sayısal Dönüştürücü)"),
    ("BiGRU", "Bidirectional Gated Recurrent Unit (Çift Yönlü Kapılı Yinelemeli Birim)"),
    ("CNN", "Convolutional Neural Network (Evrişimli Sinir Ağı)"),
    ("CRC", "Cyclic Redundancy Check (Döngüsel Artıklık Denetimi)"),
    ("DAC", "Digital-Analog Converter (Sayısal-Analog Dönüştürücü)"),
    ("DE", "Driver Enable (Sürücü Etkinleştirme)"),
    ("DMA", "Direct Memory Access (Doğrudan Bellek Erişimi)"),
    ("DoS", "Denial of Service (Hizmet Engelleme)"),
    ("FC", "Function Code (Fonksiyon Kodu)"),
    ("FedAvg", "Federated Averaging (Federe Ortalama)"),
    ("GPIO", "General Purpose Input/Output (Genel Amaçlı Giriş/Çıkış)"),
    ("IDS", "Intrusion Detection System (Saldırı Tespit Sistemi)"),
    ("IIoT", "Industrial Internet of Things (Endüstriyel Nesnelerin İnterneti)"),
    ("IPS", "Intrusion Prevention System (Saldırı Önleme Sistemi)"),
    ("MQTT", "Message Queuing Telemetry Transport"),
    ("ONNX", "Open Neural Network Exchange"),
    ("RF", "Random Forest (Rastgele Orman)"),
    ("RS-485", "Recommended Standard 485 (TIA/EIA-485 seri haberleşme standardı)"),
    ("RTU", "Remote Terminal Unit (Uzak Terminal Birimi)"),
    ("SCADA", "Supervisory Control and Data Acquisition (Denetleyici Kontrol ve Veri Toplama)"),
    ("UART", "Universal Asynchronous Receiver-Transmitter"),
    ("URLLC", "Ultra-Reliable Low-Latency Communication (Ultra Güvenilir Düşük Gecikmeli Haberleşme)"),
    ("eMBB", "Enhanced Mobile Broadband (Geliştirilmiş Mobil Geniş Bant)"),
    ("XGB", "XGBoost (Extreme Gradient Boosting)"),
    ("YZ", "Yapay Zekâ"),
]


def kisaltmalar_sayfasi(doc):
    on_baslik(doc, "Simgeler ve Kısaltmalar Dizini", buyuk=False)
    for k, a in sorted(KISALTMALAR, key=lambda x: x[0].lower()):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0); pf.left_indent = Cm(0)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(3); pf.space_after = Pt(3)
        pf.tab_stops.add_tab_stop(Cm(2.5))
        r = p.add_run(f"{k}\t: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
        r2 = p.add_run(a); r2.font.name = FONT; r2.font.size = PT12


def liste_toc(doc, baslik, etiket):
    """Tablolar/Sekiller listesi: resim yazisi TOC alani."""
    on_baslik(doc, baslik, buyuk=False)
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

# Metin ici [@anahtar] -> APA (yazar, yil); KAYNAKLAR: anahtar -> (metin ici, kaynakca girdisi)
KAYNAKLAR = {
    "bahdanau2015": ("Bahdanau vd., 2015",
        "Bahdanau, D., Cho, K. ve Bengio, Y. (2015). Neural machine translation by jointly learning "
        "to align and translate. 3rd International Conference on Learning Representations (ICLR 2015), "
        "San Diego, ABD. arXiv:1409.0473."),
    "belenguer2022": ("Fernández Belenguer vd., 2022",
        "Fernández Belenguer, J. L., Navaridas, J. ve Pascual, J. A. (2022). A review of federated "
        "learning in intrusion detection systems for IoT. arXiv:2204.12443."),
    "breiman2001": ("Breiman, 2001",
        "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32. "
        "https://doi.org/10.1023/A:1010933404324"),
    "chen2016": ("Chen ve Guestrin, 2016",
        "Chen, T. ve Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the "
        "22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785–794. "
        "https://doi.org/10.1145/2939672.2939785"),
    "cho2014": ("Cho vd., 2014",
        "Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H. ve "
        "Bengio, Y. (2014). Learning phrase representations using RNN encoder–decoder for statistical "
        "machine translation. Proceedings of the 2014 Conference on Empirical Methods in Natural "
        "Language Processing (EMNLP), 1724–1734."),
    "conti2021": ("Conti vd., 2021",
        "Conti, M., Donadel, D. ve Turrin, F. (2021). A survey on industrial control system testbeds "
        "and datasets for security research. IEEE Communications Surveys &amp; Tutorials, 23(4), "
        "2248–2294. https://doi.org/10.1109/COMST.2021.3094360"),
    "cui2019": ("Cui vd., 2019",
        "Cui, Y., Jia, M., Lin, T.-Y., Song, Y. ve Belongie, S. (2019). Class-balanced loss based on "
        "effective number of samples. Proceedings of the IEEE/CVF Conference on Computer Vision and "
        "Pattern Recognition (CVPR), 9268–9277."),
    "ioffe2015": ("Ioffe ve Szegedy, 2015",
        "Ioffe, S. ve Szegedy, C. (2015). Batch normalization: Accelerating deep network training by "
        "reducing internal covariate shift. Proceedings of the 32nd International Conference on "
        "Machine Learning (ICML), PMLR 37, 448–456."),
    "kingma2015": ("Kingma ve Ba, 2015",
        "Kingma, D. P. ve Ba, J. (2015). Adam: A method for stochastic optimization. 3rd "
        "International Conference on Learning Representations (ICLR 2015), San Diego, ABD. "
        "arXiv:1412.6980."),
    "lin2017": ("Lin vd., 2017",
        "Lin, T.-Y., Goyal, P., Girshick, R., He, K. ve Dollár, P. (2017). Focal loss for dense object "
        "detection. Proceedings of the IEEE International Conference on Computer Vision (ICCV), "
        "2980–2988."),
    "mcmahan2017": ("McMahan vd., 2017",
        "McMahan, B., Moore, E., Ramage, D., Hampson, S. ve Agüera y Arcas, B. (2017). "
        "Communication-efficient learning of deep networks from decentralized data. Proceedings of "
        "the 20th International Conference on Artificial Intelligence and Statistics (AISTATS), "
        "PMLR 54, 1273–1282."),
    "modbus2006": ("Modbus Organization, 2006",
        "Modbus Organization. (2006). MODBUS over serial line specification and implementation guide "
        "(V1.02). https://modbus.org/specs.php (Erişim tarihi: 24.12.2026)."),
    "modbus2012": ("Modbus Organization, 2012",
        "Modbus Organization. (2012). MODBUS application protocol specification (V1.1b3). "
        "https://modbus.org/specs.php (Erişim tarihi: 24.12.2026)."),
    "morris2014": ("Morris ve Gao, 2014",
        "Morris, T. ve Gao, W. (2014). Industrial control system traffic data sets for intrusion "
        "detection research. J. Butts ve S. Shenoi (Ed.), Critical Infrastructure Protection VIII "
        "içinde (s. 65–78). Springer. https://doi.org/10.1007/978-3-662-45355-1_5"),
    "ochiai2023": ("Ochiai vd., 2023",
        "Ochiai, H., Hossain, M. D., Chirupphapa, P., Kadobayashi, Y. ve Esaki, H. (2023). "
        "Modbus/RS-485 attack detection on communication signals with machine learning. IEEE "
        "Communications Magazine, 61(6), 43–49. https://doi.org/10.1109/MCOM.002.2200553"),
    "onnxruntime": ("ONNX Runtime, t.y.",
        "ONNX Runtime. (t.y.). ONNX Runtime documentation. https://onnxruntime.ai/docs/ "
        "(Erişim tarihi: 24.12.2026)."),
    "oyucu2024": ("Oyucu vd., 2024",
        "Oyucu, S., Polat, O., Türkoğlu, M., Polat, H., Aksöz, A. ve Ağdaş, M. T. (2024). Ensemble "
        "learning framework for DDoS detection in SDN-based SCADA systems. Sensors, 24(1), 155. "
        "https://doi.org/10.3390/s24010155"),
    "polat2022": ("Polat vd., 2022",
        "Polat, H., Türkoğlu, M., Polat, O. ve Şengür, A. (2022). A novel approach for accurate "
        "detection of the DDoS attacks in SDN-based SCADA systems based on deep recurrent neural "
        "networks. Expert Systems with Applications, 197, 116748. "
        "https://doi.org/10.1016/j.eswa.2022.116748"),
    "pymodbus": ("pymodbus, t.y.",
        "pymodbus. (t.y.). PyModbus documentation. https://pymodbus.readthedocs.io "
        "(Erişim tarihi: 24.12.2026)."),
    "schuster1997": ("Schuster ve Paliwal, 1997",
        "Schuster, M. ve Paliwal, K. K. (1997). Bidirectional recurrent neural networks. IEEE "
        "Transactions on Signal Processing, 45(11), 2673–2681. https://doi.org/10.1109/78.650093"),
    "srivastava2014": ("Srivastava vd., 2014",
        "Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I. ve Salakhutdinov, R. (2014). "
        "Dropout: A simple way to prevent neural networks from overfitting. Journal of Machine "
        "Learning Research, 15(56), 1929–1958."),
    "tia485": ("Telecommunications Industry Association, 1998",
        "Telecommunications Industry Association. (1998). TIA/EIA-485-A: Electrical characteristics "
        "of generators and receivers for use in balanced digital multipoint systems. TIA."),
}
ATIF_KULLANILAN = set()
REF_NO = {}  # "t:id" / "s:id" -> numara (on gecis)


def apa_degistir(metin: str) -> str:
    def rep(m):
        anahtarlar = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        ATIF_KULLANILAN.update(anahtarlar)
        return "(" + "; ".join(KAYNAKLAR[k][0] for k in anahtarlar) + ")"
    metin = re.sub(r"\[(@[^\]]+)\]", rep, metin)

    def ref(m):
        k = f"{m.group(1)}:{m.group(2)}"
        if k not in REF_NO:
            raise KeyError(f"tanimsiz atif: {k}")
        REF_KULLANILAN.add(k)
        return str(REF_NO[k])
    return re.sub(r"\[\[([ts]):([\w-]+)\]\]", ref, metin)


REF_KULLANILAN = set()


def numaralari_hazirla(s):
    t = f = 0
    for e in s.find_all(["table", "figure"]):
        if e.name == "table" and "icindekiler" in (e.get("class") or []):
            continue
        if e.name == "table":
            t += 1; k = f"t:{e.get('data-id')}"; REF_NO[k] = t
        else:
            f += 1; k = f"s:{e.get('data-id')}"; REF_NO[k] = f


def _run(p, metin, boyut=12, kalin=False, italik=False, mono=False, ust=False):
    if not metin:
        return
    r = p.add_run(metin)
    r.font.name = FONT
    r.font.size = Pt(boyut)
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
    """Her liste 1'den baslar (elle numara); iki yana yasli, 6/6 nk, asili girinti."""
    for i, li in enumerate(el.find_all("li", recursive=False), 1):
        p = doc.add_paragraph(style="Govde")
        pf = p.paragraph_format
        pf.left_indent = Cm(1.6); pf.first_line_indent = Cm(-0.6)
        pf.tab_stops.add_tab_stop(Cm(1.6))
        _run(p, f"{i}.\t" if numarali else "•\t", 12)
        inline_ekle(p, li, 12)


def _rpr_kalin10(r_el):
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), FONT)
    rpr.append(rf)
    rpr.append(OxmlElement("w:b"))
    for tag in ("w:sz", "w:szCs"):
        sz = OxmlElement(tag); sz.set(qn("w:val"), "20"); rpr.append(sz)
    r_el.insert(0, rpr)


SEQ_SAYAC = {}


def _seq_field(p, ad):
    SEQ_SAYAC[ad] = SEQ_SAYAC.get(ad, 0) + 1
    run = p.add_run(); run.bold = True; run.font.size = PT10; run.font.name = FONT
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve")
    i.text = f" SEQ {ad} \\* ARABIC "
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = str(SEQ_SAYAC[ad])
    tr = OxmlElement("w:r"); _rpr_kalin10(tr); tr.append(t)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(i); run._r.append(sep)
    p._p.append(tr)
    run2 = p.add_run(); run2.bold = True; run2.font.size = PT10; run2._r.append(e)


def bos_satir_15(doc):
    """Tablo/sekil ile onceki paragraf arasinda 1,5 aralikli tek bos satir (kilavuz 2.4)."""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0); pf.space_before = Pt(0); pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.keep_with_next = True


def seq_caption(doc, etiket, aciklama):
    p = doc.add_paragraph(style="Caption")
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if etiket == "Tablo":   # tablo basligi tablonun ustunde: once 0, sonra 6 nk
        pf.space_before = Pt(0); pf.space_after = Pt(6); pf.keep_with_next = True
    else:                   # sekil yazisi altinda: once ve sonra 6 nk
        pf.space_before = Pt(6); pf.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{etiket} "); r.bold = True; r.font.name = FONT; r.font.size = PT10
    _seq_field(p, etiket)
    r2 = p.add_run(". "); r2.bold = True; r2.font.name = FONT; r2.font.size = PT10
    if aciklama:
        r3 = p.add_run(aciklama); r3.font.name = FONT; r3.font.size = PT10; r3.bold = False


def _hucre_yaz(cell, el):
    cell.text = ""
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    if el.name == "th":
        r = p.add_run(el.get_text(" ", strip=True)); r.font.name = FONT; r.font.size = PT10; r.bold = True
        return
    # hucre ici kalin parcalar korunur; geri kalan normal
    for ch in el.descendants:
        if isinstance(ch, NavigableString):
            t = re.sub(r"\s+", " ", str(ch))
            if not t.strip() and not p.runs:
                continue
            r = p.add_run(t); r.font.name = FONT; r.font.size = PT10
            r.bold = any(getattr(a, "name", None) in ("b", "strong") for a in ch.parents)
    if p.runs:
        p.runs[0].text = p.runs[0].text.lstrip()
        p.runs[-1].text = p.runs[-1].text.rstrip()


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
    baslik = el.get("data-baslik") or ctx
    if not el.get("data-baslik"):
        print("UYARI: basliksiz tablo:", el.get_text(" ", strip=True)[:60])
    bos_satir_15(doc)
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
    # sutun genisligi icerik uzunluguna orantili (kisa kod sutunlari dar, aciklamalar genis)
    uz = [7] * ncols
    for tr in trs:
        cc = 0
        for c in huc(tr):
            if int(c.get("colspan", 1)) == 1 and cc < ncols:
                uz[cc] = max(uz[cc], min(45, len(c.get_text(" ", strip=True))))
            cc += int(c.get("colspan", 1))
    # en uzun bölünmez kelime sütuna sığmalı (yoksa "Makr|o-F1" gibi kelime ortasından kırılır)
    enaz = [0.0] * ncols
    for tr in trs:
        cc = 0
        for c in huc(tr):
            if int(c.get("colspan", 1)) == 1 and cc < ncols:
                kel = max((len(w) for w in c.get_text(" ", strip=True).split()), default=0)
                enaz[cc] = max(enaz[cc], 0.2 * kel + 0.4)
            cc += int(c.get("colspan", 1))
    top = sum(uz)
    cm_ = [ICERIK_CM * u / top for u in uz]
    for _ in range(5):
        dar = [i for i in range(ncols) if cm_[i] < enaz[i]]
        if not dar:
            break
        ek = sum(enaz[i] - cm_[i] for i in dar)
        for i in dar:
            cm_[i] = enaz[i]
        genis = [i for i in range(ncols) if i not in dar]
        gtop = sum(cm_[i] for i in genis) or 1
        for i in genis:
            cm_[i] -= ek * cm_[i] / gtop
    gen = [Cm(x) for x in cm_]
    tblPr = tbl._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for i, gc in enumerate(tbl._tbl.tblGrid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(gen[i].twips)))
    for row in tbl.rows:
        for i, cell in enumerate(row.cells):
            cell.width = gen[min(i, ncols - 1)]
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
    bos_satir_15(doc)
    if png and png.exists():
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(0)
        run = p.add_run()
        try:
            run.add_picture(str(png), width=Cm(min(15, ICERIK_CM)))
        except Exception:
            _run(p, "[Görsel eklenemedi]", 10)
    else:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _run(p, "[Şekil görseli raporun HTML/PDF sürümündedir]", 10, italik=True)
    aciklama = cap.get_text(" ", strip=True) if cap else ""
    aciklama = re.sub(r"^Şekil\s*\d+\s*[—–-]\s*", "", aciklama)
    if fig.get("data-id") is None:
        print("UYARI: kimliksiz sekil:", aciklama[:60])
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

    bas = idx("Giriş")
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
    on_baslik(doc, "Kaynakça", buyuk=False)
    eksik = set(KAYNAKLAR) - ATIF_KULLANILAN
    if eksik:
        print("UYARI: metinde atif yapilmayan kaynak(lar) cikarildi:", sorted(eksik))
    girdiler = sorted((KAYNAKLAR[k][1].replace("&amp;", "&") for k in ATIF_KULLANILAN),
                      key=lambda x: x.lower())
    for k in girdiler:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(1)
        pf.first_line_indent = Cm(-1)  # asılı girinti (APA)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(6); pf.space_after = Pt(6)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(k); r.font.name = FONT; r.font.size = PT12


def ekler(doc, s):
    on_baslik(doc, "Ekler", buyuk=False)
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
    pf.tab_stops.add_tab_stop(Cm(4.5))
    r = p.add_run(f"{etiket}\t: "); r.bold = True; r.font.name = FONT; r.font.size = PT12
    r2 = p.add_run(deger); r2.font.name = FONT; r2.font.size = PT12


DOGUM = "Erzurum / 2004"
EPOSTA = "elaldiabdulkadir1@gmail.com"


def ozgecmis(doc):
    on_baslik(doc, "Özgeçmiş")
    _ozg_satir(doc, "Adı Soyadı", "Abdulkadir ELALDI")
    _ozg_satir(doc, "Yabancı Dil", "İngilizce (B1)")
    _ozg_satir(doc, "Doğum Yeri ve Yılı", DOGUM)
    _ozg_satir(doc, "E-Posta", EPOSTA)
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = p.add_run("Eğitim ve Mesleki Geçmişi:"); r.bold = True; r.font.name = FONT; r.font.size = PT12
    for t in ["2022–2023, Atatürk Üniversitesi, Hukuk Fakültesi (lisans; yatay geçişle ayrıldı)",
              "2023–2028 (beklenen), Samsun Üniversitesi, Bilgisayar ve Bilişim Bilimleri Fakültesi, "
              "Yazılım Mühendisliği Bölümü (lisans)",
              "2023–devam, Spectraloop Teknoloji Takımı (TEKNOFEST Hyperloop), Yazılım Mimarı ve Ekip Lideri",
              "2026, Adapha Yapay Zeka Ar-Ge ve Yazılım A.Ş. (Samsun Teknopark), Stajyer"]:
        pp = doc.add_paragraph(); pp.paragraph_format.first_line_indent = Cm(0)
        pp.paragraph_format.left_indent = Cm(0.6)
        pp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        rr = pp.add_run("- " + t); rr.font.name = FONT; rr.font.size = PT12
    bos(doc, 1)
    govde(doc, "Abdulkadir Elaldı, lisans öğrenimini Samsun Üniversitesi Bilgisayar ve Bilişim "
               "Bilimleri Fakültesi Yazılım Mühendisliği Bölümü’nde sürdürmektedir. Bitirme "
               "projesinde endüstriyel kontrol sistemleri güvenliği, Modbus RTU protokolü, derin "
               "öğrenme ve uçta yapay zekâ konuları üzerine çalışmıştır. Bu proje, 23 Aralık 2026 "
               "tarihinde düzenlenen bitirme projeleri sergisinde üçüncülük ödülü almıştır. "
               "Spectraloop takımıyla TEKNOFEST 2026 Hyperloop Geliştirme Yarışması'nda Teknoloji "
               "Gösterim kategorisinde Türkiye birinciliği, Performans ve Tanımlı Problem Çözme "
               "kategorilerinde Türkiye üçüncülüğü kazanmıştır.",
          tek_satir=True)

# --- Tablo/Şekil/Bölüm numarasından sonra gelen bulunma/ayrılma ekini sayının okunuşuna uydurur ---
_OKUNUS = {0: "", 1: "bir", 2: "iki", 3: "üç", 4: "dört", 5: "beş", 6: "altı", 7: "yedi", 8: "sekiz",
           9: "dokuz", 10: "on", 20: "yirmi", 30: "otuz", 40: "kırk", 50: "elli", 60: "altmış",
           70: "yetmiş", 80: "seksen", 90: "doksan"}
_EK_RE = re.compile(r"((?:Tablo|Şekil|Bölüm) (?:\d+\.)*(\d+))(['’])([dt][ae])(ki|n)?(?![a-zçğıöşü])")


def _son_kelime(n: int) -> str:
    if n == 0:
        return "sıfır"
    if n % 10:
        return _OKUNUS[n % 10]
    if n % 100:
        return _OKUNUS[n % 100]
    return "yüz" if n % 1000 else "bin"


def _bulunma(n: int) -> str:
    k = _son_kelime(n)
    unlu = [c for c in k if c in "aeıioöuü"][-1]
    a = "a" if unlu in "aıou" else "e"
    d = "t" if k[-1] in "çfhkpsşt" else "d"
    return d + a


def ek_duzelt(doc) -> int:
    def paragraflar():
        yield from doc.paragraphs
        for tb in doc.tables:
            for r in tb.rows:
                for c in r.cells:
                    yield from c.paragraphs
    say = 0
    for p in paragraflar():
        for r in p.runs:
            if "alt-tür" in r.text:
                r.text = r.text.replace("alt-tür", "alt tür")
            yeni = _EK_RE.sub(lambda m: m.group(1) + m.group(3) + _bulunma(int(m.group(2))) + (m.group(5) or ""), r.text)
            if yeni != r.text:
                say += sum(1 for a, b in zip(_EK_RE.findall(r.text), _EK_RE.findall(yeni)) if a != b)
                r.text = yeni
    return say


def main():
    s, baslik, ozet, anahtar, abs_metin, keyw = oku_html()
    numaralari_hazirla(s)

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
    liste_toc(doc, "Tablolar Listesi", "Tablo")
    liste_toc(doc, "Şekiller Listesi", "Şekil")
    kisaltmalar_sayfasi(doc)

    # --- BOLUM D: Govde (Arap 1+, ilk sayfa gizli) ---
    secD = doc.add_section(WD_SECTION.NEW_PAGE)
    kenarlari_kur(secD)
    sayfa_no_formati(secD, "decimal", 1)
    sayfa_no_goster(secD, ilk_gizli=True)
    govde_isle(doc, s)
    kaynakca(doc)
    ekler(doc, s)
    ozgecmis(doc)

    # Word acilista alanlari (icindekiler, listeler) guncellesin
    st = doc.settings.element
    uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true"); st.append(uf)
    atifsiz = set(REF_NO) - REF_KULLANILAN
    if atifsiz:
        print("UYARI: metinde atif yapilmayan tablo/sekil:", sorted(atifsiz))
    print('ek duzeltildi:', ek_duzelt(doc))
    for tb in doc.tables:
        if any("Duyarlılık" == c.text.strip() for c in tb.rows[0].cells):
            for r in tb.rows:
                for c in r.cells:
                    for pr in c.paragraphs:
                        for rn in pr.runs:
                            if rn.text.strip() == "1.000":
                                rn.text = rn.text.replace("1.000", "1,000")
    doc.save(str(CIKTI))
    print(f"Word uretildi -> {CIKTI}")
    print(f"Baslik: {baslik}")
    print(f"Bolum sayisi: {len(doc.sections)}")


if __name__ == "__main__":
    main()
