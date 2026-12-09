const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  for (const n of process.argv.slice(2)) {
    await p.goto('file://' + path.resolve(__dirname, 'styles3sq.html') + '?n=' + n);
    await p.waitForFunction(() => window.READY);
    await p.screenshot({ path: `${__dirname}/v3/focus_sq_${n}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close();
})();
