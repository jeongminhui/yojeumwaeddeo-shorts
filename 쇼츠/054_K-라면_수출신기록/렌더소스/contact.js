// node contact.js <이미지폴더> — 4A 콘택트 시트 2장(완성 스틸+표지 / 레이어 분리). build.py plates → still.js → cover.js 뒤에 실행
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const out = path.resolve(process.argv[2]), tl = JSON.parse(fs.readFileSync(__dirname + '/timeline.json')), f = s => s.toFixed(2);
  const say = {}; tl.media.forEach(m => say[m.cut] = tl.captions.filter(c => c.start < m.end - .01 && c.end > m.start + .01).map(c => c.text.replace(/\*\*/g, '').replace(/\n/g, ' ')).join(' / ') || '이제 라면 전쟁은 누가 많이 파느냐가 아니라, 공장을 어디에 먼저 세우느냐 싸움입니다. (엔딩 카드가 대신)');
  const src = m => m.type === 'graphic' ? `전용 그래픽 화면 · 완성 후 홀드 ${m.hold}초` : `실사 영상 · Pexels ${m.src}` + (m.hold ? ` · 얹은 그래픽 완성 후 홀드 ${m.hold}초` : '') + (m.deco ? ' · 글자·숫자 직접 제작' : '');
  const font = `@font-face{font-family:P;src:url(node_modules/pretendard/dist/public/static/Pretendard-Bold.otf)}*{box-sizing:border-box}body{margin:0;background:#20252B;color:#fff;font-family:P;padding:30px}h1{font-size:40px;margin:0 0 22px}h1 small{font-size:24px;color:#AEB8C2;margin-left:14px}`;
  const cell = (img, a, b, c) => `<div class="c"><img src="${img}"><p><b>${a}</b><br>${b}<br><i>${c}</i></p></div>`;
  const s1 = `<meta charset=utf-8><style>${font}.g{display:grid;grid-template-columns:repeat(5,380px);gap:18px}.c{background:#2B323A;border-radius:10px;overflow:hidden}.c img{width:380px;display:block}p{margin:0;padding:12px 14px 16px;font-size:20px;line-height:1.4;word-break:keep-all}b{color:#FFD400;font-size:24px}i{color:#9FB0BF;font-style:normal;font-size:18px}</style><h1>054 K-라면_수출신기록 · 4A 스틸<small>live-action@2 · ${tl.media.length}컷 + 표지 · ${tl.duration.toFixed(3)}초(${Math.round(tl.duration * 30)}프레임)</small></h1><div class=g>${tl.media.map(m => cell('../이미지/4A_스틸/' + m.cut + '.png', `${m.cut} · ${f(m.start)}–${f(m.end)}`, say[m.cut], src(m))).join('')}${cell('../이미지/054_live-action_cover_v1.png', '표지', '9:16 전용 표지 후보 v1', 'cover.html')}</div>`;
  const chk = 'background:repeating-conic-gradient(#59626C 0 25%,#454D56 0 50%) 0 0/24px 24px';
  const s2 = `<meta charset=utf-8><style>${font}.g{display:grid;grid-template-columns:repeat(2,1fr);gap:24px}.r{display:grid;grid-template-columns:90px repeat(4,300px);gap:10px;align-items:center;font-size:20px}.r b{color:#FFD400;font-size:30px}.w{height:290px;width:300px;overflow:hidden;position:relative;border-radius:6px}.w img{position:absolute;left:0;width:300px}.h{color:#AEB8C2}</style><h1>054 K-라면_수출신기록 · 4A 레이어 분리<small>실사 판 / 그래픽·강조(투명) / 라벨·자막(투명) / 합성 — 1080×960 창 기준 표시, 헤더는 완성 스틸에서 확인</small></h1><div class=g>${[0, 1].map(() => `<div class="r h"><span></span><span>① 실사 판</span><span>② 그래픽·강조</span><span>③ 라벨·자막</span><span>④ 합성</span></div>`).join('')}${tl.media.map((m, k) => { const o = 'top:-155.5px', L = n => `<div class=w style="${chk}"><img style="${o}" src="build/layers/${m.cut}_${n}.png"></div>`;
    return `<div class=r><b>${m.cut}</b>${m.type === 'graphic' ? `<div class=w style="background:#151515;padding:20px;color:#7A8591">실사 판 없음<br>(그래픽 화면)</div>` : `<div class=w><img style="top:0" src="build/plates/${String(k + 1).padStart(2, '0')}.png"></div>`}${L('graphic')}${L('text')}<div class=w><img style="${o}" src="../이미지/4A_스틸/${m.cut}.png"></div></div>`; }).join('')}</div>`;
  const b = await chromium.launch();
  for (const [h, w, name] of [[s1, 2032, '4A_콘택트시트.png'], [s2, 2790, '4A_레이어시트.png']]) {
    const tmp = path.join(__dirname, '.contact.html'); fs.writeFileSync(tmp, h); const p = await b.newPage({ viewport: { width: w, height: 1000 } });
    await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(out, name), fullPage: true }); await p.close(); fs.unlinkSync(tmp);
  }
  await b.close();
})();
