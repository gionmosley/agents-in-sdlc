const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const n of ['a','b','c','d','end']) { await p.goto('file://' + path.resolve(__dirname, 'frames.html') + '?n=' + n);
    await p.waitForFunction(() => window.READY); await p.screenshot({ path: `${__dirname}/bg_${n}.png` }); }
  await b.close(); })();
