"""Korean 9:16 cut and 16:9 feature. All timing in integer frames."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import math,sys,subprocess as sp,numpy as np,json,functools as ft,bisect,multiprocessing as mp
from story import titles
from math import sin,cos,pi
L='L03';FPS=30
def lim(x):return min(1,max(0,x))
def ease(t):
 v=lim(t);return v*v*(3-2*v)
def pop(t):return 1-(1-lim(t))**3*math.cos(4.42*t)
def ramp(t):return 1-(1-lim(t))**3
def R(t):return round(t*1.5)
dark='#0B1425';navy='#142340';blue='#295AE3';coral='#FF6148';mint='#68ECD1';gold='#FFD400';white='#FFFFFF';paper='#FFF9EC';light='#ADC5D5'
cache=ft.lru_cache
@cache(128)
def font(size,bold=True):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',R(size),index=1)
@cache(550)
def glyph(st,size,color,bold=True,stroke=0):
 fo=font(size,bold);b=fo.getbbox(st,stroke_width=stroke)
 out=Image.new('RGBA',(b[2]-b[0]+6,b[3]-b[1]+6));d=ImageDraw.Draw(out)
 d.text((3-b[0],3-b[1]),st,fill=color,font=fo,stroke_width=stroke,stroke_fill=color)
 return out
def put(p,x,y,s=1,al='mm',a=1,angle=0):
 if s<=.01 or a<.01:return
 if abs(s-1)>.003:p=p.resize((max(1,int(p.width*s)),max(1,int(p.height*s))),Image.Resampling.BILINEAR)
 if angle:p=p.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
 xx=R(x)-(0 if al[0]=='l' else p.width if al[0]=='r' else p.width//2)
 yy=R(y)-(0 if al[1]=='t' else p.height if al[1]=='b' else p.height//2)
 if a<.999:
  p=p.copy();p.putalpha(p.getchannel('A').point(lambda x:int(x*a)))
 im.paste(p,(xx,yy),p)
def txt(x,y,st,sz=27,c=white,al='mm',s=1,a=1,angle=0,b=True,sw=0):
 put(glyph(st,sz,c,b,sw),x,y,s,al,a,angle)
def rect(x,y,w,h,c,r=0,ol=None,lw=1):
 if min(w,h)<.4:return
 cr=[R(x),R(y),R(x+w),R(y+h)]
 if r:draw.rounded_rectangle(cr,R(r),c,ol,width=R(lw))
 else:draw.rectangle(cr,c,ol,width=R(lw))
def circ(x,y,r,c,ol=None,lw=1):
 if r>.05:draw.ellipse((R(x-r),R(y-r),R(x+r),R(y+r)),c,ol,width=R(lw))
def line(ps,c,w=1):draw.line([(R(x),R(y)) for x,y in ps],fill=c,width=R(w),joint='curve')
def poly(ps,c):draw.polygon([(R(x),R(y)) for x,y in ps],fill=c)
def chip(x,y,st,sz=23,c=gold,fg=dark,al='mm',s=1):
 k=glyph(st,sz,fg);w=k.width/1.5+30;h=sz+21
 if al=='lm':x+=w/2
 if al=='rm':x-=w/2
 rect(x-w*s/2,y-h*s/2,w*s,h*s,c,6);put(k,x,y,s)
@cache(30)
def field(long,mode):
 w,h=(1920,1080) if long else (1080,1920)
 a=np.array([int(mode[k:k+2],16) for k in [1,3,5]])
 y,x=np.ogrid[:h,:w];g=(np.random.default_rng(311).normal(0,1.3,(h,w))+12-15*((x/w-.1)**2+(y/h-.25)**2))[:,:,None]
 return Image.fromarray(np.clip(g+a[None,None,:],0,255).astype('uint8'))
@cache(12)
def shade(long,op):
 w,h=(1920,1080) if long else (1080,1920);t=np.arange(h)/h
 if long:a=np.interp(t,[0,.16,.51,.75,1],[.58,0,0,.19,.85])
 else:a=np.interp(t,[0,.065,.20,.38,.58,.70,.82,1],[.98,.65,.25 if not op else .79,0,0,.47,.87,.98])
 ov=Image.new('RGBA',(w,h),'#030810');ov.putalpha(Image.fromarray((255*a[:,None]).astype('uint8')).resize((w,h)));return ov
@cache(28)
def pic(path,src):
 p=Image.open(path).convert('RGB')
 if src.startswith('A'):
  k=int(src[1:]);w,h=p.width//2,p.height//2;x,y=k%2*w,k//2*h
  return p.crop((x+6,y+6,x+w-6,y+h-6))
 return p
def photo(j,r,long):
 p=pic(j['file'],j['src']);w,h=(1920,1080) if long else (1080,1920)
 if not long and p.height/p.width<1.35:w,h=1080,1296
 z=(1+.112*(r if j['i']%2 else 1-r))*j['zoom'];k=min(p.width/w,p.height/h)/z
 bw=w*k;bh=h*k
 x=min(max(0,p.width*(j['x']+.042*(r-.5))-bw/2),p.width-bw)
 y=min(max(0,p.height*(j['y']+.055*(r-.5))-bh/2),p.height-bh)
 u=p.resize((w,h),Image.Resampling.BILINEAR,box=(x,y,x+bw,y+bh))
 if h==1296:
  a=Image.new('RGB',(1080,1920),'#060A13');a.paste(u,(0,314));return a
 return u
def footage(j,long,sample=None):
 w,h=(1920,1080) if long else (1080,1920)
 z=j['zoom'];sw=int(w*z/2)*2;sh=int(h*z/2)*2
 vf=rf"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={w}:{h}:max(0\,min(iw-ow\,iw*{j['x']}-ow/2)):max(0\,min(ih-oh\,ih*{j['y']}-oh/2)),setsar=1,eq=contrast=1.038:saturation=1.07:brightness=0.004"
 n=j['end']-j['start']
 at=j['ins'] if sample is None else j['ins']+j['duration']*j['speed']*sample
 if sample is None:vf=f"setpts=(PTS-STARTPTS)/{j['speed']},fps=30,"+vf
 else:n=1
 return ['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-ss',str(round(at,5)),'-i',j['file'],'-an','-vf',vf,'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-']
@cache(300)
def sub(st,islong):
 if islong:
  sz=34
  while glyph(st,sz,white).width>R(1110):sz-=1
  p=glyph(st,sz,white);ov=Image.new('RGBA',(p.width+58,92));d=ImageDraw.Draw(ov)
  d.rounded_rectangle((0,0,ov.width-1,91),10,(5,12,25,224));ov.alpha_composite(p,(29,(92-p.height)//2));return ov
 words=st.split()
 key=next((s for s in ['35%','141%','7.5배','100곳','2만','30만','바나나','카페','편의점','직접','얼음컵','커피','북미','처음','중화권','레시피','동묘','러시아','모스크바','패딩','등산복','히말라야','후드','배색','아빠','친구','치즈','플래터','한 명','한 접시','고추참치','김에','카디비','마요네즈','수출액','크림','대만','물류센터','기념품','일상템','쿠팡','미리','바다'] if s in st),None)
 lines=[words]
 if glyph(st,48,white).width>R(594) and len(words)>1:
  split=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-len(' '.join(words[i:]))))
  lines=[words[:split],words[split:]]
 sz=49
 while max(glyph(' '.join(g),sz,white).width for g in lines)>R(580):sz-=1
 y=R(69);p=Image.new('RGBA',(R(625),y*len(lines)+14));d=ImageDraw.Draw(p)
 fo=font(sz)
 for i,ls in enumerate(lines):
  t=' '.join(ls);x=(p.width-fo.getlength(t))//2;b=fo.getbbox('편의점');yy=i*y+(y-b[3]-b[1])//2+6
  for word in ls:
   c=gold if key and (key in word or (word in key.split() and len(word)>1)) else white
   d.text((x,yy+4),word,fill='#070810',stroke_width=6,stroke_fill='#070810',font=fo)
   d.text((x,yy),word,fill=c,font=fo,stroke_width=1,stroke_fill=c)
   x+=fo.getlength(word+' ')
 return p
def price(x,y,s1,s2,d,col):
 p=pop(d/.25);shift=23*(1-p)
 if p<.04:return
 box=Image.new('RGBA',(799,218));a=ImageDraw.Draw(box)
 a.rounded_rectangle((0,0,798,217),24,col)
 a.ellipse((18,86,64,132),fill=dark)
 a.text((102,72),s1,font=font(23),fill=dark,anchor='lm')
 a.text((102,143),s2,font=font(44),fill=dark,anchor='lm',stroke_width=1)
 put(box,x,y+shift,p,angle=-3+2*ease(d/2.2))
def chart(s,t,r):
 if s in ['#sales','#plates','#brands','#export']:
  name,l1,l2,a,b,cap,normal,src,center={
   '#sales':('GS25 외국인 매출','북미권','중화권',.35,.35,'2026년 11월  ·  권역별 비중','35%','GS25 집계','두 권역이 나란히'),
   '#plates':('CU 플래터 매출','작년','올해',1/7.526,1,'각 연도 1~11월 누적','약 7.5배','CU 집계  ·  전년 동기 대비 +652.6%','한 접시의 인기'),
   '#export':('기타 참치캔 미국 수출액','작년','올해',1/2.411,1,'각 연도 1~11월  ·  고추참치 포함','+141.1%','2026년 전년 동기 대비  ·  품목군 전체','수출액 증가율'),
   '#brands':('쿠팡 대만 K뷰티 협력사','처음','석 달 뒤',.49,1,'협력 한국 뷰티 브랜드 수','100곳 돌파','보도 기준  ·  약 50곳에서 증가','석 달 사이')}[s]
  lightbg=s in ('#plates','#brands')
  fg=dark if lightbg else white;spot=blue if lightbg else gold
  chip(354,275,cap,23,spot,white if lightbg else dark)
  txt(356,364,name,43 if len(name)<12 else 37,fg,sw=1)
  # Single comparison: ring sectors share the same denominator.
  if s=='#sales':
   for k,label in enumerate((l1,l2)):
    x=202+k*305;u=ease((t-(.02 if k==0 else 1.47))/(1.68 if k==0 else 1.45))
    txt(x,464,label,29,white)
    circ(x,625,118,None,'#35435B',24)
    col=gold if k==0 else mint
    if u>0:draw.arc((R(x-118),R(507),R(x+118),R(743)),-90,-90+126*u,col,R(24))
    q=-pi/2+.7*pi*u;circ(x+106*cos(q),625+106*sin(q),12,col)
    if u>.96:txt(x,627,'35%',45,col,s=1+.043*sin(t*3),sw=1)
   if t>2.75:txt(356,821,center,36,gold,s=pop((t-2.75)/.43))
  else:
   for k,label in enumerate((l1,l2)):
    y=490+k*125;u=ease((t-.07-.33*k)/1.02)
    col=(blue if lightbg else gold) if k else ('#879CB6' if lightbg else '#8B9DB5')
    txt(90,y-32,label,24,fg,'lm')
    if s=='#brands' and not k:txt(613,y-32,'약 50곳',22,fg,'rm')
    rect(90,y,515,54,'#DFE4E5' if lightbg else '#263852',6)
    rect(90,y,515*[a,b][k]*u,54,col,6)
    if u>.45:line([(86+515*[a,b][k]*u,y-5),(86+515*[a,b][k]*u,y+58)],fg,3)
   v=pop((t-.92)/.4)
   txt(347,782,normal,67 if s=='#brands' else 85,spot,s=v*(1+.041*r),sw=1)
  txt(352,883,src,21,fg,b=False)
 elif s=='#five':
  txt(350,352,'종류마다 한 팩씩?',41,dark,sw=1)
  for i in range(5):
   x=[192,356,520,274,438][i];y=525 if i<3 else 708
   k=pop((t-.097*i)/.22)
   if k<.02:continue
   y+=45*(1-k)+6*sin(t*3+i)
   rect(x-64,y-61,134,142,'#E5D9BA',13);rect(x-67,y-70,134,142,white,13,dark,3)
   poly([(x-44,y-28),(x+38,y-43),(x+46,y+13),(x-39,y+43)],['#FFAF12','#EDCE57','#FFCF94','#FFDC35','#FFAC17'][i])
   circ(x+6,y-7,9,'#E38F2F');circ(x+26,y+14,6,'#E38F2F')
   rect(x-67,y+27,134,32,blue,3);txt(x,y+42,str(i+1),19)
 elif s=='#fold':
  # Individual grains, patches of sauce and seaweed flaps fold towards the middle.
  chip(350,287,'마지막은 김 한 장',31,white,dark)
  rng=np.random.default_rng(422);cx,cy=354,631+22*sin(4*r)
  circ(cx,cy,272,paper);circ(cx,cy,237,'#EEE2CE',white,8)
  poly([(cx-201,cy-107),(cx+137,cy-183),(cx+198,cy+110),(cx-144,cy+177)],'#23332F')
  for z in range(130):
   xx,yy=rng.normal(0,53,2);x=cx+xx;y=cy+yy*.68+12
   circ(x,y,11,'#FFFADE' if z%3 else white)
  for z in range(50):
   xx,yy=rng.normal(0,38,2);x=cx+xx;y=cy+yy*.54-10
   circ(x,y,13,('#DE4921','#EF6827','#D04619','#FA9740')[z%4])
  line([(cx+v*3-75,cy+30*sin(.37*v)) for v in range(51)],paper,8)
  for sign in (-1,1):
   u=ease((r-(.14 if sign<0 else .37))/.5);edge=sign*(198-175*u)
   poly([(cx+sign*154,cy-117),(cx+edge,cy-108-14*u),(cx+edge*.76,cy+100),(cx+sign*143,cy+127)],'#253E31' if sign>0 else '#314D39')
   for z in range(70):
    x=(edge*.91-sign*146)*rng.random()+sign*146;y=rng.uniform(-97,94)
    line([(cx+x,cy+y),(cx+x+5,cy+y+3)],'#698360',2)
 elif s=='#route':
  txt(360,399,'주문보다 먼저',52,gold,sw=1)
  for i,st in enumerate(['한국','대만']):
   x=136+i*435;circ(x,688,77,gold if i else white)
   txt(x,688,st,33,dark)
  p=ease(t/1.05)
  for i in range(20):
   k=i/19;circ(214+279*k,654-87*sin(k*pi),4,mint if k<p else '#60758E')
  x=214+279*p;y=654-87*sin(p*pi);rect(x-36,y-37,72,66,'#EBAD5B',4,dark,3);rect(x-6,y-37,12,63,paper)
def short(j,t,r,c,ep):
 src=j['src'];lab=j['label'];opening=j['i']==1
 if j['type']=='motion':
  global im,draw
  chart(src,t,r)
  # Pull the comparison into view while the speaker reads it.
  zoom=.096*r+.009*sin(r*pi)
  im=im.resize((1080,1920),Image.Resampling.BILINEAR,box=(round(540*zoom),round(875*zoom),1080-round(540*zoom),1920-round(1045*zoom)))
  draw=ImageDraw.Draw(im)
 else:im.paste(shade(False,opening),(0,0),shade(False,opening))
 rect(0,0,720,12,gold)
 chip(46,90,'국내' if ep=='025' else '해외',22,gold if ep=='025' else '#58CCFF',dark,'lm')
 txt(153,90,'요즘왜떠',24,dark if src in ('#five','#plates','#brands') else white,'lm',sw=1)
 if opening:
  for k,st in enumerate(titles[ep]):
   sz=53 if len(st)<11 else 48;x=351
   u=1 if k==0 else .96+.04*pop(t/.23)
   tx=glyph(st,sz,white,True,1)
   if k==1:rect(x-tx.width/3,273,tx.width/1.5*ramp((t+.03)/.37),8,gold,2)
   put(tx,x,164+k*75,u)
 if j['type']!='motion':
  if src.startswith('A'):st='AI 재현'
  elif j['type']=='photo':st='자료 사진'
  else:st='자료 화면'
  chip(637,90,st,17,navy,white,'rm')
 if lab=='@price':price(338,770,'서울 동묘  ·  보도 사례','2만 원대',t+.08,gold)
 elif lab=='@rub':price(338,728+32*r,'모스크바  ·  판매 게시가','약 26만~32만 원',t+.03,mint)
 elif lab=='@sauce':
  chip(220,788,'마요네즈',28,white,dark,s=pop((t+.03)/.18))
  if t>.46:chip(454,788,'+ 매운 소스',28,coral,white,s=pop((t-.46)/.21))
 elif lab:
  y=799 if j['type']=='photo' else 759
  if ep=='026' and j['src']=='market3':y=289
  chip(57,y,lab,27,gold if ep!='027' else mint,dark,'lm',pop((t+.03)/.22))
 if c:put(sub(c['text'],False),337,993)
def frame(j,k,e,img,a):
 global im,draw
 t=k/30;r=k/(j['end']-j['start']);ts=(j['start']+k)/30;long=e==L
 if j['type']=='photo':im=photo(j,r,long)
 elif j['type']=='motion':im=field(long,paper if j['src'] in ['#plates','#brands','#five'] else dark).copy()
 else:im=img
 draw=ImageDraw.Draw(im)
 cs=a['captions'];i=bisect.bisect_right([c['at'] for c in cs],ts+.009)-1
 c=cs[i] if i>=0 and cs[i]['end']>ts else None
 if long:
  from album import album
  album(sys.modules[__name__],j,t,r,c,ts,a)
 else:short(j,t,r,c,e)
 # Short aperture transitions on the main turns. No empty transition frames.
 main={'023':[2,9],'024':[5,11],'025':[6,11],'026':[3,12],'027':[5,10],L:[18,35,55]}
 if j['i'] in main[e] and 0<=t<.146:
  w=1280 if long else 720;h=720 if long else 1280
  x=(w+384)*ramp(t/.146)-180
  poly([(x,0),(x+86,0),(x-87,h),(x-180,h)],gold)
 return im
def run(arg):
 e,i,preview=arg;p=Path('out')/e;a=json.load(open(p/'timeline.json'));j=a['shots'][i];long=e==L
 n=j['end']-j['start'];w,h=(1920,1080) if long else (1080,1920)
 dest=p/'cuts'/('%02d.mp4'%j['i'])
 if preview:
  data=sp.check_output(footage(j,long,.56)) if j['type']=='clip' else None
  img=Image.frombytes('RGB',(w,h),data) if data else None
  im=frame(j,int(n*.56),e,img,a)
  im.thumbnail((375,211) if long else (194,345));return im
 if dest.is_file():return
 tmp=dest.with_suffix('.tmp.mp4')
 src=sp.Popen(footage(j,long),stdout=sp.PIPE,bufsize=w*h*3) if j['type']=='clip' else None
 enc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-g','60','-crf','18','-maxrate','3250k' if long else '6400k','-bufsize','3800k' if long else '7800k','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(tmp)],stdin=sp.PIPE)
 try:
  for k in range(n):
   img=None
   if src:
    b=src.stdout.read(w*h*3);assert len(b)==w*h*3,(e,i,k,n)
    img=Image.frombytes('RGB',(w,h),b)
   enc.stdin.write(frame(j,k,e,img,a).tobytes())
 finally:
  enc.stdin.close();enc.wait()
  if src:src.stdout.close();src.wait()
 assert not enc.returncode;tmp.replace(dest);print(e,i+1,j['src'],flush=True)
def build(ep,preview):
 with mp.get_context('fork').Pool(3) as pool:
  for e in ep:
   p=Path('out')/e;(p/'cuts').mkdir(exist_ok=True)
   n=len(json.load(open(p/'timeline.json'))['shots'])
   frames=pool.map(run,[(e,i,preview) for i in range(n)],chunksize=1)
   if preview:
    c=4 if e==L else 7;w,h=frames[0].size;board=Image.new('RGB',(c*(w+2),(h+2)*math.ceil(n/c)))
    for k,m in enumerate(frames):board.paste(m,((k%c)*(w+2),(k//c)*(h+2)))
    board.save(p/'pre.jpg',quality=90)
if __name__=='__main__':build(sys.argv[2:] or list(titles),sys.argv[1]=='preview')

