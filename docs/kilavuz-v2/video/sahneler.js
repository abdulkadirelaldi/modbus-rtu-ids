// Sahne tanımları. lines: "altyazı||seslendirme" (seslendirme yoksa altyazı okunur)
const G='../gorseller/';
const dot=(path,dur,color,ph,s,d)=>`<div data-s="${s}" data-a="i" ${d?`data-d="${d}"`:''}><div class="dot" style="offset-path:path('${path}');animation:mv ${dur}s linear ${(-ph*dur).toFixed(2)}s infinite;background:${color};color:${color}"></div></div>`;
const shot=(path,dur,color,s,d,lbl)=>`<div data-s="${s}" data-a="i" ${d?`data-d="${d}"`:''}><div data-s="${s}" ${d?`data-d="${d}"`:''} data-a="mvOnce ${dur}s ease-in-out" class="dot" style="offset-path:path('${path}');background:${color};color:${color};width:${lbl?'auto':'18px'};height:${lbl?'auto':'18px'};${lbl?'padding:6px 14px;border-radius:10px;font:700 22px Menlo,monospace;color:#04121f;box-shadow:0 0 18px '+color:''}">${lbl||''}</div></div>`;
const box=(x,y,w,h,title,sub,col,s,d,extra='')=>`<div class="abs card" data-s="${s}" ${d!=null?`data-d="${d}"`:''} style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-color:${col||'var(--line)'};${extra}"><div style="font-size:28px;font-weight:800;color:${col||'var(--text)'}">${title}</div>${sub?`<div style="font-size:20px;color:var(--muted);margin-top:6px;line-height:1.3">${sub}</div>`:''}</div>`;
const photo=(src,x,y,w,h,s,d,cap)=>`<div class="abs" data-s="${s}" data-a="p" ${d!=null?`data-d="${d}"`:''} style="left:${x}px;top:${y}px;width:${w}px"><div class="photo" style="height:${h}px"><img src="${G}${src}"></div>${cap?`<div style="font-size:24px;font-weight:700;margin-top:10px">${cap}</div>`:''}</div>`;

const SAHNELER=[
/* 1 */{id:'acilis',chap:'Giriş',
lines:[
"Selam! Bu videoda bitirme projemizin yeni halini baştan sona birlikte konuşacağız.",
"Hocalarımız projeyi makaleye çevirmek için dört şey önerdi: SCADA, kablosuz IoT, daha fazla saldırı ve 6G.||Hocalarımız projeyi makaleye çevirmek için dört şey önerdi: Skada, kablosuz nesnelerin interneti, daha fazla saldırı ve altı ge.",
"Ne yapıyoruz, neden yapıyoruz, nasıl yapıyoruz; hepsini sırayla, adım adım anlatacağım.",
"Kahveni al, başlıyoruz."],
html:`
<div class="abs" style="left:160px;top:230px;width:1600px">
 <div data-s="-1" class="chip" style="background:#0ea5e922;color:var(--cyan);border:1px solid var(--cyan)">BİTİRME PROJESİ → MAKALE · 2026–2027</div>
 <h1 class="big" data-s="-1" data-d=".3" style="margin-top:30px">Hibrit SCADA / IIoT Ağları için<br><span class="cy">Uçta Çalışan</span> Saldırı Tespit Ağ Geçidi</h1>
 <div data-s="-1" data-d=".6" style="font-size:34px;color:var(--muted);margin-top:24px">Bayttan fiziğe: çok katmanlı kanıt füzyonu · Raspberry Pi 5</div>
</div>
<div class="abs" style="left:160px;top:640px;display:flex;gap:26px">
 ${[['SCADA','var(--cyan)'],['Kablosuz IoT','var(--green)'],['Daha çok saldırı','var(--red)'],['6G','var(--violet)']].map((b,i)=>`<div data-s="1" data-a="p" data-d="${1.2+i*.9}" class="card" style="border-color:${b[1]};font-size:34px;font-weight:800;color:${b[1]};padding:22px 40px">${b[0]}</div>`).join('')}
</div>
<div class="abs" style="left:160px;top:800px;display:flex;gap:60px;font-size:44px;font-weight:800">
 <span data-s="2" data-d=".2">Ne?</span><span data-s="2" data-d="1.2" class="or">Neden?</span><span data-s="2" data-d="2.4" class="cy">Nasıl?</span>
 <span data-s="3" data-a="p" style="font-size:60px">☕</span>
</div>`},

/* 2 */{id:'problem',chap:'Problem',
lines:[
"Önce hatırlayalım: fabrikalarda, su tesislerinde cihazlar hâlâ Modbus RTU ile konuşuyor.||Önce hatırlayalım: fabrikalarda, su tesislerinde cihazlar hâlâ Modbus R T U ile konuşuyor.",
"Bu protokolde kimlik yok, şifre yok, imza yok.",
"Çerçevenin sonunda bir CRC var ama o sadece kazara bozulmayı yakalar.||Çerçevenin sonunda bir C R C var. Ama o sadece kazara bozulmayı yakalar.",
"Saldırgan CRC'yi kendisi hesaplar ve 'pompayı kapat' komutunu sanki ustaymış gibi gönderir.||Saldırgan C R C'yi kendisi hesaplar, ve pompayı kapat komutunu sanki ustaymış gibi gönderir.",
"İşte bizim ağ geçidimiz bu sahte komutları yakalamak için var."],
html:`
<svg class="full">
 <line x1="330" y1="430" x2="1650" y2="430" stroke="#38bdf8" stroke-width="6" stroke-linecap="round" class="d" pathLength="1" data-s="0" data-a="d"/>
 <line x1="330" y1="444" x2="1650" y2="444" stroke="#f59e0b" stroke-width="6" stroke-linecap="round" class="d" pathLength="1" data-s="0" data-a="d" data-d=".2"/>
 ${[700,1050,1400].map((x,i)=>`<line x1="${x}" y1="444" x2="${x}" y2="520" stroke="#8aa4bf" stroke-width="4" data-s="0" data-d="${.6+i*.2}"/>`).join('')}
</svg>
${box(120,360,210,150,'USTA','Master · PLC','var(--cyan)',0)}
${box(600,520,200,120,'Sıcaklık','Slave 1','',0,.6)}
${box(950,520,200,120,'Pompa','Slave 2','',0,.8)}
${box(1300,520,200,120,'Tank','Slave 3','',0,1)}
<div class="abs" data-s="4" data-a="i" style="left:950px;top:520px;width:200px;height:120px;border-radius:18px;border:3px solid var(--red);background:#2a0f14;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;color:var(--red)" ><span class="blink">DURDU</span></div>
${dot('M330,430 L1650,430',3.2,'#38bdf8',0,0,1)}
<div class="abs" style="left:300px;top:200px;display:flex;gap:30px">
 ${['Kimlik','Şifre','İmza'].map((k,i)=>`<div data-s="1" data-a="p" data-d="${i*.7}" class="card" style="font-size:32px;font-weight:800;padding:14px 30px">${k} <span class="rd">✗</span></div>`).join('')}
</div>
<div class="abs" data-s="2" style="left:300px;top:700px;display:flex;gap:10px;font:700 40px Menlo,monospace">
 ${['02','05','00 00','00 00'].map((b,i)=>`<div class="card" style="padding:14px 22px">${b}</div>`).join('')}
 <div class="card" style="padding:14px 22px;border-color:var(--orange);color:var(--orange)">CD F9</div>
</div>
<div class="abs" data-s="2" data-d=".8" style="left:1180px;top:712px;font-size:28px;width:600px"><span class="or" style="font-weight:800">CRC</span> = kazara bozulma kontrolü<br><span class="mu">kilit değil · anahtar yok</span></div>
<div class="abs" data-s="3" data-a="r" style="left:1660px;top:250px;width:220px;height:150px;border-radius:18px;border:2px solid var(--red);background:#2a0f14;text-align:center;padding-top:20px"><div style="font-size:54px">💀</div><div style="font-size:22px;font-weight:800;color:var(--red)">Saldırgan</div></div>
<svg class="full"><path d="M1770,400 C1770,430 1700,430 1650,437" stroke="#ef4444" stroke-width="5" fill="none" class="d" pathLength="1" data-s="3" data-a="d" data-d=".4"/></svg>
${shot('M1650,437 L1050,437',1.8,'#ef4444',3,1.2,'02 05 00 00 00 00 CD F9')}
<div class="abs" data-s="4" data-a="p" data-d=".5" style="left:1150px;top:690px;width:620px;text-align:center"><div class="card" style="border-color:var(--green);font-size:34px;font-weight:800;color:var(--green)">🛡️ Uç saldırı tespit ağ geçidi</div></div>`},

/* 3 */{id:'scada',chap:'SCADA nedir?',
lines:[
"Peki SCADA ne demek? Açılımı: Supervisory Control and Data Acquisition, yani denetleyici kontrol ve veri toplama.||Peki Skada ne demek? İngilizce açılımı, denetleyici kontrol ve veri toplama demek.",
"Tek bir cihaz değil; bir tesisi uzaktan izleyen ve yöneten sistemin tamamı.",
"Gerçek hayatta böyle kontrol odaları olarak görürsün: operatör ekranlardan bütün tesisi izler.",
"Endüstride bu yapı katmanlarla anlatılır. Buna Purdue modeli denir.||Endüstride bu yapı katmanlarla anlatılır. Buna, Pördü modeli denir.",
"En altta, seviye sıfırda, sensörler ve pompalar var.",
"Seviye birde onları yöneten PLC ve RTU'lar.||Seviye birde onları yöneten, P L C ve R T U'lar.",
"Seviye ikide SCADA ana bilgisayarı ve operatör ekranı, yani HMI.||Seviye ikide Skada ana bilgisayarı ve operatör ekranı, yani H M I.",
"Üstte de geçmiş veri kayıtları ve şirket ağı.",
"Seviye bir ile iki arasındaki konuşma Modbus gibi protokollerle olur. Bizim sahamız tam burası."],
html:`
<div class="abs" style="left:140px;top:170px;width:1640px;text-align:center">
 <div data-s="0" style="font-size:60px;font-weight:900;letter-spacing:6px">S · C · A · D · A</div>
 <div data-s="0" data-d="1.2" style="font-size:32px;color:var(--muted);margin-top:10px"><b class="cy">S</b>upervisory <b class="cy">C</b>ontrol <b class="cy">a</b>nd <b class="cy">D</b>ata <b class="cy">A</b>cquisition → <b>denetleyici kontrol ve veri toplama</b></div>
 <div data-s="1" data-o="3" style="font-size:30px;margin-top:22px">Bir cihaz değil → <span class="or" style="font-weight:800">tesisi izleyen ve yöneten sistemin tamamı</span></div>
</div>
<div data-s="2" data-a="p" data-o="3" class="abs" style="left:260px;top:420px;width:820px"><div class="photo" style="height:440px"><img data-s="2" data-a="k" src="${G}scada.jpg"></div><div class="cap">Gerçek bir SCADA kontrol odası (NEWater, Singapur) · Foto: Z22, CC BY-SA 4.0</div></div>
<div data-s="2" data-a="p" data-d=".8" data-o="3" class="abs" style="left:1120px;top:420px;width:560px"><div class="photo" style="height:440px"><img src="${G}scada2.jpg" style="object-position:30% 50%"></div><div class="cap">Operatör SCADA panelinde · U.S. Navy, kamu malı</div></div>
<div class="abs" data-s="3" data-d=".4" style="left:0;right:0;top:300px;text-align:center;font-size:40px;font-weight:800">Purdue modeli</div>
${[
 ['Seviye 3–5','Historian · MES · şirket ağı · internet','#a78bfa',7],
 ['Seviye 2','SCADA master + HMI (operatör ekranı)','#38bdf8',6],
 ['Seviye 1','PLC / RTU — sahadaki kontrol cihazları','#22c55e',5],
 ['Seviye 0','Sensörler ve eyleyiciler: termometre, pompa, vana','#f59e0b',4]
].map((r,i)=>{const w=820+i*170;return `<div class="abs card" data-s="${r[3]}" style="left:${960-w/2}px;top:${380+i*125}px;width:${w}px;height:105px;border-color:${r[2]};display:flex;align-items:center;gap:30px"><span style="font-size:30px;font-weight:900;color:${r[2]};width:190px">${r[0]}</span><span style="font-size:28px">${r[1]}</span></div>`}).join('')}
<div class="abs" data-s="8" data-a="x" style="left:420px;top:619px;width:1080px;height:14px;background:var(--orange);border-radius:7px;box-shadow:0 0 30px var(--orange)"></div>
<div class="abs" data-s="8" data-d=".6" data-a="r" style="left:1560px;top:560px;font-size:30px;font-weight:900;color:var(--orange);width:330px">⟵ Modbus<br><span style="font-size:24px;color:var(--text)">bizim sahamız</span></div>
<div class="abs" data-s="5" data-a="r" style="left:1650px;top:770px;width:230px"><div class="photo" style="height:120px"><img src="${G}plc.jpg"></div><div class="cap">PLC örnekleri · CC BY-SA 3.0</div></div>`},

/* 4 */{id:'mini',chap:'SCADA nedir?',
lines:[
"Şimdi güzel haber: bizim masa üstü düzeneğimiz zaten küçük bir SCADA.||Şimdi güzel haber: bizim masa üstü düzeneğimiz, zaten küçük bir Skada.",
"HP dizüstü bilgisayarda çalışan Python master, SCADA ana bilgisayarı ve operatör ekranı rolünde.||Makte çalışan paytın master, Skada ana bilgisayarı ve operatör ekranı rolünde.",
"Üç farklı STM32 Nucleo kartı, sahadaki RTU'lar.||Üç farklı S T M otuz iki Nükleo kartı, sahadaki R T U'lar.",
"Sıcaklık, pompa ve tank da seviye sıfırdaki fiziksel süreç.",
"Yani hocanın 'bu zaten SCADA' demesi bu. Hiçbir şeyi çöpe atmıyoruz; projeyi daha büyük bir literatüre yerleştiriyoruz.||Yani hocanın, bu zaten Skada, demesi bu. Hiçbir şeyi çöpe atmıyoruz. Projeyi daha büyük bir literatüre yerleştiriyoruz."],
html:`
<div class="abs" style="left:200px;top:170px;font-size:34px;font-weight:800" data-s="0">Endüstri</div>
<div class="abs" style="left:1180px;top:170px;font-size:34px;font-weight:800" data-s="0" data-d=".3">Bizim masa</div>
${[['Seviye 2','SCADA + HMI','#38bdf8',1],['Seviye 1','RTU / PLC','#22c55e',2],['Seviye 0','Süreç','#f59e0b',3]].map((r,i)=>`
 <div class="abs card" data-s="0" data-d="${.3+i*.3}" style="left:160px;top:${250+i*200}px;width:560px;height:150px;border-color:${r[2]}"><div style="font-size:32px;font-weight:900;color:${r[2]}">${r[0]}</div><div style="font-size:28px;margin-top:8px">${r[1]}</div></div>`).join('')}
${box(1140,250,620,150,'💻 HP laptop · Python master','pymodbus ile her 500 ms\'de sorgu + basit panel','var(--cyan)',1,.6)}
${box(1140,450,620,150,'Nucleo G071RB · F401RE · L152RE','Slave 1 sıcaklık · Slave 2 pompa · Slave 3 tank','var(--green)',2,.6)}
${box(1140,650,620,150,'🌡️ Sıcaklık · ⚙️ Pompa · 🛢️ Tank','fiziksel olarak tutarlı sahte süreç','var(--orange)',3,.6)}
<svg class="full">${[1,2,3].map((s,i)=>`<path d="M720,${325+i*200} C900,${325+i*200} 960,${325+i*200} 1140,${325+i*200}" stroke="${['#38bdf8','#22c55e','#f59e0b'][i]}" stroke-width="5" fill="none" stroke-dasharray="1" class="d" pathLength="1" data-s="${s}" data-a="d"/>`).join('')}</svg>
<div class="abs card" data-s="4" data-a="p" style="left:410px;top:830px;width:1100px;text-align:center;border-color:var(--green);font-size:32px;font-weight:800;padding:16px">✅ Düzenek aynı kalıyor → çerçeve: <span class="cy">SCADA güvenliği</span></div>`},

/* 5 */{id:'rs485',chap:'Kablolu hat',
lines:[
"Kablolu tarafımız RS-485 hattı. Hızlıca hatırlayalım.||Kablolu tarafımız, R S dört yüz seksen beş hattı. Hızlıca hatırlayalım.",
"Bu hat iki tel kullanır: A ve B. Bilgi tellerin kendisinde değil, aralarındaki farkta taşınır.",
"Dışarıdan gelen gürültü iki tele aynı anda biner; fark değişmez. Bu yüzden fabrikada bile sağlam çalışır.",
"Tüm cihazlar aynı hatta, inci dizisi gibi sıralanır. İki uca 120 ohm sonlandırma direnci koyarız.||Tüm cihazlar aynı hatta, inci dizisi gibi sıralanır. İki uca, yüz yirmi ohm sonlandırma direnci koyarız.",
"Ve önemli bir detay: her verici bu hatta kendi elektriksel izini bırakır. Bunu birazdan kullanacağız."],
css:`.wv{fill:none;stroke-width:5}`,
html:`
<svg class="full">
 <g data-s="1" data-o="3">
  <text x="150" y="275" fill="#38bdf8" font-size="32" font-weight="800">A</text>
  <text x="150" y="425" fill="#f59e0b" font-size="32" font-weight="800">B</text>
  <text x="110" y="625" fill="#22c55e" font-size="30" font-weight="800">A − B</text>
  <path class="wv d" pathLength="1" data-s="1" data-a="d" stroke="#38bdf8" d="M220,300 h120 v-60 h120 v60 h240 v-60 h120 v60 h120 v-60 h240 v60 h120 v-60 h120 v60 h200"/>
  <path class="wv d" pathLength="1" data-s="1" data-a="d" data-d=".2" stroke="#f59e0b" d="M220,390 h120 v60 h120 v-60 h240 v60 h120 v-60 h120 v60 h240 v-60 h120 v60 h120 v-60 h200"/>
  <path class="wv d" pathLength="1" data-s="1" data-a="d" data-d=".6" stroke="#22c55e" d="M220,650 h120 v-80 h120 v80 h240 v-80 h120 v80 h120 v-80 h240 v80 h120 v-80 h120 v80 h200"/>
  <g data-s="2" data-a="i">
   <path d="M220,300 q20,-25 40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0" stroke="#ef4444" stroke-width="3" fill="none" opacity=".8"/>
   <path d="M220,420 q20,-25 40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0 t40,0" stroke="#ef4444" stroke-width="3" fill="none" opacity=".8"/>
   <text x="1660" y="370" fill="#ef4444" font-size="28" font-weight="800">⚡ gürültü</text>
   <text x="1520" y="620" fill="#22c55e" font-size="30" font-weight="800">fark temiz ✓</text>
  </g>
 </g>
 <g data-s="3" data-a="i">
  <line x1="260" y1="380" x2="1660" y2="380" stroke="#38bdf8" stroke-width="6"/>
  <line x1="260" y1="410" x2="1660" y2="410" stroke="#f59e0b" stroke-width="6"/>
  ${[260,1660].map(x=>`<rect x="${x-22}" y="360" width="44" height="70" rx="6" fill="#132a43" stroke="#f472b6" stroke-width="4"/><text x="${x}" y="470" text-anchor="middle" fill="#f472b6" font-size="26" font-weight="800">120 Ω</text>`).join('')}
  ${[['Master',480],['Slave 1',820],['Slave 2',1160],['Slave 3',1460]].map(n=>`<line x1="${n[1]}" y1="410" x2="${n[1]}" y2="530" stroke="#8aa4bf" stroke-width="4"/><rect x="${n[1]-100}" y="530" width="200" height="90" rx="14" fill="#132a43" stroke="#1f3d5c" stroke-width="2"/><text x="${n[1]}" y="585" text-anchor="middle" fill="#e6f1fb" font-size="28" font-weight="700">${n[0]}</text>`).join('')}
 </g>
 <g data-s="4" data-a="i">${[480,820,1160,1460].map((x,i)=>`<text x="${x}" y="720" text-anchor="middle" font-size="64" font-weight="900" fill="${['#38bdf8','#22c55e','#f59e0b','#a78bfa'][i]}" class="pulse">∿</text><text x="${x}" y="770" text-anchor="middle" fill="${['#38bdf8','#22c55e','#f59e0b','#a78bfa'][i]}" font-size="22" font-weight="800">imza #${i+1}</text>`).join('')}</g>
</svg>
<div class="abs" data-s="3" data-d=".8" style="left:420px;top:240px;font-size:30px;font-weight:700">bus topolojisi · sonlandırma <span style="color:var(--pink)">yalnızca iki uçta</span> · ortak GND</div>`},

/* 6 */{id:'mqtt',chap:'Kablosuz IIoT',
lines:[
"Şimdi yeni kısım: kablosuz endüstriyel IoT.||Şimdi yeni kısım: kablosuz endüstriyel nesnelerin interneti.",
"Uzaktaki bir depoya kablo çekmek pahalıysa, sensörü Wi-Fi ile bağlarsın.||Uzaktaki bir depoya kablo çekmek pahalıysa, sensörü vay fay ile bağlarsın.",
"Bunun için ESP32 kullanacağız: içinde Wi-Fi olan, birkaç yüz liralık bir mikrodenetleyici.||Bunun için, E S P otuz iki kullanacağız. İçinde vay fay olan, birkaç yüz liralık bir mikrodenetleyici.",
"Haberleşme MQTT ile olur. Mantığı bir postane gibi düşün.||Haberleşme, M Q T T ile olur. Mantığı bir postane gibi düşün.",
"Sensör mesajını bir konu başlığına bırakır; buna publish denir.||Sensör mesajını bir konu başlığına bırakır. Buna pablış denir.",
"Ortadaki broker, yani postane, bu mesajı o konuya abone olan herkese dağıtır.||Ortadaki brokır, yani postane, bu mesajı o konuya abone olan herkese dağıtır.",
"Broker'ı Raspberry Pi üzerinde Mosquitto programıyla çalıştıracağız.||Brokırı, Raspberi pay üzerinde, Moskito programıyla çalıştıracağız.",
"Dikkat: standart kurulumda kimse kimliğini kanıtlamıyor. Saldırgan da sensör adına mesaj bırakabilir."],
html:`
${photo('esp32.jpg',140,300,330,250,2,0,'ESP32 · Wi-Fi + Bluetooth')}
<div class="abs cap" data-s="2" style="left:140px;top:610px">Foto: Edwiyanto, CC BY-SA 4.0</div>
<div class="abs" data-s="1" data-a="p" style="left:200px;top:180px;font-size:90px">📡</div>
<div class="abs card" data-s="3" data-a="p" style="left:760px;top:340px;width:400px;height:220px;border-color:var(--orange);text-align:center"><div style="font-size:60px">🏤</div><div style="font-size:34px;font-weight:900;color:var(--orange)">Broker</div><div style="font-size:22px" class="mu">Mosquitto · Raspberry Pi 5</div></div>
${[['🖥️ SCADA master / HMI',260],['📊 Canlı panel',440],['🗄️ Kayıt (historian)',620]].map((s,i)=>`<div class="abs card" data-s="5" data-d="${i*.3}" style="left:1450px;top:${s[1]}px;width:380px;font-size:26px;font-weight:700">${s[0]}<div style="font-size:18px" class="mu">abone: tesis/depo/#</div></div>`).join('')}
${shot('M470,420 L760,440',1.4,'#22c55e',4,.4,'tesis/depo/seviye = 72')}
${[300,480,660].map((y,i)=>shot(`M1160,450 L1450,${y+40}`,1.2,'#22c55e',5,1+i*.2,'72'))}
<div class="abs card" data-s="7" data-a="p" style="left:520px;top:690px;width:300px;border-color:var(--red);text-align:center"><div style="font-size:50px">💀</div><div style="color:var(--red);font-weight:800;font-size:24px">Saldırgan Pi 4 (aynı Wi-Fi)</div></div>
${shot('M820,760 L900,560',1.2,'#ef4444',7,1,'seviye = 50')}
${[300,480,660].map((y,i)=>shot(`M1160,450 L1450,${y+40}`,1.2,'#ef4444',7,2.4+i*.2,'50 ⚠'))}
<div class="abs" data-s="7" data-d="3.6" style="left:900px;top:820px;font-size:28px;font-weight:800;color:var(--red)">varsayılan ayarda kimlik doğrulama yok</div>`},

/* 7 */{id:'mimari',chap:'Yeni mimari',
lines:[
"Hepsini birleştirelim. İşte yeni sistemimizin tamamı.",
"Solda kablolu saha: master, üç slave ve RS-485 hattı.||Solda kablolu saha: master, üç sleyv, ve R S dört yüz seksen beş hattı.",
"Sağda kablosuz saha: iki ESP32 sensör ve MQTT.||Sağda kablosuz saha: iki E S P otuz iki sensör, ve M Q T T.",
"Ortada her şeyi gören tek göz: Raspberry Pi 5, yani uç ağ geçidimiz. F407 Discovery kartı da ona hattın elektriğini taşır.||Ortada her şeyi gören tek göz: Raspberi pay beş, yani uç ağ geçidimiz. F dört yüz yedi Diskavıri kartı da, ona hattın elektriğini taşır.",
"Pi iki tarafı da aynı anda dinler, zaman damgası basar, modeline sorar ve gerekirse alarm verir.||Pay, iki tarafı da aynı anda dinler, zaman damgası basar, modeline sorar, ve gerekirse alarm verir.",
"Kablolu tarafta Pi'nin gönderme pinini bilerek boş bırakıyoruz. Yani hatta asla yazamaz; bu donanımla garanti.||Kablolu tarafta, payın gönderme pinini bilerek boş bırakıyoruz. Yani hatta asla yazamaz. Bu, donanımla garanti.",
"Saldırgan ise ayrı bir Raspberry Pi 4. İki taraftan da saldırır: kendi RS-485 dönüştürücüsüyle hatta, Wi-Fi'yle de kablosuz ağda.||Saldırgan ise ayrı bir Raspberi pay dört. İki taraftan da saldırır: kendi R S dört seksen beş dönüştürücüsüyle hatta, vay fay'la da kablosuz ağda."],
html:`
<div class="abs" data-s="1" style="left:90px;top:160px;font-size:26px;font-weight:900;color:var(--cyan)">KABLOLU SAHA · RS-485 · 19200 8E1</div>
<div class="abs" data-s="2" style="left:1290px;top:160px;font-size:26px;font-weight:900;color:var(--green)">KABLOSUZ SAHA · Wi-Fi · MQTT</div>
<svg class="full">
 <g data-s="1" data-a="i">
  <line x1="120" y1="640" x2="760" y2="640" stroke="#38bdf8" stroke-width="6"/><line x1="120" y1="656" x2="760" y2="656" stroke="#f59e0b" stroke-width="6"/>
  ${[200,380,560,720].map(x=>`<line x1="${x}" y1="656" x2="${x}" y2="720" stroke="#8aa4bf" stroke-width="3"/>`).join('')}
  <line x1="200" y1="640" x2="200" y2="560" stroke="#8aa4bf" stroke-width="3"/>
 </g>
 <g data-s="2" data-a="i">
  ${[[1440,330],[1440,560]].map(p=>`<path d="M${p[0]},${p[1]+40} Q1250,${p[1]+60} 1130,470" stroke="#22c55e" stroke-width="3" fill="none" stroke-dasharray="10 10"/>`).join('')}
 </g>
 <g data-s="3" data-a="i">
  <path d="M760,648 C860,648 860,520 900,520" stroke="#38bdf8" stroke-width="5" fill="none"/>
 </g>
</svg>
${box(100,450,200,110,'💻 Master','pymodbus','var(--cyan)',1,.2)}
${['S1 sıcaklık','S2 pompa','S3 tank'].map((s,i)=>box(285+i*180,720,170,90,s.split(' ')[0],s.split(' ')[1],'',1,.4+i*.2)).join('')}
${box(1440,330,360,120,'📡 ESP32 #1','hat akışı (pompa)','var(--green)',2,.2)}
${box(1440,560,360,120,'📡 ESP32 #2','tank seviyesi','var(--green)',2,.5)}
<div class="abs card" data-s="3" data-a="p" style="left:900px;top:330px;width:230px;height:420px;border-color:var(--orange);text-align:center;padding:18px 10px">
 <img src="${G}pi5y.jpg" style="width:200px;border-radius:10px">
 <div style="font-size:28px;font-weight:900;color:var(--orange);margin-top:10px">Pi 5</div>
 <div style="font-size:18px;margin-top:10px;line-height:1.6;text-align:left;padding-left:12px">Kol 1 · RS-485 dinle<br>Kol 2 · MQTT broker<br>Füzyon modeli<br>Panel · alarm</div>
</div>
${dot('M760,648 C860,648 860,520 900,520',1.4,'#38bdf8',0,4)}
${dot('M1440,370 Q1250,390 1130,470',1.6,'#22c55e',.3,4)}
${dot('M1440,600 Q1250,620 1130,470',1.6,'#22c55e',.7,4)}
${dot('M120,648 L760,648',2.4,'#38bdf8',.2,4)}
<div class="abs" data-s="4" data-a="p" data-d="1.4" style="left:930px;top:770px;width:180px;text-align:center"><div style="font-size:54px" class="blink">🚨</div></div>
<div class="abs card" data-s="5" data-a="p" style="left:560px;top:200px;width:560px;border-color:var(--pink)"><div style="font-size:26px;font-weight:800;color:var(--pink)">GPIO14 (TX) → bilerek BOŞ</div><div class="mu" style="font-size:20px">pasif dinleme · hatta yazamaz · IPS değil, IDS</div></div>
${box(80,830,330,100,'💀 Pi 4','Waveshare · hatta','var(--red)',6,0,'padding:14px 20px')}
${box(560,470,300,110,'👁 F407 Disco','elektrik gözü → Pi 5','var(--violet)',3,.6)}
${box(1450,780,360,100,'💀 Pi 4','aynı Wi-Fi · sahte MQTT','var(--red)',6,.6,'padding:14px 20px')}`},

/* 8 */{id:'donanim',chap:'Donanım',
lines:[
"Masada hangi parçalar olacak, gerçek hallerine bakalım. Kart satın almıyoruz: bir Raspberry Pi 5 ve dört STM32 kartı elde; Raspberry Pi 4 ile iki ESP32 hocadan ödünç.||Masada hangi parçalar olacak, gerçek hallerine bakalım. Kart satın almıyoruz. Bir Raspberi pay beş, ve dört S T M otuz iki kartı elde. Raspberi pay dört ile iki E S P otuz iki, hocadan ödünç.",
"Sadece iki Raspberry yetiyor. Pi 5 bekçimiz, Pi 4 saldırgan. İkisi ayrı cihaz olmalı ki saldırı yazılımı bekçinin ölçümünü bozmasın.||Sadece iki Raspberi yetiyor. Pay beş bekçimiz, pay dört saldırgan. İkisi ayrı cihaz olmalı ki, saldırı yazılımı bekçinin ölçümünü bozmasın.",
"Üç slave üç farklı STM32 ailesinden: G071 sıcaklık, F401 pompa, L152 tank. Çekirdekleri ve saatleri farklı; hatta bıraktıkları elektrik imzaları da farklı olur.||Üç sleyv, üç farklı S T M otuz iki ailesinden: G sıfır yetmiş bir sıcaklık, F dört yüz bir pompa, L yüz elli iki tank. Çekirdekleri ve saatleri farklı. Hatta bıraktıkları elektrik imzaları da farklı olur.",
"F407 Discovery elektriksel gözümüz: iki ADC'yi aynı anda çalıştırıp A ve B tellerini eşzamanlı okur.||F dört yüz yedi Diskavıri, elektriksel gözümüz. İki A D C'yi aynı anda çalıştırıp, A ve B tellerini eşzamanlı okur.",
"İki ESP32 kablosuz sensörlerimiz. Slave'lerin hepsi 3,3 volt olduğu için ESP32'lere doğrudan bağlanırlar, bölücüye gerek yok.||İki E S P otuz iki, kablosuz sensörlerimiz. Sleyvlerin hepsi üç virgül üç volt olduğu için, E S P'lere doğrudan bağlanırlar. Bölücüye gerek yok.",
"Waveshare dönüştürücüler HP laptopu ve saldırgan Pi'yi hatta bağlar. Üçüncüsü yalnızca dinleyip kayıt tutar.||Veyvşer dönüştürücüler, maki ve saldırgan payı hatta bağlar. Üçüncüsü, yalnızca dinleyip kayıt tutar.",
"XY-485 modülleri üç slave'i ve bekçi Pi'yi hatta bağlar. Alınacak tek ciddi parça bunlar.||İks ve dört seksen beş modülleri, üç sleyvi ve bekçi payı hatta bağlar. Alınacak tek ciddi parça bunlar.",
"Elde olan küçükler de işe yarıyor: trafik ışığı modülü alarm için, USB hub HP laptopa, yarım breadboard da hat için. Pi 5'in soğutucusu zaten üstünde.||Elde olan küçükler de işe yarıyor: trafik ışığı modülü alarm için, U S B hab maka, yarım breadbord da hat için. Pay beşin soğutucusu, zaten üstünde.",
"Kesin alınacaklar: dört XY-485, jumper kablolar, birkaç direnç. Yaklaşık altı yüz lira. Op-amp ve lojik analizör almıyoruz.||Kesin alınacaklar: dört iks ve dört seksen beş, jumper kablolar, birkaç direnç, ve mak için U S B çevirici. Yaklaşık yedi yüz lira. Op amp ve lojik analizör almıyoruz."],
html:`
<div class="abs" data-s="0" data-o="1" style="left:110px;top:200px;width:1700px;display:grid;grid-template-columns:repeat(4,1fr);gap:30px">
 ${[['pi5u.jpg','Pi 5','elde'],['f407.jpg','STM32 ×4','elde'],['pi4.jpg','Pi 4','hocadan'],['esp32.jpg','ESP32 ×2','hocadan']].map((p,i)=>`<div data-s="0" data-a="p" data-d="${.8+i*.5}"><div class="photo" style="height:300px"><img src="${G}${p[0]}"></div><div style="font-size:30px;font-weight:900;margin-top:12px">✅ ${p[1]} <span class="${p[2]=='elde'?'gr':'cy'}" style="font-size:22px">${p[2]}</span></div></div>`).join('')}
</div>
${[['pi5u.jpg','Raspberry Pi 5','bekçi · saldırı tespiti',1,'kendi','elde'],['pi4.jpg','Raspberry Pi 4','saldırgan · kablolu + Wi-Fi',1,'kendi','hoca'],['g071.jpg','Nucleo G071RB','S1 sıcaklık · G0 (M0+)',2,'kendi','elde'],['f401.jpg','Nucleo F401RE','S2 pompa · F4 (M4)',2,'kendi','elde'],['l152.jpg','Nucleo L152RE','S3 tank · L1 (M3) · DAC',2,'kendi','elde'],['f407.jpg','F407G-DISC1','elektriksel göz · çift ADC',3,'kendi','elde'],['esp32.jpg','ESP32 ×2','kablosuz sensör · 3,3 V doğrudan',4,'Edwiyanto, CC BY-SA 4.0','hoca'],['waveshare.jpg','Waveshare ×3','HP laptop · saldırgan · kayıtçı',5,'kendi','elde'],['xy485.svg','XY-485 ×4','3 slave + bekçi Pi',6,'çizim','al'],['trafik.jpg','Trafik ışığı','alarm · GPIO22/27/17',7,'kendi','elde']].map((p,i)=>`
<div class="abs" data-s="${p[3]}" data-a="p" data-d="${[0,.5,0,.5,1,0,0,0,0,0][i]}" style="left:${70+(i%5)*360}px;top:${140+Math.floor(i/5)*350}px;width:340px">
 <div class="photo" style="height:215px"><img src="${G}${p[0]}" style="${p[0]=='esp32.jpg'?'object-position:center 8%':''}${p[0].endsWith('.svg')?';object-fit:contain':''}"></div>
 <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:8px"><span style="font-size:25px;font-weight:900">${p[1]}</span><span style="font-size:16px;font-weight:800;padding:2px 10px;border-radius:20px;border:1.5px solid;color:var(--${{elde:'green',hoca:'cyan',al:'orange'}[p[5]]})">${{elde:'ELDE',hoca:'HOCADAN',al:'ALINACAK'}[p[5]]}</span></div>
 <div class="cy" style="font-size:19px;font-weight:700">${p[2]}</div>
 <div class="cap" style="font-size:13px">${p[4]=='çizim'?'temsili çizim':p[4]=='kendi'?'Foto: senin kartın':'Foto: '+p[4]+' · temsili'}</div>
</div>`).join('')}
<div class="abs card" data-s="8" data-a="p" style="left:60px;top:130px;width:1800px;height:800px;background:#0a1422;border-color:var(--orange);padding:40px 60px">
 <div style="font-size:40px;font-weight:900;color:var(--orange)">Kesin alınacaklar</div>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px 60px;font-size:29px;margin-top:26px;line-height:1.4">
  <div>🟦 XY-485 ×4 <span class="mu">— 3,3/5 V, otomatik yön</span></div><div>🧵 jumper E-E · E-D · D-D <span class="mu">— 40 · 20 · 40</span></div>
  <div>🟣 120 Ω ×2 <span class="mu">— yalnız iki uçta</span></div><div>🟤 560 Ω ×2 <span class="mu">— failsafe bias</span></div>
  <div>🔢 10k + 15k ×2 <span class="mu">— göz bölücüsü (elde)</span></div><div>🔌 Waveshare ×3 <span class="mu">— USB-RS485 yerine (elde)</span></div>
  <div>💻 HP laptop <span class="mu">— master + HMI (elde)</span></div><div>🚦 trafik ışığı · breadboard · USB hub <span class="mu">(elde)</span></div>
  <div>🚫 op-amp <span class="mu">— gerek yok</span></div><div>🚫 lojik analizör <span class="mu">— gerekirse laboratuvar</span></div>
 </div>
 <div style="font-size:34px;font-weight:900;margin-top:34px">Ek maliyet: <span class="gr">≈ 600 TL</span> <span class="mu" style="font-size:24px">(+ evde yoksa microSD, adaptör, kablo · ayrıntı: parça listesi PDF'i)</span></div>
</div>`},

/* 8b */{id:'masa',chap:'Masa düzeneği',
lines:[
"Şimdi bunları masaya yerleştirelim. Kuşbakışı bakıyoruz.",
"Ortada RS-485 omurgası var: breadboard üstünde bükümlü jumper çifti, A ve B. 120 ohm dirençler yalnızca iki uçta.||Ortada R S dört seksen beş omurgası var: breadbord üstünde bükümlü jumper çifti, A ve B. Yüz yirmi ohm dirençler, yalnızca iki uçta.",
"Sol üstte HP laptop: master ve operatör ekranı. Waveshare dönüştürücüsü hattın sol ucuna bağlanır; ikinci Waveshare yalnızca dinleyip kayıt tutar.||Sol üstte Mak: master ve operatör ekranı. Veyvşer dönüştürücüsü, hattın sol ucuna bağlanır. İkinci Veyvşer, yalnızca dinleyip kayıt tutar.",
"Altta üç slave: G071 sıcaklık, F401 pompa, L152 tank. Her biri hatta bir XY-485 modülüyle bağlanır.||Altta üç sleyv: G sıfır yetmiş bir sıcaklık, F dört yüz bir pompa, L yüz elli iki tank. Her biri hatta, bir iks ve dört seksen beş modülüyle bağlanır.",
"Pompa ve tank kartlarının hemen altında iki ESP32. Kartlara doğrudan bağlılar; süreci kablodan bağımsız ölçer, Wi-Fi ile yayınlarlar.||Pompa ve tank kartlarının hemen altında iki E S P otuz iki. Kartlara doğrudan bağlılar. Süreci kablodan bağımsız ölçer, vay fay ile yayınlarlar.",
"Sağ altta bekçi: Pi 5. Hattın sağ ucunda, yalnızca dinler. Broker, model, panel ve trafik ışığı alarmı onda.||Sağ altta bekçi: pay beş. Hattın sağ ucunda, yalnızca dinler. Brokır, model, panel, ve trafik ışığı alarmı onda.",
"Üstte F407 Discovery elektrik gözü: hatta bölücüyle bağlanır, verisini USB'den bekçi Pi'ye yollar.||Üstte F dört yüz yedi Diskavıri, elektrik gözü. Hatta bölücüyle bağlanır, verisini U S B'den bekçi paya yollar.",
"Sağ üstte Pi 4: saldırgan. Hem kablolu hatta hem Wi-Fi ağında saldırı yapacak.||Sağ üstte pay dört: saldırgan. Hem kablolu hatta, hem vay fay ağında saldırı yapacak.",
"Parçaların tam listesi ve nereden alınacağı parça listesi PDF'inde.||Parçaların tam listesi ve nereden alınacağı, parça listesi pe de ef'inde."],
css:`.ring{position:absolute;border:5px solid #fbbf24;border-radius:16px;box-shadow:0 0 0 4px #0008,0 0 30px #fbbf24}`,
html:`
<div class="abs" data-s="-1" data-a="i" style="left:50px;top:140px;width:1250px"><img src="${G}masa.png" style="width:1250px;display:block;border-radius:14px;box-shadow:0 20px 50px #0009"></div>
${(()=>{const k=1250/1047,X=v=>50+v*k,Y=v=>140+v*k;
const R=[[1,55,285,940,66],[2,10,10,262,232],[3,50,385,140,195],[3,340,385,130,85],[3,575,385,130,85],[4,432,522,88,100],[4,667,522,88,100],[5,815,380,228,205],[6,274,92,108,130],[7,772,10,188,212]];
return R.map(r=>`<div class="ring" data-s="${r[0]}" data-a="p" data-o="${r[0]+1}" style="left:${X(r[1])}px;top:${Y(r[2])}px;width:${r[3]*k}px;height:${r[4]*k}px"></div>`).join('')})()}
${[[1,'RS-485 omurgası','A/B bükümlü · 120 Ω iki uçta · ortak GND','#38bdf8'],[2,'① HP laptop','master + HMI · Waveshare #1 sol uç · #3 kayıtçı','#f59e0b'],[3,'③④ 3 slave','G071RB · F401RE · L152RE · XY-485 ile','#38bdf8'],[4,'⑥ ESP32 ×2','akış + seviye · 3,3 V doğrudan · Wi-Fi/MQTT','#22c55e'],[5,'⑦ Pi 5 · bekçi','yalnız RX · broker · model · trafik ışığı','#22c55e'],[6,'⑤ Elektrik gözü','F407 · çift ADC · 10k/15k bölücü → USB → Pi 5','#a78bfa'],[7,'② Pi 4 · saldırgan','Waveshare #2 · Wi-Fi saldırıları','#ef4444']].map((c,i)=>`<div class="abs card" data-s="${c[0]}" data-a="r" style="left:1340px;top:${140+i*112}px;width:530px;height:100px;padding:12px 18px;border-color:${c[3]}"><div style="font-size:25px;font-weight:900;color:${c[3]}">${c[1]}</div><div class="mu" style="font-size:18px;margin-top:4px">${c[2]}</div></div>`).join('')}
<div class="abs card" data-s="8" data-a="p" style="left:330px;top:330px;width:1000px;text-align:center;border:3px solid var(--orange);background:#0a1422f2;padding:36px">
 <div style="font-size:64px">📄</div><div style="font-size:40px;font-weight:900;margin-top:10px" class="or">Bitirme_Guncel_Eksik_Parca_Listesi.pdf</div>
 <div style="font-size:28px;margin-top:14px">ne · nereden · neden · nerede · ≈ 600 TL</div></div>`},

/* 9 */{id:'fikir',chap:'Ana fikir',
lines:[
"Şimdi projenin kalbine geliyoruz. Hocalar literatürden farklı bir şey istiyor.",
"Sadece daha çok saldırı ya da daha büyük bir model eklemek yetmez; bunun yüzlerce örneği var.",
"Bizim fikrimiz tek cümle: Bayttan fiziğe.",
"Saldırgan baytları taklit edebilir. CRC'yi de hesaplar.||Saldırgan baytları taklit edebilir. C R C'yi de hesaplar.",
"Zamanlamayı da taklit edebilir; ritme uyar.",
"Ama vericisinin elektriğini taklit edemez. Kendi donanımı kendi izini bırakır.",
"Ve tesisin fiziğini taklit edemez. Pompa kapalıyken tank dolmaya devam edemez.",
"Biz bu dört katmanı aynı anda izliyoruz. Hepsini birden kandırmak neredeyse imkânsız."],
html:`
<div class="abs" data-s="1" data-o="2" style="left:0;right:0;top:300px;text-align:center;font-size:40px;line-height:1.6"><span class="mu">daha çok saldırı + daha büyük model =</span><br><b class="rd">özgünlük değil</b></div>
<div class="abs" data-s="2" data-a="p" style="left:0;right:0;top:150px;text-align:center;font-size:80px;font-weight:900">Bayttan <span class="cy">→</span> <span class="or">fiziğe</span></div>
${[['L2 · Protokol','baytlar, FC, adres, CRC','✓ taklit edebilir','var(--red)',3],['L3 · Zamanlama','ritim, gecikme, t3.5','✓ taklit edebilir','var(--red)',4],['L1 · Elektrik','vericinin analog imzası','✗ taklit edemez','var(--green)',5],['L4 · Fizik','süreç tutarlılığı','✗ taklit edemez','var(--green)',6]].map((r,i)=>`
<div class="abs card" data-s="${r[4]}" data-a="l" style="left:200px;top:${320+i*125}px;width:1340px;height:105px;display:flex;align-items:center;gap:40px;border-color:${r[3]}">
 <span style="font-size:34px;font-weight:900;width:330px">${r[0]}</span><span style="font-size:28px;flex:1" class="mu">${r[1]}</span><span style="font-size:30px;font-weight:900;color:${r[3]}">Saldırgan: ${r[2]}</span></div>`).join('')}
<div class="abs" data-s="7" data-a="p" style="left:1610px;top:410px;font-size:140px">🛡️</div>
<div class="abs" data-s="7" data-d=".6" style="left:1570px;top:600px;font-size:28px;font-weight:900;color:var(--green);width:220px;text-align:center">füzyon:<br>4 katman birden</div>`},

/* 10 */{id:'elektrik',chap:'Katman 1 · Elektrik',
lines:[
"Birinci katman: elektriksel parmak izi.",
"Aynı baytı gönderen iki vericiye osiloskopla bakarsan sinyaller birbirinin aynısı değildir.",
"Voltaj seviyesi biraz farklı, yükselme hızı farklı, köşelerdeki taşma farklı.",
"Bunu yakalamak için STM32F407 Discovery kartının analog dijital çeviricilerini, yani ADC'lerini kullanacağız. Bu kartta üç ADC var.||Bunu yakalamak için, S T M otuz iki F dört yüz yedi Diskavıri kartının analog dijital çeviricilerini, yani A D C'lerini kullanacağız. Bu kartta üç A D C var.",
"19200 baud hızında bir bit 52 mikrosaniye sürer. İki ADC'yi eşzamanlı çalıştırıyoruz: biri A telini, diğeri B telini tam aynı anda okur. Her tel için saniyede yaklaşık 1,3 milyon örnek, yani bit başına 70 civarı ölçüm. İki tel arasında hiç zaman kayması yok.||On dokuz bin iki yüz bod hızında, bir bit elli iki mikrosaniye sürer. İki A D C'yi eşzamanlı çalıştırıyoruz. Biri A telini, diğeri B telini, tam aynı anda okur. Her tel için saniyede yaklaşık bir virgül üç milyon örnek, yani bit başına yetmiş civarı ölçüm. İki tel arasında hiç zaman kayması yok.",
"A ve B tellerini on ve on beş kiloohmluk birer bölücüyle karta bağlıyoruz; beş volt, üç volta iner. Op-amp'a gerek yok.||A ve B tellerini, on ve on beş kiloohmluk birer bölücüyle karta bağlıyoruz. Beş volt, üç volta iner. Op ampa gerek yok.",
"Her çerçevenin imzasını çıkarıp Pi'ye gönderiyoruz. Kayıtlı vericinin imzasına uymuyorsa bu bir uyarı.||Her çerçevenin imzasını çıkarıp, paya gönderiyoruz. Kayıtlı vericinin imzasına uymuyorsa, bu bir uyarı.",
"Arabalardaki CAN hattında bu fikir biliniyor; RS-485'te ise çok az çalışılmış.||Arabalardaki ken hattında bu fikir biliniyor. R S dört seksen beşte ise, çok az çalışılmış."],
html:`
<div class="abs card" data-s="1" style="left:110px;top:170px;width:1120px;height:520px;background:#06121e;border-color:#2a5070">
 <div class="mu" style="font-size:20px">OSİLOSKOP · A−B farkı · aynı bayt (0x02)</div>
</div>
<svg class="full">
 <g data-s="1" data-a="i">${[0,1,2,3,4,5,6,7,8].map(i=>`<line x1="${150+i*120}" y1="220" x2="${150+i*120}" y2="670" stroke="#ffffff10"/>`).join('')}${[0,1,2,3,4].map(i=>`<line x1="130" y1="${240+i*100}" x2="1210" y2="${240+i*100}" stroke="#ffffff10"/>`).join('')}</g>
 <path class="d" pathLength="1" data-s="1" data-a="d" data-d=".5" fill="none" stroke="#38bdf8" stroke-width="5" d="M150,560 L270,560 L282,340 L290,328 L300,340 L390,340 L402,560 L510,560 L522,340 L532,330 L542,340 L870,340 L882,560 L1200,560"/>
 <path class="d" pathLength="1" data-s="2" data-a="d" fill="none" stroke="#f59e0b" stroke-width="5" d="M150,575 L270,575 L300,380 L312,370 L330,380 L390,380 L420,575 L510,575 L540,380 L870,380 L900,575 L1200,575"/>
 <g data-s="2" data-a="i" data-d="1">
  <text x="560" y="315" fill="#38bdf8" font-size="24" font-weight="800">Verici A (gerçek master)</text>
  <text x="560" y="415" fill="#f59e0b" font-size="24" font-weight="800">Verici B (saldırgan)</text>
  <text x="250" y="300" fill="#e6f1fb" font-size="20">taşma</text><text x="300" y="470" fill="#e6f1fb" font-size="20">yükselme süresi</text><text x="930" y="365" fill="#e6f1fb" font-size="20">↕ seviye farkı</text>
 </g>
 <g data-s="4" data-a="i">${Array.from({length:40},(_,i)=>`<circle cx="${510+i*9}" cy="${i<1?560:i<3?420:340}" r="6" fill="#a78bfa"/>`).join('')}</g>
</svg>
<div class="abs" data-s="3" data-a="r" style="left:1290px;top:170px;width:520px"><div class="photo" style="height:200px"><img src="${G}f407.jpg" style="object-position:center 35%"></div><div style="font-size:26px;font-weight:900;margin-top:8px">STM32F407G-DISC1 = “elektriksel göz”</div><div class="cap">ADC1 + ADC2 eşzamanlı · PA1 / PA2 · USB → Pi 5</div></div>
<div class="abs" style="left:1290px;top:470px;width:520px;display:grid;gap:12px">
 ${[['1 bit @19200','52 µs'],['ADC (her tel, eşzamanlı)','≈ 1,3 Msps'],['bit başına örnek (tel)','≈ 70']].map((r,i)=>`<div class="card" data-s="4" data-d="${i*.8}" style="display:flex;justify-content:space-between;font-size:28px;padding:14px 22px"><span class="mu">${r[0]}</span><b class="vi">${r[1]}</b></div>`).join('')}
</div>
<div class="abs card" data-s="5" data-a="p" style="left:110px;top:720px;width:620px;font-size:24px;line-height:1.5"><b class="cy">A</b> ─[ 10k ]─┬─[ 15k ]─ GND<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└──→ ADC1 (≈3,0 V) <span class="mu">· B için aynısı → ADC2</span></div>
<div class="abs card" data-s="6" data-a="p" style="left:780px;top:720px;width:640px;font-size:24px;border-color:var(--red)">imza = [seviye, yükselme, taşma, bias…] → <b>Pi</b><br><b class="rd">kayıtlı “master” imzasına uymuyor → uyarı</b></div>
<div class="abs card" data-s="7" data-a="p" style="left:1470px;top:720px;width:340px;font-size:22px;border-color:var(--violet)"><b class="vi">CAN</b>: Viden, Scission…<br><b class="or">RS-485</b>: az çalışılmış</div>`},

/* 11 */{id:'protokol',chap:'Katman 2–3 · Protokol ve zaman',
lines:[
"İkinci ve üçüncü katman zaten asıl planımızdaydı.",
"Protokol katmanı baytlara bakar: kim, hangi fonksiyon koduyla, hangi adrese, hangi değeri yazıyor.",
"Zamanlama katmanı ritme bakar: istekler arası süre, cevap gecikmesi, üç buçuk karakterlik sessizlik.",
"Normalde master çok düzenlidir; her şey saat gibi tıkır tıkır işler.",
"Bu ikisini derin öğrenme modelimiz okuyacak: son 64 çerçeveyi tek bir pencere olarak görüyor.||Bu ikisini, derin öğrenme modelimiz okuyacak. Son altmış dört çerçeveyi, tek bir pencere olarak görüyor."],
html:`
<div class="abs" data-s="1" style="left:140px;top:180px;display:flex;gap:10px;font:700 36px Menlo,monospace">
 ${[['02','adres','var(--cyan)'],['06','fonksiyon','var(--orange)'],['00 01','register','var(--green)'],['01 F4','değer=500','var(--violet)'],['xx xx','CRC','var(--muted)']].map((b,i)=>`<div style="text-align:center" data-s="1" data-d="${i*.3}"><div class="card" style="padding:14px 24px;border-color:${b[2]};color:${b[2]}">${b[0]}</div><div style="font:600 20px -apple-system;margin-top:8px" class="mu">${b[1]}</div></div>`).join('')}
</div>
<div class="abs" data-s="1" data-d="1.6" style="left:1060px;top:200px;font-size:28px;width:760px;line-height:1.5"><b>Kim?</b> · <b>ne yapıyor?</b> · <b>nereye?</b> · <b>hangi değer?</b><br><span class="mu">değer normal aralıkta mı? bu master bu FC'yi hiç kullanır mı?</span></div>
<svg class="full">
 <line x1="140" y1="560" x2="1780" y2="560" stroke="#1f3d5c" stroke-width="3" data-s="2"/>
 ${Array.from({length:14},(_,i)=>{const x=170+i*115;return `<g data-s="2" data-d="${.1*i}"><rect x="${x}" y="510" width="46" height="50" rx="4" fill="#38bdf8"/><rect x="${x+52}" y="525" width="30" height="35" rx="4" fill="#22c55e"/></g>`}).join('')}
 <g data-s="3" data-a="i"><text x="170" y="625" fill="#8aa4bf" font-size="22">istek</text><text x="222" y="650" fill="#22c55e" font-size="22">cevap</text>
  ${Array.from({length:13},(_,i)=>`<text x="${255+i*115}" y="495" fill="#e6f1fb" font-size="18" text-anchor="middle">500ms</text>`).join('')}</g>
 <rect x="150" y="480" width="1640" height="200" rx="16" fill="none" stroke="#a78bfa" stroke-width="4" stroke-dasharray="14 10" data-s="4" data-a="i"/>
</svg>
<div class="abs card" data-s="2" data-d="1.5" style="left:140px;top:700px;width:760px;font-size:26px"><b class="cy">Zaman özellikleri</b>: istekler arası süre · cevap gecikmesi · t3.5 sessizlik (19200’de 2,0 ms) · µs damga</div>
<div class="abs card" data-s="4" data-a="p" style="left:980px;top:700px;width:800px;font-size:26px;border-color:var(--violet)"><b class="vi">Pencere: 64 çerçeve × 12 özellik</b> → CNN → BiGRU → dikkat → <b>normal / saldırı türü</b></div>`},

/* 12 */{id:'fizik',chap:'Katman 4 · Fizik',
lines:[
"Dördüncü katman: tesisin fiziği.",
"Pompa çalışıyorsa tank dolar, durursa seviye sabit kalır ya da düşer. Bu ilişki kaybolmaz.",
"Şimdi en tehlikeli senaryoya bakalım: koordineli saldırı.",
"Saldırgan önce kablosuz sensörü taklit eder ve operatöre 'seviye normal' der.",
"Aynı anda kablolu hatta pompayı kapatır.",
"Operatör ekranında her şey yolunda görünür. Bu, Stuxnet'in kullandığı mantığın aynısı.||Operatör ekranında her şey yolunda görünür. Bu, Staksnetin kullandığı mantığın aynısı.",
"Ama Pi iki tarafı birden gördüğü için tutarsızlığı yakalar: pompa kapalı ama sensör hâlâ doluyor diyor. Alarm!||Ama pay, iki tarafı birden gördüğü için tutarsızlığı yakalar. Pompa kapalı, ama sensör hâlâ doluyor diyor. Alarm!"],
css:`@keyframes fill{from{height:60px}to{height:300px}} @keyframes drain{from{height:300px}to{height:150px}} @keyframes rot{to{transform:rotate(360deg)}}`,
html:`
<div class="abs" data-s="0" style="left:200px;top:200px;width:260px;height:420px;border:5px solid #8aa4bf;border-top:none;border-radius:0 0 24px 24px">
 <div style="position:absolute;left:0;right:0;bottom:0;background:linear-gradient(#38bdf8aa,#0ea5e9);height:60px" data-s="1" data-a="fill 6s ease-in-out" data-o="4" data-od="1.2"></div>
 <div style="position:absolute;left:0;right:0;bottom:0;background:linear-gradient(#38bdf8aa,#0ea5e9);height:300px;opacity:0" data-s="4" data-a="fIn .1s linear" data-d="1.2"></div>
</div>
<div class="abs" data-s="0" style="left:230px;top:640px;font-size:28px;font-weight:800">🛢️ Tank</div>
<div class="abs" data-s="0" style="left:540px;top:430px;font-size:110px"><span style="display:inline-block" data-s="1" data-a="rot 1.2s linear" data-inf="rot 1.2s linear infinite" data-o="4" data-od="1.2">⚙️</span></div>
<div class="abs" data-s="4" data-d="1.2" style="left:540px;top:430px;font-size:110px;filter:grayscale(1)">⚙️</div>
<div class="abs" data-s="0" style="left:530px;top:600px;font-size:28px;font-weight:800">Pompa <span class="gr" data-s="0" data-o="4" data-od="1.2">AÇIK</span></div>
<div class="abs" data-s="4" data-d="1.2" style="left:650px;top:600px;font-size:28px;font-weight:900;color:var(--red)">KAPALI</div>
<div class="abs card" data-s="1" data-d="1" style="left:120px;top:730px;width:640px;font-size:26px">pompa açık ⇒ seviye ↑ · pompa kapalı ⇒ seviye → / ↓</div>
<div class="abs" data-s="2" data-a="p" style="left:860px;top:160px;font-size:40px;font-weight:900;color:var(--red)">⚠ Koordineli saldırı</div>
<div class="abs card" data-s="3" style="left:860px;top:240px;width:420px;border-color:var(--green)"><div style="font-size:26px;font-weight:800">📡 ESP32 “seviye”</div><div style="font-size:44px;font-weight:900;font-family:Menlo" class="gr">72 % <span style="font-size:22px">(sahte)</span></div></div>
<div class="abs card" data-s="4" style="left:860px;top:420px;width:470px;border-color:var(--red)"><div style="font-size:24px;font-weight:800" class="rd">💀 RS-485 → Slave 2</div><div style="font:700 24px Menlo;white-space:nowrap">02 05 00 00 00 00 CD F9</div><div class="mu" style="font-size:20px">pompa kapat · CRC geçerli</div></div>
<div class="abs card" data-s="5" data-a="p" style="left:1360px;top:240px;width:440px;height:330px;background:#05101c;border-color:#2a5070">
 <div class="mu" style="font-size:20px">HMI · operatör ekranı</div>
 <div style="font-size:30px;margin-top:20px">Seviye: <b class="gr">72 %</b></div><div style="font-size:30px;margin-top:10px">Durum: <b class="gr">NORMAL ✓</b></div>
 <div style="font-size:22px;margin-top:30px" class="or">Stuxnet mantığı: fiziksel etki + kandırılmış ekran</div>
</div>
<div class="abs card" data-s="6" data-a="p" style="left:860px;top:620px;width:940px;border:3px solid var(--red);background:#2a0f14">
 <div style="font-size:36px;font-weight:900" class="rd"><span class="blink">🚨</span> Pi: FİZİKSEL TUTARSIZLIK</div>
 <div style="font-size:26px;margin-top:10px">kablolu: pompa <b>KAPALI</b> (FC05) · kablosuz: seviye <b>yükseliyor</b> → mümkün değil</div>
</div>`},

/* 13 */{id:'saldirilar',chap:'Saldırı kataloğu',
lines:[
"Saldırı sayısını nasıl artıracağız? Dört grupta.",
"A grubu, kablolu Modbus: dinleme moduna zorlama, yayın adresine yazma, sahte slave cevabı, zamanlama oyunları ve fuzzing.||A grubu, kablolu Modbus: dinleme moduna zorlama, yayın adresine yazma, sahte sleyv cevabı, zamanlama oyunları, ve fazing.",
"B grubu, kablosuz: sahte MQTT mesajı, bütün konuları gizlice dinleme, kalıcı mesaj zehirleme, kimlik kapma, mesaj seli ve tekrar gönderme.||B grubu, kablosuz: sahte M Q T T mesajı, bütün konuları gizlice dinleme, kalıcı mesaj zehirleme, kimlik kapma, mesaj seli, ve tekrar gönderme.",
"C grubu, iki dünyayı birleştiren koordineli saldırılar.",
"D grubu ise bambaşka: hedef tesis değil, bizim ağ geçidimiz.",
"Mevcut dokuz saldırıyla birlikte toplam sayı rahatça yirmi beşi, otuzu geçiyor.",
"Bir not: kablosuz saldırıları yalnızca kendi kapalı test ağımızda, kendi cihazlarımıza yapıyoruz. Gerçek frekans karıştırma yasal değil; onu sadece simüle ediyoruz."],
html:`
${[
 ['A · Kablolu Modbus','var(--cyan)',1,['FC08 dinleme moduna zorlama','Yayın (adres 0) ile yazma','Sahte slave cevabı (yarış)','t3.5 ihlali / parçalama','Fonksiyon kodu fuzzing']],
 ['B · Kablosuz IIoT','var(--green)',2,['Sahte MQTT publish','“#” ile gizli dinleme','Retained mesaj zehirleme','Client-ID kapma','MQTT seli · replay','Wi-Fi deauth (kapalı ağ)']],
 ['C · Çapraz alan','var(--orange)',3,['Sensör sahte + pompa kapat','Fizik tutarsızlığı gizleme','Kablolu↔kablosuz replay']],
 ['D · Ağ geçidine','var(--violet)',4,['Yükle boğma (çerçeve kaybı)','Çekişmeli (adversarial)','Veri zehirleme','NTP / saat kaydırma','SSH · SD kart erişimi']]
].map((g,i)=>`<div class="abs card" data-s="${g[2]}" style="left:${90+i*440}px;top:170px;width:420px;height:560px;border-color:${g[1]}">
 <div style="font-size:30px;font-weight:900;color:${g[1]}">${g[0]}</div>
 ${g[3].map((t,j)=>`<div data-s="${g[2]}" data-d="${.4+j*.5}" style="font-size:24px;margin-top:18px;line-height:1.25">• ${t}</div>`).join('')}</div>`).join('')}
<div class="abs" data-s="5" data-a="p" style="left:0;right:0;top:750px;text-align:center;font-size:56px;font-weight:900">9 <span class="mu">→</span> <span class="rd">25–30+</span> <span style="font-size:30px" class="mu">saldırı senaryosu</span></div>
<div class="abs card" data-s="6" data-a="p" style="left:260px;top:180px;width:1400px;height:540px;background:#0a1422f2;border:3px solid var(--orange);text-align:center;padding-top:90px">
 <div style="font-size:80px">⚖️</div><div style="font-size:40px;font-weight:900;margin-top:20px" class="or">Etik ve yasal sınır</div>
 <div style="font-size:30px;margin-top:24px;line-height:1.5">Kablosuz saldırılar yalnızca <b>kendi izole test ağımızda, kendi cihazlarımıza</b>.<br>RF karıştırma (jamming) BTK mevzuatına göre yasak → <b>yalnızca simülasyon</b>.</div></div>`},

/* 14 */{id:'pi-saldiri',chap:'Ağ geçidine saldırı',
lines:[
"D grubuna yakından bakalım. Saldırgan akıllıysa önce bekçiyi etkisiz bırakmaya çalışır.",
"Hattı yoğun trafiğe boğar; Pi yetişemezse çerçeve kaçırır. Biz de bunu ölçeceğiz: hangi yükte yüzde kaç kayıp var.||Hattı yoğun trafiğe boğar. Pay yetişemezse çerçeve kaçırır. Biz de bunu ölçeceğiz: hangi yükte, yüzde kaç kayıp var.",
"Ya da saldırısını modelin 'normal' dediği şekle uydurur. Buna çekişmeli saldırı denir.",
"Gece eğitim verisi toplanırken araya kötü veri sokup modeli zehirlemeye çalışabilir.",
"Pi'nin saatini kaydırıp zaman damgalarını bozabilir.||Payın saatini kaydırıp, zaman damgalarını bozabilir.",
"Ya da en klasiği: SSH şifresini dener, SD karta fiziksel erişir. Bunun için Pi'nin kendisini de izleyen küçük bir modül ekliyoruz.||Ya da en klasiği: S S H şifresini dener, S D karta fiziksel erişir. Bunun için, payın kendisini de izleyen küçük bir modül ekliyoruz."],
html:`
<div class="abs" data-s="0" data-a="p" style="left:810px;top:360px;width:300px;text-align:center"><img src="${G}pi5.jpg" style="width:300px;border-radius:14px;border:3px solid var(--orange)"><div style="font-size:30px;font-weight:900;color:var(--orange);margin-top:10px">🛡️ Bekçi: Pi 5</div></div>
${[
 [1,140,200,'🌊 Yükle boğma','yük ↑ → çerçeve kaybı % ?','var(--red)'],
 [2,1300,200,'🎭 Çekişmeli saldırı','“normal” kılığına girmek','var(--red)'],
 [3,140,600,'☠️ Veri zehirleme','eğitim gecesine kötü veri','var(--red)'],
 [4,1300,600,'⏰ Saat kaydırma','NTP sahteciliği → damga bozulur','var(--red)'],
 [5,700,780,'🔑 SSH / SD kart','host izleme modülü: auth log, CPU, dosya bütünlüğü','var(--violet)']
].map(a=>`<div class="abs card" data-s="${a[0]}" data-a="p" style="left:${a[1]}px;top:${a[2]}px;width:${a[0]==5?520:480}px;border-color:${a[5]}"><div style="font-size:32px;font-weight:900">${a[3]}</div><div class="mu" style="font-size:22px;margin-top:6px">${a[4]}</div></div>`).join('')}
<svg class="full">${[[1,620,270,810,430],[2,1300,270,1110,430],[3,620,660,810,560],[4,1300,660,1110,560]].map(a=>`<line x1="${a[1]}" y1="${a[2]}" x2="${a[3]}" y2="${a[4]}" stroke="#ef4444" stroke-width="5" stroke-dasharray="1" class="d" pathLength="1" data-s="${a[0]}" data-a="d" data-d=".3"/>`).join('')}</svg>
<div class="abs card" data-s="1" data-d="1.5" style="left:140px;top:350px;width:480px">
 <div style="font-size:20px" class="mu">temsili ölçüm planı</div>
 ${[[1,'1×',8],[2,'5×',30],[3,'20×',75]].map(b=>`<div style="display:flex;align-items:center;gap:12px;margin-top:8px;font-size:20px"><span style="width:50px">${b[1]}</span><div style="height:16px;width:${b[2]*3}px;background:var(--red);border-radius:6px;transform-origin:left" data-s="1" data-a="x" data-d="${1.8+b[0]*.4}"></div><span class="mu">kayıp ?</span></div>`).join('')}
</div>`},

/* 15 */{id:'merdiven',chap:'Değerlendirme',
lines:[
"Peki dedektörümüzün gerçekten iyi olduğunu nasıl kanıtlayacağız? Saldırgan merdiveniyle.",
"Literatürde çoğu makale yüzde doksan dokuz doğruluk bildiriyor. Ama sadece en saf saldırganı test ediyor.",
"Biz saldırganı basamak basamak güçlendiriyoruz.",
"Sıfırıncı basamak hiçbir şeyi gizlemez. Birinci basamak protokolü taklit eder. İkinci basamak zamanlamayı da taklit eder.",
"Üçüncü basamak fiziği tutarlı tutmaya çalışır. Dördüncü basamak gerçek master'ı ele geçirmiştir.",
"Her basamakta her katmanın başarısını ölçüyoruz. Tek katmanlar tek tek düşer; birleşik sistem ayakta kalır.",
"Hangi saldırgana karşı ne kadar dayanıklıyız, bunu dürüstçe gösteren bir grafik. Makalenin en güçlü figürü bu olacak. Şu an gördüğün değerler temsili; gerçeğini biz ölçeceğiz."],
html:`
<div class="abs card" data-s="1" data-a="p" data-o="2" style="left:610px;top:330px;width:700px;text-align:center;padding:40px"><div style="font-size:90px;font-weight:900" class="gr">%99,9</div><div style="font-size:30px;margin-top:10px">…ama yalnızca <b class="rd">L0</b> saldırgana karşı</div></div>
${[['L0','hiçbir şey gizlemez'],['L1','+ protokolü taklit'],['L2','+ zamanlamayı taklit'],['L3','+ fiziği tutarlı tutar'],['L4','meşru master ele geçirilmiş']].map((r,i)=>`
<div class="abs" data-s="${i<3?3:4}" data-d="${(i%3)*1.4}" style="left:${120}px;top:${780-i*120}px;width:470px;height:100px;border-radius:14px;background:linear-gradient(90deg,#ef4444${(20+i*15).toString(16)},transparent);border-left:6px solid var(--red);padding:14px 20px"><div style="font-size:32px;font-weight:900">${r[0]}</div><div style="font-size:22px" class="mu">${r[1]}</div></div>`).join('')}
<div class="abs" data-s="2" data-a="p" style="left:150px;top:180px;font-size:34px;font-weight:900">🪜 Saldırgan merdiveni</div>
<div class="abs" data-s="5" style="left:680px;top:190px;width:1160px;height:620px">
 <div style="font-size:24px;font-weight:800">Tespit oranı (%) · <span class="or">TEMSİLİ — hipotez, sonuç değil</span></div>
 <div style="display:flex;gap:18px;margin-top:10px;font-size:18px">${[['Protokol','#38bdf8'],['Zaman','#f59e0b'],['Elektrik','#a78bfa'],['Fizik','#f472b6'],['Füzyon','#22c55e']].map(l=>`<span><i style="display:inline-block;width:14px;height:14px;background:${l[1]};border-radius:3px"></i> ${l[0]}</span>`).join('')}</div>
 <div style="position:absolute;left:0;right:0;bottom:40px;height:480px;border-bottom:2px solid #8aa4bf;display:flex;justify-content:space-around;align-items:flex-end">
 ${[[98,97,95,40,99],[30,92,95,45,97],[25,30,94,50,95],[25,28,93,35,92],[20,25,15,80,82]].map((g,i)=>`<div style="display:flex;gap:6px;align-items:flex-end;height:100%">${g.map((v,j)=>`<div data-s="5" data-a="g" data-d="${i*.5+j*.1}" style="width:30px;height:${v*4.6}px;background:${['#38bdf8','#f59e0b','#a78bfa','#f472b6','#22c55e'][j]};border-radius:4px 4px 0 0;transform-origin:bottom;${j==4?'box-shadow:0 0 18px #22c55e':''}"></div>`).join('')}</div>`).join('')}
 </div>
 <div style="position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-around;font-size:24px;font-weight:800">${['L0','L1','L2','L3','L4'].map(x=>`<span>${x}</span>`).join('')}</div>
</div>`},

/* 16 */{id:'veri',chap:'Veri',
lines:[
"Model için veri lazım. Bu veriyi hiçbir yerden indirmiyoruz, kendimiz üretiyoruz.",
"Düzenek geceleri sekiz ila on saat kendi kendine çalışır. Bitirme için üç gece, makale için kalan geceler.",
"Saldırı aracı ne zaman hangi saldırıyı yaptığını bir kayıt dosyasına yazar.",
"Sabah bir betik, Pi'nin yakaladığı her çerçeveyi bu kayıtla eşleştirir. Elle tek bir etiket bile yok.||Sabah bir betik, payın yakaladığı her çerçeveyi bu kayıtla eşleştirir. Elle tek bir etiket bile yok.",
"İlk iki gece eğitim, üçüncü gece test. Model test gecesini hiç görmediği için sınavda ezberden cevap veremez.",
"Bir de kontrol kaydı var: aynı saldırıları master'ın kendi portundan gönderiyoruz. Model saldırıyı mı öğrenmiş, saldırganın cihazını mı, işte bunu ayırıyor."],
html:`
<div class="abs" style="left:120px;top:190px;display:flex;gap:20px">
 ${[['G1','eğitim','#38bdf8'],['G2','eğitim','#38bdf8'],['G3','test','#22c55e'],['Kısa','kontrol (E4)','#f472b6'],['G4+','Faz 2 · makale','#a78bfa']].map((g,i)=>`<div class="card" data-s="1" data-a="p" data-d="${i*.35}" style="width:220px;text-align:center;padding:18px"><div style="font-size:44px">🌙</div><div style="font-size:30px;font-weight:900">${g[0]}</div><div data-s="${i==3?5:4}" style="font-size:22px;font-weight:800;color:${g[2]};margin-top:6px">${g[1]}</div></div>`).join('')}
</div>
<div class="abs card" data-s="2" data-a="l" style="left:120px;top:470px;width:640px;border-color:var(--red);font:22px/1.6 Menlo,monospace"><div style="font-weight:800" class="rd">saldiri_log.csv</div>02:14:07.512 S1_dusuk_hiz BAŞLA<br>02:14:31.004 S1_dusuk_hiz BİTİR<br>03:41:12.230 C2_sahte_yazma BAŞLA<br>03:41:20.118 C2_sahte_yazma BİTİR</div>
<div class="abs card" data-s="3" data-a="r" style="left:1160px;top:470px;width:640px;border-color:var(--cyan);font:22px/1.6 Menlo,monospace"><div style="font-weight:800" class="cy">pi_yakalama.parquet</div>02:14:07.513 02 06 00 01 … → <b class="rd">S1</b><br>02:14:08.010 02 03 00 00 … → <b class="gr">normal</b><br>03:41:12.231 02 05 00 00 … → <b class="rd">C2</b></div>
<svg class="full"><path d="M760,560 C900,560 1020,560 1160,560" stroke="#22c55e" stroke-width="6" fill="none" class="d" pathLength="1" data-s="3" data-a="d" data-d=".5"/></svg>
<div class="abs" data-s="3" data-d="1" style="left:850px;top:500px;font-size:26px;font-weight:900" class="gr">⚙️ eşleştir</div>
<div class="abs card" data-s="4" data-a="p" style="left:120px;top:740px;width:840px;font-size:26px;border-color:var(--green)">Gece bazlı bölme → <b>veri sızıntısı yok</b><br><span class="mu">rastgele karıştırma = komşu çerçeveler hem eğitimde hem testte</span></div>
<div class="abs card" data-s="5" data-a="p" style="left:1000px;top:740px;width:800px;font-size:26px;border-color:var(--pink)"><b style="color:var(--pink)">E4 kontrolü</b>: saldırı master portundan → model <b>saldırıyı mı</b>, <b>cihazı mı</b> öğrendi?</div>`},

/* 17 */{id:'model',chap:'Model',
lines:[
"Model tarafında her katmanın kendi küçük dedektörü var.",
"Protokol ve zaman için CNN, çift yönlü GRU ve dikkat katmanından oluşan modelimiz.||Protokol ve zaman için, C N N, çift yönlü G R U, ve dikkat katmanından oluşan modelimiz.",
"Elektriksel imza için küçük bir sınıflandırıcı; fizik için de beklenen değerden sapmayı ölçen bir model.",
"Hiç görülmemiş saldırılar için bir otokodlayıcı: normali öğrenir, normalden sapmayı işaretler.",
"Hepsi bir füzyon katmanında birleşir ve alarmın hangi katmandan geldiğini operatöre söyler.",
"Bunları kural tabanlı sistemle, Random Forest ve XGBoost ile karşılaştırıyoruz. Derin öğrenmeyi sadece gerçekten kazandığı yerde iddia edeceğiz.||Bunları kural tabanlı sistemle, rendım forest ve ekz cı bust ile karşılaştırıyoruz. Derin öğrenmeyi, sadece gerçekten kazandığı yerde iddia edeceğiz.",
"Son olarak model ONNX formatına çevrilip Pi'de hızlandırılmış olarak çalışır.||Son olarak model, O N N X formatına çevrilip, payda hızlandırılmış olarak çalışır."],
html:`
${[['L2+L3','CNN → BiGRU → dikkat','< 100k parametre · 64×12','#38bdf8',1],['L1','imza sınıflandırıcı','küçük MLP / RF','#a78bfa',2],['L4','fizik kalıntısı','beklenen − ölçülen','#f472b6',2],['?','otokodlayıcı','görülmemiş saldırı','#f59e0b',3]].map((m,i)=>`<div class="abs card" data-s="${m[4]}" data-a="l" data-d="${i==2?1:0}" style="left:120px;top:${180+i*165}px;width:640px;height:140px;border-color:${m[3]}"><div style="font-size:30px;font-weight:900;color:${m[3]}">${m[0]} · ${m[1]}</div><div class="mu" style="font-size:22px;margin-top:8px">${m[2]}</div></div>`).join('')}
<svg class="full">${[0,1,2,3].map(i=>`<path d="M760,${250+i*165} C900,${250+i*165} 900,500 1000,500" stroke="#8aa4bf" stroke-width="4" fill="none" class="d" pathLength="1" data-s="4" data-a="d" data-d="${i*.15}"/>`).join('')}<path d="M1320,500 L1440,500" stroke="#22c55e" stroke-width="6" class="d" pathLength="1" data-s="4" data-a="d" data-d="1"/></svg>
<div class="abs card" data-s="4" data-a="p" data-d=".6" style="left:1000px;top:400px;width:320px;height:200px;border-color:var(--green);text-align:center;padding-top:40px"><div style="font-size:40px;font-weight:900" class="gr">Füzyon</div><div class="mu" style="font-size:22px">katman güvenleri birleşir</div></div>
<div class="abs card" data-s="4" data-a="p" data-d="1.4" style="left:1440px;top:390px;width:380px;border:3px solid var(--red)"><div style="font-size:30px;font-weight:900" class="rd">🚨 ALARM</div><div style="font-size:22px;margin-top:6px">neden: <b>elektrik imzası</b> uymuyor<br>+ <b>fizik</b> tutarsız</div></div>
<div class="abs" data-s="5" style="left:1000px;top:200px;width:820px"><div style="font-size:26px;font-weight:800">Zorunlu tabanlar</div><div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:10px">${['Kural tabanlı','Random Forest','XGBoost','Isolation Forest','1D-CNN','LSTM'].map(b=>`<span class="chip" style="background:#ffffff12;font-size:22px">${b}</span>`).join('')}</div></div>
<div class="abs card" data-s="6" data-a="p" style="left:1000px;top:680px;width:820px;font-size:26px">PyTorch → <b>ONNX</b> → INT8 → <b class="or">Pi 5 · onnxruntime</b> · hedef &lt; 10 ms / pencere</div>`},

/* 18 */{id:'6g',chap:'6G',
lines:[
"Gelelim 6G'ye. Dürüst olalım: 6G henüz yok. Ticari olarak 2030 civarında bekleniyor.||Gelelim altı geye. Dürüst olalım: altı ge henüz yok. Ticari olarak, iki bin otuz civarında bekleniyor.",
"Satın alabileceğin bir 6G modülü yok. Boş bir etiket olarak kullanırsak hakemler hemen yakalar.||Satın alabileceğin bir altı ge modülü yok. Boş bir etiket olarak kullanırsak, hakemler hemen yakalar.",
"6G'nin ana fikirlerinden biri, zekânın ağın ucunda çalışması. Bizim Pi tam olarak bu.||Altı genin ana fikirlerinden biri, zekânın ağın ucunda çalışması. Bizim pay, tam olarak bu.",
"İlk adım federated öğrenme: farklı tesislerdeki ağ geçitleri ham veriyi paylaşmadan, sadece model güncellemelerini paylaşarak birlikte öğrenir.||İlk adım, federe öğrenme. Farklı tesislerdeki ağ geçitleri, ham veriyi paylaşmadan, sadece model güncellemelerini paylaşarak birlikte öğrenir.",
"İkinci adım: Mac'te Open5GS ve UERANSIM ile yazılımsal bir 5G ağı kuracağız. Çekirdek Mac'te çalışır, Pi'yi yormaz.||İkinci adım: makte, open beş ge es, ve yu-ran-sim ile, yazılımsal bir beş ge ağı kuracağız. Çekirdek makte çalışır, payı yormaz.",
"Alarmlar ve model güncellemeleri bu ağ üzerinden taşınacak; gecikmeyi ve veri boyutunu ölçeceğiz.",
"Böylece 6G iddiamız ölçülebilir ama mütevazı olur.||Böylece altı ge iddiamız, ölçülebilir ama mütevazı olur."],
html:`
<div class="abs" data-s="0" data-o="3" style="left:120px;top:190px;width:520px"><div class="photo" style="height:520px"><img data-s="0" data-a="k" src="${G}anten5g.jpg"></div><div class="cap">5G baz istasyonu antenleri · Yumikember, CC BY-SA 4.0</div></div>
<div class="abs" data-s="0" data-d=".8" data-o="3" style="left:720px;top:230px;width:1100px">
 <div style="display:flex;align-items:center;gap:0;font-size:30px;font-weight:900">${[['4G','2010'],['5G','2019'],['5G-Adv.','2024'],['6G','≈2030']].map((g,i)=>`<div style="flex:1;text-align:center"><div style="color:${i==3?'var(--violet)':'var(--text)'}">${g[0]}</div><div style="height:10px;background:${i==3?'repeating-linear-gradient(90deg,var(--violet) 0 14px,transparent 14px 24px)':'var(--cyan)'};margin:10px 0"></div><div class="mu" style="font-size:22px">${g[1]}</div></div>`).join('')}</div>
 <div class="card" data-s="1" style="margin-top:50px;border-color:var(--red);font-size:30px">❌ satın alınabilir 6G modülü yok<br>❌ “6G” etiketi tek başına → <b class="rd">ret sebebi</b></div>
 <div class="card" data-s="2" style="margin-top:24px;border-color:var(--green);font-size:30px">✅ 6G vizyonu: <b>AI-native, zekâ ağın ucunda</b> → <b class="or">bizim Pi</b></div>
</div>
${[[300,'Tesis A','Pi 5'],[960,'Tesis B','Pi 4 / simüle'],[1620,'Tesis C','simüle (Mac)']].map((t,i)=>`<div class="abs card" data-s="3" data-a="p" data-d="${i*.4}" style="left:${t[0]-150}px;top:640px;width:300px;text-align:center;border-color:var(--orange)"><div style="font-size:26px;font-weight:900">🏭 ${t[1]}</div><div class="mu" style="font-size:20px">${t[2]} + yerel veri 🔒</div></div>`).join('')}
<div class="abs card" data-s="3" data-a="p" data-d="1.4" style="left:760px;top:240px;width:400px;text-align:center;border-color:var(--violet)"><div style="font-size:28px;font-weight:900" class="vi">Federated sunucu</div><div class="mu" style="font-size:20px">yalnızca ağırlıkları birleştirir</div></div>
${[300,960,1620].map((x,i)=>dot(`M${x},640 L960,330`,2,'#a78bfa',i*.33,3,2))}
<div class="abs card" data-s="4" data-a="p" style="left:660px;top:420px;width:600px;text-align:center;border-color:var(--cyan)"><div style="font-size:28px;font-weight:900" class="cy">📶 Open5GS + UERANSIM</div><div class="mu" style="font-size:20px">yazılımsal 5G çekirdeği + baz istasyonu (Mac)</div></div>
<div class="abs card" data-s="5" data-a="p" style="left:1300px;top:420px;width:500px;font-size:24px"><b>ölç</b>: alarm gecikmesi (ms) · güncelleme boyutu (KB) · tur sayısı</div>
<div class="abs" data-s="6" data-a="p" style="left:140px;top:430px;width:460px;font-size:30px;font-weight:900;color:var(--violet)">6G = bağlam,<br>katkı değil ✔</div>`},

/* 19 */{id:'adimlar',chap:'Yol haritası',
lines:[
"Şimdi en pratik kısım: adım adım ne yapacağız?",
"Adım bir: parçalar gelmeden önce Mac'te sanal seri portlarla master ve slave yazılımını test ediyoruz.||Adım bir: parçalar gelmeden önce, makte sanal seri portlarla, master ve sleyv yazılımını test ediyoruz.",
"Adım iki: parçalar gelince kablolu hattı kuruyoruz. XY-485 modülleri, sonlandırma, bias dirençleri, ortak toprak. Kayıtçı Waveshare ile ilk çerçeveyi görüyoruz.||Adım iki: parçalar gelince kablolu hattı kuruyoruz. İks ve dört seksen beş modülleri, sonlandırma, bayas dirençleri, ortak toprak. Kayıtçı Veyvşer ile ilk çerçeveyi görüyoruz.",
"Adım üç: bekçi Pi dinlemeye başlıyor, çerçeveleri zaman damgasıyla kaydediyor.||Adım üç: bekçi pay dinlemeye başlıyor, çerçeveleri zaman damgasıyla kaydediyor.",
"Adım dört: saldırgan Pi'ye saldırı aracını yazıp ilk gece kaydını alıyoruz.||Adım dört: saldırgan paya saldırı aracını yazıp, ilk gece kaydını alıyoruz.",
"Adım beş: F407 Discovery kartıyla elektriksel göz prototipi.||Adım beş: F dört yüz yedi Diskavıri kartıyla, elektriksel göz prototipi.",
"Adım altı: ESP32 sensörler ve Mosquitto broker.||Adım altı: E S P otuz iki sensörler, ve Moskito brokır.",
"Adım yedi: modeller, füzyon ve canlı panel. Adım sekiz: 6G deneyleri ve makale.||Adım yedi: modeller, füzyon ve canlı panel. Adım sekiz: altı ge deneyleri ve makale."],
html:`
${[['1','Sanal hat','socat + pymodbus · Mac','#38bdf8'],['2','Kablolu hat','XY-485 · 120 Ω · 560 Ω bias · GND · kayıtçı','#38bdf8'],['3','Pi 5 dinler','UART RX (pin 10) · µs damga · parquet','#f59e0b'],['4','Saldırı aracı','Pi 4 · C/S saldırıları · ilk gece','#ef4444'],['5','Elektriksel göz','F407 · çift ADC · USB → Pi 5','#a78bfa'],['6','Kablosuz','ESP32 · Mosquitto · MQTT yakalama','#22c55e'],['7','Model + panel','dedektörler · füzyon · FastAPI','#f472b6'],['8','6G + makale','federated · Open5GS · yazım','#a78bfa']].map((a,i)=>`
<div class="abs card" data-s="${i<7?i+1:7}" data-a="p" data-d="${i==7?2.5:0}" style="left:${110+(i%4)*435}px;top:${190+Math.floor(i/4)*330}px;width:400px;height:290px;border-color:${a[3]}">
 <div style="font-size:70px;font-weight:900;color:${a[3]};line-height:1">${a[0]}</div>
 <div style="font-size:34px;font-weight:900;margin-top:14px">${a[1]}</div>
 <div class="mu" style="font-size:22px;margin-top:10px;line-height:1.35">${a[2]}</div>
 <div style="position:absolute;right:20px;top:18px;font-size:22px;font-weight:800" class="${i<4||i==6?'gr':'mu'}">${i<4||i==6?'Faz 1':i<6?'Faz 1–2':'Faz 2'}</div>
</div>`).join('')}`},

/* 20 */{id:'takvim',chap:'Takvim',
lines:[
"Takvim sıkı, o yüzden iki faza bölüyoruz.",
"Faz bir, bitirme: teslim yirmi bir Aralık, sergi yirmi üç Aralık. Kablolu sistem, temel kablosuz düğüm ve elektriksel göz prototipi.",
"Kurulum on altı Aralık'ta başlıyor. İlk gece kaydı on yedi, model on dokuz, canlı demo yirmi Aralık.",
"Faz iki, makale: Ocak'tan Mart'a. Saldırgan merdiveni, koordineli saldırılar, federated öğrenme ve 5G deneyleri.||Faz iki, makale: Ocaktan marta. Saldırgan merdiveni, koordineli saldırılar, federe öğrenme ve beş ge deneyleri.",
"Zaman sıkışırsa öncelik sırasının sonundan keseriz; çekirdek hiçbir zaman riske girmez."],
html:`
<svg class="full"><line x1="140" y1="500" x2="1780" y2="500" stroke="#8aa4bf" stroke-width="6" class="d" pathLength="1" data-s="0" data-a="d"/></svg>
<div class="abs" data-s="1" data-a="x" style="left:140px;top:470px;width:780px;height:60px;background:#38bdf855;border:2px solid var(--cyan);border-radius:12px;transform-origin:left"></div>
<div class="abs" data-s="1" data-d=".8" style="left:160px;top:380px;font-size:32px;font-weight:900" class="cy">Faz 1 · Bitirme</div>
<div class="abs" data-s="3" data-a="x" style="left:930px;top:470px;width:850px;height:60px;background:#a78bfa55;border:2px solid var(--violet);border-radius:12px;transform-origin:left"></div>
<div class="abs" data-s="3" data-d=".8" style="left:950px;top:380px;font-size:32px;font-weight:900" class="vi">Faz 2 · Makale</div>
${[['16 Ara','kurulum',150,0],['17 Ara','1. gece',300,2],['19 Ara','model · test',450,2],['20 Ara','canlı demo',600,2],['21 Ara','TESLİM',750,1],['23 Ara','SERGİ',890,1],['Ocak','ek geceler',1080,3],['Şubat','6G deneyleri',1400,3],['Mart','gönderim',1720,3]].map((m,i)=>`<div class="abs" data-s="${m[3]}" data-a="p" data-d="${i*.25}" style="left:${m[2]-70}px;top:560px;width:140px;text-align:center"><div style="width:22px;height:22px;border-radius:50%;background:var(--orange);margin:-48px auto 18px"></div><div style="font-size:24px;font-weight:900">${m[0]}</div><div class="mu" style="font-size:20px">${m[1]}</div></div>`).join('')}
<div class="abs card" data-s="1" data-d="1.4" style="left:140px;top:690px;width:760px;font-size:24px;line-height:1.5">✔ kablolu hat + Pi + saldırılar + model<br>✔ ESP32 / MQTT · ✔ elektriksel göz: ilk ölçüm</div>
<div class="abs card" data-s="3" data-d="1.4" style="left:960px;top:690px;width:820px;font-size:24px;line-height:1.5">✔ saldırgan merdiveni · ✔ C/D grubu saldırılar<br>✔ federated + Open5GS/UERANSIM · ✔ makale yazımı</div>
<div class="abs" data-s="4" data-a="p" style="left:0;right:0;top:200px;text-align:center;font-size:30px;font-weight:800">Öncelik: <span class="cy">E1 › E2 › E4 › E6 › E3 › E5 › E7 › E8</span> · sondan kes, çekirdeği koru</div>`},

/* 21 */{id:'kapanis',chap:'Kapanış',
lines:[
"Toparlayalım.",
"Saldırgan baytları, CRC'yi ve zamanlamayı taklit edebilir. Ama aynı anda verici elektriğini ve tesisin fiziğini taklit edemez.||Saldırgan baytları, C R C'yi, ve zamanlamayı taklit edebilir. Ama aynı anda, verici elektriğini ve tesisin fiziğini taklit edemez.",
"Biz bunu ölçüyoruz. Projemizin tek cümlelik özeti bu.",
"Ayrıntılar yanındaki PDF kılavuzda. Hadi başlayalım!||Ayrıntılar, yanındaki pe de ef kılavuzda. Hadi başlayalım!"],
html:`
<div class="abs" style="left:200px;top:260px;width:1520px;text-align:center">
 <div data-s="1" style="font-size:50px;font-weight:800;line-height:1.35">Saldırgan <span class="rd">baytları, CRC'yi ve zamanlamayı</span> taklit edebilir.</div>
 <div data-s="1" data-d="3.5" style="font-size:50px;font-weight:800;line-height:1.35;margin-top:20px">Ama aynı anda <span class="cy">verici elektriğini</span> ve <span class="or">tesisin fiziğini</span> taklit edemez.</div>
 <div data-s="2" data-a="p" style="font-size:72px;font-weight:900;margin-top:50px" class="gr">Biz bunu ölçüyoruz.</div>
 <div data-s="3" style="font-size:32px;margin-top:40px" class="mu">📄 Ayrıntılı kılavuz: PDF · 🎓 Danışman: Doç. Dr. Muammer Türkoğlu · Samsun Üniversitesi</div>
</div>`}
];
if(typeof module!=='undefined')module.exports=SAHNELER;
