// kullanım: node render.js stills [idx...] | node render.js video [baş son]
// puppeteer-core: PUPPETEER_YOLU ortam değişkeni (node_modules içindeki paket klasörü) ya da yerel kurulum.
const puppeteer = require(process.env.PUPPETEER_YOLU || 'puppeteer-core');
const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const FPS = 25;
const [mode, ...rest] = process.argv.slice(2);
const S = require('./sahneler.js');
global.window = {}; eval(fs.readFileSync(__dirname + '/zaman.js', 'utf8')); const Z = window.ZAMAN;
(async () => {
  const br = await puppeteer.launch({executablePath: CHROME, headless: 'new',
    args: ['--allow-file-access-from-files', '--disable-web-security', '--force-color-profile=srgb', '--hide-scrollbars']});
  const page = await br.newPage(); await page.setViewport({width: 1920, height: 1080, deviceScaleFactor: 1});
  const url = i => 'file://' + path.join(__dirname, 'sahne.html') + '?s=' + i;
  if (mode === 'stills') {
    fs.mkdirSync(__dirname + '/kare', {recursive: true});
    const idxs = rest.length ? rest.map(Number) : S.map((_, i) => i);
    for (const i of idxs) {
      await page.goto(url(i)); await page.evaluate(() => window.HAZIR);
      const z = Z[S[i].id]; const t = z.dur - 0.1;
      await page.evaluate(t => seek(t), t);
      await page.screenshot({path: `${__dirname}/kare/s${String(i).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 70});
    }
  } else {
    const a = rest.length ? +rest[0] : 0, b = rest.length > 1 ? +rest[1] : S.length - 1;
    fs.mkdirSync(__dirname + '/parca', {recursive: true});
    for (let i = a; i <= b; i++) {
      const z = Z[S[i].id]; const n = Math.round(z.dur * FPS);
      await page.goto(url(i)); await page.evaluate(() => window.HAZIR);
      const out = `${__dirname}/parca/v${String(i).padStart(2, '0')}.mp4`;
      const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
        '-i', path.join(__dirname, z.ses), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
        '-r', String(FPS), '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest', out]);
      const t0 = Date.now();
      for (let f = 0; f < n; f++) {
        await page.evaluate(t => seek(t), f / FPS);
        const buf = await page.screenshot({type: 'jpeg', quality: 90});
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      }
      ff.stdin.end(); await new Promise(r => ff.on('close', r));
      console.log('sahne', i, S[i].id, n, 'kare', ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
  }
  await Promise.race([br.close(), new Promise(r => setTimeout(r, 3000))]); process.exit(0);
})();
