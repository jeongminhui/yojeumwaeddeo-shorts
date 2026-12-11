const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const jobs = [
  ['profileA', 800, 800, 'profile_A_노랑.png'],
  ['profileB', 800, 800, 'profile_B_검정.png'],
  ['banner', 2560, 1440, 'banner_v4_2560x1440.png']
];
async function main() {
  const onlyBanner = process.argv.includes('--banner');
  const output = name => path.join(__dirname, '..', name);
  if (onlyBanner && process.argv.includes('--svg')) {
    const sharp = require('sharp');
    const svg = fs.readFileSync(path.join(__dirname, 'banner_v4.svg'));
    const result = await sharp(svg).png().toFile(output(jobs[2][3]));
    if (result.width !== 2560 || result.height !== 1440 || result.size > 6000000) {
      throw Error('배너 크기를 확인해 주세요.');
    }
    return;
  }
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  try {
    for (const [file, width, height, name] of jobs) {
      if (onlyBanner && file !== 'banner') continue;
      const page = await browser.newPage({viewport:{width, height}, deviceScaleFactor:1});
      await page.goto(pathToFileURL(path.join(__dirname, file + '.html')).href);
      await page.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map(img => img.decode()));
      });
      await page.screenshot({path: output(name)});
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
