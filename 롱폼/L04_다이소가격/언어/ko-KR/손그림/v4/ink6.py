"""요즘왜떠 | 왜콩과 덥석. 손으로 그린 윤곽과 움직이는 표정. 좌표는 540x960. (L06 v1 ink6.py 복사본, L04 v4에서 크기가 0이거나 뒤집힌 상자를 건너뛰도록 수정)"""
from PIL import Image, ImageDraw, ImageFont
from math import sin,cos,pi,sqrt,atan2,hypot
from functools import lru_cache
from contextlib import contextmanager
from pathlib import Path
import os

I='#2c201e'; W='#fffdf5'; P='#fff6e2'; R='#ed4728'; Y='#ffd84a'
B='#4797cc'; C='#6acdb4'; O='#ffa555'; G='#19756d'; F='#ff7461'
def sat(v):return min(1,max(0,v))
def smooth(v):
    v=sat(v);return v*v*(3-2*v)
def pop(v):
    v=sat(v);return 1-(1-v)**3*cos(6*v)
def lerp(a,b,t):return a+(b-a)*t
def bump(v):return sin(pi*sat(v))
def begin(t,scale=2,bg=P):
    global img,d,T,S,M
    S=scale;T=t; M=(0,0,S,0);img=Image.new('RGB',(540*S,960*S),bg);d=ImageDraw.Draw(img)
def xy(x,y):
    X,Y,a,b=M;return (X+x*a-y*b,Y+y*a+x*b)
@contextmanager
def at(x=0,y=0,s=1,a=0):
    global M
    old=M; u,v=xy(x,y);a*=pi/180; k,l=old[2:];M=(u,v,s*(k*cos(a)-l*sin(a)),s*(k*sin(a)+l*cos(a)))
    yield
    M=old
def scale():return hypot(*M[2:])
def line(ps,w=4,col=I,closed=False):
    if not w:return
    p=[xy(*z) for z in ps]
    if closed:p.append(p[0])
    wd=max(1,round(w*scale()));r=wd/2
    d.line(p,fill=col,width=wd,joint='curve')
    if not closed:
        for x,y in (p[0],p[-1]):d.ellipse((x-r,y-r,x+r,y+r),fill=col)
def poly(ps,fill,w=4,ink=I):
    d.polygon([xy(*z) for z in ps],fill)
    if w:line(ps,w,ink,True)
def curve(ps,w=4,col=I,fill=None):
    path=[];n=len(ps);cl=fill is not None
    for i in range(n if cl else n-1):
        a=ps[i-1] if cl or i else ps[0];b=ps[i];c=ps[(i+1)%n];e=ps[(i+2)%n] if cl or i+2<n else c
        for j in range(8):
            t=j/8;t2=t*t;t3=t2*t
            path.append(tuple((2*y+(z-x)*t+(2*x-5*y+4*z-h)*t2+(3*(y-z)+h-x)*t3)/2 for x,y,z,h in zip(a,b,c,e)))
    if cl:poly(path,fill,w,col)
    else:line(path+[ps[-1]],w,col)
def el(x,y,rx,ry,fill,w=3.7,ink=I):
    if min(rx,ry)<=0:return
    if abs(M[3])<.02 or rx==ry:
        u,v=xy(x,y);a=rx*scale();b=ry*scale();ww=round(w*scale());q=ww/2
        d.ellipse((u-a-q,v-b-q,u+a+q,v+b+q),fill=fill,outline=ink if w else None,width=ww)
    else:poly([(x+rx*cos(i*pi/20),y+ry*sin(i*pi/20)) for i in range(40)],fill,w,ink)
def box(x,y,w,h,fill,r=9,b=3.6,ink=I):
    if abs(M[3])<.01:
        (a1,b1),(a2,b2)=xy(x,y),xy(x+w,y+h)
        if abs(a2-a1)<1 or abs(b2-b1)<1:return
        d.rounded_rectangle([(min(a1,a2),min(b1,b2)),(max(a1,a2),max(b1,b2))],radius=round(r*scale()),fill=fill,outline=ink,width=round(b*scale()))
    else:
        r=min(r,w/2,h/2)
        poly([(cx+r*cos((k+j/5)*pi/2),cy+r*sin((k+j/5)*pi/2)) for k,(cx,cy) in enumerate([(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r),(x+w-r,y+r)]) for j in range(6)],fill,b,ink)
@lru_cache(100)
def font(sz,hand):return ImageFont.truetype(str(Path(os.getenv('INK_FONTS','.'))/('Gaegu-Bold.ttf' if hand else 'Jua-Regular.ttf')),max(5,sz))
def txt(x,y,s,sz=32,col=I,mw=450,hand=False,outline=0,edge=W):
    s=str(s);f=font(round(sz*scale()),hand);tw=f.getlength(s)
    if tw>mw*scale():f=font(int(f.size*mw*scale()/tw),hand)
    u,v=xy(x,y);l,t,r,b=f.getbbox(s)
    d.text((u-(l+r)*.5,v-(t+b)*.5),s,font=f,fill=col,stroke_width=round(scale()*outline),stroke_fill=edge)
def rays(t,c1='#fff3bf',c2='#ffe697',x=270,y=510,n=15):
    d.rectangle((0,0,img.width,img.height),fill=c1)
    for i in range(n):
        a=i*pi*2/n+t*.055
        poly([(x,y),(x+880*cos(a),y+880*sin(a)),(x+880*cos(a+pi/n),y+880*sin(a+pi/n))],c2,0)
def spark(x,y,s=14,c=Y):
    s*=.88+.16*sin(T*8+x+y)
    poly([(x+cos(i*pi/4)*s*(.32 if i%2 else 1),y+sin(i*pi/4)*s*(.32 if i%2 else 1)*1.23) for i in range(8)],c,2.4)
def heart(x,y,s=1):
    with at(x,y,s,-12+6*sin(T*5)):
        curve([(0,-6),(-10,-14),(-23,-8),(-20,5),(-1,22),(21,2),(20,-11),(10,-15)],3,I,F)
        line([(-16,-3),(-13,-7)],3,W)
def glints(t):
    for x,y in [(69,372),(415,306),(470,450),(74,638),(429,658)]:spark(x,y,12+4*cos(x+t*7),W)
def header(a,b,c=R,sz=59):
    txt(265,130,a,42,I,455,True,3.4)
    txt(265,207,b,sz,c,466,False,5)
    curve([(132,251),(262,245),(389,251)],6,Y)
def note(s,x,y,size=33,mw=330,col=I):
    txt(x,y,s,size,col,mw,True,3.2)
def streak(x,y,a=0,s=1):
    with at(x,y,s,a):
        for i in [-1,0,1]:line([(12,i*12),(32-(4 if i else 0),i*24)],4)
def floor(y=681,fill='#efc493'):
    poly([(-5,y),(550,y+1),(550,980),(-5,980)],fill,0)
    curve([(-4,y),(155,y+1),(336,y-1),(548,y+1)],4)
    for i in range(12):
        x=((i*179)%531);v=y+17+(i*39)%201
        line([(x,v),(x+23,v+.7)],2,'#daa87a' if fill=='#efc493' else '#f9dfbd')
def shadow(x,y,rx=96,ry=11):el(x,y,rx,ry,'#dca777',0)
def paw(x,y,r=22,col=W):
    el(x,y,r,r*.92,col,3.8)
speech=0
def face(x,y,mood,t,cat=False,tilt=0,look=0):
    with at(x,y,1,tilt):
        skin='#ffb665' if cat else W
        if cat:
            curve([(-112,12),(-104,-39),(-90,-90),(-46,-67),(0,-74),(50,-68),(91,-93),(103,-34),(116,20),(101,61),(0,76),(-100,60)],4.6,I,skin)
            for h in [-1,1]:
                poly([(h*70,-64),(h*87,-80),(h*94,-46)],'#fb8860',0)
                for v in [0,16]:line([(h*109,v),(h*94,v+4)],5,'#e88937')
            for h in [-21,0,21]:line([(h,-67),(h-4,-50)],6,'#e88937')
        else:
            curve([(-120,43),(-104,5),(-84,-47),(-44,-77),(6,-83),(60,-70),(91,-33),(106,7),(121,44),(95,63),(30,72),(-49,70),(-102,60)],4.6,I,skin)
            for i in [-1,0,1]:curve([(0,-82),(i*12-3,-99),(i*28-3,-110+abs(i)*7)],4)
        for side in [-1,1]:
            u=side*43;el(side*76,32,17,8,'#ffab91' if not cat else '#fc865d',0)
            if mood in ('sleep','sigh','sad'):
                curve([(u-11,8),(u,12),(u+11,8)],4)
                if mood=='sad':line([(u-side*6,-11),(u+side*13,-2)],3.5)
                if mood=='sleep':curve([(u-17,16),(u,20),(u+17,16)],5,'#b37a78')
            elif mood=='joy' or (t+.64*cat)%3.15<.125 and t>.14:
                curve([(u-14,13),(u,1),(u+13,12)],5)
            elif mood=='star':
                el(u,6,22,24,I,0)
                poly([(u-3+cos(j*pi/4)*(5 if j%2 else 13),4+sin(j*pi/4)*(5 if j%2 else 16)) for j in range(8)],W,0)
                el(u+10,17,3.2,3.2,W,0)
            elif mood=='panic':
                el(u,7,16,19,W,3.4);el(u+look,6,4,6,I,0)
                line([(u+side*12,-24),(u-side*8,-17)],3.7)
            elif mood=='squint':line([(u-10*side,-4),(u+10*side,8),(u-10*side,17)],5)
            else:
                el(u+look,10,5,8,I,0)
                if mood=='huh':line([(u-7,-15+side*6),(u+7,-16+side*6)],3.5)
        if speech>.12:
            ry=3+12*speech
            el(0,33,9+5*speech,ry,I,0)
            if ry>8:el(0,33+ry*.51,6*speech,ry*.27,'#ff8973',0)
        elif mood in ['huh','panic']:el(0,31,7,6+1.5*sin(t*13),I,0)
        elif mood in ['joy','star']:
            curve([(-16,27),(0,30),(16,26),(11,45),(0,51),(-11,45)],3,I,'#cf4938')
            el(0,42,9,5,'#ff9c92',0)
        elif mood in ('squint','sad','sleep'):line([(-12,35),(0,30),(12,35)],3)
        else:curve([(-15,27),(-9,33),(0,29),(8,33),(15,27)],3.2)
        if mood=='panic':
            curve([(87,-55),(78,-33),(81,-24),(92,-23),(96,-30)],2.8,I,'#92dbee')
def hero(x,y,s=1,m='star',cat=False,tilt=0,arms=None,walk=0,look=0):
    t=T;sy=sin(t*5+cat*2);body=C if cat else F
    with at(x,y+sy*2*s,s):
        if cat:
            sw=sin(3*t)
            path=[(56,136),(110,123),(119+sw*9,86),(146+sw*12,71+sw*14)]
            curve(path,30);curve(path,22,'#ffb665')
            for j in [1,2]:el(*path[j],5,8,'#e88937',0)
        for side in [-1,1]:
            with at(side*39,157+side*walk*7,1,side*walk*16):
                box(-25,-24,51,56,W,17,4)
        curve([(-65,43),(-81,85),(-84,146),(0,159),(84,146),(80,83),(60,46)],4.5,I,body)
        if not cat:
            for k in [91,122]:curve([(-79,k),(0,k+10),(78,k+1)],9,P)
        if arms is None: arms=((-78,106),(77,105))
        for side,(u,v) in zip([-1,1],arms):
            path=[(side*62,94),(side*78+(u-side*65)*.55,(v+109)*.5),(u,v)]
            curve(path,31);curve(path,23,body)
        face(0,0,m,t,cat,tilt+1.9*sy,look)
        for u,v in arms:paw(u,v,21,'#ffca8d' if cat else W)
def awning(name,t,col=G,y=310):
    box(27,y,479,345,'#bee6e7',11,4)
    for x in [59,201,341]:
        box(x,y+37,125,279,'#d6f1ee',3,3)
        for h in [72,152,228]:
            for i in range(4):
                a=x+10+26*i;z=y+h+27
                box(a,z-35-i%2*9,20,39+i%2*9,[F,Y,B,W][(i+h//8)%4],4,2)
            box(x+1,z,122,9,W,2,2)
    for j in range(10):box(21+j*49,y-10,52,62,col if j%2==0 else W,15,3)
    box(122,y-52,286,66,W,15,4)
    txt(264,y-20,name,38,col,250)
def phone(x,y,s,t,body='#d4eff7',angle=0):
    with at(x,y,s,angle):
        box(-95,-148,190,299,I,26)
        box(-87,-139,174,279,body,19,3)
        box(-26,-133,52,11,I,6,0)
        line([(-21,130),(21,130)],4)
def caption(s):
    if not s:return
    txt(252,765,s,36,I,451,False,4,W)
