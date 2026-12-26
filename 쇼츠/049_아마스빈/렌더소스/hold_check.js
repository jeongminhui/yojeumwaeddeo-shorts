// node hold_check.js — 그래픽·엔딩·목록 컷이 timeline의 done 이후 컷 끝까지 정말 멈춰 있는지 프레임마다 그래픽 레이어 픽셀로 확인한다. MP4는 만들지 않는다.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json'), 'utf8')), b = await chromium.launch(); let bad = 0;
  const run = async m => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto('file://' + path.join(__dirname, 'overlay.html')); await p.evaluate(tl => init(tl), tl); await p.evaluate(() => window.READY);
    const a = Math.round(m.start * 30), z = Math.round(m.end * 30) - 1;
    const shot = async f => { await p.evaluate(t => render(t, 'graphic'), f / 30 + 1e-5); return p.screenshot({ clip: { x: 0, y: 560, width: 1080, height: 960 }, omitBackground: true }); };
    const last = await shot(z); let f = z; while (f > a && (await shot(f - 1)).equals(last)) f--;
    const hold = (z + 1 - f) / 30, [lo, hi] = m.id === 'g7' ? [1, 1.5] : [2.2, 2.8], ok = hold >= lo - 1e-6 && hold <= hi + 1e-6; if (!ok) bad++;
    console.log(`${ok ? 'OK ' : 'BAD'} ${m.cut} 컷 ${(m.end - m.start).toFixed(2)}초 · 실제 완성 ${((f - a) / 30).toFixed(2)}초(계획 ${m.done}) · 정지 홀드 ${hold.toFixed(2)}초`); await p.close();
  };
  const q = tl.media.filter(m => 'done' in m); await Promise.all([0, 1, 2].map(async () => { while (q.length) await run(q.shift()); }));
  await b.close(); process.exit(bad ? 1 : 0);
})();
