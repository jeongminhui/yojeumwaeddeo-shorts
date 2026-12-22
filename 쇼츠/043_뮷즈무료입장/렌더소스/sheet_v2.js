// node sheet_v2.js <v2.mp4> <출력.png> — 완성 MP4에서 직접 뽑은 프레임으로 v2 검수시트(03b·05b·06·07)를 만든다
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'), path = require('path');
(async () => {
  const [mp4, out] = process.argv.slice(2).map(p => path.resolve(p)), tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json')));
  const m = Object.fromEntries(tl.media.map(x => [x.cut, x])), dir = path.join(__dirname, 'build', 'sheet'); fs.mkdirSync(dir, { recursive: true });
  const rows = { '03b': [[0, '첫 프레임'], [.3, "'0원' 줄 등장"], [.5, '완성'], [-1, '홀드 끝']], '05b': [[0, '첫 프레임'], [.3, '관람객 칸'], [.8, '완성'], [-1, '홀드 끝']], '06': [[0, '첫 프레임'], [.6, '굿즈 막대 성장'], [1.0, '완성'], [-1, '홀드 끝']], '07': [[0, '첫 프레임'], [.4, '질문 등장'], [1.0, '댓글·구독 바'], [-1, '마지막 프레임']] };
  let html = '';
  for (const [c, l] of Object.entries(rows)) { const a = Math.round(m[c].start * 30), b = Math.round(m[c].end * 30);
    for (const [u, t] of l) { const f = u < 0 ? b - 1 : a + Math.round(u * 30), png = path.join(dir, `${c}_${f}.png`);
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String((f - .5 > 0 ? f - .5 : 0) / 30), '-i', mp4, '-frames:v', '1', png]);
      html += `<div class=c><img src="file://${png}"><p><b>${c} · ${(f / 30).toFixed(2)}초</b><br>${t}</p></div>`; } }
  const h = `<meta charset=utf-8><style>@font-face{font-family:P;src:url(node_modules/pretendard/dist/public/static/Pretendard-Bold.otf)}*{box-sizing:border-box}body{margin:0;background:#20252B;color:#fff;font-family:P;padding:30px}h1{font-size:40px;margin:0 0 22px}.g{display:grid;grid-template-columns:repeat(8,400px);gap:16px}.c{background:#2B323A;border-radius:10px;overflow:hidden}.c img{width:400px;height:711px;display:block}p{margin:0;padding:10px 14px 14px;font-size:22px;line-height:1.4}b{color:#FFD400}</style><h1>043 뮷즈무료입장 · 4B v2 검수시트 — 최종 MP4에서 추출 (${tl.duration}초)</h1><div class=g>${html}</div>`;
  const tmp = path.join(__dirname, '.sheet.html'); fs.writeFileSync(tmp, h); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 3372, height: 1000 } });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out, fullPage: true }); await b.close(); fs.unlinkSync(tmp);
})();
