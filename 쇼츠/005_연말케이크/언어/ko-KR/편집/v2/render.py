"""Render only this episode's local HTML animation with its bundled timeline."""
import os,sys,json,asyncio
from pathlib import Path
from playwright.async_api import async_playwright

root=Path(__file__).resolve().parent
timeline=json.loads((root/'timeline.json').read_text(encoding='utf-8'))
pre='--preview' in sys.argv
output=root/'build'/('preview' if pre else 'ov')
output.mkdir(parents=True,exist_ok=True)
fps=timeline['fps']
frames=[round(t*fps) for t in (0.7,2.4,4.75,5.85,7.9,9.8,11.9,12.95,14.5,16.8,18.4,19.5,20.75,21.98,23.8,25.5,26.4,28.95)] if pre else list(range(round(timeline['duration']*fps)))
workers=int(os.environ.get('CAKE_WORKERS','4'))
async def worker(browser,num):
    page=await browser.new_page(viewport={'width':1080,'height':1920}, device_scale_factor=1)
    await page.goto((root/'overlay.html').as_uri())
    await page.evaluate('t => init(t)',timeline)
    await page.evaluate('() => window.READY')
    await page.evaluate("Promise.all([500,600,700,800,900].map(w=>document.fonts.load(w+' 48px P','한글ABC123')))")
    for f in frames[num::workers]:
        save=output/f'{f:05d}.png'
        if not pre and save.exists(): continue
        await page.evaluate('t => render(t)',f/fps)
        await page.screenshot(path=str(save),omit_background=True)
    await page.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'))
        await asyncio.gather(*(worker(b,i) for i in range(workers)))
        await b.close()
if __name__=='__main__': asyncio.run(main())
