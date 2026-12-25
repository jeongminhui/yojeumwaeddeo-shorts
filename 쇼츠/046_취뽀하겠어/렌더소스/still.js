// 046(041·043·044와 같은 스크립트) 게이트 4A: node still.js <plates폴더> <스틸폴더> <레이어폴더>
// 040 render.js와 같은 Playwright·overlay.html로 컷별 완성 스틸(실사 창 + 오버레이)과 분리 레이어 PNG를 뽑는다. MP4는 만들지 않는다.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [plates, out, lay] = process.argv.slice(2).map(p => path.resolve(p)); [out, lay].forEach(d => fs.mkdirSync(d, { recursive: true }));
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json'), 'utf8'));
  const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'overlay.html')); await page.evaluate(tl => init(tl), tl); await page.evaluate(() => window.READY);
  await page.evaluate(() => Promise.all([600, 700, 800, 900].map(w => document.fonts.load(w + ' 40px P', '가나다ABC123'))));
  await page.evaluate(() => { const i = document.createElement('img'); i.id = 'plate'; i.style.cssText = 'position:absolute;left:0;top:560px;width:1080px;height:960px;z-index:-1'; document.body.prepend(i); });
  for (const [k, m] of tl.media.entries()) {
    const t = m.start + m.still;
    const plate = 'data:image/png;base64,' + fs.readFileSync(path.join(plates, String(k + 1).padStart(2, '0') + '.png')).toString('base64');
    await page.evaluate(async s => { const i = document.getElementById('plate'); i.src = s; await i.decode(); }, plate);
    for (const [name, layer, showPlate, dir] of [['', 'all', true, out], ['_graphic', 'graphic', false, lay], ['_text', 'text', false, lay]]) {
      await page.evaluate(([t, layer, sp]) => { render(t, layer); document.getElementById('plate').style.display = sp ? 'block' : 'none'; document.documentElement.style.background = sp ? '#000' : 'transparent'; }, [t, layer, showPlate]);
      await page.screenshot({ path: path.join(dir, m.cut + name + '.png'), omitBackground: !showPlate });
    }
    console.log(m.cut, t.toFixed(2));
  }
  await browser.close();
})();
