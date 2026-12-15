"""Long-form motion design. Geometry in 1280×720 logical units, 1.5× output."""
from prep import *
from PIL import ImageFont,ImageOps,ImageFilter
import numpy as np
import functools as ft, random, time
from math import sin,cos,pi
S=1.5; W=1920;H=1080
ink='#112337';paper='#F7F3E7';yel='#FFDC28';red='#FF553D';blue='#1556DE';aqua='#6CF1DB';white='#FFFFFF';silver='#B4C8D6'
cache=ft.lru_cache
R=lambda a:round(a*S)
def lim(x):return max(0,min(1,x))
def ease(x):
 x=lim(x);return x*x*(3-2*x)
def pop(x):
 x=lim(x);return 1-(1-x)**3*math.cos(4*x)
def out(x):return 1-(1-lim(x))**3
@cache(80)
def font(size,bold):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',size,index=1)
@cache(480)
def glyph(st,sz,color,bold=True,stroke=0):
 f=font(R(sz),bold)
 b=f.getbbox(st,stroke_width=stroke)
 im=Image.new('RGBA',(b[2]-b[0]+6,b[3]-b[1]+6));d=ImageDraw.Draw(im)
 d.text((3-b[0],3-b[1]),st,color,font=f,stroke_width=stroke,stroke_fill=color)
 return im
def put(a,x,y,anchor='mm',alpha=1,scale=1,ang=0):
 if alpha<.01 or scale<.01:return
 if abs(scale-1)>.003:a=a.resize((max(1,round(a.width*scale)),max(1,round(a.height*scale))),Image.Resampling.BILINEAR)
 if abs(ang)>.05:a=a.rotate(ang,expand=True,resample=Image.Resampling.BICUBIC)
 pos=round(R(x)-a.width*('lmr'.index(anchor[0])*.5)),round(R(y)-a.height*('tmb'.index(anchor[1])*.5))
 mask=a.getchannel('A') if a.mode=='RGBA' else None
 if alpha<.997:mask=mask.point(lambda i:i*alpha) if mask else Image.new('L',a.size,int(255*alpha))
 im.paste(a,pos,mask)
def text(x,y,st,sz=42,c=ink,al='mm',b=True,opacity=1,sc=1,angle=0,stroke=0):
 put(glyph(str(st),sz,c,b,stroke),x,y,al,opacity,sc,angle)
def box(x,y,w,h,c,r=0,edge=None,lw=1):
 if w<.3 or h<.3:return
 co=(R(x),R(y),R(x+w),R(y+h))
 if r>0:draw.rounded_rectangle(co,R(r),c,edge,width=R(lw))
 else:draw.rectangle(co,c,edge,width=R(lw))
def line(ps,c,w=2):
 draw.line([(R(x),R(y)) for x,y in ps],c,width=R(w),joint='curve')
def circle(x,y,r,c,outline=None,lw=1):
 if r>0:draw.ellipse((R(x-r),R(y-r),R(x+r),R(y+r)),c,outline,width=R(lw))
def polygon(ps,c):draw.polygon([(R(x),R(y)) for x,y in ps],c)
def arrow(x,y,x2,y2,c=ink):
 line([(x,y),(x2,y2)],c,4)
 a=math.atan2(y2-y,x2-x)
 line([(x2-16*cos(a-p),y2-16*sin(a-p)) for p in [.6,0,-.6]][:1]+[(x2,y2),(x2-16*cos(a+.6),y2-16*sin(a+.6))],c,4)
@cache(15)
def bg(c):
 rng=np.random.default_rng(103)
 a=np.array(bytes.fromhex(c[1:]).hex() and list(bytes.fromhex(c[1:])),np.int16)
 y,x=np.ogrid[:H,:W]
 q=(rng.normal(0,2.15,(H,W))+6-8*((x/W-.53)**2+(y/H-.42)**2)).astype(np.int16)
 return Image.fromarray(np.clip(a[None,None,:]+q[:,:,None],0,255).astype('uint8'))
@cache(15)
def shade(direction):
 if direction=='v':p=np.linspace(0,1,H)[:,None];a=np.clip((p-.66)*2.38,0,.80)+np.clip((.22-p)*1.55,0,.34)
 elif direction=='l':a=.7*np.clip(1.25-np.linspace(0,1,W)[None,:]*2,0,1)
 elif direction=='r':a=.7*np.clip(np.linspace(0,1,W)[None,:]*2-.75,0,1)
 else:a=np.array([[float(direction)]])
 result=Image.new('RGBA',(W,H),'#020C17');result.putalpha(Image.fromarray((a*255).astype('uint8')).resize((W,H)))
 return result
def shadein(key):im.paste(shade(key),(0,0),shade(key))
@cache(10)
def tag(st,c,fg):
 a=Image.new('RGBA',(R(317),R(171)));d=ImageDraw.Draw(a)
 d.rounded_rectangle((4,6,R(314),R(169)),R(11),c)
 d.ellipse((R(15),R(78),R(28),R(91)),fill=fg)
 for i in range(27):
  if i%3!=1:d.rectangle((R(47+i*3),R(121),R(47+i*3)+1+i%3,R(140)),fg)
 for s,x,y,sz in [(st,171,75,60),('KRW',252,132,16)]:
  t=glyph(s,sz,fg)
  a.paste(t,(R(x)-t.width//2,R(y)-t.height//2),t)
 return a
def price(x,y,s,c,fg,d,angle=0,scale=1):
 if d<0:return
 put(tag(s,c,fg),x,y+47*(1-out(d/.28)),scale=scale*pop(d/.37),ang=angle*(1+.3*(1-lim(d/.35))))
@cache(90)
def cup(w,c,dark=False):
 # Tapered clear tumbler. Highlights wrap around a thick base.
 w=max(15,w);h=round(w*1.25);k=2 if w<85 else 1
 a=Image.new('RGBA',(R(w)*k,R(h)*k))
 dd=ImageDraw.Draw(a);u=lambda x:round(x*R(w)*k/100)
 def L(p,col,wi):dd.line([(u(x),u(y)) for x,y in p],fill=col,width=max(1,u(wi)),joint='curve')
 def P(p,col):dd.polygon([(u(x),u(y)) for x,y in p],fill=col)
 def E(p,fi,ol,wi):dd.ellipse(tuple(u(x) for x in p),fi,ol,width=max(1,u(wi)))
 fc=ink if dark else '#FFFFFF'
 P([(5,12),(95,12),(85,111),(78,117),(26,117),(15,111)],c)
 E((15,100,85,121),c,fc,2.2)
 P([(7,13),(93,13),(84,107),(66,111),(34,111),(16,107)],c)
 E((17,96,83,113),None,fc,1.5)
 L([(5,12),(15,111)],fc,2.2);L([(95,12),(85,111)],fc,2.2)
 P([(10,14),(18,15),(25,103),(19,101)],'#FFFFFFA0')
 P([(77,16),(91,14),(82,101),(75,105)],'#0B477D4A')
 L([(26,27),(30,71)],'#FFFFFFBA',1.4)
 E((4,2,96,23),c,fc,2.2);E((10,6,90,20),None,'#FFFFFFCC',1.1)
 if k>1:a=a.resize((R(w),R(h)),Image.Resampling.LANCZOS)
 return a
def label(x,y,t,c=yel,fg=ink,sz=21):
 a=glyph(t,sz,fg);w=a.width/S+26
 box(x,y-20,w,40,c,4);put(a,x+13,y,'lm')
def marker(x,y,t,p=1,col=yel):
 if p<=0:return
 a=glyph(t,41,white,True,1)
 w=a.width/S+40
 x-=w/2
 y+=30*(1-out(p/.32))
 box(x,y-35,w,70,ink,8)
 box(x+2,y-33,6,66,col,2)
 put(a,x+22,y,'lm',lim(p/.17))
def hero(x,y,st,sz,p,c=white,al='lm'):
 if p>0:text(x,y+29*(1-out(p/.36)),st,sz,c,al,True,lim(p/.18),stroke=1)
@cache(72)
def captext(st):
 f=33
 while glyph(st,f,white).width>R(1142):f-=1
 a=glyph(st,f,white)
 sheet=Image.new('RGBA',(a.width+R(40),R(62)))
 ImageDraw.Draw(sheet).rounded_rectangle((0,0,sheet.width-1,sheet.height-1),R(6),(6,13,22,218))
 sheet.alpha_composite(a,(R(20),(sheet.height-a.height)//2))
 return sheet
def underline(x,y,w,t,c=red):
 f=out(t/.34)
 if f:line([(x,y),(x+w*f*.45,y-4),(x+w*f,y-1)],c,6)
def cross(x,y,w,t,c=red):
 for q,r in [(t,1),(t-.10,-1)]:
  if q>0:
   p=out(q/.22)
   line([(x-w/2,y-r*w*.28),(x+w*(p-.5),y+r*w*.28*(2*p-1))],c,10)
def motif(x,y,p):
 for u in range(8):
  a=u*pi/4+0.1
  r=30+40*out(p/.42);r2=r+34*sin(pi*lim(p/.47))
  if r2>r+.2:line([(x+r*cos(a),y+r*sin(a)),(x+r2*cos(a),y+r2*sin(a))],yel,4)
def art(j,t,d):
 global im,draw
 n=j['name']
 dark=n in ('switch','merge','grid','ledger')
 im=bg(ink if dark else paper).copy();draw=ImageDraw.Draw(im)
 if n=='six':
  text(640,127,'다이소의 여섯 가지 가격',42)
  for k,s in enumerate(['500원','1,000원','1,500원','2,000원','3,000원','5,000원']):
   p=d-[.19,1.17,1.98,3.15,4.08,5.04][k]
   x=295+k%3*345;y=291+k//3*189
   if p<0:
    box(x-150,y-78,300,156,None,9,'#D7D6CE',2);text(x,y,'?',40,'#BABAB5')
   else:price(x,y,s,yel if k in [1,2] else white,ink,p,(-1)**k*2)
  text(640,587,'자료  아성다이소  〈고객과의 약속〉',18,'#465364',b=False)
 elif n=='jump':
  text(640,126,'100원만 올리고 싶은데…' if d<3.83 else '딱 한 칸 올렸을 뿐인데',45)
  price(245,383,'1,000원',white,ink,d,0,1.07)
  a=out((d-1.6)/.68)
  if d>.4:
   yy=383+540*ease((d-1.52)/.43)
   price(640,yy,'1,100원','#D7D8D2',ink,d-.4,-4)
   cross(640,yy,285,d-1.08)
  if d>1.53:arrow(436,380,436+411*a,380)
  price(1032,383,'1,500원',yel,ink,d-2.06,0,1.08)
  if d>3.86:
   text(640,302,'+50%',75,red,sc=pop((d-3.86)/.49),stroke=1)
   underline(530,349,217,d-4.16)
   put(cup(57,'#8BD4E0',True),245,540)
   put(cup(57,'#8BD4E0',True),1032,540)
   hero(640,541,'같은 컵, 500원 차이',31,d-4.53,ink,'mm')
 elif n=='switch':
  text(640,122,'가격을 바꾼 단서',41,white)
  # Toggle pulls a luminous running time line through the frame.
  p=ease((d-1.38)/.31);w=330
  box(475,230,w,154,yel if p>.48 else '#475769',77)
  circle(553+174*p,307,64,ink)
  text(580 if p>.45 else 703,307,'ON' if p>.45 else 'OFF',46,ink if p>.45 else white)
  if d>1.36:
   q=lim((d-1.36)/3.25)
   for k in range(42):
    box(231+20*k,449,11,12+28*(k%6==0),yel if k<q*42 else '#667184',2)
   hero(640,541,'전기로를 켜 두는 시간',46,d-1.81,yel,'mm')
  else:text(640,511,'컵의 두께?',48,white)
 elif n=='merge':
  text(640,127,'잘게 쪼갠 주문을 한 번에',46,white)
  for k in range(5):
   p=ease((d-.59-.06*k)/.65)
   x=235+201*k+(640-235-201*k)*p;y=326-40*sin(pi*p)
   if d<1.54:
    box(x-82,y-87,164,177,paper,7)
    text(x,y-42,'주문서',26)
    for l in range(3):box(x-50,y+l*19,101-l*12,5,'#7290A1')
  if d>=1.54:
   q=pop((d-1.54)/.45)
   box(640-218*q,316-88*q,436*q,176*q,yel,13)
   text(640,316,'대량 주문',59,ink,sc=q)
   motif(876,258,d-1.64)
   for k in range(16):
    v=lim((d-1.52-.065*k)/.24);put(cup(42,'#24719B'),172+62*k,516+(1-v)*25,alpha=v)
 elif n in ('fixed','hundred','thousand'):
  label(80,111,'가상 공장  /  계산 예시',blue,white,20)
  if n=='fixed':
   hero(80,208,'한 번 준비할 때',39,d,ink)
   hero(80,313,f'{round(100*out(d/1.22))*1000:,}원',87,d+.01,blue)
   line([(632,167),(632,556)],'#C0C8CB',2)
   for k in range(10):
    a=out((d-.195*k)/.45);box(87+k*48,515-85*a,37,85*a,blue,3)
   if d>2.98:
    hero(713,208,'컵 한 개를 만들 때',39,d-2.98,ink)
    put(cup(130,'#86DCED',True),795,451,scale=pop((d-3.05)/.51))
    text(1008,456,'재료 + 가공',30)
    hero(709,313,f'{round(6*out((d-5.35)/.44))*100}원',87,d-5.35,ink)
  else:
   th=n=='thousand'
   if th and d<2.53:
    box(0,0,1280,720,blue)
    label(80,111,'가상 공장  /  계산 예시',yel,ink,20)
    text(82,213,'주문이 열 배라면?',43,white,'lm')
    count=1+round(ease((d-.15)/1.6)*9)
    text(82,344,f'{count*100:,}개',93,yel,'lm')
    text(82,495,'한 줄에 100개씩',26,white,'lm')
    for row in range(10):
     p=out((d-.155*row)/.44)
     if p>0:
      for col in range(10):
       put(cup(36,'#60CBDD' if row else '#F3AE26'),612+54*col+(1-p)*166,107+50*row,alpha=p)
    if d>2.15:box(0,0,1280*ease((d-2.15)/.38),720,paper)
    return
   val=1000 if th else 100
   hero(80,200,f'{val:,}개 생산',55,d,ink)
   text(80,284,'준비비',27,blue,'lm')
   if d>.19:text(193,285,f'100,000원 ÷ {val:,}',31,ink,'lm',opacity=lim((d-.19)/.3))
   for k in range(10):
    sz=46 if th else 48
    p=out((d-.06*k)/.42)
    put(cup(sz,'#A6DFF1',True),110+k*54,449+(1-p)*40,alpha=p)
    if p>.98:box(89+k*54,398-(12 if th else 66)*out((d-.55)/.45),42,(12 if th else 66)*out((d-.55)/.45),blue,3)
   text(352,544,'컵 하나에 나눠 담는 준비비',27,ink)
   x=710
   tt=2.92 if th else 2.17
   total=6.1 if th else 4.63
   for k,(amt,lbl,cl) in enumerate([(1000,'100개 생산','#DFE3E1' if th else blue),(100,'1,000개 생산',blue)]):
    if k==1 and not th:break
    y=267+213*k
    text(x,y-67,lbl,23,ink,'lm')
    text(x+438,y-67,'한 개당',20,ink,'rm')
    p=out((d-(tt if k or not th else -1))/.52)
    w=275*amt/1000
    box(x,y-23,165,50,ink,3)
    box(x+165,y-23,w*p,50,cl,2)
    text(x+82,y+1,'600원',21,white)
    if p>.58:
     if k==0:text(x+292,y+1,'+ 1,000원',23,ink if th else white)
     else:text(x+217,y+1,'+ 100원',24,blue,'lm')
    if d>total or (th and k==0):
     text(x+438,y+73,'700원' if k else '1,600원',54,blue if k else ink,'rm',sc=1 if th and not k else pop((d-total)/.4))
     if k:underline(x+266,y+111,175,d-total-.1,red)
   if not th:text(x,493,'재료·가공비',24,ink,'lm');box(x,527,134,10,ink);text(x+207,493,'준비비',24,blue,'lm');box(x+207,527,98,10,blue)
 elif n=='grid':
  label(80,110,'가상 공장  /  판매 실험',yel,ink,20)
  text(82,198,'1,000개를 만들고',46,white,'lm')
  if d>3:hero(82,297,f'{round(70*ease((d-3)/1.7))}만 원',79,d-3,yel)
  if d>3.25:hero(83,382,'1,000개 × 700원',30,d-3.25,white)
  if d>5.1 and d<7.75:hero(83,514,'다 팔릴까요?',40,d-5.1,aqua)
  sold=int(ease((d-7.79)/1.66)*50)
  for k in range(100):
   x=662+(k%10)*49;y=119+(k//10)*46
   p=lim((d-k*.019)/.20)
   if p==0:break
   if k<sold:
    box(x-13,y-16,26,33,'#243B4D',5)
   else:put(cup(32,'#2DA59E' if d>8.4 and k>=50 else '#668DD8'),x,y+15*(1-p),alpha=p)
  text(884,591,'컵 하나가 10개를 뜻해요',21,silver)
  if d>7.78:
   text(81,487,f'판매  {sold*10:,}개',32,white,'lm')
   text(81,551,f'재고  {(100-sold)*10:,}개',38,aqua,'lm')
 elif n=='ledger':
  label(80,109,'가상 공장  /  배송비 반영 전',yel,ink,20)
  hero(80,193,'절반만 팔렸다면',47,d,white)
  for k,(t0,s,amount,w,c) in enumerate([(-.3,'생산비','70만 원',760,silver),(.88,'판매액','50만 원',760*5/7,aqua)]):
   y=307+k*101
   text(82,y,s,30,white,'lm')
   p=out((d-t0)/.8);box(245,y-33,w*p,66,c,4)
   if p>.7:text(245+w*p-18,y,amount,32,ink,'rm')
  if d>3.83:
   l=245+760*5/7
   for r in range(16):
    if d>3.83+.018*r:line([(l+13*r,441),(l+10+13*r,376)],red,5)
   hero(1004,541,'20만 원 부족',62,d-4.4,'#FF765C','rm')
   if d>4.8:text(82,539,'500개 × 1,000원',31,white,'lm')
   underline(644,588,367,d-5.58,red)
def footage(j,d):
 n=j['name']
 shadein('v')
 if n in ('offer','pick','price','thin','running','risk','order','form','group','till','margin','problem','divide','ship','direct','search','more','refusal','clue','hold','people','stack','water','who','question','setup'):
  if n not in ('offer','pick','thin','hold','price','ship','people','stack','water','clue','refusal','running','form','margin','who','divide'):shadein('l')
 if n=='pick':
  shadein('l')
  if d>.22:
   x=78+23*ease((d-.2)/2.6)
   label(x,223,'오늘의 물건',yel)
   hero(x,316,'유리컵 하나',72,d-.26)
   underline(x,372,312,d-.56)
 elif n=='offer':
  if d<2.53:price(282,320,'1,000원',yel,ink,d,-5,1.15)
  else:
   price(971,315,'1,100원?',red,white,d-2.53,6,1.2)
   motif(1133,203,d-2.6)
 elif n=='search':
  hero(85,242,'왜 이 가격표만',52,d)
  hero(85,326,'없을까?',76,d+.03,yel)
  price(291,473,'1,100원',white,ink,d-.29,-3,.93)
  cross(289,473,245,d-1.32)
 elif n=='street':
  marker(636,484,'가격표는 딱 6가지',d-1.03)
 elif n=='till':
  hero(84,261,'5,000원 × 2',55,d)
  hero(84,366,'10,000원',78,d-1.98,yel)
 elif n=='problem':
  hero(90,261,'그런데',47,d)
  hero(90,348,'만드는 쪽에선?',65,d-.74,yel)
 elif n=='coin':price(907,298,'+100원',yel,ink,d-1.22,-8)
 elif n=='hold':
  price(260,337,'1,000원',yel,ink,d-.35,4)
  if d>1.17:marker(934,336,'지킬 수 있을까?',d-1.17)
 elif n=='guess':marker(862,264,'싼 데는 이유가 있다?',d-.4)
 elif n=='thin':marker(352,238,'유리가 얇다?',d-.1)
 elif n=='price':marker(854,231,'납품가를 깎았다?',d-.26)
 elif n=='shop':label(73,516,'서울 군자역점')
 elif n=='refusal':
  if d>1.28:marker(397,255,'그 가격은 어렵습니다',d-1.28,red)
 elif n=='clue':hero(73,298,'뜻밖의 단서',68,d-.34,yel)
 elif n=='heat':label(76,521,'불을 올리고',yel)
 elif n=='stop' and d>1.01:
  shadein('.35')
  p=pop((d-1.01)/.21)
  for x in [593,658]:box(x,189,32,99*p,yel,4)
  text(641,393,'생산 중단',63,white,sc=p)
 elif n=='waste':label(78,532,'미처 쓰지 못한 원료',white)
 elif n=='relight':label(78,532,'다시 가열',yel)
 elif n=='running':
  label(71,181,'대량 주문',yel)
  hero(70,268,'계속 가동',57,d-.41)
 elif n=='saving':marker(804,328,'재가동 비용 ↓',d-.22)
 elif n=='divide':
  if d>2.75:marker(644,196,'컵 하나당 얼마?',d-2.75)
 elif n=='setup':
  hero(74,232,'원리를 살펴볼 계산 예시',32,d,white)
  hero(74,325,'가상의 공장',67,d-.48,yel)
  hero(74,412,'조건을 같게 두고 비교해 볼게요',26,d-.81)
 elif n=='margin':
  if d>.56:
   marker(656,274,'300원이 이익?',d-.56)
   if d>2.02:cross(648,271,308,d-2.02)
 elif n in ('pack','truck','stack'):
  p=['pack','truck','stack'].index(n)
  for l in range(p+1):label(80+l*148,490,['+ 포장비','+ 운송비','+ 진열비'][l],yel if l==p else white,ink,25)
 elif n=='ship':
  if d>.65:marker(354,229,'전 세계 협력사',d-.65)
 elif n=='direct':
  hero(77,251,'직접 거래',67,d)
  hero(77,349,'유통 비용 ↓',57,d-.61,yel)
 elif n=='question':hero(80,310,'이제 끝?',74,d-.21,yel)
 elif n=='more':
  hero(80,263,'많이 만들수록',52,d)
  hero(80,356,'무조건 이득?',69,d-.49,yel)
 elif n=='risk':
  hero(83,241,'개당 비용은 줄었지만',43,d)
  hero(83,347,'남은 컵은?',70,d-1.0,yel)
 elif n=='who':marker(647,364,'누가 다 사 줄까?',d-.56)
 elif n=='form':
  if d>.34:marker(871,220,'주문까지 한 적은 없는데…',d-.34)
 elif n in ('near','another'):marker(643,335,'우리 동네 +1' if n=='near' else '옆 동네 +1',d-.07)
 elif n=='together':
  for k in range(12):
   p=lim((d-.18*k)/1.5)
   if 0<p<1:
    x=118+(k*319)%1030;y=128+(k*181)%346
    text(x+(640-x)*p**3,y-53*p+(318-y)*p**3,'+1',38,yel,sc=pop(p*4)*(1-p**4))
  if d>2.83:marker(640,328,'하나씩, 한꺼번에',d-2.83)
 elif n=='order':
  hero(82,228,'공장에 도착한 건',40,d)
  hero(82,323,'큰 주문 단 한 건',65,d-.76,yel)
 elif n=='group':
  hero(79,235,'우리도 모르게',44,d)
  hero(79,330,'아주 큰 공동구매',64,d-.44,yel)
  underline(78,392,472,d-.91,yel)
 elif n=='finish' and d>3.15:
  p=ease((d-3.15)/1.1)
  if p>0:
   put(glyph('요즘왜떠',31,yel),640,548,alpha=p)
def photo(j,d):
 a=photo_src(j['file']);x=lim(d/j['duration'])
 # single, non-repeating archive image, preserving the entire shop name
 w=int(a.width/(1.01+.052*x));h=int(w*9/16)
 if h>a.height:h=int(a.height/(1.01+.052*x));w=int(h*16/9)
 left=(a.width-w)//2;top=int((a.height-h)*(.16+.31*x if j['src']=='pcc51' else .23))
 return a.crop((left,top,left+w,top+h)).resize((W,H),Image.Resampling.BILINEAR)
@cache(4)
def photo_src(name):return Image.open(name).convert('RGB')
def overlay(j,ts):
 global draw,im
 d=ts-j['at'];n=j['name'];t=at(ts);ix=bisect.bisect_right(OLD,t)-1
 if j['type']=='animation':art(j,t,d)
 else:
  if j['type']=='photo':im=photo(j,d)
  draw=ImageDraw.Draw(im)
  footage(j,d)
 # Editorial bug. Source line stays separate from the caption.
 artlight=n in ('six','jump','fixed','hundred','thousand')
 dark=j['type']=='animation'
 if ts<D-1.45:
  a=0 if t<25.015 else 1 if t<63.285 else 2 if t<95.725 else 3 if t<147 else 4 if t<181.265 else 5
  name=['천 원 다음은?','100원의 벽','공장의 시간','한 개의 가격','절반만 팔린다면','나도 공동구매?'][a]
  box(53,36,117,38,yel,4)
  text(111.5,54.5,'요즘왜떠',22,ink)
  tx=glyph(name,19,white)
  box(167,36,tx.width/S+31,38,ink,3)
  put(tx,182,55,'lm')
  if not dark:
   s='자료화면  ·  독일 게른하임 유리공방' if j['src'] in ('glass','body','rim') else '자료 사진  ·  종각점' if n=='street' else '자료 사진  ·  명동' if n=='near' else '자료 사진' if n=='shop' else '자료화면  ·  서울 홍대' if n in ['another','who','people'] else '자료화면'
   g=glyph(s,16,white,True)
   x=1226-g.width/S-24
   box(x,39,g.width/S+24,31,ink,4)
   put(g,x+12,54,'lm')
 idx=bisect.bisect_right(capstarts,ts)-1
 if idx>=0 and ts<captions[idx]['end']:put(subs[idx],640,642)
 # Wipes lead the change, so the speaker's first syllable lands on the new visual.
 for s,kind in [(25.015,0),(43.95,1),(63.285,2),(84.005,0),(95.725,1),(101.64,0),(147.015,2),(153.79,1),(181.265,0),(199.605,2)]:
  h=ts-when(s)
  if -.30<h<.23:
   p=ease((h+.30)/.53)
   if kind==0:
    for a,c in [(0,ink),(-49,yel)]:
     x=-800+2600*p+a
     polygon([(x+115,0),(x+489,0),(x+124,720),(x-250,720)],c)
   elif kind==1:
    for i in range(11):
     x=(-.39+1.53*ease((h+.30-i*.006)/.46))*1280
     box(x,i*66,343,67,yel if i in (2,8) else ink)
   else:
    a=sin(pi*p)**2
    for y in [0,720-360*a]:box(0,y,1280,360*a,ink)
    if a>.2:box(0,360-4*a,1280,8*a,yel)
 return im
capstarts=[c['at'] for c in captions];subs=[captext(c['text']) for c in captions]
def thumbs():
 global im
 outdir=Path('frames');outdir.mkdir(exist_ok=True)
 for j in shots:
  samples=[.55]
  if j['type']=='animation':samples=[.13,.54,.9]
  if j['name'] in ['offer','margin','till','finish','pick','stop','group','price','hold','heat','refusal']:samples=[.28,.76]
  for k in samples:
   if j['type']=='clip':
    b=sp.check_output(base(j,j['ins']+(j['out']-j['ins'])*k,True))
    im=Image.frombytes('RGB',(352,198),b).resize((W,H))
   ts=j['at']+j['duration']*k
   overlay(j,ts).resize((640,360),Image.Resampling.LANCZOS).save(outdir/('%02d_%s_%s.jpg'%(j['i'],j['name'],k)),quality=90)
def render(idx):
 global im
 j=shots[idx];n=j['end']-j['start'];final=Path('parts')/(j['name']+'.mp4')
 if final.is_file():return
 dst=final.with_suffix('.tmp.mp4')
 src=sp.Popen(base(j),stdout=sp.PIPE,bufsize=W*H*3) if j['type']=='clip' else None
 encoder=sp.Popen(['ffmpeg','-nostdin','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-', '-c:v','libx264','-threads','3','-preset','medium' if j['name'] in ('more','ship','order','who','together','setup','another','people') else 'veryfast','-crf','20' if j['name'] in ('more','ship','order','who','together','setup','another','people') else '19','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-vf','scale=out_color_matrix=bt709','-y',str(dst)],stdin=sp.PIPE)
 try:
  for v in range(n):
   if src:
    b=src.stdout.read(W*H*3)
    if len(b)!=W*H*3:raise Exception((j['name'],v,n))
    im=Image.frombytes('RGB',(W,H),b)
   frame=overlay(j,(j['start']+v)/FPS)
   encoder.stdin.write(frame.tobytes())
 finally:
  encoder.stdin.close()
  if src:src.stdout.close();src.wait()
  status=encoder.wait()
 assert status==0
 dst.replace(final);print(j['name'],n,time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='preview':thumbs()
 else:
  import multiprocessing as mp
  os.makedirs('parts',exist_ok=True)
  indexes=[i for i,j in enumerate(shots) if len(sys.argv)<3 or j['name'] in sys.argv[2:]]
  with mp.Pool(3) as workers:workers.map(render,indexes,chunksize=1)
