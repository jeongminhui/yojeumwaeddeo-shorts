// 050~052와 같은 스크립트에서 편 이름·엔딩 문장만 054에 맞췄다(엔딩 카드 g7 처리 동일, 컷이 10개라 한 줄에 8장 · 30프레임 = 4줄).
// node sheet_4b.js <최종.mp4> <출력.png> [--samples] — 완성 MP4에서 직접 뽑은 컷마다 3프레임(첫 프레임 / 4A 스틸 시점 / 마지막 프레임) 검수시트. --samples는 컷마다 첫 프레임 / 4A 스틸 시점(엔딩 05a는 카드가 완성된 시점 = 컷 시작 + done) 2프레임만 담는다
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'), path = require('path');
(async () => {
  const [mp4, out] = process.argv.slice(2).map(p => path.resolve(p)), tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json')));
  const dir = path.join(__dirname, 'build', 'sheet'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const samples = process.argv.includes('--samples');
  const F = s => Math.round(s * tl.fps), pick = [];
  for (const m of tl.media) {
    pick.push([m.cut, '첫 프레임', F(m.start)]);
    if (samples && m.id === 'g7') pick.push([m.cut, '엔딩 카드', F(m.start + m.done)]); else pick.push([m.cut, '4A 스틸 시점', F(m.start + m.still)]);
    if (!samples) pick.push([m.cut, '마지막 프레임', F(m.end) - 1]);
  }
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', mp4, '-vf', `select=${pick.map(p => `eq(n\\,${p[2]})`).join('+')}`, '-fps_mode', 'passthrough', path.join(dir, '%02d.png')]);
  const cap = f => { const t = f / tl.fps + 1e-5, c = tl.captions.find(c => c.start <= t && t < c.end); return c ? c.text.replace(/\*\*/g, '').replace(/\n/g, ' ') : '이제 라면 전쟁은 누가 많이 파느냐가 아니라, 공장을 어디에 먼저 세우느냐 싸움입니다. (엔딩 카드)'; };
  const cell = pick.map(([c, t, f], k) => `<div class=c><img src="file://${dir}/${String(k + 1).padStart(2, '0')}.png"><p><b>${c} · ${(f / tl.fps).toFixed(2)}초</b><br>${t} · ${f}프레임<br><i>${cap(f)}</i></p></div>`).join('');
  const h = `<meta charset=utf-8><style>@font-face{font-family:P;src:url(node_modules/pretendard/dist/public/static/Pretendard-Bold.otf)}*{box-sizing:border-box}body{margin:0;background:#20252B;color:#fff;font-family:P;padding:30px}h1{font-size:40px;margin:0 0 22px}.g{display:grid;grid-template-columns:repeat(8,340px);gap:14px}.c{background:#2B323A;border-radius:10px;overflow:hidden}.c img{width:340px;height:604px;display:block}p{margin:0;padding:10px 14px 14px;font-size:21px;line-height:1.4}b{color:#FFD400}i{font-style:normal;color:#9FB0BF;font-size:19px}</style><h1>054 K-라면_수출신기록 · 4B v1 ${samples ? '프레임 샘플 시트' : '검수시트'} — 최종 MP4에서 추출 (${tl.media.length}컷 · ${tl.duration}초 · ${F(tl.duration)}프레임)</h1><div class=g>${cell}</div>`;
  const tmp = path.join(__dirname, '.sheet.html'); fs.writeFileSync(tmp, h); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 2902, height: 1000 } });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out, fullPage: true }); await b.close(); fs.unlinkSync(tmp);
})();
