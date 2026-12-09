const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +(process.env.SCALE || 1) });
  for (const [m, n] of [['bg','x'],['t','a'],['t','b'],['t','c'],['t','d'],['t','d2']]) {
    await p.goto('file://' + path.resolve(__dirname, 'panel.html') + `?m=${m}&n=${n}`);
    await p.waitForFunction(() => window.READY);
    await p.screenshot({ path: `${__dirname}/${process.env.SCALE>1?'4k_':''}${m==='bg'?'bg':'txt_'+n}.png`, omitBackground: true });
  }
  await b.close();
})();
