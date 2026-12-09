const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  for (const n of ['cover','s2','s3','s4','s5']) { const p = await b.newPage({ viewport: { width: 1080, height: n==='cover'?1920:1350 } });
    await p.goto('file://' + path.resolve(__dirname, 'slides.html') + '?n=' + n); await p.waitForFunction(() => window.READY);
    await p.screenshot({ path: `${__dirname}/${n==='cover'?'reel_cover_1080x1920':'carousel_'+n}.jpg`, type:'jpeg', quality:93 }); await p.close(); }
  await b.close(); })();
