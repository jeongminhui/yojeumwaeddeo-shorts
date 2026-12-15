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
  if (mode === 'all') {
    jobs = Array.from({ length: total }, (_, f) => ({ t: f / tl.fps, name: String(f).padStart(5, '0') + '.png' }));
  } else {
    jobs = mode.split(',').map(s => ({ t: parseFloat(s), name: 't' + s + '.png' }));
  }

  // The underlying clips run in real time. Reuse only fully static overlay PNGs.
  const repeat = [];
  if(mode === 'all') {
    const frames = new Map();
    jobs = jobs.filter(j=>{
      const t=j.t+0.000001;
      const m=tl.media.find(x=>x.start<=t&&x.end>t);
      const c=tl.captions.find(x=>x.start<=t&&x.end>t);
      if(!c || !m || t-c.start<0.24) return true;
      const u=t-m.start;
      const busy=m.id==='g1'?[[0,0.76],[m.bAt-0.13,m.bAt+m.bDur+0.08],[m.xAt-.03,m.pAt+.26]]:
         m.id==='g2'?[[0,m.aAt+m.aDur+.25],[m.sAt-.05,m.xAt+.24]]:
         m.id==='g3'?[[0,m.r0+.3],[m.r1-.06,m.r2+.3]]:[];
      if(busy.some(([a,b])=>u>=a&&u<=b))return true;
      const key=[m.start,c.start,busy.filter(([a,b])=>u>b).length].join('/');
      if(!frames.has(key)){frames.set(key,j.name);return true;}
      repeat.push([frames.get(key),j.name]);
      return false;
    });
  }
  const browser = await chromium.launch(process.env.CHROMIUM_PATH ? {executablePath:process.env.CHROMIUM_PATH} : {});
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
      await page.evaluate(t => render(t), j.t+0.000001);
      await page.screenshot({ path: path.join(out, j.name), omitBackground: true });
    }
    await page.close();
  }));
  await browser.close();
  for(const [src,dst] of repeat){
    const dest=path.join(out,dst);
    if(fs.existsSync(dest))fs.unlinkSync(dest);
    fs.copyFileSync(path.join(out,src),dest);
  }
  console.log('rendered', jobs.length, 'frames in', ((Date.now() - t0) / 1000).toFixed(1) + 's');
})();
