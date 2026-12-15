"""An original visual explanation of random cards, a drawing, and album sales."""
from PIL import Image,ImageDraw
import math,bisect,functools
from math import pi,sin,cos
colors=['#7173F8','#EF5B43','#248580','#F6A629','#BC68B4','#3756AE','#895CDD','#ED6566','#127D9A','#B44548','#0D779E','#538560']
def album(f,j,t,r,c,ts,a):
 x=f.txt;B=f.rect;C=f.circ;P=f.poly;L=f.line;put=f.put
 D=f.dark;N=f.navy;W=f.white;Y=f.gold;A=f.mint;R=f.coral;G=f.paper;U=f.blue;H=f.light;V='#B6A7FF'
 k=j['src'];u=f.ease;pop=f.pop;roll=f.ramp
 def snap(b):return pop((t-b)/.31)
 def disc(x1,y,rr,turn):
  # foil reflections travel at the angular rate of the disc
  for m in range(96):
   theta=m*pi/48;b=theta+.074;q=theta-turn
   col=tuple(round(164+60*cos(q*3+c)+20*sin(q*6.0)) for c in (0,2.1,4.4))
   P([(x1,y),(x1+rr*cos(theta),y+rr*sin(theta)),(x1+rr*cos(b),y+rr*sin(b))],col)
  C(x1,y,rr,None,W,2);C(x1,y,.29*rr,N,W,2);C(x1,y,.14*rr,G)
 def albumcase(xx,yy,w,i=0):
  if w<2:return
  cc=colors[i%12];X=xx-w/2;Z=yy-w/2
  B(X+6,Z+8,w,w,'#051023',2);B(X,Z,w,w,cc,3)
  B(X,Z,w*.08,w,'#10172C',1);L([(X+.12*w,Z),(X+.12*w,Z+w)],W,1)
  for m in range(5):
   C(xx+w*.05,yy,.11*w+m*.045*w,None,G if m%2 else W,max(1,w*.012))
  if w>=70:x(xx+w*.05,yy,f'{i+1:02}',max(12,round(w*.12)),W,s=1)
 def card(xx,y,w,i,hidden=False):
  if w<3:return
  h=w*1.4;z=y-h/2;q=xx-w/2
  B(q+7,z+9,w,h,'#070C19',.07*w);B(q,z,w,h,G,.07*w)
  co=colors[i%12];B(q+.045*w,z+.045*w,w*.91,h-.09*w,co,.06*w)
  if hidden:
   for m in range(6):C(xx,y,.10*w+.045*w*m,None,W,1.4)
   x(xx,y,'?',round(w*.28),W)
  else:
   C(xx+w*.18,y-.31*w,.085*w,Y)
   P([(xx-.45*w,y+.23*w),(xx-.08*w,y-.15*w),(xx+.23*w,y+.2*w),(xx+.45*w,y-.1*w),(xx+.45*w,y+.4*w),(xx-.45*w,y+.4*w)],N)
   B(q+.045*w,y+.31*w,.91*w,.337*w,G)
   x(xx,y+.483*w,'ABCD'[i%4],max(11,round(w*.16)),D)
 def person(xx,y,w,clr):
  C(xx,y-19*w,w*14,clr);B(xx-25*w,y,50*w,29*w,clr,12*w)
 def ticket(xx,y,num,scale=1):
  w=378*scale;h=154*scale;z=xx-w/2;q=y-h/2
  B(z+7,q+9,w,h,'#060C1A',9);B(z,q,w,h,G,9)
  for i in range(8):B(z+.765*w,q+5+i*h/8,2,10*scale,D,1)
  C(z,y,h*.067,D);C(z+w,y,h*.067,D)
  x(z+w*.38,y-.18*h,'응모 번호 예시',20,U,s=scale)
  x(z+w*.38,y+h*.13,num,30,D,s=scale)
  for i in range(15):B(z+w*.807+i*w*.01,y-.29*h,(1+i%3)*scale,h*.58,D)
 def group(xx,y,n):
  for m in range(n):
   q=m%7;z=m//7;person(xx+q*42,y+z*44,.56,A if m%3==1 else V)
 def heading(st,tag=''):
  x(640,149,st,46,W,sw=1)
  if tag:x(640,555,tag,23,H)
 if j['type']=='motion':
  if k=='#unwrap':
   albumcase(640,341,424,4)
   p=u(r);m=418*(1-p)
   if m>0:
    P([(431,127),(431+m,127),(431+m*.87,553),(431,553)],'#6675A2')
    L([(431+m,127),(431+m*.87,553)],W,7)
    for i in range(5):L([(431+m*(.55+.07*i),127),(431+m*(.11+.08*i),552)],'#93A4BF',2)
   x(976,320,'첫 개봉',38,Y)
  elif k=='#slide':
   # A photo peeks out of a bound insert.
   B(225,152,835,393,'#303452',11)
   card(788,341-89*u(r),179,2,True)
   B(238,175,378,347,G,4);B(625,224,422,296,'#E1DED8',6)
   for i in range(8):B(288,242+i*26,276-i%3*35,5,'#B5BCBA',3)
   for i in range(9):B(608,235+i*29,28,6,D,3)
   x(823,371,'잠깐!',59,D,s=snap(.69))
  elif k=='#flip':
   for n in range(3):
    p=pop((t-.08*n)/.54)
    card(640+234*(n-1)*p,366+18*sin(t*4+n),171 if n!=1 else 204,n,True)
   x(640,143,'어떤 사진일까?',46,Y,s=snap(.11))
  elif k=='#cover':
   disc(324+178*roll(r),359,173,t*.78);albumcase(326,353,357,6)
   x(744,262,'스트레이 키즈',34,A,'lm')
   x(737,364,'SUIATSU',77,W,'lm',sw=2);x(744,452,'일본 미니앨범',29,W,'lm')
   B(743,423,365*u(r),7,Y);x(320,575,'구성 설명용 그래픽',20,H)
  elif k in ('#first','#sum'):
   n=k=='#sum';heading('일본에서 몇 장 팔렸을까?','Billboard JAPAN   /   Top Albums Sales')
   p=1 if n else u(t/2.5);q=u(t/1.47) if n else 0
   x(154,255,'2026.11.23 – 11.29',24,W,'lm');x(1114,252,'942,832장',35,A,'rm')
   B(153,286,961,34,N,4);B(153,286,926*p,34,A,4)
   if n:
    x(154,372,'11.30 – 12.06',24,W,'lm')
    x(1114,372,'+ 36,112장',32,Y,'rm',s=snap(.16))
    B(153,403,961,19,N,3);B(153,403,35.5*q,19,Y,3)
    if t>1.24:x(640,482,'합계  978,944장',53,Y,s=snap(1.24))
   else:
    for m in range(12):
     if t>m*.14:B(214+72*m,435-88*p,54,88*p,colors[m],5)
    x(640,504,'첫 주에만 94만 장',31,Y,s=snap(1.78))
  elif k=='#buyers':
   x(107,225,'두 주 판매량',30,A,'lm');x(100,319,'약 98만 장',69,W,'lm',sw=1)
   x(100,445,'구매자도 98만 명?',45,Y,'lm',s=snap(.87))
   for n in range(42):
    v=u((t-n*.065)/.48)
    if v>0:person(719+65*(n%7),198+62*(n//7)+17*(1-v),.84*v,A if n%2 else V)
   if t>2.3:
    C(918,343,105+6*sin(t*2),Y);x(918,346,'?',105,D)
  elif k=='#cases':
   heading('같은 앨범인데 표지가 다르다','표지와 색은 이해를 돕기 위한 예시')
   for i in range(3):
    p=snap(.57*i);albumcase(313+329*i,371-29*sin(t*1.8-.9*i),231*p,i+2)
  elif k=='#twelve':
   for i in range(12):
    p=snap(.112*i);u1=u((t-2.1-i*.07)/.45) if i<8 else 0
    xx=176+i%4*137;yy=211+i//4*143
    albumcase(xx,yy,107*p,i)
    if u1>0:B(xx-59,yy-58,123,123,None,4,Y,4*u1)
   x(810,183,'발매 형태',32,A,'lm')
   x(802,283,'12종',83,W,'lm',s=snap(.34))
   if t>2.4:
    x(810,394,'그중 멤버별',31,W,'lm')
    x(805,486,'8종',76,Y,'lm',s=snap(2.62))
   x(810,561,'일본 공식 발매 안내',20,H,'lm')
  elif k=='#pick':
   heading('좋아하는 멤버가 두 명이라면?')
   for z in range(2):
    p=sin(t*2.7+z*pi);albumcase(429+422*z,360-15*p,252+18*p,[1,7][z])
    if p>0:C(539+422*z,248-15*p,28,Y);x(539+422*z,249-15*p,'✓',29,D)
   x(640,546,'어느 쪽을 고를까?',31,Y)
  elif k in ('#four','#two','#open'):
   heading('멤버별 버전의 첫 출고분' if k=='#four' else '4종 중 무작위 2장' if k=='#two' else '열어 봐야 아는 두 장','사진은 조합 설명용 예시')
   if k!='#open':
    for i in range(4):
     pick=i in (0,2);rr=u((t-.22)/1.34) if k=='#two' else 0
     yy=364+rr*(-10 if pick else 525)
     xx=(302+i*226)*(1-rr)+(487+i*153)*rr
     card(xx,yy+9*sin(3*t+i),162*snap(i*.19 if k=='#four' else -.4),i,k=='#four')
   else:
    for i in range(2):
     v=f.lim((t-.78*i-.26)/1.15);w=max(4,188*abs(cos(pi*v)))
     card(490+300*i,350+13*sin(t*3+i),w,[1,3][i],v<.5)
  elif k=='#serial':
   ticket(640,324,'EX  •  07  •  42',1.5+.13*roll(r))
   x(640,513,'작은 종이에 찍힌 번호',33,Y,s=snap(.25))
  elif k=='#places':
   heading('개인 하이터치 행사','일본 공식 행사 안내  ·  두 장소 합계')
   for i in range(2):
    group(199+i*623,257,21);x(324+i*623,384,'첫 번째 장소' if not i else '두 번째 장소',26)
   x(640,294,'+',67,Y)
   x(640,477,'총 10,400명 추첨',61,Y,s=snap(1.74),sw=1)
  elif k=='#draw':
   for i in range(9):
    xx=(160*i+260*r)%1420-68;yy=361+58*sin(i+5*t)
    ticket(xx,yy,'EX  ·  0'+str(i),.42)
   B(466,258,354,195,Y,18);x(643,355,'추첨',86,D,sw=1)
  elif k in ('#again','#copy'):
   heading('다른 번호가 있다면?' if k=='#again' else '대상 앨범 한 장을 더 열면','행사별 응모 조건을 따릅니다')
   if k=='#again':
    ticket(397,332,'예시 번호 1');ticket(875,414-105*roll(r),'예시 번호 2')
    x(640,470,'한 번 더 응모 가능',37,Y,s=snap(.47))
   else:
    for i in range(2):
     v=u((t-i*1.09)/.75);xx=438+i*434
     if v>0:
      albumcase(xx,359,210*v,3)
      if v>.6:ticket(xx,437+40*u((t-.78-i*1.2)),f'기회 {i+1}',.73)
  elif k=='#odds':
   x(640,177,'당첨 확률도 알 수 있을까?',44,W)
   x(640,334,'10,400명   ÷   978,944장',60,W)
   v=roll((t-.6)/.68)
   L([(229,390),(229+818*v,390-110*v)],R,12)
   x(640,485,'실제 응모 건수가 필요해요',42,Y,s=snap(1.12))
  elif k in ('#eight','#one','#equal'):
   heading({'#eight':'여덟 명이 한 장씩 산 경우','#one':'한 명이 여덟 버전을 모은 경우','#equal':'판매 차트에 찍히는 숫자'}[k],'구매 방식이 다른 두 가지 예시')
   if k=='#equal':
    for i in range(2):
     x(340+599*i,288,['8명 × 1장','1명 × 8장'][i],38)
     x(340+599*i,412,'8장',83,Y,s=snap(.2*i))
    x(640,375,'=',73,A)
   else:
    for i in range(8):
     xx=184+i*130
     if k=='#eight':person(xx,265,1.07,A)
     q=snap(i*.123);albumcase(xx,404-10*sin(4*t+i/2),99*q,i if k=='#one' else 2)
    if k=='#one':person(640,251,1.28,Y)
  elif k=='#receipt':
   B(164,131,526,432,G,6)
   x(221,202,'판매 집계',30,D,'lm');L([(217,252),(632,252)],N,2)
   for z,(key,v) in enumerate([('판매량','978,944장'),('구매자 수','알 수 없음'),('한 사람당 구매량','알 수 없음')]):
    if t<z*.43:continue
    x(218,313+z*83,key,24,D,'lm');x(635,313+z*83,v,27,U if not z else '#AC3D2D','rm',s=snap(z*.43))
   x(780,316,'구매 인원은',45,W,'lm')
   x(780,409,'따로 집계해야 해요',37,Y,'lm',s=snap(1.2))
  elif k in ('#japan','#disc'):
   disc(340,344,204,t*.87)
   if k=='#disc':
    val=u(t/1.31);f.draw.arc((f.R(119),f.R(123),f.R(561),f.R(565)),-90,-90+360*.42*val,Y,28)
    x(692,236,'CD의 금액 비중',38,W,'lm')
    x(684,365,'약 42%',96,Y,'lm',s=snap(.63),sw=1)
   else:
    x(685,252,'2025년',41,A,'lm');x(678,353,'일본 음악 시장',57,W,'lm',sw=1)
   x(689,482,'음악 소프트 + 디지털 합계',27,W,'lm');x(689,538,'자료  일본레코드협회 추산',22,H,'lm')
  elif k=='#memory':
   # A photograph develops, with the day of the exchange written under it.
   B(173,105,366,479,G,6);B(195,128,322,351,'#6E66CC',3)
   C(396,260-32*u(r),76,'#FFB276')
   for z in range(3):
    ps=[(195,477)]+[(195+2*i,330+39*z+30*sin(i*.037+z*.8+1.8*r)) for i in range(162)]+[(517,477)]
    P(ps,['#78599E','#334A8C','#142541'][z])
   x(355,533,'같이 들었던 날',30,D,s=snap(.6))
   x(637,282,'노래를 꺼내면',42,W,'lm')
   x(632,372,'그날도 함께',61,Y,'lm',s=snap(.56),sw=1)
   if t>2.05:x(639,478,'요즘왜떠',26,W,'lm',a=u((t-2.05)/.45))
  else:raise ValueError(k)
  # Track the focus from the evidence to the result.
  p=.062*r+.018*sin(r*pi);xx=.39+.27*r
  region=(round(1920*p*xx),round(1080*p*.44),1920-round(1920*p*(1-xx)),1080-round(1080*p*.56))
  f.im=f.im.resize((1920,1080),Image.Resampling.BILINEAR,box=region);f.draw=ImageDraw.Draw(f.im)
 else:
  ov=f.shade(True,False);f.im.paste(ov,(0,0),ov)
  name='AI 재현' if k.startswith('A') else '자료 사진' if j['type']=='photo' else '연출 예시  ·  자료 영상'
  f.chip(1228,59,name,17,N,W,'rm')
  if j['label']:f.chip(74,513,j['label'],27,Y,D,'lm',snap(-.1))
  if j['i']==1:f.chip(78,339,'앨범이 왔다!',48,Y,D,'lm',.96+.04*roll(t/.27))
  if k=='cd4':
   f.chip(105,258,'같은 음원',33,Y,D,'lm',snap(.37))
   for q in range(42):
    v=7+(28+24*sin(q*.52+t*5)**2)*(.4+.6*cos(q*.68+6*t)**2)
    B(110+11*q,377-v,7,2*v,Y,3)
  if k=='print8':
   for id,st in enumerate(['사진을 갖고 싶어서','다른 행사에 가려고']):
    z=snap(.07+1.05*id)
    if z>.01:f.chip(84+27*t,278+id*104,st,33,Y if not id else A,D,'lm',z)

 ch=bisect.bisect_right([z['time'] for z in a['chapters']],ts+.02)-1
 if k!='#memory':
  f.chip(51,57,'요즘왜떠',21,Y,D,'lm')
  f.chip(172,57,['98만 장의 의미','열두 가지 앨범','번호 한 장의 쓸모','남는 건 뭘까?'][max(ch,0)],19,N,W,'lm')
 if c:put(f.sub(c['text'],True),640,641)

