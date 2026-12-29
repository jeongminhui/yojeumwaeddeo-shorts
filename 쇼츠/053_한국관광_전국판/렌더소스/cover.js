// node cover.js <출력.png> — fetch_media.sh가 src/img/7005937.jpg(표지 배경)를 받은 뒤에 실행 · 052 v2 표지(2026-12-28)
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/cover.html'); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: process.argv[2] }); await b.close(); })();
