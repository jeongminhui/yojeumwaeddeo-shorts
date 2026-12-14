from playwright.sync_api import sync_playwright
from pathlib import Path
import json,os
tl=json.loads(Path('timeline.json').read_text())
lines=[
(0,'도시락을 한 사람이'),
(1.12,'**90개**나 샀다고요?'),
(2.88,'CU에서 나온'),
(4.02,'**리센느 원이** 도시락인데요'),
(6.45,'예약 판매 기간'),
(7.35,'**22일** 동안'),
(8.42,'**한 명**이 산 수량이에요'),
(10.29,'정가로 계산하면'),
(11.56,'무려 **53만 1천 원**'),
(13.97,'그런데 이 도시락'),
(15.12,'메뉴는 **두 가지**만 있어도'),
(17.29,'포토카드는 **15종류**예요'),
(19.82,'한 개에 **한 장씩**'),
(20.96,'**랜덤**으로 들어 있거든요'),
(22.74,'CU가 꼽은'),(23.86,'인기 비결 중 하나도'),
(25.39,'바로 이 **모으는 재미**였어요')]
def fmt(t):
 v=round(t*1000)
 return f'00:00:{v//1000:02},{v%1000:03}'
tl['captions']=[]
srt=[]
for i,(t,line) in enumerate(lines):
 e=lines[i+1][0] if i<len(lines)-1 else 27.6
 tl['captions'].append(dict(start=t,end=e,text=line))
 srt.append(f"{i+1}\n{fmt(t)} --> {fmt(e)}\n{line.replace('**','')}\n")
Path('timeline.json').write_text(json.dumps(tl,ensure_ascii=False,indent=2))
Path('CU_Woni.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
events={0,80,192,308,417,526,594,681}
import math
for t,_ in lines:
 n=math.ceil((t-.022)*30)
 events.update(range(n,n+6))
for t in [.95,6.63,11.53,17.53,24.55]:
 n=math.ceil(t*30)
 events.update(range(n,n+8))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 pg=b.new_page(viewport={'width':1080,'height':1920})
 pg.goto(Path('overlay.html').resolve().as_uri())
 pg.evaluate('async tl=>{init(tl);await Promise.all([600,700,800,900].map(w=>document.fonts.load(w+" 74px P")));await document.fonts.ready;fitTitle()}',tl)
 for alt in (False,True):
  out=Path('build/altov' if alt else 'build/ov')
  out.mkdir(exist_ok=True)
  for n in range(828):
   f=out/f'{n:05}.png'
   f.unlink(missing_ok=True)
   if alt and not 80<=n<192:
    os.link(Path('build/ov')/f.name,f)
   elif n in events:
    pg.evaluate('([n,a])=>draw(n,a)',[n,alt])
    if pg.evaluate('document.querySelector(".capline")?.scrollWidth > 1000'): print('OVERFLOW',n,flush=True)
    pg.screenshot(omit_background=True,path=f)
   else: os.link(out/f'{n-1:05}.png',f)
 b.close()
