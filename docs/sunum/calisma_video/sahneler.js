// Savunma ÇALIŞMA videosu: sunum akışı + her bölümde jürinin sorabileceği sorular.
// lines: "altyazı||seslendirme". data-s = hangi satırda görünür.
// Sayılar: gerçek = docs/model/sonuclar/gercek/*, sentetik = docs/model/sonuclar/*; rapor/sunumla aynı.
const G='img/';
const T=t=>`<h2 class="t" data-s="-1">${t}</h2>`;
const photo=(src,x,y,w,h,s,cap,fit)=>`<div class="abs" data-s="${s}" data-a="p" style="left:${x}px;top:${y}px;width:${w}px"><div class="photo" style="height:${h}px"><img src="${G}${src}" style="object-fit:${fit||'cover'}"></div>${cap?`<div style="font-size:22px;font-weight:700;margin-top:8px;text-align:center">${cap}</div>`:''}</div>`;
// madde listesi: [satır, html, renk?]
const liste=(it,x,y,w,fs=27)=>`<div class="abs" style="left:${x}px;top:${y}px;width:${w}px;display:flex;flex-direction:column;gap:14px">${it.map(r=>`<div class="card" data-s="${r[0]}" data-a="l" style="font-size:${fs}px;line-height:1.35;padding:14px 22px;border-color:${r[2]||'var(--line)'}">${r[1]}</div>`).join('')}</div>`;
// jüri sorusu kartı
const qa=(s,q,a,x,y,w,fs=25)=>`<div class="abs card" data-s="${s}" data-a="p" style="left:${x}px;top:${y}px;width:${w}px;border-color:var(--violet);background:linear-gradient(180deg,#2a1f4a,#1a1533)"><div style="font-size:20px;letter-spacing:2px;font-weight:800" class="vi">❓ JÜRİ SORARSA</div><div style="font-size:${fs+2}px;font-weight:800;margin-top:6px">${q}</div><div data-s="${s}" data-d="1.2" style="font-size:${fs}px;margin-top:10px;line-height:1.38;color:#d9e6f5">→ ${a}</div></div>`;
const stat=(s,v,l,c,x,y,w,d=0)=>`<div class="abs card" data-s="${s}" data-d="${d}" data-a="p" style="left:${x}px;top:${y}px;width:${w}px;text-align:center;border-color:${c}"><div style="font-size:64px;font-weight:900;color:${c}">${v}</div><div style="font-size:23px;color:var(--muted);margin-top:2px">${l}</div></div>`;
const etiket=(t,s,x,y)=>{const g=t==='GERÇEK';return `<div class="abs" style="left:${x}px;top:${y}px"><span class="chip" data-s="${s}" data-a="p" style="font-size:21px;letter-spacing:2px;background:${g?'#22c55e22':'#f59e0b22'};color:${g?'var(--green)':'var(--orange)'};border:1.5px solid ${g?'var(--green)':'var(--orange)'}">${g?'GERÇEK VERİ (G3)':'SENTETİK VERİ'}</span></div>`};
const bars=(rows,x,y,w,s,mx,lw=300,rh=60)=>`<div class="abs" style="left:${x}px;top:${y}px;width:${w}px">${rows.map((r,i)=>`
 <div data-s="${s}" data-d="${i*.3}" style="display:flex;align-items:center;height:${rh}px;gap:16px">
  <div style="width:${lw}px;text-align:right;font-size:25px;font-weight:${r[4]?800:500}">${r[0]}</div>
  <div style="flex:1;height:32px;position:relative"><div data-s="${s}" data-d="${i*.3+.2}" data-a="x" style="transform-origin:left;position:absolute;left:0;top:0;bottom:0;width:${(r[1]/mx*100).toFixed(1)}%;background:${r[2]};border-radius:0 6px 6px 0"></div>
   <div style="position:absolute;left:calc(${(r[1]/mx*100).toFixed(1)}% + 14px);top:-2px;font-size:27px;font-weight:800">${r[3]}</div></div>
 </div>`).join('')}</div>`;

const SAHNELER=[
/* 1 */{id:'giris',chap:'Bu video nasıl kullanılır?',
lines:[
"Selam! Bu, savunma için çalışma videon. Sunumu baştan sona, slayt sırasıyla geçeceğiz.",
"Her bölümün sonunda mor kartlar çıkacak: jürinin o bölümde sorabileceği sorular ve kısa, net cevapları.",
"Kural basit: sayı uydurma yok. Gerçek sonuçlar G3 gecesinden; sentetik olanı her seferinde ayrıca söyleyeceğim.||Kural basit: sayı uydurma yok. Gerçek sonuçlar G üç gecesinden. Sentetik olanı her seferinde ayrıca söyleyeceğim.",
"Bilmediğin bir şey sorulursa dürüstçe 'bunu denemedim' de. Jüri dürüstlüğü, şişirilmiş cevaptan çok daha fazla puanlar.",
"Hazırsan başlıyoruz."],
html:`
<div class="abs" style="left:150px;top:190px;width:1620px">
 <div data-s="-1" style="display:flex;align-items:center;gap:26px"><img src="${G}logo.png" style="width:110px"><div style="font-size:25px;color:var(--muted);line-height:1.4">YZM401 Bitirme Projesi II · Abdulkadir Elaldı<br>Danışman: Doç. Dr. Muammer Türkoğlu</div></div>
 <h1 class="big" data-s="0" style="margin-top:30px;font-size:66px">Savunma <span class="cy">Çalışma Videosu</span><br><span style="font-size:44px;color:var(--muted)">Modbus RTU Saldırı Tespit Ağ Geçidi</span></h1>
</div>
<div class="abs" style="left:150px;top:560px;display:flex;gap:24px">
 <div class="card" data-s="1" data-a="p" style="width:520px;border-color:var(--cyan);font-size:26px"><b class="cy">📊 Slayt akışı</b><br><span class="mu">sunumdaki sırayla</span></div>
 <div class="card" data-s="1" data-d=".5" data-a="p" style="width:520px;border-color:var(--violet);font-size:26px;background:linear-gradient(180deg,#2a1f4a,#1a1533)"><b class="vi">❓ Jüri sorarsa</b><br><span class="mu">soru + kısa cevap</span></div>
 <div class="card" data-s="2" data-a="p" style="width:520px;border-color:var(--green);font-size:26px"><b class="gr">✅ Gerçek</b> / <b class="or">🧪 Sentetik</b><br><span class="mu">her zaman ayrı</span></div>
</div>
<div class="abs card" data-s="3" data-a="p" style="left:150px;top:720px;width:1620px;font-size:28px;border-color:var(--orange)">💬 Bilmiyorsan: <b class="or">"Bunu denemedim, gelecek çalışma olarak planlıyorum."</b></div>`},

/* 2 */{id:'problem',chap:'Problem ve araştırma soruları',
lines:[
"Problemle başla. Modbus RTU fabrikalarda, su arıtmada, enerjide hâlâ çok yaygın.||Problemle başla. Modbus R T U fabrikalarda, su arıtmada, enerjide hâlâ çok yaygın.",
"Ama protokolde kimlik doğrulama, şifreleme ya da imza yok. Hatta erişen her cihaz sahte komut gönderebilir, mesela pompayı durdurabilir.",
"Çerçevenin sonundaki CRC güvenlik değildir; sadece kazara bozulmayı yakalar. Saldırgan CRC'yi kendisi hesaplar.||Çerçevenin sonundaki C R C güvenlik değildir. Sadece kazara bozulmayı yakalar. Saldırgan C R C'yi kendisi hesaplar.",
"Çalışan tesiste cihazları değiştirmek pahalı. O yüzden çözüm: sisteme dokunmadan, hattı dinleyip saldırıyı yakalamak.",
"Üç araştırma sorun var. Bir: pasif bağlı küçük bir cihaz saldırıyı düşük yanlış alarmla yakalayabilir mi?",
"İki: hangi kanıt ne katıyor? Üç: model saldırıyı mı öğreniyor, yoksa saldırganın cihazını mı?",
"Jüri 'neden uçta, neden buluta göndermiyorsun' derse: gecikme düşük, internete bağımlı değil ve tesis verisi dışarı çıkmıyor. Yani gizlilik."],
html:`${T('Problem: Modbus RTU güvenliksiz doğdu')}
${liste([[1,'🔓 Kimlik doğrulama <b class="rd">yok</b> · şifreleme <b class="rd">yok</b> · imza <b class="rd">yok</b>'],[2,'🧮 <b class="or">CRC ≠ güvenlik</b>: yalnız kazara bozulma; saldırgan CRC\'yi kendisi hesaplar'],[3,'🛡️ Çözüm: <b class="gr">sisteme dokunmadan hattı dinle</b>, saldırıyı yakala','var(--green)']],110,200,880)}
<div class="abs" style="left:1040px;top:200px;width:770px">
 ${[['S1','Pasif bağlı küçük cihaz, saldırıyı düşük yanlış alarmla yakalar mı?',4],['S2','Hangi kanıt (içerik, zamanlama, süreç, elektrik) ne katar?',5],['S3','Model saldırıyı mı, saldırganın cihazını mı öğreniyor?',5]].map((r,i)=>`<div class="card" data-s="${r[2]}" data-d="${i==2?.8:0}" data-a="r" style="margin-bottom:14px;font-size:25px;border-color:var(--cyan)"><b class="cy" style="font-size:30px">${r[0]}</b> ${r[1]}</div>`).join('')}
</div>
${qa(6,'Neden uçta? Neden buluta göndermiyorsun?','Düşük gecikme, internetten bağımsız, tesis verisi dışarı çıkmaz → gizlilik.',110,640,1700)}`},

/* 3 */{id:'katki',chap:'Katkılar ve literatür',
lines:[
"Katkıların dört tane. Bir: gerçek bir RS-485 düzeneği kurdun; üç STM32 slave'in yazılımını C ile kendin yazdın.||Katkıların dört tane. Bir: gerçek bir R S dört yüz seksen beş düzeneği kurdun. Üç S T M otuz iki slave'in yazılımını C ile kendin yazdın.",
"İki: veri setini kendin ürettin. Üç gece, yaklaşık doksan dört bin çerçeve, on dört saldırı ailesi, otomatik etiketli.",
"Üç: on sekiz bin parametrelik hafif bir model ve gerçek veride kanıtların tek tek çıkarılıp ölçülmesi.",
"Dört: model Raspberry Pi 4'te bir milisaniyenin altında çalışıyor, veri tesisten çıkmıyor.||Dört: model Raspberry Pay dörtte bir milisaniyenin altında çalışıyor, veri tesisten çıkmıyor.",
"Literatürde Morris ve Gao'nun Modbus veri setleri klasik. Conti'nin derlemesi düzeneklerin çoğunun Ethernet olduğunu söylüyor. Ochiai RS-485 sinyalinden tespit yapmış.||Literatürde Morris ve Gao'nun Modbus veri setleri klasik. Konti'nin derlemesi düzeneklerin çoğunun Ethernet olduğunu söylüyor. Oçiai, R S dört yüz seksen beş sinyalinden tespit yapmış.",
"Bu yüzden asla 'ilk' deme. Farkın: gerçek düzenek ve gerçek veri, hatta yazamayan uç cihaz, hiç görülmemiş gecede test ve kanıtların ayrı ayrı sınanması.",
"Danışmanının grubu da SCADA'da GRU ve LSTM ile çalıştı; bunu bildiğini göstermek artı puan.||Danışmanının grubu da Skada'da G R U ve L S T M ile çalıştı. Bunu bildiğini göstermek artı puan."],
html:`${T('Dört katkı · "ilk" deme')}
<div class="abs" style="left:110px;top:200px;display:grid;grid-template-columns:1fr 1fr;gap:16px;width:1000px">
 ${[['1','Gerçek RS-485 düzeneği','3 STM32 slave, C ile','var(--cyan)',0],['2','Kendi veri seti','3 gece · ~94 bin çerçeve · 14 aile','var(--green)',1],['3','Hafif model + ablasyon','18.128 parametre, kanıt kanıt ölçüm','var(--orange)',2],['4','Uçta çalışır','Pi 4\'te < 1 ms, veri dışarı çıkmaz','var(--violet)',3]].map(k=>`<div class="card" data-s="${k[4]}" data-a="p" style="border-color:${k[3]}"><div style="font-size:42px;font-weight:900;color:${k[3]}">${k[0]}</div><div style="font-size:27px;font-weight:800">${k[1]}</div><div class="mu" style="font-size:21px;margin-top:4px">${k[2]}</div></div>`).join('')}
</div>
${liste([[4,'📚 Morris & Gao: Modbus veri setleri'],[4,'📚 Conti vd.: düzeneklerin çoğu Ethernet'],[4,'📚 Ochiai vd.: RS-485 sinyaliyle tespit'],[6,'📚 Polat, Türkoğlu vd.: SCADA\'da GRU/LSTM']],1160,200,650,23)}
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:600px;width:1700px;border-color:var(--green);font-size:27px"><b class="gr">Farkım:</b> gerçek düzenek + gerçek veri · <b>hatta yazamayan</b> uç cihaz · <b>hiç görülmemiş gecede</b> test · kanıtların <b>tek tek</b> sınanması</div>`},

/* 4 */{id:'mimari',chap:'Mimari',
lines:[
"Mimari tek bir RS-485 hattı. Master dizüstü bilgisayar, yani SCADA. Üç STM32 slave: sıcaklık bir, pompa iki, tank üç.||Mimari tek bir R S dört yüz seksen beş hattı. Master dizüstü bilgisayar, yani Skada. Üç S T M otuz iki slave: sıcaklık bir, pompa iki, tank üç.",
"Hat 19200 baud, 8E1. Saldırgan ayrı bir Raspberry Pi 4. Bekçi de ayrı bir Raspberry Pi 4.||Hat on dokuz bin iki yüz baud, sekiz E bir. Saldırgan ayrı bir Raspberry Pay dört. Bekçi de ayrı bir Raspberry Pay dört.",
"En kritik nokta: bekçinin MAX485 çipinde DE ve RE uçları toprağa bağlı. Sürücü kalıcı kapalı; bekçi hatta fiziksel olarak yazamaz, yazılımı ele geçirilse bile.||En kritik nokta: bekçinin MAX dört yüz seksen beş çipinde D E ve R E uçları toprağa bağlı. Sürücü kalıcı kapalı. Bekçi hatta fiziksel olarak yazamaz, yazılımı ele geçirilse bile.",
"İki ESP32, pompa akışını ve tank seviyesini Wi-Fi ve MQTT ile ayrı kanaldan bildiriyor. Bu kanal modele girmiyor; ayrı bir kural katmanı.||İki E S P otuz iki, pompa akışını ve tank seviyesini Vay Fay ve M Q T T ile ayrı kanaldan bildiriyor. Bu kanal modele girmiyor, ayrı bir kural katmanı.",
"Soru gelebilir: neden iki Pi, tek Pi olmaz mı? Olmaz. Saldırgan ve bekçi aynı cihaz olsaydı bekçi kendi gönderdiğini bilirdi; test hileli olurdu.",
"Bir de: Pi'nin pini 3,3 volt, MAX485'in çıkışı 5 volt. Arada gerilim bölücü var, yoksa pin yanardı.||Bir de: Pay'ın pini üç virgül üç volt, MAX dört yüz seksen beşin çıkışı beş volt. Arada gerilim bölücü var, yoksa pin yanardı."],
html:`${T('Tek RS-485 hattı · bekçi yalnız dinler')}
${photo('mimari.png',110,190,900,605,0,'',"contain")}
${liste([[1,'⚙️ <b>19200 baud, 8E1</b> · master + 3 slave'],[2,'🔌 Bekçi MAX485: <b class="gr">DE = RE = GND</b> → <b>fiziksel olarak yazamaz</b>','var(--green)'],[3,'📡 2× ESP32 · Wi-Fi + MQTT · ayrı kural katmanı']],1060,200,760,25)}
${qa(4,'Neden iki Raspberry Pi?','Aynı cihaz olsaydı bekçi kendi gönderdiğini bilirdi → test hileli olurdu.',1060,520,760,23)}
<div class="abs card" data-s="5" data-a="p" style="left:1060px;top:740px;width:760px;font-size:23px;border-color:var(--orange)">⚡ 5 V → 3,3 V <b class="or">gerilim bölücü</b> (yoksa Pi pini yanar)</div>`},

/* 5 */{id:'donanim',chap:'Donanım ve plandan sapmalar',
lines:[
"Bunlar düzenekteki gerçek kartlar. Plandan iki sapma var ve bunları kendin söyle, jüri sormadan.",
"Bir: S1 için planlanan G071 kartının USB girişi arızalandı. Yerine ikinci bir F401RE koydun. Yani iki işlemci ailesi var: iki F4 ve bir L1.||Bir: S bir için planlanan G sıfır yetmiş bir kartının U S B girişi arızalandı. Yerine ikinci bir F dört yüz bir koydun. Yani iki işlemci ailesi var: iki F dört ve bir L bir.",
"İki: Pi 5 açılmadı; bekçi Pi 4 üzerinde çalışıyor.||İki: Pay beş açılmadı. Bekçi Pay dört üzerinde çalışıyor.",
"Hat testinde üç slave de iki yüzde iki yüz doğru cevap verdi, ortalama cevap süresi on üç virgül üç milisaniye.",
"Günlerce süren arızanın sebebi bozuk bir jumper kablosuydu. OpenOCD ile kartın yazmaçlarını okuyarak buldun. Bu, mühendislik süreci sorusunda güzel bir hikâye.||Günlerce süren arızanın sebebi bozuk bir jumper kablosuydu. Open O C D ile kartın yazmaçlarını okuyarak buldun. Bu, mühendislik süreci sorusunda güzel bir hikâye.",
"Neden STM32? Ucuz, endüstride yaygın ve gerçek bir PLC gibi register tutup Modbus cevabı verebiliyor.||Neden S T M otuz iki? Ucuz, endüstride yaygın, ve gerçek bir P L C gibi register tutup Modbus cevabı verebiliyor."],
html:`${T('Gerçek donanım')}
${photo('donanim.png',110,190,1050,535,0,'',"contain")}
${liste([[1,'🔁 G071 arızalı → <b>ikinci F401RE</b> (2 aile: F4×2 + L1)','var(--orange)'],[2,'🔁 Pi 5 açılmadı → bekçi <b>Pi 4</b>','var(--orange)'],[3,'✅ Hat testi <b class="gr">200/200 ×3</b>, ort. <b>13,3 ms</b>','var(--green)'],[4,'🔍 Arıza = bozuk jumper; <b>OpenOCD</b> ile yazmaç okuyarak bulundu']],1200,190,620,23)}
${qa(5,'Neden STM32?','Ucuz, endüstride yaygın; PLC gibi register tutup Modbus cevabı verir.',110,745,1710,23)}`},

/* 6 */{id:'video',chap:'Düzenek çalışırken',
lines:[
"Sunumda bu slaytta düzeneğin videosu var. Yaklaşık yirmi saniye, konuşmadan izlet ya da tek cümle söyle.",
"Normal trafikte bekçinin ışığı yeşil.",
"Saldırgan Pi saldırı gönderince ışık kırmızıya dönüyor. Ekran ve fiziksel ışık aynı anda.||Saldırgan Pay saldırı gönderince ışık kırmızıya dönüyor. Ekran ve fiziksel ışık aynı anda.",
"Jüri 'bu canlı mı' derse: video gerçek düzenekte çekildi. Paneldeki demo ise G3 gecesinin kaydının, Pi'de gerçek modelle, gerçek zaman damgalarıyla oynatılması. Kod yolu canlıyla aynı.||Jüri, bu canlı mı derse: video gerçek düzenekte çekildi. Paneldeki demo ise G üç gecesinin kaydının, Pay'da gerçek modelle, gerçek zaman damgalarıyla oynatılması. Kod yolu canlıyla aynı."],
html:`${T('Düzenek çalışırken')}
${photo('duzenek_normal.png',110,200,820,462,1,'🟢 Normal trafik')}
${photo('duzenek_saldiri.png',990,200,820,462,2,'🔴 Saldırı anında')}
${qa(3,'Bu demo canlı mı?','Video gerçek düzenekte. Panel demosu = G3 kaydı, Pi\'de gerçek modelle, gerçek zaman damgalarıyla oynatılıyor; kod yolu canlıyla aynı.',110,730,1700,23)}`},

/* 7 */{id:'veri',chap:'Veri seti ve etiketleme',
lines:[
"Hazır bir RS-485 saldırı veri seti yok, o yüzden veriyi kendin ürettin.||Hazır bir R S dört yüz seksen beş saldırı veri seti yok, o yüzden veriyi kendin ürettin.",
"Saldırgan Pi on dört saldırı ailesini çalışan hatta gönderiyor ve gönderdiği her çerçeveyi kaydediyor.||Saldırgan Pay on dört saldırı ailesini çalışan hatta gönderiyor ve gönderdiği her çerçeveyi kaydediyor.",
"Bekçinin gördüğü çerçeve aynı baytlarla ve en fazla altmış milisaniye farkla eşleşirse otomatik etiketleniyor. Elle etiket yok.",
"Saldırgan arada masum trafik de gönderiyor, buna N0 diyoruz. Böylece model 'bu cihaz konuşuyorsa saldırıdır' kestirmesini öğrenemiyor.||Saldırgan arada masum trafik de gönderiyor, buna N sıfır diyoruz. Böylece model, bu cihaz konuşuyorsa saldırıdır kestirmesini öğrenemiyor.",
"Üç gece: G1 yoğun, kırk yedi bin. G2 sakin, yirmi üç bin. G3 müdahaleli, yine yirmi üç bin. Toplam doksan üç bin altı yüz iki çerçeve.||Üç gece: G bir yoğun, kırk yedi bin. G iki sakin, yirmi üç bin. G üç müdahaleli, yine yirmi üç bin. Toplam doksan üç bin altı yüz iki çerçeve.",
"G1 ve G2 eğitim, G3 test. Model G3'ü hiç görmedi. Pencere sayıları: yedi bin kırk üç eğitim, bin yedi yüz altmış bir doğrulama, bin dört yüz otuz sekiz test.||G bir ve G iki eğitim, G üç test. Model G üçü hiç görmedi. Pencere sayıları: yedi bin kırk üç eğitim, bin yedi yüz altmış bir doğrulama, bin dört yüz otuz sekiz test.",
"Neden rastgele bölmedin? Pencereler örtüşüyor. Rastgele bölseydin aynı anın komşu pencereleri hem eğitime hem teste düşerdi; sonuç şişerdi. Buna veri sızıntısı denir."],
html:`${T('Veri: üç gece, otomatik etiket')}
<div class="abs" style="left:110px;top:195px;width:820px">
 <div data-s="1" class="card" style="font:500 21px Menlo,monospace;border-color:var(--red)"><b class="rd" style="font-family:sans-serif">saldırgan kaydı</b> t=12.403 · C2 · 02 05 00 00 …</div>
 <div data-s="2" class="card" style="font:500 21px Menlo,monospace;margin-top:12px;border-color:var(--green)"><b class="gr" style="font-family:sans-serif">bekçi kaydı</b> t=12.431 · 02 05 00 00 …</div>
 <div data-s="2" data-d=".8" data-a="p" style="margin-top:12px;font-size:26px;font-weight:800">aynı bayt + |Δt| ≤ 60 ms ⇒ <span class="rd">etiket: C2</span></div>
 <div data-s="3" data-a="p" class="card" style="margin-top:12px;font-size:24px;border-color:var(--green)">😇 <b class="gr">N0 masum trafik</b>: saldırgan cihaz da normal konuşur → model cihazı değil saldırıyı öğrenir</div>
</div>
<div class="abs" style="left:980px;top:195px;display:flex;gap:16px">
 ${[['G1','yoğun','47.281','var(--cyan)','EĞİTİM'],['G2','sakin','23.265','var(--cyan)','EĞİTİM'],['G3','müdahale','23.056','var(--orange)','TEST']].map((g,i)=>`<div data-s="4" data-a="p" data-d="${i*.5}" class="card" style="width:265px;text-align:center;border-color:${g[3]}"><div style="font-size:22px" class="mu">🌙 ${g[1]}</div><div style="font-size:48px;font-weight:900">${g[0]}</div><div style="font-size:28px;font-weight:800">${g[2]}</div><div data-s="5" class="chip" style="margin-top:8px;font-size:20px;background:${g[3]}22;color:${g[3]};border:1px solid ${g[3]}">${g[4]}</div></div>`).join('')}
</div>
<div class="abs" data-s="5" data-a="p" style="left:980px;top:470px;width:830px;font-size:24px" class="mu"><span class="mu">Pencere: </span><b>7043</b> eğitim · <b>1761</b> doğrulama · <b class="or">1438</b> test</div>
${qa(6,'Neden rastgele bölmedin?','Pencereler örtüşür; komşu pencereler hem eğitime hem teste düşer → sızıntı, şişkin sonuç. Gece bazlı bölme dürüst test.',980,530,830,23)}`},

/* 8 */{id:'tehdit',chap:'Tehdit modeli',
lines:[
"Tehdit modeli: saldırgan panoya küçük bir cihaz takmış ve protokolü biliyor.",
"On dört aile üç katmanda. Ağ katmanı: sel, sahte komut, tekrar oynatma gibi. Mesajın kendisi ya da ritmi tuhaf.",
"Fiziksel katman: mesaj kusursuz ama değer yalan. Yavaş kayma, sıçrama, donma, sapma, salınım.",
"Gizli katman: düşük ve yavaş saldırı, koordineli çok noktalı saldırı. Normale benzemek için tasarlandılar.",
"En zorları fiziksel ve gizli olanlar. Bu, sonuçlarda da görülüyor: hataların çoğu bu alt türlerin birbirine karışması.",
"Saldırılar yalnızca kendi izole test hattında çalıştırıldı. Etik soru gelirse bunu söyle."],
html:`${T('Tehdit modeli: 14 aile, 3 katman')}
<div class="abs" style="left:110px;top:200px;display:flex;gap:22px">
 <div class="card" data-s="1" data-a="p" style="width:540px;height:400px;border-color:var(--red)"><div style="font-size:32px;font-weight:900" class="rd">🌐 Ağ</div><div style="font-size:25px;margin-top:14px;line-height:1.6">sel (flood)<br>sahte komut<br>tekrar oynatma<br>sahte cevap …</div><div class="mu" style="font-size:21px;margin-top:10px">mesaj / ritim tuhaf</div></div>
 <div class="card" data-s="2" data-a="p" style="width:540px;height:400px;border-color:var(--orange)"><div style="font-size:32px;font-weight:900" class="or">🌡️ Fiziksel</div><div style="font-size:25px;margin-top:14px;line-height:1.6">yavaş kayma · sıçrama<br>donma · sapma<br>salınım</div><div class="mu" style="font-size:21px;margin-top:10px">mesaj kusursuz, değer yalan</div></div>
 <div class="card" data-s="3" data-a="p" style="width:540px;height:400px;border-color:var(--violet)"><div style="font-size:32px;font-weight:900" class="vi">🕵️ Gizli</div><div style="font-size:25px;margin-top:14px;line-height:1.6">X1 düşük ve yavaş<br>X2 koordineli</div><div class="mu" style="font-size:21px;margin-top:10px">normale benzemek için</div></div>
</div>
<div class="abs card" data-s="4" data-a="p" style="left:110px;top:630px;width:1665px;font-size:27px;border-color:var(--orange)">⚠️ En zor: <b class="or">fiziksel + gizli</b> → hataların çoğu alt türlerin karışması</div>
<div class="abs" data-s="5" data-a="p" style="left:110px;top:740px;font-size:25px"><span class="mu">🔒 Tüm saldırılar yalnız kendi izole test hattında</span></div>`},

/* 9 */{id:'oznitelik',chap:'Pencere ve kanıtlar',
lines:[
"Model ham baytı değil, her çerçeveden çıkarılan on iki sayıyı görüyor: yön, adres, fonksiyon kodu, uzunluk, CRC geçerli mi, sessizlik, ritim, register değeri gibi.||Model ham baytı değil, her çerçeveden çıkarılan on iki sayıyı görüyor: yön, adres, fonksiyon kodu, uzunluk, C R C geçerli mi, sessizlik, ritim, register değeri gibi.",
"Son altmış dört çerçeve bir pencere. Gerçek hatta bu yaklaşık bir virgül altı saniye.",
"Kanıtları dört grupta düşündün. K1 içerik, K2 zamanlama, K3 süreç fiziği yani register değeri mantıklı mı, K4 elektriksel iz.||Kanıtları dört grupta düşündün. K bir içerik, K iki zamanlama, K üç süreç fiziği yani register değeri mantıklı mı, K dört elektriksel iz.",
"Gerçek modelde ilk üçü var. K4 tasarlandı, F407 yazılımı derlendi ama ölçüm yapılmadı. Bunu net söyle.||Gerçek modelde ilk üçü var. K dört tasarlandı, F dört yüz yedi yazılımı derlendi ama ölçüm yapılmadı. Bunu net söyle.",
"Jüri 'pencere bir virgül altı saniye ise alarm nasıl iki yüz kırk iki milisaniyede geliyor' derse: karar her yeni çerçevede kayan pencereyle veriliyor. Birkaç saldırı çerçevesi pencereye girince karar değişiyor."],
html:`${T('1 çerçeve → 12 sayı · pencere = 64 çerçeve')}
<div class="abs" style="left:110px;top:200px;width:1700px">
 <div style="display:flex;gap:8px">${Array.from({length:24},(_,i)=>`<div data-s="1" data-d="${i*.04}" data-a="p" style="width:62px;height:56px;border-radius:8px;background:${i>=8?'#38bdf833':'#ffffff10'};border:1px solid ${i>=8?'var(--cyan)':'var(--line)'}"></div>`).join('')}</div>
 <div data-s="1" data-d="1.1" style="margin-top:8px;margin-left:${8*70}px;width:${16*70-8}px;border-top:3px solid var(--cyan);text-align:center;font-size:23px;padding-top:6px" class="cy">pencere = son 64 çerçeve ≈ 1,6 sn · her yeni çerçevede kayar</div>
</div>
<div class="abs card" data-s="0" style="left:110px;top:350px;width:700px;font-size:23px;line-height:1.55"><b>12 öznitelik</b><br><span class="mu">yön · adres · FC · uzunluk · CRC ok · sessizlik · ritim · register değeri …</span></div>
<div class="abs" style="left:860px;top:350px;width:950px;display:grid;grid-template-columns:1fr 1fr;gap:14px">
 ${[['K1 · İçerik','mesajın kendisi','var(--cyan)','✓ gerçek'],['K2 · Zamanlama','sessizlik, ritim','var(--green)','✓ gerçek'],['K3 · Süreç','register değeri mantıklı mı?','var(--orange)','✓ gerçek'],['K4 · Elektriksel iz','vericinin sinyal biçimi','var(--violet)','✗ ölçülmedi']].map((k,i)=>`<div data-s="${i<3?2:3}" data-a="p" data-d="${i<3?i*.4:0}" class="card" style="border-color:${k[2]};padding:14px 20px"><div style="font-size:26px;font-weight:900;color:${k[2]}">${k[0]}</div><div style="font-size:21px;margin-top:4px">${k[1]}</div><div style="font-size:20px;margin-top:4px;font-weight:800" class="${i<3?'gr':'rd'}">${k[3]}</div></div>`).join('')}
</div>
${qa(4,'Pencere 1,6 sn ise alarm nasıl 242 ms?','Karar her yeni çerçevede kayan pencereyle verilir; birkaç saldırı çerçevesi girince karar değişir.',110,640,1700,23)}`},

/* 10 */{id:'model',chap:'Model: CNN – BiGRU – dikkat',
lines:[
"Model üç parça. CNN: iki tane bir boyutlu evrişim, on ikiden otuz ikiye, otuz ikiden otuz ikiye; batch norm ve ReLU. Kısa desenleri yakalıyor: sel, ani boşluk.||Model üç parça. C N N: iki tane bir boyutlu evrişim, on ikiden otuz ikiye, otuz ikiden otuz ikiye. Batch norm ve Relu. Kısa desenleri yakalıyor: sel, ani boşluk.",
"BiGRU: çift yönlü GRU, her yönde otuz iki birim. Pencereyi baştan ve sondan okuyor: tekrar oynatma, yavaş kayma gibi zamana yayılan saldırılar.||Bay G R U: çift yönlü G R U, her yönde otuz iki birim. Pencereyi baştan ve sondan okuyor: tekrar oynatma, yavaş kayma gibi zamana yayılan saldırılar.",
"Dikkat katmanı hangi çerçevenin önemli olduğunu tartıyor; alarmın gerekçesi buradan çıkarılabilir. Sonra yüzde otuz dropout ve on beş sınıflı çıkış: on dört saldırı ve normal.||Dikkat katmanı hangi çerçevenin önemli olduğunu tartıyor. Alarmın gerekçesi buradan çıkarılabilir. Sonra yüzde otuz dropout, ve on beş sınıflı çıkış: on dört saldırı, ve normal.",
"Toplam on sekiz bin yüz yirmi sekiz parametre. Çoğu GRU'da: on iki bin altı yüz yetmiş iki. CNN dört bin dört yüz on altı.||Toplam on sekiz bin yüz yirmi sekiz parametre. Çoğu G R U'da: on iki bin altı yüz yetmiş iki. C N N dört bin dört yüz on altı.",
"Eğitim: Adam, öğrenme oranı sıfır virgül sıfır sıfır iki, sınıf ağırlıklı çapraz entropi, kırk epok. Doğrulamada Makro-F1'i en iyi olan epok saklandı.",
"Neden LSTM değil GRU? Daha az parametre, kısa pencerede benzer başarı. Neden Transformer yok? Altmış dört adımlık kısa pencere ve uç cihaz için ağır; denemedin, öyle söyle.||Neden L S T M değil G R U? Daha az parametre, kısa pencerede benzer başarı. Neden Transformer yok? Altmış dört adımlık kısa pencere ve uç cihaz için ağır. Denemedin, öyle söyle.",
"Model ONNX'e çevrildi; Pi'de PyTorch değil, hafif ONNX Runtime çalışıyor.||Model Onniks'e çevrildi. Pay'da PayTorç değil, hafif Onniks Rantaym çalışıyor."],
html:`${T('CNN → BiGRU → Dikkat · 18.128 parametre')}
<div class="abs" style="left:90px;top:195px;display:flex;align-items:center;gap:16px">
 <div data-s="0" class="card" style="width:190px;height:230px;text-align:center"><div style="font-size:24px;font-weight:800">Girdi</div><div class="mu" style="font-size:21px;margin-top:6px">64 × 12</div><div style="display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin-top:14px">${Array.from({length:30},()=>`<div style="height:16px;background:#38bdf833;border-radius:3px"></div>`).join('')}</div></div>
 <div data-s="0" style="font-size:40px" class="mu">→</div>
 <div data-s="0" data-a="p" class="card" style="width:300px;height:230px;border-color:var(--cyan);text-align:center"><div style="font-size:30px;font-weight:900" class="cy">CNN</div><div style="font-size:20px;margin-top:6px">Conv1d 12→32, 32→32<br>BN + ReLU</div><div class="mu" style="font-size:19px;margin-top:8px">kısa desen: sel, boşluk</div><div class="mono" style="font-size:19px;margin-top:6px">4.416</div></div>
 <div data-s="1" style="font-size:40px" class="mu">→</div>
 <div data-s="1" data-a="p" class="card" style="width:300px;height:230px;border-color:var(--green);text-align:center"><div style="font-size:30px;font-weight:900" class="gr">BiGRU ⇄</div><div style="font-size:20px;margin-top:6px">32 + 32 birim</div><div class="mu" style="font-size:19px;margin-top:8px">sıra: tekrar oynatma,<br>yavaş kayma</div><div class="mono" style="font-size:19px;margin-top:6px">12.672</div></div>
 <div data-s="2" style="font-size:40px" class="mu">→</div>
 <div data-s="2" data-a="p" class="card" style="width:270px;height:230px;border-color:var(--orange);text-align:center"><div style="font-size:30px;font-weight:900" class="or">Dikkat</div><div style="display:flex;gap:5px;justify-content:center;align-items:flex-end;height:70px;margin-top:10px">${[20,35,15,70,90,30,18].map(h=>`<div style="width:15px;height:${h}%;background:#f59e0b;border-radius:3px"></div>`).join('')}</div><div class="mu" style="font-size:19px;margin-top:6px">hangi çerçeve önemli?</div><div class="mono" style="font-size:19px;margin-top:4px">65</div></div>
 <div data-s="2" style="font-size:40px" class="mu">→</div>
 <div data-s="2" data-d=".6" data-a="p" class="card" style="width:210px;height:230px;text-align:center"><div style="font-size:28px;font-weight:900">15 sınıf</div><div class="mu" style="font-size:19px;margin-top:8px">14 saldırı<br>+ normal</div><div style="font-size:18px;margin-top:8px">dropout 0,3</div><div class="mono" style="font-size:19px;margin-top:4px">975</div></div>
</div>
<div class="abs card" data-s="4" data-a="p" style="left:90px;top:460px;width:820px;font-size:23px;line-height:1.5">🏋️ <b>Adam</b> lr 0,002 · wd 0,0001 · <b>sınıf ağırlıklı CE</b> · 40 epok · en iyi doğrulama Makro-F1 epoğu</div>
<div class="abs card" data-s="6" data-a="p" style="left:90px;top:620px;width:820px;font-size:23px;border-color:var(--cyan)">📦 PyTorch → <b class="cy">ONNX</b> → Pi'de ONNX Runtime</div>
${qa(5,'Neden GRU, neden Transformer değil?','GRU: LSTM\'den az parametre, kısa pencerede yeterli. Transformer: 64 adım + uç cihaz için ağır; denemedim.',960,460,860,23)}`},

/* 11 */{id:'sonuc',chap:'Ana sonuçlar',
lines:[
"Şimdi en önemli slayt. Bütün sayılar modelin hiç görmediği G3 gecesinden.||Şimdi en önemli slayt. Bütün sayılar modelin hiç görmediği G üç gecesinden.",
"Saldırı pencerelerinin yüzde doksan beş virgül beşi yakalanıyor.",
"On beş sınıfı ayırma ölçütü Makro-F1 sıfır virgül yedi yüz altmış bir. İkili F1 sıfır virgül dokuz yüz elli iki.||On beş sınıfı ayırma ölçütü Makro F bir, sıfır virgül yedi yüz altmış bir. İkili F bir, sıfır virgül dokuz yüz elli iki.",
"Yanlış alarm oranı sıfır virgül yüz elli altı. Doğruluk sıfır virgül yedi yüz doksan altı.",
"Makro-F1'de RandomForest sıfır virgül altı yüz altmış yedi, XGBoost sıfır virgül altı yüz on iki. Derin model ikisini de geçiyor.||Makro F birde Random Forest sıfır virgül altı yüz altmış yedi, Ekstrim Gradyan Boost sıfır virgül altı yüz on iki. Derin model ikisini de geçiyor.",
"Dürüst kısım: ikili tespitte RandomForest ile başa başsın, XGBoost daha az yanlış alarm veriyor. Derin modelin farkı alt türleri ayırmada.||Dürüst kısım: ikili tespitte Random Forest ile başa başsın, Ekstrim Gradyan Boost daha az yanlış alarm veriyor. Derin modelin farkı alt türleri ayırmada."],
html:`${T('Ana sonuçlar · hiç görülmemiş G3 gecesi')}
${etiket('GERÇEK',0,110,190)}
${stat(1,'%95,5','saldırı yakalama','var(--green)',110,250,400)}
${stat(2,'0,761','Makro-F1 (15 sınıf)','var(--cyan)',530,250,400)}
${stat(2,'0,952','ikili F1','var(--cyan)',950,250,400,.6)}
${stat(3,'0,156','yanlış alarm oranı','var(--orange)',1370,250,440)}
<div class="abs" data-s="4" style="left:110px;top:470px;font-size:26px;font-weight:800">Makro-F1 karşılaştırması</div>
${bars([['CNN–BiGRU–dikkat',0.761,'var(--cyan)','0,761',1],['Random Forest',0.667,'#64748b','0,667'],['XGBoost',0.612,'#64748b','0,612']],110,510,960,4,1,300)}
<div class="abs card" data-s="5" data-a="p" style="left:1120px;top:480px;width:690px;font-size:24px;line-height:1.45;border-color:var(--orange)">⚖️ <b class="or">Dürüst not</b><br>İkili tespitte RF ile başa baş (3 tohum F1: 0,944 vs 0,944). XGBoost daha az yanlış alarm.<br><b>Fark: alt türleri ayırmada.</b></div>`},

/* 12 */{id:'sorular1',chap:'Sonuç soruları',
lines:[
"Sonuçlardan sonra gelecek soruları hazırlayalım. Birincisi: sıfır virgül dokuz yüz elli iki mi, sıfır virgül dokuz yüz kırk dört mü?",
"Sıfır virgül dokuz yüz elli iki ana model, G3'te tek ölçüm. Sıfır virgül dokuz yüz kırk dört üç tohum ortalaması; tabanlarla kıyas ve ablasyon için.||Sıfır virgül dokuz yüz elli iki ana model, G üçte tek ölçüm. Sıfır virgül dokuz yüz kırk dört, üç tohum ortalaması. Tabanlarla kıyas ve ablasyon için.",
"İkinci soru: test setinin çoğu saldırı, ikili F1 şişkin değil mi? Evet, haklı. Bin yetmiş dokuz saldırı, üç yüz elli dokuz normal pencere.",
"Her şeye saldırı diyen bir model bile ikili F1'de yaklaşık sıfır virgül seksen altı alırdı. Bu yüzden yanlış alarmı ve Makro-F1'i ayrıca veriyorsun.||Her şeye saldırı diyen bir model bile ikili F birde yaklaşık sıfır virgül seksen altı alırdı. Bu yüzden yanlış alarmı ve Makro F biri ayrıca veriyorsun.",
"Üçüncü soru: derin öğrenmeye gerek var mıydı? Saldırı var-yok için RandomForest yeterli olabilir. Ama hangi saldırı sorusunda, yani on beş sınıfta, derin model açık ara önde.||Üçüncü soru: derin öğrenmeye gerek var mıydı? Saldırı var yok için Random Forest yeterli olabilir. Ama hangi saldırı sorusunda, yani on beş sınıfta, derin model açık ara önde."],
html:`${T('Sonuç soruları')}
${qa(0,'0,952 mi, 0,944 mü?','0,952 = ana model, G3\'te tek ölçüm. 0,944 ± 0,006 = 3 tohum ortalaması (taban kıyası, ablasyon).',110,200,1700,25)}
${qa(2,'Test seti saldırı ağırlıklı, ikili F1 şişkin değil mi?','Evet: 1.079 saldırı + 359 normal pencere. Hepsine "saldırı" diyen model bile ≈ 0,86 alırdı → bu yüzden yanlış alarm ve Makro-F1 ayrıca veriliyor.',110,420,1700,25)}
${qa(4,'Derin öğrenmeye gerek var mıydı?','Var/yok için RF yeterli olabilir; "hangi saldırı?" (15 sınıf) sorusunda derin model önde: 0,761 vs 0,667.',110,660,1700,25)}`},

/* 13 */{id:'esik',chap:'Yanlış alarm ve karar eşiği',
lines:[
"Yanlış alarm hikâyesi. Eşiksiz modelde yanlış alarm yüzde otuz altı virgül beşti; çok yüksekti.",
"Normal sınıfın puanına bir karar eşiği eklendi, b eşittir sıfır virgül yetmiş beş. Bu eşik sadece G1 ve G2 doğrulama verisinde seçildi.||Normal sınıfın puanına bir karar eşiği eklendi, b eşittir sıfır virgül yetmiş beş. Bu eşik sadece G bir ve G iki doğrulama verisinde seçildi.",
"Sonuç: yanlış alarm yüzde on beş virgül altıya indi. Normal pencereleri doğru tanıma sıfır virgül altı yüz otuz beşten sıfır virgül sekiz yüz kırk dörde çıktı.",
"Bedeli var: saldırı yakalama sıfır virgül dokuz yüz doksan birden sıfır virgül dokuz yüz elli beşe düştü. Bu bir takas.",
"Jüri 'eşiği teste bakarak mı seçtin' derse: hayır. G3'ü yalnızca bir kez ölçtün.",
"Hatta doğrulamada daha iyi görünen bir eğitim reçetesi denedin: doğrulamada sıfır virgül sekiz yüz altmış bir, ama G3'te sıfır virgül yedi yüz elli. Mevcut modeli geçemedi, o yüzden tutmadın. Bu, test protokolünün işe yaradığını gösteriyor.||Hatta doğrulamada daha iyi görünen bir eğitim reçetesi denedin: doğrulamada sıfır virgül sekiz yüz altmış bir, ama G üçte sıfır virgül yedi yüz elli. Mevcut modeli geçemedi, o yüzden tutmadın. Bu, test protokolünün işe yaradığını gösteriyor."],
html:`${T('Karar eşiği: yanlış alarm ↓, bedeli yakalama ↓')}
${etiket('GERÇEK',0,110,190)}
<div class="abs" style="left:110px;top:250px;width:900px">
 ${[['Yanlış alarm',0.365,0.156,'var(--orange)',0,2],['Normal tanıma',0.635,0.844,'var(--green)',2,2],['Saldırı yakalama',0.991,0.955,'var(--cyan)',3,3]].map((r,i)=>`<div data-s="${r[4]}" style="margin-bottom:26px"><div style="font-size:26px;font-weight:800">${r[0]}</div>
  <div style="display:flex;align-items:center;gap:12px;margin-top:8px"><div style="width:130px;font-size:21px" class="mu">eşiksiz</div><div style="flex:1;height:30px;position:relative"><div data-s="${r[4]}" data-a="x" style="transform-origin:left;position:absolute;inset:0;width:${r[1]*85}%;background:#64748b;border-radius:0 6px 6px 0"></div><div style="position:absolute;left:calc(${r[1]*85}% + 10px);font-size:24px;font-weight:800">${r[1].toFixed(3).replace('.',',')}</div></div></div>
  <div style="display:flex;align-items:center;gap:12px;margin-top:6px"><div style="width:130px;font-size:21px" class="mu">b = 0,75</div><div style="flex:1;height:30px;position:relative"><div data-s="${r[5]}" data-d=".5" data-a="x" style="transform-origin:left;position:absolute;inset:0;width:${r[2]*85}%;background:${r[3]};border-radius:0 6px 6px 0"></div><div data-s="${r[5]}" data-d=".5" style="position:absolute;left:calc(${r[2]*85}% + 10px);font-size:24px;font-weight:800">${r[2].toFixed(3).replace('.',',')}</div></div></div></div>`).join('')}
</div>
<div class="abs card" data-s="1" data-a="p" style="left:1060px;top:250px;width:750px;font-size:24px;border-color:var(--cyan)">🎚️ Eşik <b>b = 0,75</b> yalnız <b>G1+G2 doğrulamasında</b> seçildi; G3 bir kez ölçüldü</div>
${qa(4,'Eşiği teste bakarak mı seçtin?','Hayır. Doğrulamada en iyi reçete (0,861) G3\'te 0,750 kaldı → mevcut model (0,761) korundu. Protokol işe yaradı.',1060,420,750,23)}`},

/* 14 */{id:'hata',chap:'Hata analizi',
lines:[
"Hata analizi, jürinin sevdiği bir konu. G3'te bin yetmiş dokuz saldırı penceresi var.",
"Sekiz yüz kırk biri tamamen doğru. Yüz otuz biri aynı katmanda yanlış alt tür. Elli sekizi farklı katmana gitmiş.",
"Sadece kırk dokuzu kaçırılmış, yani normal sanılmış. Bu yüzde dört virgül beş.",
"Hataların yüzde yetmiş dokuzu sadece alt tür karışması. Model 'saldırı var' diyor ama türünü şaşırıyor. Operatör için alarm yine çalıyor.",
"Yanlış alarmlar ise çoğunlukla X1, yani düşük ve yavaş sınıfına gidiyordu. Bu sınıf zaten normale benzemek için tasarlandı; eşiksiz modelde yüz otuz bir yanlış alarmın yüz on altısı X1'di.||Yanlış alarmlar ise çoğunlukla X bir, yani düşük ve yavaş sınıfına gidiyordu. Bu sınıf zaten normale benzemek için tasarlandı. Eşiksiz modelde yüz otuz bir yanlış alarmın yüz on altısı X birdi."],
html:`${T('Hata analizi: 1.079 saldırı penceresi')}
${etiket('GERÇEK',0,110,190)}
<div class="abs" style="left:110px;top:260px;width:1700px;height:90px;display:flex;border-radius:12px;overflow:hidden">
 ${[[841,'var(--green)','841 doğru',1],[131,'var(--cyan)','131 aynı katman',1],[58,'var(--orange)','58',1],[49,'var(--red)','49',2]].map(r=>`<div data-s="${r[3]}" data-a="i" style="width:${r[0]/1079*100}%;background:${r[1]};display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:900;color:#04121f;border-right:2px solid var(--bg)">${r[2]}</div>`).join('')}
</div>
<div class="abs" data-s="1" style="left:110px;top:365px;font-size:22px" class="mu"><span class="gr">■</span> doğru &nbsp; <span class="cy">■</span> aynı katmanda yanlış alt tür &nbsp; <span class="or">■</span> farklı katman &nbsp; <span class="rd">■</span> kaçırıldı</div>
${stat(2,'%4,5','kaçırılan saldırı (49)','var(--red)',110,430,520)}
${stat(3,'%79','hataların alt tür karışması','var(--cyan)',660,430,560)}
<div class="abs card" data-s="4" data-a="p" style="left:1250px;top:430px;width:560px;font-size:23px;line-height:1.45;border-color:var(--violet)">🕵️ Yanlış alarmlar çoğunlukla → <b class="vi">X1 düşük-yavaş</b><br><span class="mu">eşiksiz modelde 131'in 116'sı</span></div>
<div class="abs card" data-s="3" data-a="p" style="left:110px;top:650px;width:1700px;font-size:26px;border-color:var(--green)">✅ Alt tür karışsa bile <b class="gr">alarm çalıyor</b>: operatör için asıl önemli olan saldırının fark edilmesi</div>`},

/* 15 */{id:'pi',chap:'Uçta çalışma: Raspberry Pi 4',
lines:[
"Uçta performans. Pi 4'te ONNX ile model pencere başına sıfır virgül yetmiş dört milisaniye; yüzde doksan beşlik dilim sıfır virgül seksen iki.||Uçta performans. Pay dörtte Onniks ile model pencere başına sıfır virgül yetmiş dört milisaniye. Yüzde doksan beşlik dilim sıfır virgül seksen iki.",
"Canlı işleme, yani çerçeveyi okuyup öznitelik çıkarıp karar vermek, ortalama bir virgül doksan dokuz milisaniye.",
"Hatta çerçeveler yaklaşık altmış milisaniyede bir geliyor. Yani cihaz, gereken hızın çok üstünde.",
"Alarm gecikmesi: kırk iki atakta hiç kaçırma yok. Ortalama iki yüz kırk iki milisaniye, yüzde doksan beşi bir saniyenin altında.",
"Bilinen bir sınır: Pi'nin seri portu baytları biriktirip toplu veriyor. Bu yüzden slave'in cevap süresini ölçemedin. Hassas zamanlama F407 gözüyle gelecek.||Bilinen bir sınır: Pay'ın seri portu baytları biriktirip toplu veriyor. Bu yüzden slave'in cevap süresini ölçemedin. Hassas zamanlama F dört yüz yedi gözüyle gelecek."],
html:`${T('Raspberry Pi 4 üzerinde gerçek ölçüm')}
${etiket('GERÇEK',0,110,190)}
${stat(0,'0,74 ms','ONNX çıkarım / pencere (p95 0,82)','var(--cyan)',110,250,540)}
${stat(1,'1,99 ms','canlı işleme ort. (p95 4,25)','var(--cyan)',690,250,540)}
${stat(2,'~62 ms','iki istek arası (hat ritmi)','var(--muted)',1270,250,540)}
${stat(3,'42 / 42','atakta alarm · kaçırma 0','var(--green)',110,470,540)}
${stat(3,'242 ms','ortalama alarm gecikmesi','var(--green)',690,470,540,.5)}
${stat(3,'%95 < 1 sn','p95 882 ms','var(--green)',1270,470,540,1)}
<div class="abs card" data-s="4" data-a="p" style="left:110px;top:690px;width:1700px;font-size:25px;border-color:var(--orange)">⚠️ Sınır: Pi UART baytları FIFO'da biriktirip toplu veriyor → <b class="or">slave dönüş süresi ölçülemedi</b> · çözüm: F407 göz (ADC)</div>`},

/* 16 */{id:'ablasyon',chap:'Ablasyon: hangi kanıt ne katıyor?',
lines:[
"İkinci araştırma sorusu: ablasyon. Her kanıtı çıkarıp modeli sıfırdan, üç tohumla yeniden eğittin.",
"Gerçek veride tam model Makro-F1 sıfır virgül yedi yüz kırk altı. Zamanlama çıkarılınca sıfır virgül yedi yüz on sekiz; en büyük düşüş bu.||Gerçek veride tam model Makro F bir, sıfır virgül yedi yüz kırk altı. Zamanlama çıkarılınca sıfır virgül yedi yüz on sekiz. En büyük düşüş bu.",
"Yanlış alarmı en çok içerik ve register değeri bastırıyor. Çıkarılınca sıfır virgül iki yüz on yediden, sıfır virgül üç yüz otuz bir ve sıfır virgül üç yüz kırk sekize çıkıyor.",
"Dürüst not: farklar küçük, kısmen tohum gürültüsü içinde. Bunu sen söyle.",
"Sentetik veride ise en belirleyici kanıt içerik; çıkarınca sıfır virgül dört yüz seksen birden sıfır virgül dört yüz yediye düşüyor.||Sentetik veride ise en belirleyici kanıt içerik. Çıkarınca sıfır virgül dört yüz seksen birden sıfır virgül dört yüz yediye düşüyor.",
"Üçüncü soru, cihaz ezberi, yalnız sentetikte sınandı: elektriksel iz modele verilince görülmemiş cihazda başarı sıfır virgül beş yüz otuz dokuzdan sıfır virgül iki yüz seksen sekize düştü. Bu yüzden iz modele girmiyor, ayrı bir beyaz liste olarak öneriliyor.||Üçüncü soru, cihaz ezberi, yalnız sentetikte sınandı: elektriksel iz modele verilince görülmemiş cihazda başarı sıfır virgül beş yüz otuz dokuzdan sıfır virgül iki yüz seksen sekize düştü. Bu yüzden iz modele girmiyor, ayrı bir beyaz liste olarak öneriliyor."],
html:`${T('Ablasyon: her kanıtı çıkar, yeniden eğit (3 tohum)')}
${etiket('GERÇEK',0,110,190)}
<div class="abs card" data-s="1" style="left:110px;top:250px;width:1000px;padding:20px 26px">
 <table style="width:100%;font-size:27px;border-collapse:collapse">
  <tr class="mu" style="font-size:22px"><td>Model</td><td style="text-align:right">Makro-F1</td><td style="text-align:right">Yanlış alarm</td></tr>
  ${[['Tam (K1+K2+K3)','0,746','0,217','',1],['− K1 içerik','0,730','0,331','or',2],['− K2 zamanlama','0,718','0,268','rd',1],['− K3 register','0,734','0,348','or',2]].map(r=>`<tr data-s="${r[4]}" style="border-top:1px solid var(--line);height:62px"><td style="font-weight:700">${r[0]}</td><td style="text-align:right;font-weight:800" class="${r[0].includes('K2')?'rd':''}">${r[1]}</td><td style="text-align:right;font-weight:800" class="${r[3]=='or'?'or':''}">${r[2]}</td></tr>`).join('')}
 </table>
 <div data-s="3" class="mu" style="font-size:21px;margin-top:10px">Farklar küçük; kısmen tohum gürültüsü içinde · K4 ölçülmedi</div>
</div>
${etiket('SENTETİK',4,1160,190)}
<div class="abs card" data-s="4" data-a="p" style="left:1160px;top:250px;width:650px;font-size:24px;line-height:1.5;border-color:var(--orange)">En belirleyici: <b>K1 içerik</b><br>tam 0,481 → −K1 <b class="or">0,407</b></div>
<div class="abs card" data-s="5" data-a="p" style="left:1160px;top:420px;width:650px;font-size:23px;line-height:1.5;border-color:var(--orange)">🧪 <b>S3 cihaz ezberi</b>: K4 modele girince görülmemiş cihazda <b>0,539 → 0,288</b><br>⇒ K4 = <b class="gr">ayrı beyaz liste</b></div>`},

/* 17 */{id:'ek',chap:'Kablosuz kanal, 6G, federe öğrenme',
lines:[
"Ek kanallar. Kablosuz kanalda yirmi dört Aralık'ta gerçek donanımda sahte akış yayını denedin: on iki sahte yayının on ikisi yakalandı, yanlış alarm sıfır, ilk alarm yaklaşık iki yüz seksen bir milisaniye.",
"Mantık: Modbus 'pompa kapalı' diyor ama ESP32 akış görüyorsa, iki kanal çelişiyor; bu bir kural katmanı.||Mantık: Modbus, pompa kapalı diyor ama E S P otuz iki akış görüyorsa, iki kanal çelişiyor. Bu bir kural katmanı.",
"6G sorusu kesin gelir. 'Altı G kullandım' deme. Uçta yapay zekâ gerçek ölçüm. Federe öğrenme sentetik veride. Ağ dilimi yalnızca simülasyon.",
"Federe öğrenme sentetikte merkezî eğitime denk: sıfır virgül beş yüz elli bire karşı sıfır virgül beş yüz kırk iki. Yani 'daha iyi' değil, 'denk ve veri paylaşmadan' de.",
"Bir de dil modeli sorulursa: eklenecekse gizlilik gereği bulutta değil, yerelde çalışan bir model, örneğin Ollama.||Bir de dil modeli sorulursa: eklenecekse gizlilik gereği bulutta değil, yerelde çalışan bir model, örneğin Olama."],
html:`${T('Ek kanallar ve 6G bağlamı')}
${etiket('GERÇEK',0,110,190)}
${stat(0,'12 / 12','sahte akış yayını yakalandı','var(--green)',110,250,420)}
${stat(0,'0','yanlış alarm','var(--green)',550,250,300,.4)}
${stat(0,'~281 ms','ilk alarm','var(--green)',870,250,340,.8)}
<div class="abs card" data-s="1" data-a="p" style="left:1250px;top:250px;width:560px;font-size:23px;line-height:1.45;border-color:var(--cyan)">🔁 Modbus "pompa kapalı" ↔ ESP32 "akış var" → <b class="cy">çelişki = alarm</b> (kural)</div>
<div class="abs" style="left:110px;top:480px;display:flex;gap:18px">
 ${[['Uçta YZ','gerçek ölçüm','var(--green)'],['Federe öğrenme','sentetik · 0,551 ≈ 0,542','var(--orange)'],['Ağ dilimi','yalnız simülasyon','var(--muted)']].map((k,i)=>`<div class="card" data-s="${i==1?3:2}" data-d="${i*.4}" data-a="p" style="width:540px;border-color:${k[2]}"><div style="font-size:28px;font-weight:900;color:${k[2]}">${k[0]}</div><div style="font-size:23px;margin-top:6px">${k[1]}</div></div>`).join('')}
</div>
${qa(2,'6G kullandın mı?','Hayır. Uçta YZ gerçek; federe sentetik ve merkezîye denk (daha iyi değil); ağ dilimi simülasyon.',110,640,1150,23)}
<div class="abs card" data-s="4" data-a="p" style="left:1290px;top:640px;width:520px;font-size:23px;border-color:var(--violet)">🤖 LLM eklenirse: <b class="vi">yerel</b> (Ollama), bulut değil</div>`},

/* 18 */{id:'sinir',chap:'Sınırlılıklar ve gelecek çalışma',
lines:[
"Sınırlılıkları kendin söyle; jüri bunu olgunluk olarak görür. Laboratuvar ölçeği: tek hat, üç gece.",
"Yanlış alarm hâlâ yüksek, yüzde on beş virgül altı. Sahte cevap alt türleri zor.",
"Slave dönüş süresi ölçülemedi, elektriksel iz ölçülmedi.",
"Gelecek çalışma: F407 gözüyle elektriksel izi gerçekten ölçmek.||Gelecek çalışma: F dört yüz yedi gözüyle elektriksel izi gerçekten ölçmek.",
"Yanlış alarmı ardışık pencere oylamasıyla düşürmek, yani birkaç pencere üst üste saldırı derse alarm vermek.",
"Kablosuz kanalı modele kanıt olarak katmak; farklı günlerde, birden çok saldırgan cihazla daha uzun kayıt almak."],
html:`${T('Sınırlılıklar → gelecek çalışma')}
${liste([[0,'🧪 Laboratuvar ölçeği: <b>tek hat, üç gece</b>','var(--orange)'],[1,'🚨 Yanlış alarm hâlâ yüksek (<b>0,156</b>)','var(--orange)'],[1,'🔀 Sahte cevap alt türleri zor','var(--orange)'],[2,'⏱️ Slave dönüş süresi ölçülemedi (Pi UART)','var(--orange)'],[2,'⚡ Elektriksel iz (K4) ölçülmedi','var(--orange)']],110,200,820,25)}
${liste([[3,'🔬 <b>F407 göz</b> ile elektriksel iz ölçümü','var(--green)'],[4,'🗳️ Ardışık pencere <b>oylaması</b> → yanlış alarm ↓','var(--green)'],[5,'📡 Kablosuz kanalı modele kanıt olarak kat','var(--green)'],[5,'📅 Farklı günler, çok saldırgan, uzun kayıt','var(--green)']],990,200,820,25)}`},

/* 19 */{id:'ezber',chap:'Ezber kartı',
lines:[
"Son olarak ezber kartı. Bunları uykunda söyleyebilmelisin.",
"Yakalama yüzde doksan beş virgül beş. Makro-F1 sıfır virgül yedi yüz altmış bir. Yanlış alarm sıfır virgül yüz elli altı. Kaçırılan yüzde dört virgül beş.||Yakalama yüzde doksan beş virgül beş. Makro F bir, sıfır virgül yedi yüz altmış bir. Yanlış alarm sıfır virgül yüz elli altı. Kaçırılan yüzde dört virgül beş.",
"On sekiz bin yüz yirmi sekiz parametre. Pi'de sıfır virgül yetmiş dört milisaniye. Kırk iki atağın hepsinde alarm, yüzde doksan beşi bir saniyenin altında.||On sekiz bin yüz yirmi sekiz parametre. Pay'da sıfır virgül yetmiş dört milisaniye. Kırk iki atağın hepsinde alarm, yüzde doksan beşi bir saniyenin altında.",
"Üç gece, doksan üç bin altı yüz iki çerçeve, on dört saldırı ailesi. G1 ve G2 eğitim, G3 test.||Üç gece, doksan üç bin altı yüz iki çerçeve, on dört saldırı ailesi. G bir ve G iki eğitim, G üç test.",
"Kapanış cümlen: hatta yazamayan, düşük maliyetli bir uç cihaz, hiç görmediği bir gecede saldırıların yüzde doksan beş virgül beşini yakaladı ve veri tesisten çıkmadı. Teşekkür ederim.",
"Bu kadar. Sakin ol, yavaş konuş, bilmediğini dürüstçe söyle. Bol şans!"],
html:`${T('🧠 Ezber kartı')}
<div class="abs" style="left:110px;top:200px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px;width:1700px">
 ${[['%95,5','yakalama','var(--green)',1],['0,761','Makro-F1','var(--cyan)',1],['0,156','yanlış alarm','var(--orange)',1],['%4,5','kaçırılan','var(--red)',1],['18.128','parametre','var(--violet)',2],['0,74 ms','Pi 4 çıkarım','var(--cyan)',2],['42/42','atakta alarm','var(--green)',2],['%95 < 1 sn','alarm gecikmesi','var(--green)',2],['3 gece','G1+G2 eğitim · G3 test','var(--cyan)',3],['93.602','çerçeve','var(--cyan)',3],['14','saldırı ailesi + N0','var(--red)',3],['RF 0,667','XGB 0,612','#94a3b8',3]].map((k,i)=>`<div class="card" data-s="${k[3]}" data-d="${(i%4)*.25}" data-a="p" style="text-align:center;border-color:${k[2]};padding:16px"><div style="font-size:44px;font-weight:900;color:${k[2]}">${k[0]}</div><div class="mu" style="font-size:21px">${k[1]}</div></div>`).join('')}
</div>
<div class="abs card" data-s="4" data-a="p" style="left:110px;top:690px;width:1700px;font-size:26px;border-color:var(--green);text-align:center">🎤 "Hatta yazamayan, düşük maliyetli bir uç cihaz, hiç görmediği gecede saldırıların <b class="gr">%95,5</b>'ini yakaladı; veri tesisten çıkmadı."</div>`}
];
if(typeof module!=='undefined')module.exports=SAHNELER;
