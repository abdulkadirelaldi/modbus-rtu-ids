// Kısa sergi videosu (~4-5 dk): sahne tanımları. lines: "altyazı||seslendirme". data-s = hangi satırda görünür.
// Sayılar: docs/model/sonuclar/gercek/{sonuc,pi_olcum}.json. Örnek tablo satırları açıklama amaçlı (CRC'ler doğru).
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
/* 1 */{id:'kanca',chap:'Neden bu proje?',
lines:[
"Bir fabrikanın kablosuna takılan tek bir cihaz, pompayı durdurabilir.",
"Çünkü sahada hâlâ çok yaygın olan Modbus RTU'da kimlik, şifre ya da imza yok.||Çünkü sahada hâlâ çok yaygın olan Modbus R T U'da kimlik, şifre ya da imza yok.",
"Ben bu hattı yalnızca dinleyen ve saldırıyı görünce kırmızı ışık yakan bir yapay zekâ bekçisi yaptım.",
"Bekçi hatta tek bir bayt bile yazamaz; tesise hiç dokunmaz."],
html:`
<div class="abs" data-s="-1" style="left:150px;top:140px;display:flex;align-items:center;gap:24px"><img src="${G}logo.png" style="width:100px"><div style="font-size:24px;color:var(--muted);line-height:1.4">Abdulkadir Elaldı · Samsun Üniversitesi Yazılım Mühendisliği<br>Danışman: Doç. Dr. Muammer Türkoğlu</div></div>
<div class="abs" data-s="0" style="left:150px;top:300px;width:1000px"><h1 class="big" style="font-size:76px">Tek bir cihaz <span class="rd">pompayı durdurabilir.</span></h1></div>
${photo('scada.jpg',1240,280,560,300,0,.4,'',"center 40%")}
<div class="abs" data-s="0" data-d=".7" style="left:1240px;top:590px;font-size:16px;color:var(--muted)">Gerçek bir SCADA kontrol odası · Foto: Z22, CC BY-SA 4.0</div>
<div class="abs" style="left:150px;top:520px;display:flex;gap:22px">
 ${['Kimlik','Şifre','İmza'].map((k,i)=>`<div data-s="1" data-a="p" data-d="${i*.5}" class="card" style="font-size:34px;font-weight:800;padding:14px 30px">${k} <span class="rd">✗</span></div>`).join('')}
 <div data-s="1" data-d="1.6" style="font-size:26px;color:var(--muted);align-self:center">Modbus RTU · 1979</div>
</div>
<div class="abs card" data-s="2" data-a="p" style="left:150px;top:680px;width:1650px;font-size:38px;font-weight:800;border-color:var(--green)">🛡️ Hattı <span class="gr">sessizce dinleyen</span> yapay zekâ bekçisi → saldırıda <span class="rd">🔴 kırmızı ışık</span></div>
<div class="abs" data-s="3" data-a="p" style="left:150px;top:820px;font-size:30px"><span class="chip" style="background:#22c55e22;border:1px solid var(--green);color:var(--green)">hatta yazamaz · tesise dokunmaz</span></div>`},

/* 2 */{id:'kartlar',chap:'Gerçek kartlarla kurdum',
lines:[
"Her şeyi gerçek kartlarla kurdum.",
"Üç STM32 kartı sıcaklık, pompa ve tank gibi davranıyor; yazılımlarını C ile kendim yazdım.||Üç S T M otuz iki kartı, sıcaklık, pompa ve tank gibi davranıyor. Yazılımlarını C ile kendim yazdım.",
"Bir laptop SCADA master'ı oynuyor; iki Raspberry Pi 4'ten biri bekçi, diğeri saldırgan.||Bir laptop Skada master'ı oynuyor. İki Raspberry Pi dörtten biri bekçi, diğeri saldırgan.",
"Bekçinin MAX485 çipinde gönderme ucu toprağa bağlı; yani donanım olarak hatta yazamıyor.||Bekçinin MAX dört yüz seksen beş çipinde gönderme ucu toprağa bağlı. Yani donanım olarak hatta yazamıyor.",
"İki ESP32 ikinci bir yoldan kablosuz ölçüm gönderiyor. Hat testi: 600 sorgunun 600'ü doğru.||İki E S P otuz iki, ikinci bir yoldan kablosuz ölçüm gönderiyor. Hat testi: altı yüz sorgunun altı yüzü doğru."],
html:`
<svg class="full"><line x1="100" y1="520" x2="1820" y2="520" stroke="#e6f1fb" stroke-width="8" class="d" pathLength="1" data-s="0" data-a="d"/></svg>
<div class="abs mono" data-s="0" data-d=".8" style="left:960px;top:528px;font-size:20px;color:var(--muted)">RS-485 · Modbus RTU · 19200 8E1</div>
${photo('f401.jpg',110,590,240,160,1,0,'S1 sıcaklık · F401RE')}
${photo('f401.jpg',400,590,240,160,1,.4,'S2 pompa · F401RE')}
${photo('l152.jpg',690,590,240,160,1,.8,'S3 tank · L152RE')}
<div class="abs" data-s="1" data-d="1.4" style="left:110px;top:810px;font-size:24px"><span class="chip" style="background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan)">slave yazılımı: C, kendim yazdım</span></div>
${photo('waveshare.jpg',110,150,250,170,2,null,'Master · laptop')}
${photo('pi4.jpg',760,150,260,170,2,.5,'Saldırgan · Pi 4')}
${photo('pi4.jpg',1330,150,260,170,2,1,'Bekçi · Pi 4')}
<svg class="full">
 <line x1="235" y1="370" x2="235" y2="520" stroke="#38bdf8" stroke-width="5" data-s="2"/>
 <line x1="890" y1="370" x2="890" y2="520" stroke="#ef4444" stroke-width="5" data-s="2" data-d=".5"/>
 <line x1="1460" y1="370" x2="1460" y2="520" stroke="#22c55e" stroke-width="5" data-s="2" data-d="1"/>
 ${[230,520,810].map(x=>`<line x1="${x}" y1="520" x2="${x}" y2="590" stroke="#8aa4bf" stroke-width="5" data-s="1"/>`).join('')}
</svg>
<div class="abs card" data-s="3" data-a="p" style="left:1610px;top:150px;width:250px;border-color:var(--green);font-size:21px;line-height:1.4"><b class="gr">MAX485</b><br>DE = RE = GND<br><b>hatta yazamaz</b></div>
${photo('trafik.jpg',1620,330,200,140,3,.6,'')}
${photo('esp32.jpg',1080,590,220,150,4,null,'ESP32 × 2 · MQTT')}
<div class="abs" style="left:1340px;top:600px;display:flex;gap:18px">
 <div data-s="4" data-a="p" data-d="1.5" class="card" style="border-color:var(--green);text-align:center;padding:14px 30px"><div style="font-size:56px;font-weight:900" class="gr">600/600</div><div style="font-size:20px" class="mu">hat testi · doğru cevap</div></div>
</div>
${dot('M100,520 L1820,520',3.5,'#38bdf8',0,2)}`},

/* 3 */{id:'veriseti',chap:'Veri setini kendim ürettim',
lines:[
"Bu düzenek için hazır bir veri seti yoktu; veri setini kendim ürettim.",
"Saldırgan Pi gönderdiği her mesajı zaman damgasıyla kendi kaydına yazıyor.",
"Bekçi de hatta gördüğü her mesajı kaydediyor. İki kayıt, aynı baytlar ve 60 milisaniyelik zaman toleransıyla eşleşiyor.||Bekçi de hatta gördüğü her mesajı kaydediyor. İki kayıt, aynı baytlar ve altmış milisaniyelik zaman toleransıyla eşleşiyor.",
"Böylece her mesaj otomatik etiketleniyor; elle tek bir etiket koymadım.",
"Sonuç bir veri tabanı: her satır bir mesaj; zaman, adres, fonksiyon kodu, ham baytlar, CRC ve etiket.||Sonuç bir veri tabanı: her satır bir mesaj. Zaman, adres, fonksiyon kodu, ham baytlar, C R C ve etiket."],
html:`
<div class="abs card" data-s="0" data-a="p" style="left:110px;top:150px;width:1750px;font-size:40px;font-weight:900;text-align:center;border-color:var(--orange)">Hazır veri seti yok → <span class="or">kendim ürettim</span></div>
<div class="abs" style="left:110px;top:300px;width:820px">
 <div data-s="1" data-a="l" class="card" style="font:500 22px Menlo,monospace;border-color:var(--red)"><b class="rd" style="font-family:sans-serif">💀 saldırgan kaydı</b><br>t=12.403 · C2 · 02 05 00 00 00 00 CD F9</div>
 <div data-s="2" data-a="l" class="card" style="font:500 22px Menlo,monospace;margin-top:16px;border-color:var(--green)"><b class="gr" style="font-family:sans-serif">🛡️ bekçi kaydı</b><br>t=12.431 · 02 05 00 00 00 00 CD F9</div>
 <div data-s="2" data-d="1.6" data-a="p" class="chip" style="margin-top:16px;background:#a78bfa22;border:1px solid var(--violet);color:var(--violet);font-size:24px">aynı bayt + |Δt| ≤ 60 ms</div>
 <div data-s="3" data-a="p" style="margin-top:20px;font-size:32px;font-weight:900">⇒ <span class="rd">etiket: C2</span> · <span class="gr">otomatik</span>, elle etiket yok</div>
</div>
<div class="abs card" data-s="4" data-a="r" style="left:990px;top:300px;width:870px;padding:18px 20px">
 <div style="font-size:26px;font-weight:900;margin-bottom:12px">🗄️ Kayıt veri tabanı <span class="mu" style="font-size:18px;font-weight:500">(örnek satırlar)</span></div>
 <table style="width:100%;border-collapse:collapse;font:500 19px Menlo,monospace">
  <tr style="color:var(--muted);font-family:sans-serif;font-size:18px">${['zaman','adr','FC','ham bayt','CRC','etiket'].map(h=>`<td style="padding:6px 6px;border-bottom:1px solid var(--line)">${h}</td>`).join('')}</tr>
  ${[['12.391','1','04','01 04 00 00 00 02 71 CB','✓','normal','gr'],['12.403','2','05','02 05 00 00 00 00 CD F9','✓','C2','rd'],['12.458','3','04','03 04 00 00 00 01 30 28','✓','normal','gr'],['12.476','3','04','03 04 02 01 C2 40 F1','✓','S2','or']].map((r,i)=>`<tr data-s="4" data-d="${.5+i*.45}">${r.slice(0,5).map(c=>`<td style="padding:8px 6px;border-bottom:1px solid #ffffff10">${c}</td>`).join('')}<td style="padding:8px 6px;border-bottom:1px solid #ffffff10;font-weight:800" class="${r[6]}">${r[5]}</td></tr>`).join('')}
 </table>
</div>`},

/* 4 */{id:'saldiri',chap:'14 saldırı ailesi',
lines:[
"Saldırgan Pi, üç katmanda 14 farklı saldırı ailesi üretiyor.||Saldırgan Pi, üç katmanda on dört farklı saldırı ailesi üretiyor.",
"Ağ katmanında hattı boğma, sahte komut, eski mesajı tekrar oynatma ve sahte cevap gibi yedi saldırı.",
"Fizik katmanında sensör değerini yavaşça kaydırma, sıçratma ve dondurma gibi beş saldırı.",
"Ve fark edilmemek için tasarlanmış iki gizli saldırı: düşük ve yavaş, ve koordineli.",
"Saldırgan arada masum trafik de gönderiyor; böylece model cihazı değil saldırıyı öğreniyor. Hepsi kendi izole test hattımda.||Saldırgan arada masum trafik de gönderiyor. Böylece model cihazı değil, saldırıyı öğreniyor. Hepsi kendi izole test hattımda."],
html:`
<div class="abs" data-s="0" style="left:110px;top:150px;font-size:44px;font-weight:900"><span class="rd">14</span> saldırı ailesi · <span class="mu">3 katman</span></div>
<div class="abs" style="left:110px;top:240px;width:1700px;display:flex;gap:26px">
 <div class="card" data-s="1" style="flex:1.4;border-color:var(--red)"><div style="font-size:30px;font-weight:900" class="rd">Ağ / protokol · 7</div>
  ${[['C1','Sel (hattı boğma)'],['C2','Sahte komut'],['C3','Tekrar oynatma'],['C4','Sahte cevap'],['C5','Keşif / tarama'],['C6','Bozuk çerçeve'],['C7','Yayın istismarı']].map((r,i)=>`<div data-s="1" data-d="${.3+i*.4}" style="font-size:25px;margin-top:10px"><b class="mono rd">${r[0]}</b> ${r[1]}</div>`).join('')}</div>
 <div class="card" data-s="2" style="flex:1.2;border-color:var(--orange)"><div style="font-size:30px;font-weight:900" class="or">Fiziksel / sensör · 5</div>
  ${[['S2','Yavaş kayma'],['S4','Ani sıçrama'],['S5','Donma'],['S6','Sabit sapma'],['S7','Salınım']].map((r,i)=>`<div data-s="2" data-d="${.3+i*.4}" style="font-size:25px;margin-top:10px"><b class="mono or">${r[0]}</b> ${r[1]}</div>`).join('')}
  <svg width="100%" height="100" style="margin-top:10px" data-s="2" data-d="2.3"><polyline points="0,80 60,78 120,75 180,70 240,62 300,52 360,40" fill="none" stroke="#f59e0b" stroke-width="4"/><text x="200" y="96" fill="#8aa4bf" font-size="18">kayma: fark edilmeden</text></svg></div>
 <div class="card" data-s="3" style="flex:1;border-color:var(--violet)"><div style="font-size:30px;font-weight:900" class="vi">Gizli · 2</div>
  ${[['X1','Düşük ve yavaş'],['X2','Koordineli']].map((r,i)=>`<div data-s="3" data-d="${.3+i*.6}" style="font-size:25px;margin-top:10px"><b class="mono vi">${r[0]}</b> ${r[1]}</div>`).join('')}
  <div data-s="4" data-a="p" style="margin-top:40px;border-top:1px solid var(--line);padding-top:18px"><div style="font-size:28px;font-weight:900" class="gr">+ masum trafik</div><div style="font-size:22px;color:var(--muted);margin-top:6px">saldırgandan gelir, etiketi <b class="gr">normal</b> → model cihazı ezberlemez</div></div></div>
</div>
<div class="abs" data-s="4" data-d="2.5" style="left:110px;top:800px;font-size:24px;color:var(--muted)">🔒 Tüm saldırılar yalnızca kendi izole test hattımda</div>`},

/* 5 */{id:'geceler',chap:'Üç gece, 94 bin mesaj',
lines:[
"Kaydı üç ayrı gecede aldım; her gecede 14 ailenin hepsi hatta gerçekten göründü.||Kaydı üç ayrı gecede aldım. Her gecede on dört ailenin hepsi hatta gerçekten göründü.",
"Birinci gece yoğun trafik, 47 bin mesaj. İkinci gece sakin, 23 bin. Üçüncü gece müdahaleli, yine 23 bin.||Birinci gece yoğun trafik, kırk yedi bin mesaj. İkinci gece sakin, yirmi üç bin. Üçüncü gece müdahaleli, yine yirmi üç bin.",
"Toplam yaklaşık 94 bin gerçek mesaj.||Toplam yaklaşık doksan dört bin gerçek mesaj.",
"İlk iki geceyle modeli eğittim; üçüncü geceyi model hiç görmedi, sınav o oldu.",
"Rastgele bölseydim, birbirine çok benzeyen mesajlar hem eğitimde hem sınavda olurdu ve sonuç sahte biçimde şişerdi."],
html:`
<div class="abs" data-s="0" style="left:110px;top:150px">${etiket('GERÇEK',0)} <span class="chip" data-s="0" data-d=".6" style="margin-left:12px;font-size:22px;background:#38bdf81a;border:1px solid var(--cyan);color:var(--cyan)">her gecede 14/14 aile</span></div>
<div class="abs" style="left:110px;top:240px;display:flex;gap:26px">
 ${[['G1','yoğun','47.281','var(--cyan)','EĞİTİM'],['G2','sakin','23.265','var(--cyan)','EĞİTİM'],['G3','müdahale','23.056','var(--orange)','SINAV · hiç görülmedi']].map((g,i)=>`<div data-s="1" data-a="p" data-d="${i*1.4}" class="card" style="width:360px;text-align:center;border-color:${g[3]}"><div style="font-size:26px" class="mu">🌙 ${g[1]}</div><div style="font-size:60px;font-weight:900">${g[0]}</div><div style="font-size:40px;font-weight:800">${g[2]}</div><div class="mu" style="font-size:20px">mesaj (çerçeve)</div><div data-s="3" data-d="${i*.4}" class="chip" style="margin-top:12px;font-size:21px;background:${g[3]}22;color:${g[3]};border:1px solid ${g[3]}">${g[4]}</div></div>`).join('')}
</div>
<div class="abs card" data-s="2" data-a="p" style="left:1290px;top:240px;width:570px;height:330px;text-align:center;border-color:var(--green);display:flex;flex-direction:column;justify-content:center"><div class="mu" style="font-size:26px">toplam</div><div style="font-size:96px;font-weight:900" class="gr">≈ 94 bin</div><div style="font-size:26px">gerçek mesaj</div></div>
<div class="abs card" data-s="3" data-a="p" style="left:110px;top:640px;width:1750px;border-color:var(--green);font-size:28px"><b class="gr">✓ Geceye göre bölme:</b> G1 + G2 ile eğit, G3 ile sına → gerçek kullanıma benzer</div>
<div class="abs card" data-s="4" data-a="p" style="left:110px;top:760px;width:1750px;border-color:var(--red);font-size:28px"><b class="rd">✗ Rastgele bölme:</b> benzer mesajlar iki tarafta da olur → <b>sahte, şişkin başarı</b></div>`},

/* 6 */{id:'model',chap:'Model: CNN – BiGRU – dikkat',
lines:[
"Modelim üç parçalı: CNN, BiGRU ve dikkat.||Modelim üç parçalı: C N N, Bay G R U, ve dikkat.",
"CNN ani bir mesaj patlaması gibi kısa örüntüleri yakalar. BiGRU olayların sırasını ileri ve geri okur; tekrar oynatma ve yavaş kayma için şart.||C N N, ani bir mesaj patlaması gibi kısa örüntüleri yakalar. Bay G R U olayların sırasını ileri ve geri okur. Tekrar oynatma ve yavaş kayma için şart.",
"Dikkat katmanı karar için en önemli mesajları tartar. Çıkışta 15 sınıf var: 14 saldırı ve normal.||Dikkat katmanı, karar için en önemli mesajları tartar. Çıkışta on beş sınıf var: on dört saldırı, ve normal.",
"Model sadece 18 bin parametre; Raspberry Pi'de bir kararı 0,74 milisaniyede veriyor.||Model sadece on sekiz bin parametre. Raspberry Pi'de bir kararı sıfır virgül yetmiş dört milisaniyede veriyor.",
"Karşılaştırmak için Random Forest, XGBoost ve kural tabanlı bir yöntem de denedim.||Karşılaştırmak için Random Forest, X G Boost, ve kural tabanlı bir yöntem de denedim."],
html:`
<div class="abs" style="left:90px;top:200px;display:flex;align-items:center;gap:22px">
 <div data-s="0" class="card" style="width:220px;height:260px;text-align:center"><div style="font-size:24px;font-weight:800">Girdi</div><div class="mu" style="font-size:20px;margin-top:8px">64 mesaj × 12 özellik</div>
  <div style="display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin-top:16px">${Array.from({length:36},()=>`<div style="height:18px;background:#38bdf833;border-radius:3px"></div>`).join('')}</div></div>
 <div data-s="0" data-d=".4" style="font-size:44px" class="mu">→</div>
 <div data-s="1" data-a="p" class="card" style="width:270px;height:260px;border-color:var(--cyan);text-align:center"><div style="font-size:32px;font-weight:900" class="cy">CNN</div><div class="mu" style="font-size:20px;margin-top:14px">kısa örüntü:<br>patlama, sessizlik</div></div>
 <div data-s="1" data-d="2" style="font-size:44px" class="mu">→</div>
 <div data-s="1" data-d="2.4" data-a="p" class="card" style="width:290px;height:260px;border-color:var(--green);text-align:center"><div style="font-size:32px;font-weight:900" class="gr">BiGRU</div><div style="font-size:30px;margin-top:4px">⇄</div><div class="mu" style="font-size:20px;margin-top:6px">sıra, ileri + geri:<br>tekrar oynatma,<br>yavaş kayma</div></div>
 <div data-s="2" style="font-size:44px" class="mu">→</div>
 <div data-s="2" data-a="p" class="card" style="width:260px;height:260px;border-color:var(--orange);text-align:center"><div style="font-size:32px;font-weight:900" class="or">Dikkat</div><div style="display:flex;gap:5px;justify-content:center;align-items:flex-end;height:80px;margin-top:14px">${[20,35,15,70,90,30,18].map(h=>`<div style="width:16px;height:${h}%;background:#f59e0b;border-radius:3px"></div>`).join('')}</div><div class="mu" style="font-size:19px;margin-top:8px">hangi mesaj önemli?</div></div>
 <div data-s="2" data-d="1.5" style="font-size:44px" class="mu">→</div>
 <div data-s="2" data-d="1.8" data-a="p" class="card" style="width:230px;height:260px;text-align:center"><div style="font-size:32px;font-weight:900">15 sınıf</div><div class="mu" style="font-size:20px;margin-top:10px">14 saldırı<br>+ normal</div></div>
</div>
<div class="abs" style="left:90px;top:530px;display:flex;gap:20px">
 <div data-s="3" data-a="p" class="card" style="text-align:center;padding:16px 34px"><div style="font-size:58px;font-weight:900" class="cy">18 bin</div><div class="mu" style="font-size:22px">parametre · çok küçük</div></div>
 <div data-s="3" data-a="p" data-d=".8" class="card" style="text-align:center;padding:16px 34px;border-color:var(--green)"><div style="font-size:58px;font-weight:900" class="gr">0,74 ms</div><div class="mu" style="font-size:22px">karar süresi · Raspberry Pi 4</div></div>
</div>
<div class="abs" data-s="4" style="left:90px;top:740px;display:flex;gap:16px;align-items:center"><span style="font-size:28px;font-weight:800">Karşılaştırma:</span>${['Random Forest','XGBoost','Kural tabanı'].map((t,i)=>`<span data-s="4" data-a="p" data-d="${.4+i*.4}" class="chip" style="background:#ffffff10;border:1px solid #5b7895;font-size:26px">${t}</span>`).join('')}</div>`},

/* 7 */{id:'sonuc',chap:'Sonuç: hiç görmediği gece',
lines:[
"Hiç görmediği üçüncü gecede sonuç:",
"Saldırıların yüzde 95,5'ini yakaladı.||Saldırıların yüzde doksan beş buçuğunu yakaladı.",
"Saldırı türünü ayırmada 0,761 ile Random Forest, XGBoost ve kural tabanını geçti.||Saldırı türünü ayırmada, sıfır virgül yedi yüz altmış bir ile, Random Forest, X G Boost ve kural tabanını geçti.",
"İlk modelde yanlış alarm yüzde 36,5'ti; nedenini bulup test gecesine bakmadan bir eşik seçtim ve yüzde 15,6'ya indirdim.||İlk modelde yanlış alarm yüzde otuz altı buçuktu. Nedenini bulup, test gecesine bakmadan bir eşik seçtim, ve yüzde on beş virgül altıya indirdim.",
"Bu hâlâ en zayıf yanım ve bunu açıkça söylüyorum."],
html:`
<div class="abs" style="left:110px;top:150px">${etiket('GERÇEK',0)} <span class="chip" data-s="0" data-d=".5" style="margin-left:12px;font-size:22px;background:#f59e0b1a;border:1px solid var(--orange);color:var(--orange)">G3 · model hiç görmedi</span></div>
<div class="abs card" data-s="1" data-a="p" style="left:110px;top:240px;width:600px;height:300px;text-align:center;border-color:var(--green);display:flex;flex-direction:column;justify-content:center"><div style="font-size:130px;font-weight:900;line-height:1" class="gr">%95,5</div><div style="font-size:30px;margin-top:10px">saldırı yakalandı</div></div>
<div class="abs" data-s="2" style="left:780px;top:240px;font-size:28px;font-weight:800">Saldırı türünü ayırma · Makro-F1</div>
${bars([['CNN–BiGRU (bizim)',0.761,'var(--green)','0,761',1],['Random Forest',0.667,'#5b7895','0,667'],['XGBoost',0.612,'#5b7895','0,612'],['Kural tabanı*',0.592,'#5b7895','0,592']],780,290,1080,2,0.85,280,60)}
<div class="abs" data-s="2" data-d="2" style="left:780px;top:540px;font-size:19px;color:var(--muted)">*kural tabanı yalnız var/yok kararı verir</div>
<div class="abs" style="left:110px;top:620px;display:flex;gap:20px;align-items:stretch">
 <div data-s="3" data-a="p" class="card" style="text-align:center;padding:16px 34px;border-color:var(--red)"><div class="mu" style="font-size:22px">yanlış alarm · ilk model</div><div style="font-size:64px;font-weight:900" class="rd">%36,5</div></div>
 <div data-s="3" data-d="1.5" style="font-size:60px;align-self:center" class="mu">→</div>
 <div data-s="3" data-a="p" data-d="2.5" class="card" style="text-align:center;padding:16px 34px;border-color:var(--green)"><div class="mu" style="font-size:22px">eşik test gecesine bakmadan seçildi</div><div style="font-size:64px;font-weight:900" class="gr">%15,6</div></div>
 <div data-s="4" data-a="p" class="card" style="padding:16px 30px;border-color:var(--orange);font-size:28px;font-weight:800;display:flex;align-items:center;width:560px">⚠️ en zayıf yanım:<br>yanlış alarm hâlâ iyileştirilecek</div>
</div>`},

/* 8 */{id:'canli',chap:'Canlı demo',
lines:[
"Alarm trafik ışığında ve web panelinde aynı anda görünüyor: yeşil normal, sarı şüpheli, kırmızı saldırı.",
"42 saldırının hepsinde alarm verdi; yüzde 95'inde bir saniyenin altında.||Kırk iki saldırının hepsinde alarm verdi. Yüzde doksan beşinde, bir saniyenin altında.",
"Model tesisin içinde, internete bağlanmadan çalışıyor; veri dışarı hiç çıkmıyor.",
"Düzenek masada çalışıyor; isterseniz canlı göstereyim. Dinlediğiniz için teşekkürler!"],
html:`
${photo('panel.png',110,150,1000,600,0,null,'')}
<div class="abs" data-s="0" data-d="1.5" style="left:110px;top:770px;display:flex;gap:20px;font-size:28px;font-weight:800"><span class="gr">● normal</span><span class="or">● şüpheli</span><span class="rd">● saldırı</span></div>
${photo('trafik.jpg',1180,150,300,200,0,.8,'')}
<div class="abs" style="left:1180px;top:380px;width:680px;display:flex;gap:16px">
 <div data-s="1" data-a="p" class="card" style="flex:1;text-align:center;border-color:var(--green)"><div style="font-size:60px;font-weight:900" class="gr">42/42</div><div class="mu" style="font-size:20px">saldırıda alarm</div></div>
 <div data-s="1" data-a="p" data-d=".6" class="card" style="flex:1;text-align:center;border-color:var(--cyan)"><div style="font-size:60px;font-weight:900" class="cy">%95</div><div class="mu" style="font-size:20px">1 saniyenin altında</div></div>
</div>
<div class="abs" data-s="1" data-d="1.4" style="left:1180px;top:560px;width:680px;font-size:17px;color:var(--muted)">Pi 4'te, kayıtlı G3 gecesi gerçek zaman damgalarıyla oynatılarak ölçüldü</div>
<div class="abs card" data-s="2" data-a="p" style="left:1180px;top:610px;width:680px;border-color:var(--cyan);font-size:28px;font-weight:800">🔒 İnternetsiz, yerinde · <span class="cy">veri tesisten çıkmaz</span></div>
<div class="abs" data-s="3" data-a="p" style="left:1180px;top:740px;width:680px;text-align:center"><div style="font-size:54px;font-weight:900">Teşekkürler 🙏</div><div class="mu" style="font-size:24px;margin-top:8px">Düzenek masada · canlı gösterebilirim</div></div>`}
];
if(typeof module!=='undefined')module.exports=SAHNELER;
