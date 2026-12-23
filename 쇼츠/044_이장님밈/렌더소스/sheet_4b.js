// node sheet_4b.js <최종.mp4> <출력.png> — 완성 MP4에서 직접 뽑은 13컷 × 3프레임(첫 프레임 / 4A 스틸 시점 / 마지막 프레임) 검수시트
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'), path = require('path');
(async () => {
  const [mp4, out] = process.argv.slice(2).map(p => path.resolve(p)), tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json')));
  const dir = path.join(__dirname, 'build', 'sheet'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const F = s => Math.round(s * tl.fps), pick = [];
  for (const m of tl.media) pick.push([m.cut, '첫 프레임', F(m.start)], [m.cut, '4A 스틸 시점', F(m.start + m.still)], [m.cut, '마지막 프레임', F(m.end) - 1]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', mp4, '-vf', `select=${pick.map(p => `eq(n\\,${p[2]})`).join('+')}`, '-fps_mode', 'passthrough', path.join(dir, '%02d.png')]);
  const cell = pick.map(([c, t, f], k) => `<div class=c><img src="file://${dir}/${String(k + 1).padStart(2, '0')}.png"><p><b>${c} · ${(f / tl.fps).toFixed(2)}초</b><br>${t} · ${f}프레임</p></div>`).join('');
  const h = `<meta charset=utf-8><style>@font-face{font-family:P;src:url(node_modules/pretendard/dist/public/static/Pretendard-Bold.otf)}*{box-sizing:border-box}body{margin:0;background:#20252B;color:#fff;font-family:P;padding:30px}h1{font-size:40px;margin:0 0 22px}.g{display:grid;grid-template-columns:repeat(9,340px);gap:14px}.c{background:#2B323A;border-radius:10px;overflow:hidden}.c img{width:340px;height:604px;display:block}p{margin:0;padding:10px 14px 14px;font-size:21px;line-height:1.4}b{color:#FFD400}</style><h1>044 이장님밈 · 4B 검수시트 — 최종 MP4에서 추출 (13컷 · ${tl.duration}초 · ${F(tl.duration)}프레임)</h1><div class=g>${cell}</div>`;
  const tmp = path.join(__dirname, '.sheet.html'); fs.writeFileSync(tmp, h); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 3232, height: 1000 } });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out, fullPage: true }); await b.close(); fs.unlinkSync(tmp);
})();
