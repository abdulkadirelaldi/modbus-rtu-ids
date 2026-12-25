import pandas as pd
from openpyxl.utils import get_column_letter
d="data/labeled_gercek/"; out="docs/veri/Veri_Kumesi_G1_G3.xlsx"  # gerçek G1-G3, depo kökünden çalıştır
ad={"G1":"G1 – yoğun trafik (eğitim)","G2":"G2 – sakin trafik (eğitim)","G3":"G3 – müdahale senaryosu (test)"}
dfs={}
for g in ad:
    x=pd.read_csv(d+g+".csv",dtype={"ham":str})
    x.insert(1,"zaman",pd.to_datetime(x.t_ns,unit="ns",utc=True).dt.tz_convert("Europe/Istanbul").dt.strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3])
    dfs[g]=x
ozet=[]
for g,x in dfs.items():
    vc=x.etiket.value_counts()
    for k,v in vc.items(): ozet.append({"gece":g,"etiket":k,"cerceve_sayisi":v,"oran_%":round(100*v/len(x),2)})
ozet=pd.DataFrame(ozet)
gen=pd.DataFrame([{"gece":g,"aciklama":ad[g],"toplam_cerceve":len(x),"normal":int((x.etiket=="normal").sum()),"saldirgan_cercevesi":int(((x.etiket!="normal")&~x.etiket.str.endswith("_etkilenmis")).sum()),"saldiri_sirasinda_etkilenen":int(x.etiket.str.endswith("_etkilenmis").sum()),"crc_hatali":int((x.crc_ok==0).sum()),"baslangic":x.zaman.iloc[0],"bitis":x.zaman.iloc[-1]} for g,x in dfs.items()])
acik=pd.DataFrame([
 ("t_ns","Bekçinin çerçeveyi aldığı an (nanosaniye, Unix zamanı)"),
 ("zaman","t_ns'in okunur hâli (İstanbul saati)"),
 ("yon","istek (master/saldırgan) ya da cevap (slave)"),
 ("adres","Modbus slave adresi: 1 sıcaklık, 2 pompa, 3 tank"),
 ("fc","Modbus fonksiyon kodu (3/4 okuma, 5/6/16 yazma vb.)"),
 ("ham","Hatta görülen ham çerçeve baytları (onaltılık, CRC dahil)"),
 ("crc_ok","1 = CRC doğru, 0 = bozuk çerçeve"),
 ("bosluk_us","Önceki çerçeveden bu yana sessizlik (mikrosaniye)"),
 ("etiket","Çerçevenin sınıfı: normal ya da saldırı ailesi (saldırganın kaydıyla zaman eşleştirmesiyle). Örn. C1 = saldırganın kendi çerçevesi; C1_etkilenmis = C1 saldırısı sürerken hatta geçen (master/slave) çerçeve"),
 ("Saldırı aileleri","Ağ/protokol: C1 sel, C2 sahte komut, C3 replay, C4 sahte cevap, C5 keşif/tarama, C6 biçimsiz çerçeve, C7 yayın istismarı · Fiziksel/sensör: S2 yavaş kayma, S4 ani sıçrama, S5 donuk/takılı, S6 sabit sapma, S7 salınım · Gizli/birleşik: X1 düşük-hızlı gizli komut, X2 eşzamanlı çok noktalı"),
 ("pencere_etiket","Çerçevenin düştüğü pencerenin etiketi (modelin öğrendiği etiket)"),
 ("verici","Çerçeveyi gönderen: master, slave ya da saldirgan"),
 ("",""),
 ("Kaynak","Gerçek RS-485 test hattı (19200 8E1): Windows master + 3 STM32 slave + Pi 4 saldırgan; Pi 4 bekçi yalnız dinleyerek kaydetti (22 Aralık 2026)."),
 ("Bölme","G1+G2 eğitim, G3 test (gece bazlı ayrım)."),
 ("Not","Saldırılar yalnız kendi izole test hattımızda üretildi. Bu dosyada sentetik veri YOK."),
],columns=["sutun","anlami"])
with pd.ExcelWriter(out,engine="openpyxl") as w:
    acik.to_excel(w,sheet_name="Açıklama",index=False); gen.to_excel(w,sheet_name="Genel",index=False); ozet.to_excel(w,sheet_name="Sınıf dağılımı",index=False)
    for g,x in dfs.items(): x.to_excel(w,sheet_name=g,index=False)
    for ws in w.book.worksheets:
        ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
        for i,col in enumerate(ws.iter_cols(min_row=1,max_row=min(200,ws.max_row)),1):
            ws.column_dimensions[get_column_letter(i)].width=min(90,max(8,max(len(str(c.value or "")) for c in col)+2))
print(gen.to_string()); print(ozet.groupby("gece").size())
