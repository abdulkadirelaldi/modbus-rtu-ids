# -*- coding: utf-8 -*-
"""Word raporunu LibreOffice ile PDF'e çevirir; önce İçindekiler ve listeleri günceller.

    python docs/rapor/pdf_uret.py

Akış: word_uret.py -> Bitirme_Projesi_Raporu.docx ==> (LibreOffice makrosu) ==> .pdf
LibreOffice'in kendi Python'u bazı Mac'lerde çalışmadığından, güncelleme işi LibreOffice içinde
bir Python makrosu olarak koşturulur. SOFFICE ortam değişkeni soffice yolunu değiştirir.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
DOCX = KOK / "docs/rapor/Bitirme_Projesi_Raporu.docx"
PDF = KOK / "docs/rapor/Bitirme_Projesi_Raporu.pdf"
SOFFICE = os.environ.get("SOFFICE", "/Applications/LibreOffice.app/Contents/MacOS/soffice")
PROFIL = Path(os.environ.get("TMPDIR", "/tmp")) / "lo_rapor_profil"

MAKRO = r'''
import uno
from com.sun.star.beans import PropertyValue

def _pv(ad, deger):
    p = PropertyValue(); p.Name = ad; p.Value = deger
    return p

def calistir(*args):
    desk = XSCRIPTCONTEXT.getDesktop()
    doc = desk.loadComponentFromURL("@DOCX@", "_blank", 0, (_pv("Hidden", True),))
    stiller = doc.StyleFamilies.getByName("ParagraphStyles")
    for ad in ("Contents 1", "Contents 2", "Contents 3", "Figure Index 1", "Table index 1",
               "Illustration Index 1", "Contents Heading"):
        if stiller.hasByName(ad):
            st = stiller.getByName(ad)
            st.CharFontName = "Times New Roman"
            st.CharHeight = 12
            if ad.startswith("Contents") and ad != "Contents Heading":
                st.CharWeight = 150.0
            ls = st.ParaLineSpacing; ls.Mode = 0; ls.Height = 100; st.ParaLineSpacing = ls
    doc.getTextFields().refresh()
    idx = doc.getDocumentIndexes()
    for _ in range(2):
        for i in range(idx.getCount()):
            idx.getByIndex(i).update()
        doc.refresh()
    doc.storeToURL("@PDF@", (_pv("FilterName", "writer_pdf_Export"),))
    doc.close(True)
    desk.terminate()
'''


def main():
    if not PROFIL.exists():
        subprocess.run([SOFFICE, "--headless", "--terminate_after_init",
                        f"-env:UserInstallation={PROFIL.as_uri()}"], check=True)
    # Times New Roman'i profile kopyala (yoksa LibreOffice Liberation Serif'e düşer)
    fontlar = PROFIL / "user/fonts"
    fontlar.mkdir(parents=True, exist_ok=True)
    for kaynak in (Path("/System/Library/Fonts/Supplemental"), Path("C:/Windows/Fonts")):
        if kaynak.exists():
            for f in kaynak.glob("Times New Roman*.ttf"):
                shutil.copy(f, fontlar / f.name)
            for f in kaynak.glob("times*.ttf"):
                shutil.copy(f, fontlar / f.name)
    hedef = PROFIL / "user/Scripts/python"
    hedef.mkdir(parents=True, exist_ok=True)
    (hedef / "rapor_pdf.py").write_text(
        MAKRO.replace("@DOCX@", DOCX.as_uri()).replace("@PDF@", PDF.as_uri()), encoding="utf-8")
    once = PDF.stat().st_mtime if PDF.exists() else 0
    subprocess.run([SOFFICE, "--headless", "--norestore", f"-env:UserInstallation={PROFIL.as_uri()}",
                    "vnd.sun.star.script:rapor_pdf.py$calistir?language=Python&location=user"],
                   timeout=300)
    if not PDF.exists() or PDF.stat().st_mtime <= once:
        sys.exit("PDF üretilemedi")
    print("->", PDF)


if __name__ == "__main__":
    main()
