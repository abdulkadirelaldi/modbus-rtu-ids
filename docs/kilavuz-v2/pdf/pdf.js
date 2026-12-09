const puppeteer=require('puppeteer-core');const path=require('path');
(async()=>{const br=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--allow-file-access-from-files']});
const p=await br.newPage();await p.goto('file://'+path.resolve(process.argv[2]),{waitUntil:'networkidle0'});
await p.pdf({path:process.argv[3],format:'A4',printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<span></span>',
footerTemplate:'<div style="width:100%;font-size:7.5px;color:#7a8a9a;padding:0 15mm;display:flex;justify-content:space-between;font-family:Helvetica"><span>Hibrit SCADA/IIoT Saldırı Tespiti · Uygulama ve Öğrenme Kılavuzu · v4</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'});
await br.close();})();
