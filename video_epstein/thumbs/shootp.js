// node shootp.js <page> <outdir> <v:0|1> ids...
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [page, outdir, v, ...ids] = process.argv.slice(2); const W = v === '1' ? 1080 : 1280, H = v === '1' ? 1920 : 720;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: W, height: H } }); p.on('pageerror', e => console.error('ERR', e.message));
  for (const n of ids) { await p.goto('file://' + path.resolve(__dirname, page) + `?n=${n}&v=${v}`); await p.waitForFunction(() => window.READY, null, { timeout: 30000 });
    await p.screenshot({ path: `${__dirname}/${outdir}/${n}.jpg`, type: 'jpeg', quality: 94 }); }
  await b.close();
})();
