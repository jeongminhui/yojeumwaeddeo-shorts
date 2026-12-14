"""Render one Korean cut. Python 3.12, Pillow 13, numpy, scipy, ffmpeg, Noto Sans CJK KR."""
import os,sys,math,json,subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
from scipy.io import wavfile
d=Path(sys.argv[1])
if (d/'편집').exists():d=d/'편집'
e=json.loads((d/'plan.json').read_text())
name=e[1];frames=json.loads((d/'frames.json').read_text())
assets=Path(os.environ.get('MEDIA',str(d/'assets')))
if not assets.exists():assets=Path('.')
W,H=1080,1920
ink='#111216';paper='#fffaf0';cream='#f6efe3';y='#FFD400';blue='#38BDF8';red='#ee4826';green='#006047'
ac=y if e[2]=='국내' else blue
@lru_cache(None)
def font(size):
 return ImageFont.truetype(os.getenv('KR_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),int(size),index=int(os.getenv('KR_INDEX','1')))
def tx(x,y,s,z,c=ink,maxw=896,anchor='mm',sw=0):
 f=font(z)
 if f.getlength(s)>maxw:f=font(max(16,int(z*maxw/f.getlength(s))))
 dr.text((int(x),int(y)-z*.055),s,font=f,fill=c,anchor=anchor,stroke_width=sw,stroke_fill=c)
def box(x,y,w,h,c,r=0):dr.rounded_rectangle((x,y,x+w,y+h),r,c)
def cir(x,y,r,c):dr.ellipse((x-r,y-r,x+r,y+r),fill=c)
def ln(x,y,u,v,c,w=4):dr.line((x,y,u,v),fill=c,width=w)
def ease(t):return 1-(1-max(0,min(1,t)))**3
@lru_cache(40)
def fit(f,w,h):
 return ImageOps.contain(Image.open(assets/f).convert('RGB'),(w,h),Image.Resampling.LANCZOS)
def im(f,x,y,w,h):
 m=fit(f,w,h);img.paste(m,(int(x-m.width/2),int(y-m.height/2)))
def pill(x,y,s,bg=ink,fg='white',size=39,pad=25):
 w=font(size).getlength(s)+2*pad;box(x-w/2,y-size*.89,w,size*1.78,bg,int(size*.89));tx(x,y-1,s,size,fg)
def tag(s):tx(540,1233,s,29,'#5d5f64')
def dotline(x,y,n):
 for a in range(x,x+n,30):ln(a,y,a+15,y,'#a6a49b',3)
def receipt(y0,level):
 box(153,y0+12,770,682,'#dcad00');box(145,y0,770,676,'white')
 for x in range(145,915,22):dr.polygon([(x,y0+676),(x+11,y0+686),(x+22,y0+676)],'white')
 tx(530,y0+69,'주문 내역',52);tx(530,y0+138,'메가커피    /    결제 예시',32,'#65615b');dotline(194,y0+187,670)
 for k,(l,r) in enumerate([('아메리카노','1,500'),('컵어묵탕','3,300')][:level]):
  h=y0+248+88*k
  if k==1:box(183,h-35,682,76,'#fff1af')
  tx(206,h,l,49,anchor='lm');tx(844,h,r,55,anchor='rm')
 dotline(194,y0+402,670);tx(201,y0+491,'합계',47,anchor='lm');tx(846,y0+485,'4,800원' if level==2 else '1,500원',86,red if level==2 else ink,anchor='rm',sw=2)
 for j in range(111):
  if (j*j+11*j+3)%19<10:box(238+j*5,y0+586,(j%4)+1,47,ink)
def ticket(x,yy,w,h,color,a,b,sub,fg=ink):
 box(x,yy,w,h,color,24)
 for side in [x,x+w]:cir(side,yy+h*.70,18,back)
 tx(x+w/2,yy+h*.18,a,37,fg,w-40)
 tx(x+w/2,yy+h*.46,b,105,fg,w-35,sw=2)
 for r in range(int(x+27),int(x+w-27),23):ln(r,yy+h*.70,r+10,yy+h*.70,fg,2)
 tx(x+w/2,yy+h*.84,sub,39,fg,w-44)
def disc(x,yy,r):
 cir(x,yy,r,'#091a23')
 for j in range(14,r,15):dr.ellipse((x-j,yy-j,x+j,yy+j),outline='#294452',width=2)
 for angle in [10,190]:
  dr.pieslice((x-r+6,yy-r+6,x+r-6,yy+r-6),angle,angle+14,fill='#264050')
 cir(x,yy,r*.32,blue);cir(x,yy,r*.065,ink)
def cafe(i,t,p):
 if i<2:
  im('cup.jpg',540 if not i else 420,821,788 if not i else 635,788)
  if i==1:
   for k,txt in enumerate(['삼진어묵','물떡']):
    if t>.15+k*.68:
     yy=[650,1030][k];ln(661,yy+50,744,yy,ink,4);cir(661,yy+50,8,ink);pill(841,yy,txt,y,ink,40)
  tag('제품 사진  ·  메가MGC커피 공식 메뉴')
 elif i==2:
  tx(540,536,'컵 안에 뭐가 들었을까?',60)
  labels=['치즈','매콤','야채','잡채','납작','물떡']
  for j,l in enumerate(labels):
   x=106+j%3*294;yy=655+j//3*154+int(80*(1-ease((t-.11*j)/.26)))
   if t>=.11*j:box(x,yy,270,132,y if j<5 else ink,66);tx(x+135,yy+63,l,55,ink if j<5 else 'white')
  if t>1.75:tx(540,1090,'3,300원',144,red,sw=3)
  tag('메가MGC커피  ·  2026. 12. 03 전국 출시')
 elif i==3:
  tx(540,515,'12월 3일 전국 출시',52)
  for j in range(7):
   x=109+124*j;box(x,633,112,146,ink if t>(j*.112) else '#fbe897',15)
   tx(x+56,703,str(j+3),54,'white')
  tx(540,850,'출시 첫 일주일 누적 판매',47)
  if t>1.0:
   tx(530,1020,f'{int(18*ease((t-1)/.70))}만 개',173,ink,sw=4)
   if t>1.7:pill(540,1151,'돌파',red,'white',50)
  tag('자료  ·  메가MGC커피 발표  2026. 12. 10')
 elif i==4:
  im('coffee.jpg',440,830,708,708)
  tx(745,786,'?',238,red,sw=5);tag('제품 사진  ·  메가MGC커피 공식 메뉴')
 elif i==5:
  im('coffee.jpg',270,827,470,470);im('cup.jpg',779,827,453,453)
  tx(540,827,'+',int(55+21*ease(t/.3)));pill(539,524,'출근길 주문 예시',ink,y)
  tx(268,1122,'커피',46);tx(778,1122,'간식',46);tag('제품 사진  ·  메가MGC커피 공식 메뉴')
 elif i==6:
  tx(540,540,'같은 손님 한 명',55)
  for k,(s,n) in enumerate([('커피 한 잔',1500),('커피 + 컵어묵탕',4800)]):
   h=705+246*k;tx(129,h,s,44,anchor='lm');tx(910,h,f'{n:,}원',53,anchor='rm')
   box(127,h+63,786,66,'#e6decc',15);box(127,h+63,int(786*n/4800*ease((t-.54*k)/.50)),66,[ink,red][k],12)
  tag('함께 구매할 경우  ·  결제 예시')
 elif i==7:receipt(491+int(150*(1-ease(t/.33))),1 if t<1.84 else 2)
 else:
  tx(534,548,'한 번에 결제한 금액',56);tx(540,702,'1,500원   →   4,800원',72)
  box(118,836,844,301,ink,25);tx(540,975,'3.2배',int(146+40*ease(t/.24)),y,sw=4)
  tag('커피와 어묵탕을 한 번에 주문한 경우')
def store(x,yy,s,n):
 box(x,yy,260,306,paper,8);box(x+19,yy+99,222,185,'#c2e6d4')
 for j in range(6):
  xx=x-14+j*48;c=[red,green,'#2670ac'][n] if j%2==0 else '#fff0c3'
  box(xx,yy+54,48,58,c);cir(xx+24,yy+110,24,c)
 box(x+38,yy+178,184,84,ink,3);tx(x+130,yy+220,s,39,'white')
def on(i,t,p):
 if i==0:
  tx(540,533,'디지털 온누리상품권',56)
  ticket(130,645,820,486,green,'12월 최대 할인','170,000원','얼마를 충전해야 할까?','white')
 elif i==1:
  tx(540,536,'연말 골목상권',79,green,sw=1)
  for j,s in enumerate(['반찬','과일','정육']):store(95+j*315,740+int(96*(1-ease((t-.13*j)/.43))),s,j)
  tag('전통시장 · 골목상권 소비 활성화  /  중소벤처기업부')
 elif i in [2,3]:
  tx(540,540,'12월 구매 한도',64)
  ticket(91,665,420,466,'white','일반 할인','7%','최대 100만 원')
  if i==3 or t>.93:ticket(551,665+int(82*(1-ease((t-.93)/.45))) if i==2 else 665,420,466,green,'특별 할인','10%','별도 100만 원','white')
  if i==3:pill([301,761][int(p>.47)],1196,['7만 원 할인','10만 원 할인'][int(p>.47)],ink,y)
  else:tag('중소벤처기업부  ·  2026. 12. 09 발표')
 elif i==4:
  tx(540,533,'두 한도를 다 쓰면',60)
  for j,s in enumerate(['일반   7만 원','특별   10만 원']):tx(540,683+j*97,s,62)
  ln(173,865,905,865,ink);tx(540,1011,'총 17만 원',int(85+39*ease(t/.4)),green,sw=3);tx(540,1160,'200만 원 충전 시 183만 원 결제',43)
 elif i==7:
  tx(540,565,'장보기 전에 확인',66);store(410,692,'마트',1)
  pill(540,1125,'디지털온누리 앱  →  가맹점 찾기',green,'white',43)
 else:
  box(176,490,728,666,'white',58);box(465,517,150,14,ink,7)
  tx(540,625,'충전 예시',41);tx(540,739,'100,000원',86,sw=2)
  if i==5:tx(540,947,'얼마가 빠질까?',54,green)
  else:
   box(229,846,622,78,'#e0f4e6',8);tx(540,882,'특별 10% 먼저    −10,000원',40,green)
   tx(540,1033,'결제   90,000원',int(45+25*ease(t/.28)),green,sw=1)
  tx(540,1222,'특별 한도 내  ·  12/31 23:30까지  ·  예산 소진 시 종료',34,ink,933)
def album(i,t,p):
 covers=['Bang-Chan','Lee-Know','Changbin','Hyunjin','HAN','Felix','Seungmin','I.N']
 if i==0:
  disc(651,822,341);im('jk-t.webp',413,820,647,647);tag('재킷  ·  Stray Kids Japan   /   SUIATSU')
 elif i==1:
  tx(540,520,'Billboard JAPAN',59);tx(540,605,'Top Albums Sales   /   SUIATSU',36)
  for j,(a,b) in enumerate([('11.23 – 29','942,832장'),('11.30 – 12.06','36,112장')]):
   yy=755+j*111;tx(144,yy,a,46,anchor='lm');tx(923,yy,b,62,anchor='rm')
  ln(143,961,930,961,ink)
  if t>.95:tx(540,1090,'978,944장',112,'#004c78',sw=2)
  tag('2026년  ·  일본 실물 음반 판매량 합계')
 elif i==2:
  tx(540,610,'판매량',53);tx(540,747,'약 98만 장',108,sw=2);tx(540,896,'↓',88,'#cc391b');tx(540,1040,'98만 명?',95);tag('판매 장수만으로 구매자 수는 알 수 없어요')
 elif i==3:
  tx(540,547,'멤버별 한정판  8종',62)
  for j,person in enumerate(covers):
   if t>=j*.082:im('jk-'+person+'.webp',192+231*(j%4),769+233*(j//4),218,218)
  tag('재킷  ·  Stray Kids Japan   /   SUIATSU')
 elif i==5:
  tx(540,529,'멤버 개인 하이터치회',59)
  pill(540,686,'멤버와 장소를 골라 응모',ink,blue,44)
  tx(540,872,'10,400명',123,ink,sw=3);tx(540,1014,'일본 두 행사장 합산 추첨 인원',43)
  tag('Stray Kids Japan  ·  2026. 12. 13 응모 마감')
 else:
  tx(540,539,'두 장이면 응모도 두 번' if i==7 else '응모 대상 음반',58)
  for j in range(2 if i==7 or (i==6 and t>1.62) else 1):
   x=540 if i==4 or (i==6 and t<=1.62) else [310,768][j]
   disc(x,800,178);ticket(x-201,835+int(70*(1-ease((t-(1.62 if i==6 and j==1 else 0))/.32))),402,301,'white','응모 번호',('A 001','B 002')[j],'추첨 1회')
  tag('서로 다른 번호로 재응모 가능  ·  예시  /  응모 종료')
def draw(i,t,p):
 global img,dr,back
 img=Image.new('RGB',(W,H),'#070809');dr=ImageDraw.Draw(img)
 title={'Mega':('메가커피는 왜','어묵탕까지 팔까?'),'Onnuri':('온누리상품권','왜 17만 원 할인할까?'),'Suiatsu':('스키즈 일본 앨범','왜 98만 장 팔렸을까?')}[name]
 pill(146,122,e[2],ac,ink,38);tx(944,121,'요즘왜떠',43,'white',anchor='rm')
 if i==0:
  for k,s in enumerate(title):tx(521,230+107*k,s,86,ac if not k else 'white',910,sw=2)
 else:
  tx(82,263,{'Mega':'컵어묵탕과 커피','Onnuri':'12월 디지털 온누리상품권','Suiatsu':'Stray Kids  /  SUIATSU'}[name],58,'white',840,'lm')
  box(85,351,885,6,'#393b40');box(85,351,int(885*(i+p)/len(frames)),6,ac)
 back=('#ffffff' if i in [0,1,4,5] else y if i in [3,7,8] else paper) if name=='Mega' else '#f3ead6' if name=='Onnuri' else '#d9f3ff'
 box(0,414,1080,876,back)
 {'Mega':cafe,'Onnuri':on,'Suiatsu':album}[name](i,t,p)
 lines=e[5][i][1].split('|')
 for k,s in enumerate(lines):tx(511,1450+(k-(len(lines)-1)/2)*103,s,75,ac if len(lines)>1 and k==1 else 'white',871,sw=2)
 return img
def mix():
 root=d if (d/'voice.wav').exists() else d.parent/'내레이션'
 sr,v=wavfile.read(root/'voice.wav');v=v/32768.
 track=np.zeros(len(v))
 def note(start,f,vol,dur,noise=False):
  ix=int(start*sr);a=track[ix:ix+int(sr*dur)];t=np.arange(len(a))/sr
  s=np.sin(2*math.pi*f*t)+.25*np.sin(4*math.pi*f*t) if not noise else np.random.default_rng(ix).normal(size=len(t))
  a+=vol*s*np.minimum(t/.006,1)*np.exp(-5*t/dur)
 step=60/[114,108,127][['Mega','Onnuri','Suiatsu'].index(name)]
 for k in range(int(len(v)/sr/step)):
  f=[146.83,196,164.81,220][(k//4)%4];a=k*step
  if k%2==0:note(a,f/2,.065,.46)
  else:note(a,1100,.02,.12,True)
  if k%4 in (0,3):
   for r in (1,1.5,2.5):note(a+step*.5,f*r,.012,.31)
  note(a+step*.75,5300,.007,.06,True)
 for j,s in enumerate(np.cumsum([0]+frames[:-1])/30):
  note(s,880 if j%2==0 else 660,.036,.17)
  if j==len(frames)-1:note(s+.11,1320,.032,.47)
 track[-sr:]*=np.linspace(1,0,sr)
 wavfile.write(d/'mix.wav',sr,((track+v)*30000).clip(-32500,32500).astype('int16'))
def stamp(fr):
 ms=round(fr*1000/30);return f'00:00:{ms//1000:02d},{ms%1000:03d}'
def build():
 mix()
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(d/'mix.wav'),'-af','loudnorm=I=-15:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','160k','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(d/(name+'.mp4'))]
 ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 captions='';k=0
 for i,n in enumerate(frames):
  captions+=f'{i+1}\n{stamp(k)} --> {stamp(k+n)}\n'+e[5][i][1].replace('|','\n')+'\n\n';k+=n
  for j in range(n):
   if j%2==0:pic=draw(i,j/30,j/n).tobytes()
   ff.stdin.write(pic)
 ff.stdin.close()
 if ff.wait():raise RuntimeError('encoding error')
 (d/(name+'.srt')).write_text(captions)
if __name__=='__main__':
 grid=Image.new('RGB',(240*len(frames),427))
 for i,n in enumerate(frames):grid.paste(draw(i,n*.75/30,.75).resize((240,427)),(i*240,0))
 grid.save(d/'grid.jpg',quality=90)
 if 'test' not in sys.argv:build()
