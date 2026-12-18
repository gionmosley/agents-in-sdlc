// node shootwh.js <page> <n> <w> <h> <out>
const { chromium } = require('playwright'); const path = require('path');
(async () => { const [page, n, w, h, out] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('pageerror', e => console.error('ERR', e.message));
  await p.goto('file://' + path.resolve(page) + `?n=${n}&w=${w}&h=${h}`); await p.waitForFunction(() => window.READY, null, { timeout: 30000 });
  await p.screenshot({ path: out, type: 'jpeg', quality: 95 }); await b.close(); })();
