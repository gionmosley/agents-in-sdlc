const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', e => console.error('ERR', e.message));
  for (const n of process.argv.slice(2)) {
    await p.goto('file://' + path.resolve(__dirname, 'styles.html') + '?n=' + n);
    await p.waitForFunction(() => window.READY);
    await p.screenshot({ path: `${__dirname}/styles/style${n}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close();
})();
