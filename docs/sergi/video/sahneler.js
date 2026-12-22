// Sergi anlatım videosu: sahne tanımları.
// lines: "altyazı||seslendirme" (seslendirme yoksa altyazı okunur). data-s = hangi satırda görünür.
// Sayılar: gerçek = docs/model/sonuclar/gercek/{sonuc,pi_olcum}.json, sentetik = docs/model/sonuclar/*.
const G='img/';
const dot=(path,dur,color,ph,s,d)=>`<div data-s="${s}" data-a="i" ${d?`data-d="${d}"`:''}><div class="dot" style="offset-path:path('${path}');animation:mv ${dur}s linear ${(-ph*dur).toFixed(2)}s infinite;background:${color};color:${color}"></div></div>`;
const shot=(path,dur,color,s,d,lbl)=>`<div data-s="${s}" data-a="i" ${d?`data-d="${d}"`:''}><div data-s="${s}" ${d?`data-d="${d}"`:''} data-a="mvOnce ${dur}s ease-in-out" class="dot" style="offset-path:path('${path}');background:${color};color:${color};width:${lbl?'auto':'18px'};height:${lbl?'auto':'18px'};${lbl?'padding:6px 14px;border-radius:10px;font:700 22px Menlo,monospace;color:#04121f;box-shadow:0 0 18px '+color:''}">${lbl||''}</div></div>`;
const box=(x,y,w,h,title,sub,col,s,d,extra='')=>`<div class="abs card" data-s="${s}" ${d!=null?`data-d="${d}"`:''} style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-color:${col||'var(--line)'};${extra}"><div style="font-size:28px;font-weight:800;color:${col||'var(--text)'}">${title}</div>${sub?`<div style="font-size:21px;color:var(--muted);margin-top:6px;line-height:1.3">${sub}</div>`:''}</div>`;
const photo=(src,x,y,w,h,s,d,cap,pos)=>`<div class="abs" data-s="${s}" data-a="p" ${d!=null?`data-d="${d}"`:''} style="left:${x}px;top:${y}px;width:${w}px"><div class="photo" style="height:${h}px"><img src="${G}${src}" ${pos?`style="object-position:${pos}"`:''}></div>${cap?`<div style="font-size:22px;font-weight:700;margin-top:8px;text-align:center">${cap}</div>`:''}</div>`;
const ders=(t,s,d)=>`<div class="abs" data-s="${s}" data-a="p" ${d!=null?`data-d="${d}"`:''} style="right:56px;top:96px;background:#a78bfa22;border:1.5px solid var(--violet);color:var(--violet);border-radius:999px;padding:8px 22px;font-size:24px;font-weight:800">📚 ${t}</div>`;
const etiket=(t,s,d)=>{const g=t==='GERÇEK';return `<span class="chip" data-s="${s}" data-a="p" ${d!=null?`data-d="${d}"`:''} style="font-size:22px;letter-spacing:2px;background:${g?'#22c55e22':'#f59e0b22'};color:${g?'var(--green)':'var(--orange)'};border:1.5px solid ${g?'var(--green)':'var(--orange)'}">${g?'GERÇEK DONANIM':'SENTETİK VERİ'}</span>`};
// yatay çubuk: satırlar [etiket, değer, renk, gösterilecek metin], en fazla mx
const bars=(rows,x,y,w,s,mx,lw=330,rh=64)=>`<div class="abs" style="left:${x}px;top:${y}px;width:${w}px">${rows.map((r,i)=>`
 <div data-s="${Array.isArray(s)?s[i]:s}" data-d="${Array.isArray(s)?0:i*.35}" style="display:flex;align-items:center;height:${rh}px;gap:16px">
  <div style="width:${lw}px;text-align:right;font-size:26px;font-weight:${r[4]?800:500}">${r[0]}</div>
  <div style="flex:1;height:34px;position:relative"><div data-s="${Array.isArray(s)?s[i]:s}" data-d="${(Array.isArray(s)?0:i*.35)+.2}" data-a="x" style="transform-origin:left;position:absolute;left:0;top:0;bottom:0;width:${(r[1]/mx*100).toFixed(1)}%;background:${r[2]};border-radius:0 6px 6px 0"></div>
   <div style="position:absolute;left:calc(${(r[1]/mx*100).toFixed(1)}% + 14px);top:-2px;font-size:28px;font-weight:800">${r[3]}</div></div>
 </div>`).join('')}</div>`;

const SAHNELER=[
/* 1 */{id:'acilis',chap:'Giriş',
lines:[
"Merhaba! Ben Abdulkadir Elaldı. Bu videoda bitirme projemi baştan sona anlatıyorum.",
"Projenin adı: Hibrit SCADA/IIoT ağları için uçta çalışan, derin öğrenme tabanlı Modbus RTU saldırı tespit ağ geçidi.||Projenin adı: Hibrit Skada ve endüstriyel nesnelerin interneti ağları için, uçta çalışan, derin öğrenme tabanlı, Modbus R T U saldırı tespit ağ geçidi.",
"İsim uzun ama fikir tek cümle: endüstriyel bir hattı sessizce dinleyen ve saldırı görünce kırmızı ışık yakan küçük bir cihaz.",
"Sırayla gideceğiz: problem, düzenek, saldırılar, veri, model, sonuçlar, karşılaştığım sorunlar ve sıradaki adımlar.",
"Her adımda neyi neden seçtiğimi ve hangi dersten ne kullandığımı da söyleyeceğim."],
html:`
<div class="abs" style="left:150px;top:150px;width:1620px">
 <div data-s="-1" style="display:flex;align-items:center;gap:26px"><img src="${G}logo.png" style="width:120px"><div style="font-size:26px;color:var(--muted);line-height:1.4">Samsun Üniversitesi · Yazılım Mühendisliği<br>Bitirme Projesi · Danışman: Doç. Dr. Muammer Türkoğlu</div></div>
 <h1 class="big" data-s="1" style="margin-top:34px;font-size:70px">Hibrit SCADA/IIoT Ağları için <span class="cy">Uçta Çalışan</span>, Derin Öğrenme Tabanlı <span class="or">Modbus RTU</span> Saldırı Tespit Ağ Geçidi</h1>
</div>
<div class="abs card" data-s="2" data-a="p" style="left:150px;top:560px;width:1620px;font-size:34px;font-weight:700;border-color:var(--green)">🛡️ Hattı <span class="gr">sessizce dinler</span> → saldırı görünce <span class="rd">🔴 kırmızı ışık</span> yakar</div>
<div class="abs" style="left:150px;top:720px;display:flex;gap:14px;flex-wrap:wrap;width:1620px">
 ${['Problem','Düzenek','Saldırılar','Veri','Model','Sonuçlar','Sorunlar','Sıradaki'].map((b,i)=>`<div data-s="3" data-a="p" data-d="${i*.35}" class="chip" style="background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan);font-size:26px">${i+1} · ${b}</div>`).join('')}
</div>
<div class="abs" data-s="4" style="left:150px;top:800px;font-size:30px"><span class="or" style="font-weight:800">Neden?</span> · <span class="cy" style="font-weight:800">Nasıl?</span> · <span class="vi" style="font-weight:800">📚 Hangi ders?</span></div>`},

/* 2 */{id:'problem',chap:'Problem',
lines:[
"Fabrikalarda, su arıtma tesislerinde, enerji santrallerinde cihazlar hâlâ çoğunlukla Modbus RTU ile konuşur.||Fabrikalarda, su arıtma tesislerinde, enerji santrallerinde cihazlar hâlâ çoğunlukla Modbus R T U ile konuşur.",
"Modbus 1979'da, kapalı ve güvenli kabul edilen ağlar için tasarlandı.||Modbus bin dokuz yüz yetmiş dokuzda, kapalı ve güvenli kabul edilen ağlar için tasarlandı.",
"Mesajda kimlik yok, şifre yok, imza yok.",
"Sonda bir CRC var ama o yalnızca kazara bozulmayı yakalar; kilit değildir.||Sonda bir C R C var, ama o yalnızca kazara bozulmayı yakalar. Kilit değildir.",
"Hatta erişen bir saldırgan CRC'yi kendisi hesaplar ve 'pompayı kapat' komutunu master'mış gibi gönderir.||Hatta erişen bir saldırgan, C R C'yi kendisi hesaplar, ve pompayı kapat komutunu, master'mış gibi gönderir.",
"Çalışan bir tesisin protokolünü değiştirmek pratik değil. Çözüm: sisteme dokunmadan hattı dinleyip saldırıyı yakalamak."],
html:`
${photo('scada.jpg',1160,150,700,330,0,null,'',"center 40%")}
<div class="abs" data-s="0" data-d=".3" style="left:1160px;top:490px;font-size:16px;color:var(--muted)">Gerçek bir SCADA kontrol odası · Foto: Z22, CC BY-SA 4.0</div>
<div class="abs" data-s="1" style="left:120px;top:170px;font-size:110px;font-weight:900" class="or"><span class="or">1979</span></div>
<div class="abs" data-s="1" data-d=".4" style="left:120px;top:310px;font-size:30px;color:var(--muted)">kapalı ağlar için tasarlandı</div>
<div class="abs" style="left:120px;top:390px;display:flex;gap:22px">
 ${['Kimlik','Şifre','İmza'].map((k,i)=>`<div data-s="2" data-a="p" data-d="${i*.6}" class="card" style="font-size:32px;font-weight:800;padding:14px 28px">${k} <span class="rd">✗</span></div>`).join('')}
</div>
<div class="abs" data-s="3" style="left:120px;top:560px;display:flex;gap:10px;font:700 40px Menlo,monospace">
 ${['02','05','00 00','00 00'].map(b=>`<div class="card" style="padding:14px 22px">${b}</div>`).join('')}
 <div class="card" style="padding:14px 22px;border-color:var(--orange);color:var(--orange)">CD F9</div>
</div>
<div class="abs" data-s="3" data-d=".6" style="left:120px;top:660px;font-size:26px"><span class="mu">adres 2 · FC05 · bobin 0 · KAPAT ·</span> <span class="or" style="font-weight:800">CRC</span> <span class="mu">= kazara bozulma kontrolü, anahtar yok</span></div>
<div class="abs" data-s="4" data-a="r" style="left:1180px;top:560px;width:680px" class="card"><div class="card" style="border-color:var(--red);font-size:30px;font-weight:800"><span class="rd">💀 Saldırgan</span> aynı baytları hesaplar → <span class="rd">pompa durur</span><div style="font-size:22px;color:var(--muted);margin-top:8px">Slave, komutun master'dan mı saldırgandan mı geldiğini bilemez.</div></div></div>
<div class="abs" data-s="5" data-a="p" style="left:120px;top:760px;width:1740px"><div class="card" style="border-color:var(--green);font-size:32px;font-weight:800;text-align:center"><span class="gr">🛡️ Sisteme dokunmadan</span> → hattı dinle → saldırıyı yakala</div></div>`},

/* 3 */{id:'modbus',chap:'Modbus RTU nasıl çalışır?',
lines:[
"Önce Modbus'ın nasıl çalıştığına bakalım. Konuşmayı her zaman master başlatır; slave'ler yalnızca cevap verir.",
"Her slave'in bir adresi var. Bizde sıcaklık 1, pompa 2, tank 3.||Her slave'in bir adresi var. Bizde sıcaklık bir, pompa iki, tank üç.",
"Bir çerçeve dört parçadan oluşur: adres, fonksiyon kodu, veri ve iki baytlık CRC.||Bir çerçeve dört parçadan oluşur: adres, fonksiyon kodu, veri, ve iki baytlık C R C.",
"Fonksiyon kodu ne yapılacağını söyler: 04 ölçüm oku, 05 bobini yani pompayı aç-kapat, 06 bir ayar yaz.||Fonksiyon kodu ne yapılacağını söyler: dört, ölçüm oku. Beş, bobini yani pompayı aç kapat. Altı, bir ayar yaz.",
"Çerçeveler arasındaki yaklaşık üç buçuk karakterlik sessizlik, çerçevenin bittiğini gösterir.",
"Hattımız 19200 baud, 8 veri biti, çift parite, 1 durma biti ile çalışıyor; kısaca 8E1.||Hattımız on dokuz bin iki yüz baud, sekiz veri biti, çift parite, bir durma biti ile çalışıyor. Kısaca, sekiz E bir.",
"Bu istek–cevap ve hata kontrolü mantığını Bilgisayar Ağları dersinden biliyoruz."],
html:`
${box(110,190,300,150,'MASTER','SCADA · laptop','var(--cyan)',0)}
${[['1 · Sıcaklık',220],['2 · Pompa',420],['3 · Tank',620]].map((b,i)=>box(1500,b[1]-30,300,120,b[0],'slave','',1,i*.3)).join('')}
<svg class="full"><path d="M410,265 C800,265 1100,190 1500,250" stroke="#38bdf8" stroke-width="4" fill="none" class="d" pathLength="1" data-s="0" data-a="d"/>
<path d="M1500,460 C1100,460 800,300 410,300" stroke="#22c55e" stroke-width="4" fill="none" class="d" pathLength="1" data-s="0" data-a="d" data-d="1"/></svg>
<div class="abs mono" data-s="0" data-d=".5" style="left:820px;top:180px;font-size:24px" class="cy"><span class="cy">istek →</span></div>
<div class="abs mono" data-s="0" data-d="1.5" style="left:600px;top:330px;font-size:24px"><span class="gr">← cevap</span></div>
<div class="abs" data-s="2" style="left:110px;top:470px;display:flex;gap:10px;font:700 38px Menlo,monospace">
 <div style="text-align:center"><div class="card" style="padding:14px 22px;border-color:var(--cyan)">03</div><div style="font:600 20px sans-serif;margin-top:6px" class="cy">adres</div></div>
 <div style="text-align:center"><div class="card" style="padding:14px 22px;border-color:var(--violet)">04</div><div style="font:600 20px sans-serif;margin-top:6px" class="vi">fonksiyon</div></div>
 <div style="text-align:center"><div class="card" style="padding:14px 22px">00 00 00 01</div><div style="font:600 20px sans-serif;margin-top:6px" class="mu">veri: register 0, 1 adet</div></div>
 <div style="text-align:center"><div class="card" style="padding:14px 22px;border-color:var(--orange);color:var(--orange)">30 28</div><div style="font:600 20px sans-serif;margin-top:6px" class="or">CRC-16</div></div>
</div>
<div class="abs" data-s="2" data-d=".8" style="left:110px;top:610px;font-size:22px;color:var(--muted)">"Tank, seviye ölçümünü gönder" · gerçek çerçeve, CRC projedeki ortak/modbus_rtu.py ile hesaplandı</div>
<div class="abs" style="left:1000px;top:640px;width:860px">
 ${[['01','bobin oku'],['03','ayar oku'],['04','ölçüm oku'],['05','bobin yaz (pompa aç/kapat)'],['06','ayar yaz'],['16','çoklu ayar yaz']].map((r,i)=>`<div data-s="3" data-d="${i*.25}" style="display:flex;gap:18px;font-size:24px;padding:4px 0"><b class="vi mono" style="width:60px">${r[0]}</b><span>${r[1]}</span></div>`).join('')}
</div>
<div class="abs" data-s="4" style="left:110px;top:680px;display:flex;align-items:center;gap:10px;font:700 26px Menlo,monospace">
 <div class="card" style="padding:10px 16px">çerçeve</div><div style="width:150px;border-top:3px dashed var(--orange);text-align:center;font-size:20px;padding-top:6px" class="or">≥ 3,5 karakter</div><div class="card" style="padding:10px 16px">çerçeve</div>
</div>
<div class="abs" data-s="5" data-a="p" style="left:110px;top:790px" class="chip"><div class="chip" style="background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan);font-size:30px">19200 baud · 8 veri biti · çift parite (E) · 1 durma → 8E1</div></div>
${ders('Bilgisayar Ağları: istek–cevap, protokol, hata kontrolü',6)}`},

/* 4 */{id:'rs485',chap:'RS-485 ve pasif dinleme',
lines:[
"Fiziksel katman RS-485. İki tel var, A ve B. Bilgi iki tel arasındaki gerilim farkıyla taşınır.",
"Gürültü iki tele aynı anda biner, fark değişmez. Bu yüzden fabrikada uzun kablolarda güvenilirdir.",
"Hat yarım çift yönlüdür: aynı anda yalnızca bir cihaz konuşabilir. İki cihaz aynı anda konuşursa çerçeve bozulur.",
"Her cihaz hatta MAX485 adlı küçük bir sürücü çipiyle bağlanır. DE ucu göndermeyi, RE ucu almayı açar.||Her cihaz hatta MAX dört yüz seksen beş adlı küçük bir sürücü çipiyle bağlanır. D E ucu göndermeyi, R E ucu almayı açar.",
"Bekçide DE ve RE uçlarını doğrudan toprağa bağladım. Yani bekçi donanım olarak hatta asla yazamaz, yalnızca dinler.||Bekçide D E ve R E uçlarını doğrudan toprağa bağladım. Yani bekçi, donanım olarak hatta asla yazamaz. Yalnızca dinler.",
"Bu bir yazılım ayarı değil, bir kablo. Bekçi ele geçirilse bile tesise komut gönderemez. Bu yüzden sistem IDS, IPS değil.||Bu bir yazılım ayarı değil, bir kablo. Bekçi ele geçirilse bile tesise komut gönderemez. Bu yüzden sistem bir saldırı tespit sistemi. Engelleme sistemi değil.",
"MAX485 5 volt verir, Raspberry Pi'nin girişi 3,3 volt kaldırır. Üç tane 680 ohm dirençle gerilim bölücü yaptım.||MAX dört yüz seksen beş beş volt verir. Raspberry Pi'nin girişi ise üç virgül üç volt kaldırır. Üç tane altı yüz seksen ohm dirençle gerilim bölücü yaptım.",
"Hesap: 5 volt çarpı 1360 bölü 2040, yani 3,33 volt. Devre temelleri dersinin ilk konularından.||Hesap: beş volt çarpı bin üç yüz altmış bölü iki bin kırk. Yani üç virgül otuz üç volt. Devre temelleri dersinin ilk konularından."],
html:`
<svg class="full">
 <path d="M120,300 C300,240 420,360 600,300 S900,240 1080,300" stroke="#38bdf8" stroke-width="6" fill="none" class="d" pathLength="1" data-s="0" data-a="d"/>
 <path d="M120,380 C300,440 420,320 600,380 S900,440 1080,380" stroke="#f59e0b" stroke-width="6" fill="none" class="d" pathLength="1" data-s="0" data-a="d" data-d=".2"/>
 <text x="90" y="308" fill="#38bdf8" font-size="30" font-weight="800" data-s="0">A</text><text x="90" y="390" fill="#f59e0b" font-size="30" font-weight="800" data-s="0">B</text>
</svg>
<div class="abs" data-s="0" data-d="1" style="left:1120px;top:300px;font-size:34px;font-weight:800">bilgi = <span class="cy">A</span> − <span class="or">B</span></div>
<div class="abs" data-s="1" style="left:1120px;top:360px;font-size:26px;color:var(--muted)">gürültü ikisine birden biner → <b style="color:var(--text)">fark aynı kalır</b></div>
<div class="abs card" data-s="2" data-a="p" style="left:120px;top:470px;width:960px;font-size:26px"><b class="or">Yarım çift yönlü:</b> aynı anda tek konuşan · iki konuşan = <span class="rd" style="font-weight:800">çakışma, bozuk çerçeve</span></div>
${photo('max485_cipler.jpg',1180,450,320,210,3,null,'MAX485')}
<div class="abs card" data-s="3" data-d=".5" style="left:1530px;top:450px;width:330px;font-size:24px;line-height:1.5"><b class="cy">DE</b> = gönder (Driver Enable)<br><b class="gr">RE</b> = al (Receiver Enable)</div>
<div class="abs card" data-s="4" data-a="p" style="left:120px;top:600px;width:960px;border-color:var(--green);font-size:28px;font-weight:800"><span class="gr">Bekçi:</span> DE = RE = GND → <span class="gr">donanım olarak yalnızca dinler</span></div>
<div class="abs" data-s="5" data-a="p" style="left:120px;top:700px;display:flex;gap:16px"><div class="chip" style="background:#22c55e22;border:1px solid var(--green);color:var(--green);font-size:28px">IDS · tespit ✓</div><div class="chip" style="background:#ef444422;border:1px solid var(--red);color:var(--red);font-size:28px;text-decoration:line-through">IPS · engelleme</div></div>
<svg class="full">
 <g data-s="6" data-a="i">
 <line x1="1300" y1="690" x2="1300" y2="880" stroke="#e6f1fb" stroke-width="4"/>
 ${[0,1,2].map(i=>`<rect x="1282" y="${705+i*55}" width="36" height="40" rx="6" fill="#132a43" stroke="#f59e0b" stroke-width="3"/><text x="1335" y="${732+i*55}" fill="#f59e0b" font-size="22" font-weight="700">680 Ω</text>`).join('')}
 <text x="1200" y="700" fill="#e6f1fb" font-size="22" font-weight="700">RO 5 V</text>
 <line x1="1300" y1="755" x2="1470" y2="755" stroke="#22c55e" stroke-width="4"/><text x="1480" y="762" fill="#22c55e" font-size="24" font-weight="800">→ Pi GPIO15 (RX)</text>
 <text x="1225" y="890" fill="#8aa4bf" font-size="22">GND</text>
 </g>
</svg>
<div class="abs" data-s="7" data-a="p" style="left:1480px;top:800px;font-size:30px;font-weight:800">5 V × <span class="or">1360/2040</span> = <span class="gr">3,33 V</span></div>
${ders('Devre Temelleri: diferansiyel sinyal, gerilim bölücü',7,.6)}`},

/* 5 */{id:'duzenek',chap:'Kurduğum gerçek düzenek',
lines:[
"Şimdi kurduğum gerçek düzeneğe bakalım.",
"Laptop SCADA master'ı oynuyor; USB-RS485 dönüştürücüyle üç slave'i sürekli sorguluyor.||Laptop, Skada master'ı oynuyor. U S B, R S dört yüz seksen beş dönüştürücüyle üç slave'i sürekli sorguluyor.",
"Slave'ler STM32 geliştirme kartları: sıcaklık ve pompa için NUCLEO-F401RE, tank için NUCLEO-L152RE.||Slave'ler S T M otuz iki geliştirme kartları: sıcaklık ve pompa için Nükleo F dört yüz bir, tank için Nükleo L yüz elli iki.",
"Planda sıcaklık için G071 kartı vardı ama USB girişi arızalandı; yerine ikinci bir F401 taktım. Yani iki işlemci ailesi var: F4 ve L1.||Planda sıcaklık için G sıfır yetmiş bir kartı vardı, ama U S B girişi arızalandı. Yerine ikinci bir F dört yüz bir taktım. Yani iki işlemci ailesi var: F dört ve L bir.",
"Bekçi bir Raspberry Pi 4. Pi 5 planlanmıştı ama açılmadı; Pi 4 ile devam ettim. Bu da sistemin daha ucuz donanımda çalıştığını gösteriyor.||Bekçi bir Raspberry Pi dört. Pi beş planlanmıştı ama açılmadı. Pi dört ile devam ettim. Bu da sistemin daha ucuz donanımda çalıştığını gösteriyor.",
"Saldırgan ayrı bir Raspberry Pi 4. Saldıran ile dinleyen aynı cihaz olursa test anlamsız olur; o yüzden ikisi ayrı.||Saldırgan ayrı bir Raspberry Pi dört. Saldıran ile dinleyen aynı cihaz olursa test anlamsız olur. O yüzden ikisi ayrı.",
"İki ESP32, pompa ve tank sinyalini ikinci bir kanaldan okuyup kablosuz MQTT ile yayınlıyor. Bekçide trafik ışığı ve web paneli var.||İki E S P otuz iki, pompa ve tank sinyalini ikinci bir kanaldan okuyup, kablosuz M Q T T ile yayınlıyor. Bekçide trafik ışığı ve web paneli var.",
"Üç slave aynı hatta 600 sorgunun 600'üne doğru cevap verdi; ortalama cevap süresi 13,3 milisaniye.||Üç slave aynı hatta, altı yüz sorgunun altı yüzüne doğru cevap verdi. Ortalama cevap süresi on üç virgül üç milisaniye."],
html:`
<svg class="full"><line x1="100" y1="520" x2="1820" y2="520" stroke="#e6f1fb" stroke-width="8" class="d" pathLength="1" data-s="0" data-a="d"/></svg>
<div class="abs mono" data-s="0" data-d=".8" style="left:960px;top:528px;font-size:20px;color:var(--muted)">RS-485 · Modbus RTU · 19200 8E1</div>
${photo('waveshare.jpg',110,150,250,170,1,null,'Master · laptop')}
${photo('f401.jpg',110,590,240,160,2,0,'S1 sıcaklık · F401RE')}
${photo('f401.jpg',400,590,240,160,2,.4,'S2 pompa · F401RE')}
${photo('l152.jpg',690,590,240,160,2,.8,'S3 tank · L152RE')}
<div class="abs" data-s="3" data-a="p" style="left:110px;top:800px;width:820px;font-size:22px;color:var(--muted)"><span class="rd" style="font-weight:800">G071 arızalı (USB)</span> → ikinci F401RE · iki işlemci ailesi: <b style="color:var(--text)">F4 + L1</b></div>
${photo('pi4.jpg',1330,150,260,170,4,null,'Bekçi · Pi 4')}
<div class="abs" data-s="4" data-d=".6" style="left:1610px;top:170px;font-size:20px;color:var(--muted);width:260px">Pi 5 açılmadı →<br><b class="gr">daha ucuz Pi 4'te çalışıyor</b><br>DE = RE = GND</div>
${photo('trafik.jpg',1620,300,200,140,6,.5,'')}
${photo('pi4.jpg',760,150,260,170,5,null,'Saldırgan · Pi 4')}
<svg class="full">
 <line x1="235" y1="370" x2="235" y2="520" stroke="#38bdf8" stroke-width="5" data-s="1"/>
 <line x1="890" y1="370" x2="890" y2="520" stroke="#ef4444" stroke-width="5" data-s="5"/>
 <line x1="1460" y1="370" x2="1460" y2="520" stroke="#22c55e" stroke-width="5" data-s="4"/>
 ${[230,520,810].map(x=>`<line x1="${x}" y1="520" x2="${x}" y2="590" stroke="#8aa4bf" stroke-width="5" data-s="2"/>`).join('')}
</svg>
${photo('esp32.jpg',1080,590,220,150,6,null,'ESP32 × 2 · MQTT')}
<div class="abs" data-s="6" data-d=".4" style="left:1330px;top:600px;font-size:22px;line-height:1.5;width:520px">📶 pompa akışı (dijital) + tank seviyesi (DAC)<br><span class="mu">slave'in sinyali ikinci kanaldan → Wi-Fi → bekçi</span></div>
<div class="abs" style="left:1340px;top:690px;display:flex;gap:18px">
 <div data-s="7" data-a="p" class="card" style="border-color:var(--green);text-align:center;padding:14px 30px"><div style="font-size:52px;font-weight:900" class="gr">600/600</div><div style="font-size:20px" class="mu">doğru cevap</div></div>
 <div data-s="7" data-a="p" data-d=".4" class="card" style="text-align:center;padding:14px 30px"><div style="font-size:52px;font-weight:900">13,3 ms</div><div style="font-size:20px" class="mu">ortalama cevap</div></div>
</div>
${dot('M100,520 L1820,520',3.5,'#38bdf8',0,1)}
${ders('Gömülü Sistemler: STM32, UART, GPIO',2,.8)}`},

/* 6 */{id:'firmware',chap:'Slave yazılımı (STM32, C)',
lines:[
"Slave'lerin yazılımını C dilinde, STM32 HAL kütüphanesiyle yazdım.||Slave'lerin yazılımını C dilinde, S T M otuz iki HAL kütüphanesiyle yazdım.",
"Üç kart aynı Modbus motorunu kullanıyor; yalnızca register haritası ve fizik modeli farklı.",
"Fizik modeli şöyle: pompa açılınca akım artar, tank dolar; seviye eşiğe gelince master pompayı kapatır. Gerçek bir süreç gibi davranıyor.",
"Bayt gelince UART kesmesi tetiklenir; motor çerçeveyi toplar, CRC'yi kontrol eder ve cevabı hazırlar.||Bayt gelince U A R T kesmesi tetiklenir. Motor çerçeveyi toplar, C R C'yi kontrol eder, ve cevabı hazırlar.",
"Önemli bir hata yakaladım: HAL parite hatasında almayı durduruyor. Hata geri çağırımında almayı yeniden başlattım; yoksa slave ilk çakışmadan sonra susuyordu.",
"Motoru 19 birim testiyle, Python tarafının CRC'siyle bayt bayt karşılaştırarak doğruladım. Bu, Yazılım Gerçekleme ve Test dersinin konusu.||Motoru on dokuz birim testiyle, Python tarafının C R C'siyle bayt bayt karşılaştırarak doğruladım. Bu, Yazılım Gerçekleme ve Test dersinin konusu.",
"Pompa kartı, pompa açıkken bir pini 1 yapıyor; tank kartı seviyeyi DAC ile gerilime çeviriyor. ESP32'ler bunları okuyup MQTT'ye yazıyor.||Pompa kartı, pompa açıkken bir pini bir yapıyor. Tank kartı seviyeyi D A C ile gerilime çeviriyor. E S P otuz ikiler bunları okuyup M Q T T'ye yazıyor."],
html:`
<div class="abs card" data-s="0" style="left:110px;top:170px;width:820px;height:380px;font:500 22px Menlo,monospace;line-height:1.55">
<span class="mu">// her bayt UART kesmesiyle gelir</span><br>
<span class="vi">void</span> HAL_UART_RxCpltCallback(...) {<br>
&nbsp;&nbsp;motor_bayt_ekle(&amp;m, rx);<br>
&nbsp;&nbsp;<span class="vi">if</span> (cerceve_tamam(&amp;m) &amp;&amp; <span class="or">crc_dogru</span>(&amp;m))<br>
&nbsp;&nbsp;&nbsp;&nbsp;cevap_hazirla(&amp;m, harita);<br>
}<br>
<span data-s="4" data-a="i" class="rd">void HAL_UART_ErrorCallback(...) {</span><br>
<span data-s="4" data-a="i" class="gr">&nbsp;&nbsp;alimi_yeniden_baslat(); <span class="mu">// yoksa susar</span></span><br>
<span data-s="4" data-a="i" class="rd">}</span></div>
<div class="abs" data-s="1" style="left:990px;top:170px;width:860px">
 <div class="card" style="border-color:var(--cyan);font-size:26px;font-weight:800;text-align:center">ortak Modbus motoru (C)</div>
 <div style="display:flex;gap:14px;margin-top:14px">${['Sıcaklık','Pompa','Tank'].map((k,i)=>`<div class="card" data-s="1" data-d="${.4+i*.3}" style="flex:1;text-align:center;font-size:22px"><b>${k}</b><br><span class="mu">harita + fizik</span></div>`).join('')}</div>
</div>
<div class="abs" style="left:990px;top:400px;display:flex;align-items:center;gap:16px;font-size:26px;font-weight:700">
 <div data-s="2" data-a="p" class="card">⚡ pompa AÇ</div><span data-s="2" data-d=".5">→</span>
 <div data-s="2" data-a="p" data-d=".6" class="card">akım ↑</div><span data-s="2" data-d="1">→</span>
 <div data-s="2" data-a="p" data-d="1.1" class="card" style="position:relative;overflow:hidden">tank <span class="cy">dolar</span></div><span data-s="2" data-d="1.5">→</span>
 <div data-s="2" data-a="p" data-d="1.6" class="card" style="border-color:var(--orange)">eşik → master kapatır</div>
</div>
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:600px;width:820px;border-color:var(--green);font-size:28px;font-weight:800"><span class="gr">✓ 19 birim testi</span> · Python CRC ile bayt bayt aynı</div>
<div class="abs" data-s="6" style="left:990px;top:560px;width:870px">
 <div class="card" style="font-size:24px;line-height:1.6">S2 pompa → <b class="cy">PA6</b> dijital (pompa açık = 1)<br>S3 tank → <b class="cy">PA4 DAC</b> (seviye → gerilim)<br>→ <b class="gr">ESP32</b> okur → <b class="or">MQTT</b>: tesis/akis, tesis/seviye</div>
</div>
${ders('Yazılım Gerçekleme ve Test · Gömülü Sistemler',5,.6)}`},

/* 7 */{id:'saldiri',chap:'14 saldırı ailesi',
lines:[
"Saldırgan Pi, üç katmanda 14 saldırı ailesi üretiyor.||Saldırgan Pi, üç katmanda on dört saldırı ailesi üretiyor.",
"Ağ katmanında yedi saldırı: hattı boğan sel, sahte komut, kaydedilmiş mesajı tekrar oynatma, sahte cevap, keşif taraması, bozuk çerçeve ve yayın adresi istismarı.",
"Fiziksel katmanda beş saldırı: sensör değerini yavaşça kaydırma, ani sıçrama, değeri dondurma, sabit sapma ve salınım.",
"Gizli katmanda iki saldırı: seyrek ve sessiz komutlar, yani düşük ve yavaş saldırı; ve birden çok cihaza aynı anda koordineli müdahale.",
"Bir de saldırı olmayan bir trafik var: N0. Saldırgan cihaz, bir mühendis bilgisayarı gibi masum ayar okumaları da yapıyor.||Bir de saldırı olmayan bir trafik var: N sıfır. Saldırgan cihaz, bir mühendis bilgisayarı gibi masum ayar okumaları da yapıyor.",
"Bunu danışman hocamın önerisiyle ekledim. Yoksa model saldırıyı değil, 'bu cihaz konuşuyorsa saldırıdır' kestirmesini öğrenebilirdi.",
"Saldırılar yalnızca kendi izole test hattımda çalıştırıldı; gerçek bir sisteme değil."],
html:`
<div class="abs" style="left:110px;top:170px;width:1700px;display:flex;gap:26px">
 <div class="card" data-s="1" style="flex:1.4;border-color:var(--red)"><div style="font-size:30px;font-weight:900" class="rd">Ağ / protokol · 7</div>
  ${[['C1','Sel (DoS)'],['C2','Sahte komut'],['C3','Tekrar oynatma'],['C4','Sahte cevap'],['C5','Keşif / tarama'],['C6','Bozuk çerçeve'],['C7','Yayın istismarı']].map((r,i)=>`<div data-s="1" data-d="${.3+i*.45}" style="font-size:25px;margin-top:10px"><b class="mono rd">${r[0]}</b> ${r[1]}</div>`).join('')}</div>
 <div class="card" data-s="2" style="flex:1.2;border-color:var(--orange)"><div style="font-size:30px;font-weight:900" class="or">Fiziksel / sensör · 5</div>
  ${[['S2','Yavaş kayma'],['S4','Ani sıçrama'],['S5','Donma'],['S6','Sabit sapma'],['S7','Salınım']].map((r,i)=>`<div data-s="2" data-d="${.3+i*.45}" style="font-size:25px;margin-top:10px"><b class="mono or">${r[0]}</b> ${r[1]}</div>`).join('')}
  <svg width="100%" height="110" style="margin-top:12px" data-s="2" data-d="2.5"><polyline points="0,80 60,78 120,75 180,70 240,62 300,52 360,40" fill="none" stroke="#f59e0b" stroke-width="4"/><text x="200" y="100" fill="#8aa4bf" font-size="18">kayma: fark edilmeden</text></svg></div>
 <div class="card" data-s="3" style="flex:1;border-color:var(--violet)"><div style="font-size:30px;font-weight:900" class="vi">Gizli · 2</div>
  ${[['X1','Düşük ve yavaş'],['X2','Koordineli çok noktalı']].map((r,i)=>`<div data-s="3" data-d="${.3+i*.6}" style="font-size:25px;margin-top:10px"><b class="mono vi">${r[0]}</b> ${r[1]}</div>`).join('')}
  <div data-s="4" data-a="p" style="margin-top:40px;border-top:1px solid var(--line);padding-top:18px"><div style="font-size:28px;font-weight:900" class="gr">N0 · masum trafik</div><div style="font-size:22px;color:var(--muted);margin-top:6px">saldırgandan gelir ama etiketi <b class="gr">normal</b></div></div></div>
</div>
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:690px;width:1700px;font-size:27px;border-color:var(--green)">💡 Danışman önerisi: model <span class="rd" style="text-decoration:line-through">"bu cihaz konuşuyorsa saldırıdır"</span> kestirmesini öğrenmesin → <b class="gr">saldırgan da masum trafik gönderir</b></div>
<div class="abs" data-s="6" data-a="p" style="left:110px;top:790px;font-size:24px" class="mu"><span class="mu">🔒 Tüm saldırılar yalnızca kendi izole test hattımda</span></div>
${ders('Bilgi Güvenliği: tehdit modeli, DoS, replay',1,4)}`},

/* 8 */{id:'veri',chap:'Veri ve otomatik etiketleme',
lines:[
"Veriyi üç gece boyunca gerçek hattan kaydettim.",
"Birinci gece yoğun trafik, 47 bin çerçeve. İkinci gece sakin, 23 bin. Üçüncü gece elle müdahaleli, yine 23 bin.||Birinci gece yoğun trafik, kırk yedi bin çerçeve. İkinci gece sakin, yirmi üç bin. Üçüncü gece elle müdahaleli, yine yirmi üç bin.",
"Etiketleme otomatik: saldırgan gönderdiği her çerçeveyi zaman damgası ve baytlarıyla kaydediyor.",
"Bekçinin yakaladığı her çerçeve, bayt içeriği ve artı eksi 60 milisaniye toleransla bu kayıtla eşleşiyor. İki Pi'nin saati NTP ile senkron.||Bekçinin yakaladığı her çerçeve, bayt içeriği ve artı eksi altmış milisaniye toleransla bu kayıtla eşleşiyor. İki Pi'nin saati N T P ile senkron.",
"Bu, Veri Tabanı dersindeki birleştirme, yani join mantığı: iki tabloyu ortak bir anahtarla, burada zaman ve içerikle eşliyoruz.",
"En önemli karar: eğitim ve test farklı gecelerden. Birinci ve ikinci gece eğitim, üçüncü gece test; model test gecesini hiç görmüyor.",
"Rastgele bölseydim, aynı geceden çok benzer pencereler hem eğitimde hem testte olurdu ve sonuç yapay olarak şişerdi. Buna veri sızıntısı denir."],
html:`
<div class="abs" style="left:110px;top:170px;display:flex;gap:24px">
 ${[['G1','yoğun','47.281','var(--cyan)','EĞİTİM'],['G2','sakin','23.265','var(--cyan)','EĞİTİM'],['G3','müdahale','23.056','var(--orange)','TEST']].map((g,i)=>`<div data-s="1" data-a="p" data-d="${i*.7}" class="card" style="width:300px;text-align:center;border-color:${g[3]}"><div style="font-size:24px" class="mu">🌙 ${g[1]}</div><div style="font-size:54px;font-weight:900">${g[0]}</div><div style="font-size:30px;font-weight:800">${g[2]}</div><div class="mu" style="font-size:20px">çerçeve</div><div data-s="5" data-d="${i*.3}" class="chip" style="margin-top:10px;font-size:22px;background:${g[3]}22;color:${g[3]};border:1px solid ${g[3]}">${g[4]}</div></div>`).join('')}
</div>
<div class="abs" style="left:1130px;top:170px;width:730px">
 <div data-s="2" class="card" style="font:500 21px Menlo,monospace;border-color:var(--red)"><b class="rd" style="font-family:sans-serif">saldırgan kaydı</b><br>t=12.403 · C2 · 02 05 00 00 00 00 CD F9</div>
 <div data-s="3" class="card" style="font:500 21px Menlo,monospace;margin-top:14px;border-color:var(--green)"><b class="gr" style="font-family:sans-serif">bekçi kaydı</b><br>t=12.431 · 02 05 00 00 00 00 CD F9</div>
 <div data-s="3" data-d=".8" data-a="p" style="margin-top:14px;font-size:26px;font-weight:800">⇒ aynı bayt + |Δt| ≤ 60 ms → <span class="rd">etiket: C2</span></div>
 <div data-s="4" data-a="p" class="chip" style="margin-top:14px;background:#a78bfa22;border:1px solid var(--violet);color:var(--violet);font-size:24px">JOIN ON bayt = bayt AND |t₁ − t₂| ≤ 60 ms</div>
</div>
<div class="abs card" data-s="6" data-a="p" style="left:110px;top:600px;width:1000px;border-color:var(--red);font-size:26px"><b class="rd">✗ Rastgele bölme:</b> aynı geceden benzer pencereler eğitimde ve testte → <b>sızıntı, şişkin sonuç</b></div>
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:500px;width:1000px;border-color:var(--green);font-size:26px"><b class="gr">✓ Gece bazlı bölme:</b> G1+G2 eğitim, G3 hiç görülmeden test</div>
${ders('Veri Tabanı: şema, JOIN, veri kalitesi',4)}`},

/* 9 */{id:'ozellik',chap:'Öznitelikler ve dört kanıt',
lines:[
"Model ham baytı değil, her çerçeveden çıkarılan öznitelikleri görüyor.",
"Her çerçeve için 12 sayı: yön, adres, fonksiyon kodu, uzunluk, CRC doğru mu, hat sessizliği, ritim ve register değeri gibi.||Her çerçeve için on iki sayı: yön, adres, fonksiyon kodu, uzunluk, C R C doğru mu, hat sessizliği, ritim ve register değeri gibi.",
"Son 64 çerçeve bir pencere oluşturuyor. Model her seferinde bu pencereye bakıp karar veriyor; gerçek hatta bu yaklaşık 1,6 saniye eder.||Son altmış dört çerçeve bir pencere oluşturuyor. Model her seferinde bu pencereye bakıp karar veriyor. Gerçek hatta bu yaklaşık bir virgül altı saniye eder.",
"Öznitelikleri dört kanıt grubunda topladım. K1 içerik: mesajın kendisi.||Öznitelikleri dört kanıt grubunda topladım. K bir, içerik: mesajın kendisi.",
"K2 zamanlama: mesajlar arasındaki sessizlik ve ritim.||K iki, zamanlama: mesajlar arasındaki sessizlik ve ritim.",
"K3 süreç fiziği: değer mantıklı mı? Pompa kapalıyken tank doluyorsa bir sorun var.||K üç, süreç fiziği: değer mantıklı mı? Pompa kapalıyken tank doluyorsa bir sorun var.",
"K4 elektriksel iz: her vericinin sinyalinin kendine özgü biçimi. Bunu ölçecek STM32F407 gözü gelecek çalışma; şimdilik simülasyonda.||K dört, elektriksel iz: her vericinin sinyalinin kendine özgü biçimi. Bunu ölçecek S T M otuz iki F dört yüz yedi gözü gelecek çalışma. Şimdilik simülasyonda.",
"Fikir şu: saldırgan bir kanıtı taklit edebilir, ama dördünü birden taklit etmesi çok daha zor."],
html:`
<div class="abs" style="left:110px;top:170px;width:1740px">
 <div data-s="0" style="display:flex;gap:8px">${Array.from({length:24},(_,i)=>`<div data-s="2" data-d="${i*.05}" data-a="p" style="width:62px;height:62px;border-radius:8px;background:${i>=8?'#38bdf833':'#ffffff10'};border:1px solid ${i>=8?'var(--cyan)':'var(--line)'}"></div>`).join('')}</div>
 <div data-s="2" data-d="1.4" style="margin-top:10px;margin-left:${8*70}px;width:${16*70-8}px;border-top:3px solid var(--cyan);text-align:center;font-size:24px;padding-top:6px" class="cy">pencere = son 64 çerçeve ≈ 1,6 sn</div>
</div>
<div class="abs card" data-s="1" style="left:110px;top:330px;width:760px;font-size:24px;line-height:1.6"><b>1 çerçeve → 12 sayı</b><br><span class="mu">yön · adres · fonksiyon kodu · uzunluk · CRC geçerli mi · hat sessizliği · ritim · register değeri …</span></div>
<div class="abs" style="left:930px;top:330px;width:920px;display:grid;grid-template-columns:1fr 1fr;gap:16px">
 ${[['K1 · İçerik','mesajın kendisi','var(--cyan)',3,'kolay taklit'],['K2 · Zamanlama','sessizlik, ritim','var(--green)',4,'orta'],['K3 · Süreç fiziği','değer mantıklı mı?','var(--orange)',5,'zor'],['K4 · Elektriksel iz','vericinin sinyal biçimi','var(--violet)',6,'zor · F407 gelecek']].map(k=>`<div data-s="${k[3]}" data-a="p" class="card" style="border-color:${k[2]}"><div style="font-size:28px;font-weight:900;color:${k[2]}">${k[0]}</div><div style="font-size:22px;margin-top:6px">${k[1]}</div><div style="font-size:19px;margin-top:6px" class="mu">taklit: ${k[4]}</div></div>`).join('')}
</div>
<div class="abs card" data-s="7" data-a="p" style="left:110px;top:520px;width:760px;border-color:var(--green);font-size:28px;font-weight:800">🔐 Bir kanıt taklit edilebilir;<br><span class="gr">dördü birden çok daha zor</span></div>`},

/* 10 */{id:'model',chap:'Model: CNN – BiGRU – dikkat',
lines:[
"Model üç parçadan oluşuyor: CNN, BiGRU ve dikkat.||Model üç parçadan oluşuyor: C N N, Bay G R U, ve dikkat.",
"Evrişim katmanları, yani CNN, pencere içindeki kısa örüntüleri yakalar: ani bir mesaj patlaması ya da beklenmedik bir sessizlik.||Evrişim katmanları, yani C N N, pencere içindeki kısa örüntüleri yakalar: ani bir mesaj patlaması, ya da beklenmedik bir sessizlik.",
"Çift yönlü GRU olayların sırasını hem ileri hem geri okur. Tekrar oynatma ve yavaş kayma gibi zamana yayılan saldırılar için gerekli.||Çift yönlü G R U, olayların sırasını hem ileri hem geri okur. Tekrar oynatma ve yavaş kayma gibi zamana yayılan saldırılar için gerekli.",
"Dikkat katmanı karara en çok etki eden çerçeveleri tartar; panelde 'neden alarm verdi' sorusuna gerekçe olabilir.",
"Çıkışta 15 sınıf var: 14 saldırı ve normal.||Çıkışta on beş sınıf var: on dört saldırı, ve normal.",
"Model yaklaşık 18 bin parametreli, yani çok küçük. Bilerek küçük tuttum; Raspberry Pi'de gerçek zamanlı çalışmalı.||Model yaklaşık on sekiz bin parametreli, yani çok küçük. Bilerek küçük tuttum. Raspberry Pi'de gerçek zamanlı çalışmalı.",
"Sınıflar dengesiz olduğu için sınıf ağırlıklı çapraz entropi kullandım; en iyi modeli doğrulama verisine göre seçtim. Bunlar Yapay Sinir Ağları dersinin doğrudan uygulaması.",
"Eğitimden sonra modeli ONNX biçimine çevirdim; Pi'de PyTorch yerine hafif ONNX Runtime ile çalışıyor.||Eğitimden sonra modeli Onniks biçimine çevirdim. Pi'de PayTorç yerine, hafif Onniks Rantaym ile çalışıyor."],
html:`
<div class="abs" style="left:90px;top:220px;display:flex;align-items:center;gap:22px">
 <div data-s="0" class="card" style="width:220px;height:260px;text-align:center"><div style="font-size:24px;font-weight:800">Girdi</div><div class="mu" style="font-size:20px;margin-top:8px">64 × 12</div>
  <div style="display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin-top:16px">${Array.from({length:36},()=>`<div style="height:18px;background:#38bdf833;border-radius:3px"></div>`).join('')}</div></div>
 <div data-s="1" style="font-size:44px" class="mu">→</div>
 <div data-s="1" data-a="p" class="card" style="width:270px;height:260px;border-color:var(--cyan);text-align:center"><div style="font-size:30px;font-weight:900" class="cy">CNN</div><div style="font-size:21px;margin-top:8px">1D evrişim ×2</div><div class="mu" style="font-size:19px;margin-top:10px">kısa örüntü:<br>patlama, sessizlik</div></div>
 <div data-s="2" style="font-size:44px" class="mu">→</div>
 <div data-s="2" data-a="p" class="card" style="width:290px;height:260px;border-color:var(--green);text-align:center"><div style="font-size:30px;font-weight:900" class="gr">BiGRU</div><div style="font-size:30px;margin-top:4px">⇄</div><div class="mu" style="font-size:19px;margin-top:6px">sıra, ileri + geri:<br>tekrar oynatma,<br>yavaş kayma</div></div>
 <div data-s="3" style="font-size:44px" class="mu">→</div>
 <div data-s="3" data-a="p" class="card" style="width:260px;height:260px;border-color:var(--orange);text-align:center"><div style="font-size:30px;font-weight:900" class="or">Dikkat</div><div style="display:flex;gap:5px;justify-content:center;align-items:flex-end;height:80px;margin-top:14px">${[20,35,15,70,90,30,18].map(h=>`<div style="width:16px;height:${h}%;background:#f59e0b;border-radius:3px"></div>`).join('')}</div><div class="mu" style="font-size:19px;margin-top:8px">hangi çerçeve önemli?</div></div>
 <div data-s="4" style="font-size:44px" class="mu">→</div>
 <div data-s="4" data-a="p" class="card" style="width:230px;height:260px;text-align:center"><div style="font-size:30px;font-weight:900">15 sınıf</div><div class="mu" style="font-size:20px;margin-top:10px">14 saldırı<br>+ normal</div></div>
</div>
<div class="abs" style="left:90px;top:540px;display:flex;gap:20px">
 <div data-s="5" data-a="p" class="card" style="text-align:center;padding:16px 34px"><div style="font-size:54px;font-weight:900" class="cy">~18 bin</div><div class="mu" style="font-size:22px">parametre (hedef &lt; 100 bin)</div></div>
 <div data-s="6" data-a="p" class="card" style="padding:16px 30px;font-size:24px;line-height:1.6;width:760px">⚖️ sınıf ağırlıklı çapraz entropi<br>📈 en iyi model = en iyi <b>doğrulama</b> Makro-F1</div>
 <div data-s="7" data-a="p" class="card" style="padding:16px 30px;font-size:24px;line-height:1.6;border-color:var(--green)">PyTorch → <b class="gr">ONNX</b><br><span class="mu">Pi'de ONNX Runtime</span></div>
</div>
${ders('Yapay Sinir Ağları: CNN, GRU, dikkat, kayıp fonksiyonu',6)}`},

/* 11 */{id:'olcut',chap:'Başarıyı nasıl ölçtüm?',
lines:[
"Başarıyı nasıl ölçtüm? Doğruluk, yani accuracy kullanmadım, çünkü verinin çoğu normal.||Başarıyı nasıl ölçtüm? Doğruluk, yani ekürısi kullanmadım. Çünkü verinin çoğu normal.",
"Her şeye 'normal' diyen bir model bile yüksek doğruluk alır, ama hiçbir saldırıyı yakalamaz.",
"Yakalama oranı: saldırı pencerelerinin kaçını yakaladık? Yanlış alarm oranı: normal pencerelerin kaçında boşuna alarm verdik?",
"F1, kesinlik ve yakalamanın dengesi. Makro-F1 ise 15 sınıfın F1 değerlerinin ortalaması; nadir saldırılar da eşit ağırlık alır.||F bir, kesinlik ve yakalamanın dengesi. Makro F bir ise, on beş sınıfın F bir değerlerinin ortalaması. Nadir saldırılar da eşit ağırlık alır.",
"Sentetik deneyleri beş farklı tohumla tekrarlayıp ortalama ve standart sapma verdim; tek bir şanslı koşuya güvenmemek için.",
"Ve kuralım: sentetik ve gerçek sonuçları hiçbir zaman karıştırmıyorum."],
html:`
<div class="abs" style="left:110px;top:170px;width:820px">
 <div data-s="0" class="card" style="font-size:28px"><b>100 pencere:</b> 90 normal + 10 saldırı</div>
 <div data-s="0" data-d=".5" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:16px;width:640px">${Array.from({length:100},(_,i)=>`<div style="width:40px;height:22px;border-radius:4px;background:${i<90?'#22c55e55':'#ef4444'}"></div>`).join('')}</div>
 <div data-s="1" data-a="p" class="card" style="margin-top:18px;border-color:var(--red);font-size:26px">"Hepsi normal" diyen model → doğruluk <b>%90</b> ama yakalama <b class="rd">%0</b></div>
</div>
<div class="abs" style="left:1000px;top:170px;width:860px;display:flex;flex-direction:column;gap:16px">
 <div data-s="2" data-a="p" class="card" style="font-size:26px"><b class="gr">Yakalama</b> = yakalanan saldırı / tüm saldırı</div>
 <div data-s="2" data-a="p" data-d=".8" class="card" style="font-size:26px"><b class="rd">Yanlış alarm</b> = alarm verilen normal / tüm normal</div>
 <div data-s="3" data-a="p" class="card" style="font-size:26px"><b class="cy">F1</b> = kesinlik ve yakalamanın uyumlu ortalaması</div>
 <div data-s="3" data-a="p" data-d=".8" class="card" style="font-size:26px;border-color:var(--cyan)"><b class="cy">Makro-F1</b> = 15 sınıfın F1 ortalaması → nadir saldırı da sayılır</div>
 <div data-s="4" data-a="p" class="card" style="font-size:26px">🎲 5 tohum → <b>ortalama ± std</b></div>
</div>
<div class="abs" data-s="5" data-a="p" style="left:110px;top:720px;display:flex;gap:20px;align-items:center">${etiket('GERÇEK',5)} <span style="font-size:34px;font-weight:900">≠</span> ${etiket('SENTETİK',5,.3)}</div>
${ders('İstatistik · YSA: değerlendirme ölçütleri',3)}`},

/* 12 */{id:'sentetik',chap:'Sonuçlar: sentetik veri',
lines:[
"Önce sentetik veri: aynı yazılımın sanal bir RS-485 hattında ürettiği veri.||Önce sentetik veri: aynı yazılımın, sanal bir R S dört yüz seksen beş hattında ürettiği veri.",
"Saldırı var mı yok mu kararında modelim 0,990 F1 ve %3,5 yanlış alarm verdi; Random Forest, XGBoost ve kural tabanlı dedektörü geçti.||Saldırı var mı yok mu kararında modelim, sıfır virgül dokuz yüz doksan F bir, ve yüzde üç buçuk yanlış alarm verdi. Random Forest, X G Boost ve kural tabanlı dedektörü geçti.",
"Ablasyonda her kanıtı tek tek çıkarıp modeli yeniden eğittim. En büyük düşüş mesaj içeriği, yani K1 çıkarılınca oldu.||Ablasyonda her kanıtı tek tek çıkarıp modeli yeniden eğittim. En büyük düşüş, mesaj içeriği, yani K bir çıkarılınca oldu.",
"Elektriksel iz modele verilince model saldırganın cihazını ezberledi: görmediği bir cihazda başarı 0,539'dan 0,288'e düştü.||Elektriksel iz modele verilince, model saldırganın cihazını ezberledi. Görmediği bir cihazda başarı, sıfır virgül beş yüz otuz dokuzdan, sıfır virgül iki yüz seksen sekize düştü.",
"Bu yüzden elektriksel izi modele koymuyorum; ayrı bir beyaz liste kontrolü olarak öneriyorum.",
"Federe öğrenmede iki tesis ham veri paylaşmadan ortak model eğitti; beş tohumda merkezî eğitime denk çıktı.",
"Dürüst bir not: ilk raporda daha yüksek sayılar vardı. Masum trafik master sorgularının birebir kopyasıydı ve sonucu şişiriyordu. Düzelttim; sayılar düştü ama artık güvenilir."],
html:`
<div class="abs" style="left:110px;top:150px">${etiket('SENTETİK',0)}</div>
<div class="abs" data-s="1" style="left:110px;top:220px;font-size:28px;font-weight:800">Saldırı var/yok F1</div>
${bars([['CNN–BiGRU',0.990,'var(--cyan)','0,990',1],['XGBoost',0.927,'#5b7895','0,927'],['Random Forest',0.914,'#5b7895','0,914'],['Kural tabanlı',0.690,'#5b7895','0,690']],110,265,780,1,1.0,230,54)}
<div class="abs" data-s="1" data-d="1.6" style="left:110px;top:490px;font-size:22px" class="mu"><span class="mu">yanlış alarm: bizim <b class="gr">0,035</b> · RF 0,443 · XGB 0,051 · kural 0,051</span></div>
<div class="abs" data-s="2" style="left:1000px;top:220px;font-size:28px;font-weight:800">Ablasyon · Makro-F1 (15 sınıf)</div>
${bars([['Dört kanıt (tam)',0.481,'#5b7895','0,481'],['− K1 içerik',0.407,'var(--red)','0,407',1],['− K2 zamanlama',0.484,'#5b7895','0,484'],['− K3 fizik',0.505,'#5b7895','0,505'],['− K4 iz',0.529,'#5b7895','0,529'],['Hat öznitelikleri',0.557,'var(--cyan)','0,557',1]],1000,265,860,2,0.65,260,46)}
<div class="abs card" data-s="3" data-a="p" style="left:110px;top:560px;width:840px;border-color:var(--red)"><div style="font-size:26px;font-weight:800">Görülmemiş cihaz testi</div><div style="font-size:44px;font-weight:900;margin-top:6px">0,539 → <span class="rd">0,288</span></div><div class="mu" style="font-size:21px">iz modele girince → <b class="rd">cihaz ezberi</b></div></div>
<div class="abs" data-s="4" data-a="p" style="left:110px;top:760px;font-size:26px;font-weight:800" class="gr"><span class="gr">→ iz modelde değil, ayrı beyaz liste kontrolü</span></div>
<div class="abs card" data-s="5" data-a="p" style="left:1000px;top:580px;width:860px"><div style="font-size:26px;font-weight:800">Federe (FedAvg, 5 tohum)</div><div style="font-size:40px;font-weight:900;margin-top:6px">0,551 <span class="mu" style="font-size:30px">≈</span> 0,542 <span class="mu" style="font-size:22px">merkezî</span></div><div class="mu" style="font-size:21px">ham veri paylaşılmadan denk</div></div>
<div class="abs card" data-s="6" data-a="p" style="left:1000px;top:780px;width:860px;border-color:var(--orange);font-size:23px">⚠️ Eski 0,83 / 0,88 <b class="rd">geçersiz</b>: N0 master sorgusunun kopyasıydı → düzeltildi</div>`},

/* 13 */{id:'gercek',chap:'Sonuçlar: gerçek donanım',
lines:[
"Şimdi asıl önemli kısım: gerçek donanım sonuçları.",
"Model birinci ve ikinci gecede eğitildi, hiç görmediği üçüncü gecede test edildi.",
"Saldırı türünü ayırmada Makro-F1 0,761. Random Forest 0,667, XGBoost 0,612, kural tabanı 0,592. Derin model hepsini geçti.||Saldırı türünü ayırmada Makro F bir, sıfır virgül yedi yüz altmış bir. Random Forest sıfır virgül altı yüz altmış yedi, X G Boost sıfır virgül altı yüz on iki, kural tabanı sıfır virgül beş yüz doksan iki. Derin model hepsini geçti.",
"Ama bir sorun vardı: ilk modelde yanlış alarm %36,5'ti.||Ama bir sorun vardı: ilk modelde yanlış alarm yüzde otuz altı buçuktu.",
"Teşhis ettim: hataların çoğu, normale benzemek için tasarlanmış düşük ve yavaş saldırı sınıfına gidiyordu.",
"Çare bir karar eşiği. Eşiği yalnızca eğitim gecelerinin doğrulama kısmıyla seçtim; test gecesine hiç bakmadan.",
"Sonuç: yanlış alarm %15,6'ya indi, yakalama %99,1'den %95,5'e geriledi. Bu bir takas ve bunu açıkça söylüyorum.||Sonuç: yanlış alarm yüzde on beş virgül altıya indi. Yakalama, yüzde doksan dokuzdan, yüzde doksan beş buçuğa geriledi. Bu bir takas, ve bunu açıkça söylüyorum.",
"Zayıf kalan sınıflar da var: sahte cevap, ani sıçrama ve sabit sapma. Fiziksel saldırıların alt türlerini ayırmak hâlâ zor."],
html:`
<div class="abs" style="left:110px;top:150px">${etiket('GERÇEK',0)}</div>
<div class="abs" style="left:110px;top:210px;display:flex;gap:16px;font-size:28px;font-weight:800">
 <div data-s="1" class="chip" style="background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan)">G1 + G2 → eğitim</div><div data-s="1" data-d=".6" class="chip" style="background:#f59e0b1a;border:1px solid var(--orange);color:var(--orange)">G3 → test (görülmemiş)</div></div>
<div class="abs" data-s="2" style="left:110px;top:300px;font-size:28px;font-weight:800">Makro-F1 · G3</div>
${bars([['CNN–BiGRU',0.761,'var(--green)','0,761',1],['Random Forest',0.667,'#5b7895','0,667'],['XGBoost',0.612,'#5b7895','0,612'],['Kural tabanı*',0.592,'#5b7895','0,592']],110,345,800,2,0.85,230,58)}
<div class="abs" data-s="2" data-d="2" style="left:110px;top:590px;font-size:19px;color:var(--muted)">*kural tabanı yalnız var/yok kararı verir</div>
<div class="abs" style="left:1000px;top:300px;width:860px">
 <div data-s="3" class="card" style="border-color:var(--red)"><div style="font-size:24px" class="mu">eşiksiz model · yanlış alarm</div><div style="font-size:64px;font-weight:900" class="rd">%36,5</div></div>
 <div data-s="4" data-a="p" class="card" style="margin-top:14px;font-size:24px">🔎 hataların çoğu → <b class="vi">X1 düşük ve yavaş</b> (normale benzemek üzere tasarlandı)</div>
 <div data-s="5" data-a="p" class="card" style="margin-top:14px;font-size:24px;border-color:var(--cyan)">🎚️ karar eşiği <b>yalnız G1+G2 doğrulama</b> ile seçildi · <b>G3'e bakılmadı</b></div>
</div>
<div class="abs" style="left:1000px;top:650px;display:flex;gap:16px">
 <div data-s="6" data-a="p" class="card" style="text-align:center;border-color:var(--green);padding:14px 26px"><div class="mu" style="font-size:20px">yanlış alarm</div><div style="font-size:42px;font-weight:900">36,5 → <span class="gr">15,6</span></div></div>
 <div data-s="6" data-a="p" data-d=".5" class="card" style="text-align:center;padding:14px 26px"><div class="mu" style="font-size:20px">yakalama</div><div style="font-size:42px;font-weight:900">99,1 → <span class="or">95,5</span></div></div>
</div>
<div class="abs card" data-s="7" data-a="p" style="left:110px;top:650px;width:830px;font-size:23px;line-height:1.55;border-color:var(--orange)">Zayıf sınıflar (duyarlılık): <b class="or">C4 sahte cevap 0,46</b> · <b class="or">S4 sıçrama 0,47</b> · <b class="rd">S6 sabit sapma 0,21</b><br><span class="mu">C1 sel ve C6 bozuk çerçeve: 1,00</span></div>`},

/* 14 */{id:'uc',chap:'Uçta çalışma, panel ve gizlilik',
lines:[
"Model Raspberry Pi 4'ün üzerinde, internete bağlanmadan çalışıyor.||Model Raspberry Pi dördün üzerinde, internete bağlanmadan çalışıyor.",
"Bir pencereyi değerlendirmek 0,74 milisaniye sürüyor; öznitelik çıkarımıyla birlikte yaklaşık 2 milisaniye.||Bir pencereyi değerlendirmek sıfır virgül yetmiş dört milisaniye sürüyor. Öznitelik çıkarımıyla birlikte yaklaşık iki milisaniye.",
"Üçüncü gecenin kaydını Pi 4'te gerçek zaman damgalarıyla oynattım: 42 saldırının hepsinde alarm verdi; %95'inde 1 saniyenin altında, ortalama 242 milisaniyede.||Üçüncü gecenin kaydını Pi dörtte gerçek zaman damgalarıyla oynattım. Kırk iki saldırının hepsinde alarm verdi. Yüzde doksan beşinde bir saniyenin altında, ortalama iki yüz kırk iki milisaniyede.",
"Alarm trafik ışığında ve web panelinde aynı anda görünüyor: yeşil normal, sarı şüpheli, kırmızı saldırı.",
"Uçta çalışmanın asıl nedeni hız değil, gizlilik: SCADA verisi tesisin dışına hiç çıkmıyor.||Uçta çalışmanın asıl nedeni hız değil, gizlilik: Skada verisi tesisin dışına hiç çıkmıyor.",
"Bu, 6G'nin iki temel fikriyle de örtüşüyor: uçta yapay zekâ ve ham veri paylaşmadan federe öğrenme. 6G'nin radyo kısmı ise kapsam dışı.||Bu, altı genin iki temel fikriyle de örtüşüyor: uçta yapay zekâ, ve ham veri paylaşmadan federe öğrenme. Altı genin radyo kısmı ise kapsam dışı."],
html:`
<div class="abs" style="left:110px;top:150px">${etiket('GERÇEK',0)}</div>
<div class="abs" style="left:110px;top:220px;display:flex;gap:18px">
 <div data-s="1" data-a="p" class="card" style="text-align:center;padding:16px 30px"><div style="font-size:56px;font-weight:900" class="cy">0,74 ms</div><div class="mu" style="font-size:21px">model çıkarımı (ONNX)</div></div>
 <div data-s="1" data-a="p" data-d=".6" class="card" style="text-align:center;padding:16px 30px"><div style="font-size:56px;font-weight:900">≈ 2 ms</div><div class="mu" style="font-size:21px">öznitelik + model + karar</div></div>
</div>
<div class="abs" style="left:110px;top:420px;width:840px">
 <div data-s="2" class="card" style="border-color:var(--green)"><div style="display:flex;gap:30px;align-items:flex-end"><div><div style="font-size:62px;font-weight:900" class="gr">%95</div><div class="mu" style="font-size:20px">1 sn içinde alarm</div></div><div><div style="font-size:44px;font-weight:900">242 ms</div><div class="mu" style="font-size:20px">ortalama gecikme</div></div><div><div style="font-size:44px;font-weight:900">42/42</div><div class="mu" style="font-size:20px">saldırıda alarm</div></div></div>
 <div class="mu" style="font-size:18px;margin-top:10px">Raspberry Pi 4 · kayıtlı G3 trafiği gerçek zaman damgalarıyla oynatıldı</div></div>
</div>
${photo('panel.png',1000,180,860,520,3,null,'')}
<div class="abs" data-s="3" data-d=".6" style="left:1000px;top:715px;display:flex;gap:16px;font-size:24px;font-weight:800"><span class="gr">● normal</span><span class="or">● şüpheli</span><span class="rd">● saldırı</span></div>
<div class="abs card" data-s="4" data-a="p" style="left:110px;top:650px;width:840px;border-color:var(--cyan);font-size:27px;font-weight:800">🔒 Gizlilik: <span class="cy">SCADA verisi tesisten çıkmaz</span></div>
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:760px;width:1750px;border-color:var(--violet);font-size:25px"><b class="vi">6G bağlamı:</b> uçta yapay zekâ ✓ · federe öğrenme ✓ (sentetik) · radyo / ağ dilimi → <span class="mu">kapsam dışı, gelecek çalışma</span></div>`},

/* 15 */{id:'sorun',chap:'Karşılaştığım sorunlar',
lines:[
"Proje boyunca çok sorunla karşılaştım. En öğretici olanları şunlar.",
"Bir slave bütün gün cevap vermedi. OpenOCD ile kartın yazmaçlarını çalışırken okudum ve buldum: bozuk bir jumper kablosu, sinyal karta hiç ulaşmıyordu.||Bir slave bütün gün cevap vermedi. Open O C D ile kartın yazmaçlarını çalışırken okudum ve buldum: bozuk bir jumper kablosu. Sinyal karta hiç ulaşmıyordu.",
"Raspberry Pi'nin mini UART'ı parite desteklemiyor; Bluetooth'u kapatıp tam UART'ı hatta verdim.||Raspberry Pi'nin mini U A R T'ı parite desteklemiyor. Bluetooth'u kapatıp, tam U A R T'ı hatta verdim.",
"Bekçi kaydı SD karta yazınca saniyelerce takılıyordu; kaydı RAM'e aldım.||Bekçi, kaydı S D karta yazınca saniyelerce takılıyordu. Kaydı RAM'e aldım.",
"Bekçi gevşek güç kablosu yüzünden yeniden başladı; servisleri systemd ile açılışta kendiliğinden kalkacak hale getirdim.||Bekçi gevşek güç kablosu yüzünden yeniden başladı. Servisleri sistem D ile, açılışta kendiliğinden kalkacak hale getirdim.",
"Bir de bekçinin UART'ı istek ve cevabı tek seferde teslim ediyor; bu yüzden slave'in cevap süresini ölçemiyorum. Bunu raporda sınırlılık olarak yazdım.||Bir de bekçinin U A R T'ı, istek ve cevabı tek seferde teslim ediyor. Bu yüzden slave'in cevap süresini ölçemiyorum. Bunu raporda sınırlılık olarak yazdım."],
html:`
<div class="abs" style="left:110px;top:170px;width:1750px;display:flex;flex-direction:column;gap:18px">
 ${[['🔌','Slave sessiz','bozuk jumper kablosu','OpenOCD ile yazmaç okuyarak teşhis',1],
    ['📡','Mini UART parite yok','8E1 çalışmıyor','Bluetooth kapat → tam UART (ttyAMA0)',2],
    ['💾','SD karta yazma takılıyor','5–13 sn donma','kayıt RAM\'e (/dev/shm)',3],
    ['⚡','Bekçi yeniden başladı','gevşek güç kablosu','systemd ile otomatik açılış',4],
    ['⏱️','Cevap süresi ölçülemiyor','UART tamponu (FIFO)','dürüst sınırlılık · F407 gözüne bırakıldı',5]].map(r=>`<div data-s="${r[4]}" data-a="l" style="display:flex;align-items:center;gap:22px"><div style="font-size:46px;width:70px">${r[0]}</div><div class="card" style="flex:1;border-color:var(--red)"><b style="font-size:26px">${r[1]}</b><div class="mu" style="font-size:20px">${r[2]}</div></div><div style="font-size:40px" class="mu">→</div><div class="card" style="flex:1.2;border-color:var(--green)"><b style="font-size:26px" class="gr">${r[3]}</b></div></div>`).join('')}
</div>
${ders('İşletim Sistemleri: sürücü, tampon, servis',4,.6)}`},

/* 16 */{id:'dersler',chap:'Derslerde öğrendiklerim nerede?',
lines:[
"Derslerde öğrendiklerimi bu projede nerede kullandım?",
"Yapay Sinir Ağları: CNN, GRU, dikkat, çapraz entropi, aşırı öğrenmeyi doğrulamayla önleme.||Yapay Sinir Ağları: C N N, G R U, dikkat, çapraz entropi, aşırı öğrenmeyi doğrulamayla önleme.",
"Veri Tabanı: kayıt şeması, zaman damgasıyla eşleştirme ve veri kalitesi denetimi.",
"Yazılım Gerçekleme ve Test: 31 Python testi, 19 gömülü birim testi, sanal hatla entegrasyon ve gerçek hatta uçtan uca test.||Yazılım Gerçekleme ve Test: otuz bir Python testi, on dokuz gömülü birim testi, sanal hatla entegrasyon, ve gerçek hatta uçtan uca test.",
"Bilgisayar Ağları: protokol katmanları, istek–cevap ve MQTT'nin yayınla-abone ol modeli.||Bilgisayar Ağları: protokol katmanları, istek cevap, ve M Q T T'nin yayınla abone ol modeli.",
"Gömülü sistemler: STM32, UART kesmesi, GPIO ve DAC. Devre temelleri: diferansiyel sinyal ve gerilim bölücü.||Gömülü sistemler: S T M otuz iki, U A R T kesmesi, G P I O ve D A C. Devre temelleri: diferansiyel sinyal ve gerilim bölücü.",
"İşletim sistemleri: tampon, sürücü, servis. İstatistik: ortalama, standart sapma, yüzdelik. Bilgi güvenliği: tehdit modeli ve saldırı tespiti."],
html:`
<div class="abs" style="left:110px;top:170px;width:1750px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px">
 ${[['🧠 Yapay Sinir Ağları','CNN · BiGRU · dikkat · çapraz entropi · doğrulamayla model seçimi',1],
    ['🗄️ Veri Tabanı','kayıt şeması · zaman+bayt JOIN · veri kalitesi raporu',2],
    ['🧪 Yazılım Gerçekleme ve Test','31 pytest · 19 gömülü test · sanal hat · uçtan uca',3],
    ['🌐 Bilgisayar Ağları','Modbus istek–cevap · CRC · MQTT yayınla/abone ol',4],
    ['🔧 Gömülü Sistemler','STM32 · HAL · UART kesmesi · GPIO · DAC',5],
    ['⚡ Devre Temelleri','diferansiyel RS-485 · gerilim bölücü · pull-up',5],
    ['💻 İşletim Sistemleri','UART tamponu · sürücü · systemd',6],
    ['📊 İstatistik','ortalama ± std · 5 tohum · p95',6],
    ['🔐 Bilgi Güvenliği','tehdit modeli · IDS/IPS · DoS · replay',6]].map((r,i)=>`<div data-s="${r[2]}" data-a="p" data-d="${r[2]>=5?(i%3)*.4:0}" class="card" style="min-height:150px"><div style="font-size:28px;font-weight:900">${r[0]}</div><div class="mu" style="font-size:22px;margin-top:8px;line-height:1.4">${r[1]}</div></div>`).join('')}
</div>`},

/* 17 */{id:'gelecek',chap:'Sırada ne var?',
lines:[
"Peki sırada ne var?",
"Gerçek veride kanıt ablasyonunu beş tohumla tamamlıyorum; betiği hazır, sonuçları rapora ekleyeceğim.",
"STM32F407 ile elektriksel izi gerçekten ölçmek; yazılımı yazıldı, kartta henüz denenmedi.||S T M otuz iki F dört yüz yedi ile elektriksel izi gerçekten ölçmek. Yazılımı yazıldı, kartta henüz denenmedi.",
"Kablosuz çapraz kontrolü kayıtlı veriyle modele katmak ve sahte MQTT saldırısını denemek.||Kablosuz çapraz kontrolü kayıtlı veriyle modele katmak, ve sahte M Q T T saldırısını denemek.",
"Daha uzun kayıtlar, daha çok cihaz ve gerçek çok tesisli federe öğrenme. Bir dil modeli eklenirse, gizlilik gereği yerelde çalışan bir model.",
"Hedef: bu çalışmayı danışman hocamla birlikte bir makaleye dönüştürmek.",
"Takvim: 25 Aralık'ta jüri sunumu ve final raporu teslimi.||Takvim: yirmi beş Aralıkta jüri sunumu, ve final raporu teslimi."],
html:`
<div class="abs" style="left:110px;top:170px;width:1080px;display:flex;flex-direction:column;gap:16px">
 ${[['📊','Gerçek veride ablasyon, 5 tohum','betik hazır → rapora',1],['🔬','STM32F407 elektriksel göz','yazılım yazıldı · kartta denenmedi',2],['📶','Kablosuz çapraz kontrol modele','+ sahte MQTT saldırısı',3],['🏭','Uzun kayıt · çok cihaz · çok tesisli federe','dil modeli eklenirse: yerel (ör. Ollama)',4]].map(r=>`<div data-s="${r[3]}" data-a="l" class="card" style="display:flex;gap:20px;align-items:center"><div style="font-size:42px">${r[0]}</div><div><b style="font-size:27px">${r[1]}</b><div class="mu" style="font-size:21px">${r[2]}</div></div></div>`).join('')}
</div>
<div class="abs card" data-s="5" data-a="p" style="left:1250px;top:170px;width:610px;border-color:var(--violet);text-align:center"><div style="font-size:56px">📝</div><div style="font-size:30px;font-weight:900" class="vi">Makale</div><div class="mu" style="font-size:22px;margin-top:6px">danışmanla birlikte</div></div>
<div class="abs card" data-s="6" data-a="p" style="left:1250px;top:430px;width:610px;border-color:var(--orange);text-align:center"><div style="font-size:24px" class="mu">25 Aralık 2026</div><div style="font-size:30px;font-weight:900" class="or">Jüri sunumu + final rapor</div></div>`},

/* 18 */{id:'kapanis',chap:'Özet',
lines:[
"Toparlayalım.",
"Hatta asla yazamayan, ucuz bir Raspberry Pi gerçek bir Modbus hattında saldırıların %95'ini bir saniyenin altında yakalıyor.||Hatta asla yazamayan, ucuz bir Raspberry Pi, gerçek bir Modbus hattında saldırıların yüzde doksan beşini bir saniyenin altında yakalıyor.",
"Hiç görmediği gecede Makro-F1 0,761 ile klasik yöntemleri geçiyor; yanlış alarm 0,156 ve iyileştirilecek en önemli nokta bu.||Hiç görmediği gecede Makro F bir sıfır virgül yedi yüz altmış bir ile klasik yöntemleri geçiyor. Yanlış alarm sıfır virgül yüz elli altı, ve iyileştirilecek en önemli nokta bu.",
"Ve en önemlisi, yüksek bir sayının kaynağını sorgulayan bir yöntem: ablasyon, görülmemiş cihaz testi ve gece bazlı bölme.",
"Dinlediğin için teşekkürler. Sorularını bekliyorum."],
html:`
<div class="abs" style="left:110px;top:170px;width:1750px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px">
 ${[['0,761','Makro-F1 · görülmemiş gece','var(--green)',2],['%95','1 sn içinde alarm · Pi 4','var(--cyan)',1],['0,156','yanlış alarm (eşik öncesi 0,365)','var(--orange)',2],['600/600','üç slave, gerçek hat','var(--text)',1]].map((k,i)=>`<div data-s="${k[3]}" data-a="p" data-d="${i*.3}" class="card" style="text-align:center;border-color:${k[2]}"><div style="font-size:64px;font-weight:900;color:${k[2]}">${k[0]}</div><div class="mu" style="font-size:22px">${k[1]}</div></div>`).join('')}
</div>
<div class="abs" style="left:110px;top:440px;display:flex;gap:16px">${['🧪 ablasyon','🖥️ görülmemiş cihaz testi','🌙 gece bazlı bölme'].map((t,i)=>`<div data-s="3" data-a="p" data-d="${i*.4}" class="chip" style="background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan);font-size:28px">${t}</div>`).join('')}</div>
<div class="abs" data-s="4" style="left:110px;top:560px;width:1750px;text-align:center">
 <div style="font-size:64px;font-weight:900">Teşekkürler 🙏</div>
 <div class="mu" style="font-size:28px;margin-top:14px">Abdulkadir Elaldı · Danışman: Doç. Dr. Muammer Türkoğlu · Samsun Üniversitesi Yazılım Mühendisliği</div>
</div>`}
];
if(typeof module!=='undefined')module.exports=SAHNELER;
