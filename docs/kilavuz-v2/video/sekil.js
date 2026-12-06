// PDF için yüksek kaliteli sahne kareleri (altyazısız)
const puppeteer=require('../render/node_modules/puppeteer-core');const fs=require('fs');const path=require('path');
global.window={};eval(fs.readFileSync(__dirname+'/zaman.js','utf8'));const Z=window.ZAMAN;const S=require('./sahneler.js');
// [ad, sahne idx, satır idx (son için -1), ek saniye]
const L=[['mimari',6,-1,0],['purdue',2,-1,0],['mqtt',5,6,2.5],['fikir',9,-1,0],['elektrik',10,4,3],['fizik',12,-1,0],['merdiven',15,-1,0],['veri',16,-1,0],['model',17,-1,0],['6g',18,5,2],['rs485',4,2,2.5],['problem',1,3,3],['saldiri',13,5,1],['pi',14,-1,0],['adim',19,-1,0],['takvim',20,-1,0],['mini',3,-1,0],['donanim',7,6,2.5]];
(async()=>{
 const br=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--allow-file-access-from-files']});
 const page=await br.newPage();await page.setViewport({width:1920,height:1080});
 fs.mkdirSync(__dirname+'/../pdf/sekil',{recursive:true});
 for(const [ad,i,k,ek] of L){
  await page.goto('file://'+path.join(__dirname,'sahne.html')+'?nosub=1&s='+i);await page.evaluate(()=>window.HAZIR);
  const z=Z[S[i].id];const t=k<0?z.dur-0.05:z.cues[k]+ek;
  await page.evaluate(t=>seek(t),t);
  await page.screenshot({path:`${__dirname}/../pdf/sekil/${ad}.jpg`,type:'jpeg',quality:90});
 }
 await br.close();console.log('ok');
})();
