const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  for (const n of process.argv.slice(2)) {
    await p.goto('file://' + path.resolve(__dirname, 'thumbs.html') + '?n=' + n);
    await p.waitForFunction(() => window.READY); await p.waitForTimeout(400);
    await p.screenshot({ path: `${__dirname}/thumb_${String(n).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close();
})();
