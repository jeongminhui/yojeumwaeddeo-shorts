const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const dir = process.argv[2]; const b = await chromium.launch();
  for (const [f, w, h] of [['profile_a', 800, 800], ['profile_b', 800, 800], ['banner', 2560, 1440]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await p.goto('file://' + path.join(dir, f + '.html')); await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300); await p.screenshot({ path: path.join(dir, f + '.png') }); await p.close();
  }
  await b.close();
})();
