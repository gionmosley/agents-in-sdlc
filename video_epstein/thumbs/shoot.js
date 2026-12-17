// node shoot.js <page.html> <outdir> <w> <h> ids...
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [page, outdir, w, h, ...ids] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('pageerror', e => console.error('ERR', e.message));
  for (const n of ids) {
    await p.goto('file://' + path.resolve(__dirname, page) + '?n=' + n);
    await p.waitForFunction(() => window.READY, null, { timeout: 30000 });
    await p.screenshot({ path: `${__dirname}/${outdir}/${n}.jpg`, type: 'jpeg', quality: 94 });
  }
  await b.close();
})();
