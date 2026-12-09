// usage: node render.js video <start> <end> <out.mp4>
//        node render.js stills <outdir> t1 t2 ...
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const FPS = 30;

(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch({ args: ['--disable-web-security', '--allow-file-access-from-files', '--disable-gpu-vsync'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +(process.env.SCALE || 1) });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE:', m.text()); });
  page.on('pageerror', e => console.error('PAGEERR:', e.message));
  await page.goto('file://' + path.resolve(__dirname, 'stage/index.html'));
  await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 });

  if (mode === 'stills') {
    const out = process.argv[3];
    for (const t of process.argv.slice(4).map(Number)) {
      await page.evaluate(async t => { await setFoot(t); render(t); }, t);
      await page.screenshot({ path: `${out}/f_${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 80 });
    }
  } else {
    const start = +process.argv[3], end = +process.argv[4], out = process.argv[5];
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', process.env.SCALE > 1 ? 'fast' : 'medium', '-crf', process.env.SCALE > 1 ? '16' : '17', '-threads', '2', '-pix_fmt', 'yuv420p', '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const f0 = Math.round(start * FPS), f1 = Math.round(end * FPS);
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      await page.evaluate(async t => { await setFoot(t); render(t); }, f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 300 === 0) console.log(`${out}: frame ${f - f0}/${f1 - f0} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
