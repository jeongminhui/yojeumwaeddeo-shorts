// node cap_article.js — 세계일보(다음뉴스) 기사 첫 화면을 한 번 찍고(cap_segye_full.png) 제목 영역만 1080×960 판에 올린다(cap_article.png).
const { chromium } = require('playwright'); const { execFileSync } = require('child_process');
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 900, height: 1100 }, deviceScaleFactor: 2 });
  await p.goto('https://v.daum.net/v/20260124155952261', { waitUntil: 'domcontentloaded', timeout: 20000 }); await p.waitForTimeout(3000);
  await p.screenshot({ path: 'src/img/cap_segye_full.png' }); await b.close();
  execFileSync('convert', ['-size', '1080x960', 'xc:#10161C', '(', 'src/img/cap_segye_full.png', '-crop', '1552x500+0+0', '+repage', '-resize', '1000x', ')', '-geometry', '+40+100', '-composite', 'src/img/cap_article.png']); })();
