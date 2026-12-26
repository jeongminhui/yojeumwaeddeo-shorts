// Render transparent overlay frames: node render.js <workdir> <outdir> [all | t1,t2,...] [workers]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const work = path.resolve(process.argv[2]);
  const out = path.resolve(process.argv[3]);
  const mode = process.argv[4] || 'all';
  const workers = parseInt(process.argv[5] || '3', 10);
  fs.mkdirSync(out, { recursive: true });
  const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json'), 'utf8'));
  const total = Math.round(tl.duration * tl.fps);

  let jobs; // [{t, name}]
  // 043 4B: 시작값이 6자리로 올림된 컷(1.866667 등)에서 오버레이가 한 프레임 늦게 바뀌지 않게 1e-5초를 더한다
  if (mode === 'all') {
    jobs = Array.from({ length: total }, (_, f) => ({ t: f / tl.fps + 1e-5, name: String(f).padStart(5, '0') + '.png' }));
  } else {
    jobs = mode.split(',').map(s => ({ t: parseFloat(s), name: 't' + s + '.png' }));
  }

  const browser = await chromium.launch();
  const chunk = Math.ceil(jobs.length / workers);
  const t0 = Date.now();
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const mine = jobs.slice(w * chunk, (w + 1) * chunk);
    if (!mine.length) return;
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    await page.goto('file://' + path.join(work, 'overlay.html'));
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(tl => init(tl), tl);
    await page.evaluate(() => window.READY);
    // warm up fonts for every weight
    await page.evaluate(() => Promise.all([500,600,700,800,900].map(wt => document.fonts.load(wt + ' 40px P', '가나다ABC123'))));
    for (const j of mine) {
      await page.evaluate(t => render(t), j.t);
      await page.screenshot({ path: path.join(out, j.name), omitBackground: true });
    }
    await page.close();
  }));
  await browser.close();
  console.log('rendered', jobs.length, 'frames in', ((Date.now() - t0) / 1000).toFixed(1) + 's');
})();
