"""L06 • red envelope, two characters and a winter night. 960 x 540 logical stage."""
import ink6 as k
from ink6 import *
import json,sys,subprocess,bisect,math,time
from functools import lru_cache
D=json.loads(Path('timing.json').read_text('utf8'))
starts=[z[0] for z in D['cue']]+[D['frames']/12]
navy='#222341';plum='#623a83';lil='#bd9beb';berry='#d13a53';sea='#106458';melon='#ff958b'
ice='#d7edf5';blue='#405698';peach='#ffd5ad';rose='#ffe0d2';paper='#fff5db'; oak='#c97a4d'
def bg(c):k.d.rectangle((0,0,k.img.width,k.img.height),c)
def page(c=paper,grid=False):
    bg(c)
    if grid:
        for y in range(24,540,37):line([(0,y),(960,y)],1,'#eddabe')
        line([(71,0),(71,540)],2,'#f5ada1')
def label(x,y,s,col=I,h=34,mw=560,hw=False):txt(x,y,s,h,col,mw,hw)
def comic(x,y,s,h=43,c=I,mw=420):txt(x,y,s,h,c,mw,True,3.3,W)
def tag(x,y,s,w=144,c=navy,fg=W,h=23):
    box(x-w/2,y-19,w,38,c,16,0);label(x,y,s,fg,h,w-18)
def bubble(x,y,s,w=274,h=77,c=W,fg=I,side=1,size=34,gain=1):
    if gain<.04:return
    with at(x,y,gain):
        box(-w/2+3,-h/2+6,w,h,'#d89a7e',20,0)
        box(-w/2,-h/2,w,h,c,20,3)
        if side:
            xx=side*w*.27
            poly([(xx-14,h*.5-4),(xx+side*21,h*.5+20),(xx+15,h*.5-4)],c,0)
            line([(xx-14,h*.5-1),(xx+side*21,h*.5+19),(xx+15,h*.5-1)],3)
        label(0,0,s,fg,size,w-27)
def ping(x,y,z=1):
    with at(x,y,z,6*sin(T*6)):
        box(-36,-25,75,53,berry,18,3)
        poly([(-14,23),(-11,37),(-1,24)],berry,0);line([(-14,26),(-11,37),(-1,26)],3)
        with at(0,-2,.70):curve([(0,-6),(-10,-14),(-23,-8),(-20,5),(-1,22),(21,2),(20,-11),(10,-15)],1,W,W)
def starfield(bgcol=navy):
    bg(bgcol)
    for j in range(42):
        x=(j*117.3)%962;y=(j*191+11*T)%546
        if j%4==0:spark(x,y,6+2*sin(T*3+j),'#ffd58b')
        else:el(x,y,1.8,1.8,'#ffdaba',0)
def coin(x,y,r=38):
    el(x,y+3,r,r,'#d89032',3);el(x,y,r,r,Y,3);el(x,y,r*.81,r*.81,None,1.8,'#e99921')
    with at(x,y,r/32):line([(-16,-11),(-8,12),(0,-12),(8,12),(16,-11)],4);line([(-18,-2),(18,-2)],3)
def orb(x,y,s=1):
    with at(x,y,s):
        el(0,55,73,13,'#412f59',0)
        el(0,-6,65,65,'#8051b8',4);el(-5,-11,57,56,lil,0);el(-12,-14,42,42,'#e8c5ff',0)
        curve([(-48,-21),(-40,-36),(-26,-46)],7,W)
        box(-45,42,90,13,Y,8,3);box(-57,53,114,16,O,7,3)
        spark(18,-12+6*sin(T*4),20,W);spark(-19,19,10,Y);spark(65,-56,12,Y)
def envelope(x,y,s=1,a=0,col=W):
    with at(x,y,s,a):
        box(-64,-40,128,80,col,10,4)
        line([(-59,33),(0,-8),(59,33)],2.3,'#c27970')
        poly([(-61,-34),(0,10),(61,-34)],col,0)
        line([(-61,-35),(0,10),(61,-35)],3)
        heart(0,7,.67)
def handset(x,y,z=1,ang=0,c=navy):
    with at(x,y,z,ang):
        box(-55,-85,110,175,I,20,3);box(-51,-80,102,165,c,18,2)
        box(-42,-70,43,41,'#38283e',8,2)
        for u,v in [(-31,-61),(-12,-41),(-31,-41)]:el(u,v,7,7,blue,2);el(u-2,v-2,2,2,W,0)
        el(-12,-61,4,4,Y,0);heart(0,8,.68)
def mug(x,y,z=1,c=W):
    with at(x,y,z):
        el(32,-16,16,13,None,6);box(-30,-39,63,53,c,12,3)
        el(1,-37,30,7,oak,3);heart(0,-14,.44)
        for j in [0,1]:
            a=j*19-8;curve([(a,-54),(a+4*sin(T*5),-64),(a-4,-73),(a+2*sin(T*4),-83)],2.6,'#fffdfa')
def city(x,y,w,h):
    box(x,y,w,h,'#323462',5,3)
    el(x+w*.72,y+h*.29,28,28,'#ffe395',0);el(x+w*.72-10,y+h*.29-8,26,26,'#323462',0)
    for i in range(10):
        a=x+i*w/10;b=h*(.22+.27*abs(sin(i*13+3)))
        box(a,y+h-b,w/10+1,b,navy if i%3 else '#4b507a',1,0)
        for r in range(1,5):
            if b<r*15:continue
            if i%3==r%4:continue
            for u in [.24,.61]:box(a+w/10*u,y+h-15*r,5,7,'#ffc071' if (i+r)%2 else '#909bd2',1,0)
    for i in range(33):
        a=x+6+((i*17.83+T*7)%(w-12));b=y+5+((i*33+T*(7+i%9))%(h-10))
        el(a,b,1.4+i%3*.48,1.4+i%3*.48,ice,0)
def room(dim=False):
    bg('#c19583' if dim else '#ffe2bc')
    for j in range(29):line([(j*39,0),(j*39-1,400)],1.2,'#aa807a' if dim else '#f9d1ae')
    box(299,-9,365,267,oak,10,4);city(310,1,343,242)
    box(474,1,12,244,'#f3c994',1,2.8);box(292,238,385,19,'#ffce8e',6,3)
    for u in [303,604]:
        for i in range(3):
            x=u+18*i
            curve([(x,-20),(x-4,178),(x-7,232),(x+20,234),(x+23,194),(x+20,-20)],2.5,I,['#ee9381','#ffb396','#f68c76'][i])
    box(44,91,130,119,W,13,3);box(44,91,130,32,F,10,3)
    for i in [68,145]:line([(i,81),(i,101)],5)
    label(109,109,'12월',W,20);label(109,163,'31',berry,60);label(109,192,'목요일',I,16)
    line([(817,0),(817,77)],4)
    el(817,122,28,28,Y,3);curve([(746,118),(784,66),(817,58),(850,66),(888,118)],3,I,G)
    for i in range(6):
        x=732+i*24;y=255-8*(i%3);box(x,y,22,72+i%3*8,[C,berry,Y,W,lil,B][i],4,2.4);line([(x+5,y+12),(x+17,y+12)],2)
    box(697,324,210,21,oak,5,3)
    for i in range(3):box(0,373+i*61,960,75,'#fac58c',0,1.4,'#dd985c')
    box(77,281,808,167,'#da7765',50,4)
    for j in [101,480]:box(j,294,377,131,'#f5a17c',40,3)
    for j in [24,810]:box(j,345,126,123,'#ffbd8d',42,4)
    box(99,414,770,61,'#ea8f6e',18,3)
def table():
    el(480,533,437,117,'#c46c46',4)
    el(480,519,441,113,'#f9ca90',4)
    for x in [240,691,620,348]:line([(x,440+x%28),(x+53,440+x%28)],2,'#d59561')
    mug(190,438,.85,C);mug(754,438,.82,W)
    el(473,455,78,19,W,3)
    for j in [0,1,2]:
        a=442+j*31;b=440-j%2*15;el(a,b,21,18,O,2.6);line([(a,b-16),(a-5,b-21)],4,G)
def cast(x,y,s,cat,m='ok',pose='rest',look=0,ang=0,speak=False):
    sy=sin(T*4.9+2*cat);a=sy*4;h=sin(T*7)
    arms=((-74,107+a),(73,107-a));walk=0
    if pose=='read':arms=((-41,113+a),(39,110+3*h))
    if pose=='ask':arms=((-90,72+a),(112,65+9*h))
    if pose=='point':arms=((-68,103),(137,57+10*h))
    if pose=='worry':arms=((-92,47+a),(92,47-a))
    if pose=='cry':arms=((-64,25+a),(64,25-a))
    if pose=='call':arms=((-91,39+a),(63,101-a))
    if pose=='hug':arms=((-26,91+sy),(27,95+sy))
    if pose=='show':arms=((-108,75+a),(65,102))
    if pose=='run':arms=((-98,99+18*h),(110,82-18*h));walk=sin(T*9)
    if pose=='wow':arms=((-126,26+a),(125,24-a))
    k.speech=amp if speak else 0
    hero(x,y,s,m,cat,ang,arms,walk,look)
    k.speech=0
    with at(x,y+s*2*sy,s):
        if pose=='read':
            handset(0,93+a,.50,-6+3*h,blue if cat else berry)
            paw(-28,111+a,15,peach if cat else W);paw(27,109+4*h,15,peach if cat else W)
        if pose=='show':
            phone(-114,35+a,.43,T,'#ffcbea',-10)
            heart(-114,31+a,.94);paw(-92,75+a,15,peach)
        if pose=='call':
            handset(-98,17+a,.59,-14,blue);paw(-111,46+a,19,peach if cat else W)
        if pose=='hug':heart(1,89,.9)
        if m=='sad' and cat:
            for i in [-1,1]:
                el(i*51,19+9*(1+sin(T*3)),4,7,'#88cfee',1.3)
def duo(left='huh',right='ok',lp='ask',rp='read',who='',zoom=0,dim=False):
    with at(-480*zoom,-220*zoom,1+zoom):
        room(dim)
        cast(302,214,1.27,False,left,lp,7,4+3*sin(T*3),who=='b')
        cast(642,212,1.28,True,right,rp,-5,-4+2*sin(T*2.5),who=='c')
        table()
def close(cat,m,pose,look=0,tilt=0,speak=False,side=0,zoom=1):
    x=480+side*195;z=1.96*zoom
    cast(x,222,z,cat,m,pose,look,tilt,speak)
def mom(x,y,z,talk=False):
    with at(x,y,z):
        el(0,116,87,74,'#e794ac',4)
        k.speech=amp if talk else 0;face(0,0,'ok',T,True,2*sin(T*3),5);k.speech=0
        for x1 in [-42,42]:el(x1,9,27,23,None,3)
        line([(-15,9),(15,9)],3)
        with at(-48,-78,1,-12):
            for j in range(5):el(cos(j*1.257)*14,sin(j*1.257)*14,11,11,W,2)
            el(0,0,9,9,Y,2)
        handset(100,28,.61,14,berry);paw(99,59,22,peach)
def cut(i,j):return sat((T-starts[i])/(starts[j]-starts[i]))
def dtime(i):return T-starts[i]
def pair(a,b):return smooth(cut(a,b))
def bounce(i):return max(.01,pop(dtime(i)/.45))
def eq(i):return i==N
def source(s):
    w=min(758,font(32,False).getlength(s)/2+23)
    box(938-w,16,w,28,navy,9,0);label(938-w/2,30,s,W,16,w-12)
def calendar(x,y,m,d,z=1):
    with at(x,y,z):
        box(-103,-103,211,218,'#c97e58',13,3);box(-109,-110,216,212,W,12,4)
        box(-109,-110,216,57,berry,11,4)
        for u in [-71,71]:box(u-6,-124,13,33,'#9992ae',6,3)
        label(0,-80,m,W,31,180);label(0,23,d,I,87,198)
def rowphone(x,y,s=1,col='#ffebed',head='메시지'):
    with at(x,y,s):
        box(-157,-205,314,409,navy,32,5);box(-147,-194,294,388,col,22,2)
        box(-42,-190,84,12,navy,6,0);label(0,-149,head,I,22,244)
        line([(-139,-125),(138,-125)],2,I);line([(-36,184),(36,184)],4)
def smallmark(x,y,c=G):
    line([(x-12,y),(x-2,y+11),(x+16,y-13)],6,c)
def cards(x,y,words,sel):
    for j,w in enumerate(words):
        u=y+68*j;box(x-160,u-26,320,55,Y if j==sel else W,14,3)
        label(x+19,u+1,w,I,26,256);el(x-132,u,11,11,W,2)
        if sel==j:smallmark(x-132,u,G)
def sleepcat(q):
    room(True)
    box(39,193,883,258,'#fbeda9',45,4)
    cast(374,244,1.64,True,'sleep' if q<.6 else 'panic','worry',6,-12)
    curve([(-45,375),(164,321),(380,344),(606,379),(896,339),(997,367),(990,578),(-45,579)],5,I,'#86b4cd')
    for j in range(9):spark(51+j*115,397+23*sin(j),12,W)
    handset(659,280+7*sin(T*6),1.06,14+4*sin(T*7),blue);paw(630,342,34,peach)
    for j in range(4):
        xx=770+j*35;yy=137+17*sin(T*4+j)
        line([(xx,yy),(xx-10,yy+33)],4,plum)

def first(n):
    if n==0:
        room()
        cast(302,213,1.52,True,'panic' if T<.38 else 'huh','read',6,-5,T>.42)
        p=smooth((T-1.02)/.26)
        rowphone(696,240+29*(1-smooth(T/.25)),1,ice,'새 메시지' if p<.5 else '엄마')
        if p<.5:
            envelope(693,304,1.12,-6)
            bubble(700,189,'새해 복 많이 받아',252,64,W,I,0,29)
            ping(551,104,.92+sin(T*5)*.09)
        else:
            bubble(697,218,'나 몇 시에 태어났어?',263,64,Y,I,1,26,pop((T-1.14)/.33))
            for j in range(3):el(625+17*j,314+6*sin(T*6+j),4.3,4.3,G,0)
        tag(110,35,'12월 31일 밤',174)
    elif n==1:
        page(rose);city(31,44,354,341)
        mom(230,218,1.39,True)
        bubble(649,167,'너 작년에도',309,73,W,I,-1,37,bounce(1))
        bubble(658,300,'이맘때 그거 물어봤잖아',472,79,W,I,-1,36,pop((t-.73)/.32))
        tag(95,399,'엄마',97,berry)
    elif n in [2,3,4]:
        duo('panic' if n==4 else 'huh','joy' if n==3 else 'ok','point' if n==4 else 'ask','read','c' if n==3 else 'b',.07*cut(2,5))
        if n==2:comic(467,82,'안 믿는다며?',41)
        elif n==3 and t<.46:comic(686,55,'응!',60,R)
        else:
            with at(490,90,pop((T-starts[4]+.48)/.34)):
                box(-158,-33,316,65,Y,19,4);coin(-115,0,25);label(28,0,'결제 완료',I,36)
            if n==4:streak(152,99,210)
    elif n==5:
        rays(T,paper,'#ffe69d',480,250)
        for j in range(5):
            with at(107+j*186,275+14*sin(T*4+j),.67*max(.1,pop((t-j*.18)/.4))):
                cast(0,0,1,True,['joy','huh','star','huh','ok'][j],'read',3,j*2)
        comic(480,104,'나만 그래?',58,berry)
    elif n<10:
        page(paper,True);p=pair(6,8)
        label(480,97,'점·사주 등을 믿지 않는 사람 중',navy,38,820)
        for j in range(5):
            x=128+176*j;y=256-(13*sin(j*1.5+T*4) if n<8 else 0)
            with at(x,y,max(.1,pop((dtime(6)-j*.14)/.42))):
                el(0,0,72,72,Y if j==3 and n>=8 else W,3)

                with at(0,0,.51):face(0,0,'star' if j==3 and n>=8 else 'ok',T+j*.37,j==3,4*sin(T*3+j),3)
                if n>=8 and j==3:coin(48,43,bounce(8)*31)
                elif n<8:label(0,-94,'?',berry,40+6*sin(T*5+j))
        if n<8:comic(480,392,'돈 내고 본 적 있어요?',48,I,680)
        else:
            with at(480,389,bounce(8)):
                box(-286,-36,572,72,Y,18,0);label(0,0,'5명 중 1명은 유료 이용 경험',I,44,532)
        source('한국갤럽 2026.3  |  점·사주 비신뢰자 중 20%')
    elif n<12:
        page(ice)
        cast(254,235,1.47,False,'huh','point',8,6)
        rowphone(671,241,1,W,'AI 채팅')
        bubble(671,175,'사주 좀 봐줄래?',245,61,Y,I,1,26,bounce(10))
        if n==11:
            for j in range(3):el(602+j*20,284+6*sin(T*8+j),6,6,G,0)
            tag(314,85,'무료로도?',162,G)
        else:comic(472,116,'무료',39,G)
    elif n<15:
        starfield()
        cast(252,219,1.47,True,'star' if n==14 else 'huh','read',4,-5)
        rowphone(681,235,1,'#ecdffa','AI 사주')
        orb(680,192+6*sin(T*5),.82)
        if n<14:bubble(683,341,'새해 복 많이 받아',252,56,W,I,0,25)
        else:
            bubble(680,333,'결제 완료',227,67,Y,I,0,34,bounce(14))
            coin(807,121+20*sin(T*4),38)
        if n==13:ping(424,139,1.18)
    elif n<17:
        bg('#f9bca2');rays(T,'#ffcfb8','#ffdcbc',480,227)
        envelope(480,232,2+smooth(cut(15,17))*.76,sin(T*5)*4)
        comic(480,398,'누가 보낸 거야?' if n==15 else '새해 복 많이 받아',49,I,590)
        if n==15:comic(652,91,'?',95,R)
        else:
            for j in [-1,1]:spark(480+j*237,234+23*j,24)
    elif n<22:
        page(ice if n<20 else rose)
        rowphone(294,243,1,ice if n<20 else '#ffead9','회사 단톡방  23' if n<20 else '반년 만에 온 연락')
        bubble(291,200,'새해 복 많이 받아',252,64,W,I,-1,27)
        if n<20:
            for j in range(4):
                with at(196+j*55,322,.20):face(0,0,'joy',T+j*.2,j%2,3)
            cast(688,233,1.53,True,'ok' if n<19 else 'joy','read',-4,-4)
            if n==19:
                with at(374,259,bounce(19)):box(-36,-27,90,47,Y,21,3);smallmark(-9,-3);label(27,-2,'1',I,22)
                with at(534,148,bounce(19),-13):
                    curve([(-26,-5),(-13,-17),(0,-48),(14,-43),(11,-12),(43,-10),(36,29),(-19,27)],3,I,Y);box(-44,-7,19,41,G,5,3)
            else:comic(672,80,'단체 인사',37,G)
        else:
            cast(702,238-(14*bump(u)),1.65,True,'panic','read',-7,-8)
            if n==21:
                tag(301,315,'전 연인',151,berry);comic(682,73,'… 걔?',42,R);streak(898,153,-23)
                ping(438,147,1.32)
            else:comic(301,330,'똑같은 한 줄',33)
    elif n<25:
        if n==23:
            room();close(False,'huh','ask',6,8,True,-.4);comic(758,161,'내가…?',62)
        else:
            page(rose if n==22 else paper)
            cast(244,247,1.56,True,'huh' if n==22 else 'star','read',8,7,True)
            tag(680,99,'방금' if n==22 else '작년 12월 31일',191,navy)
            bubble(657,232,'새해 복 많이 받아'+('' if n==22 else '!!'),451,90,W,I,-1,39)
            x=821+14*sin(T*3);y=245+13*cos(T*3)
            line([(x+35,y+46),(x+91,y+107)],22);line([(x+36,y+46),(x+91,y+107)],12,oak)
            el(x,y,65,65,'#fffbea',6);label(x,y,'?' if n==22 else '!!',R,68)
            if n==24:comic(653,381,'느낌표가 두 개였네',39)
    elif n<29:
        page(paper,True)
        bubble(480,104,'새해 복 많이 받아',406,64,Y,I,0,35)
        line([(480,138),(480,177),(250,177),(250,222)],3)
        line([(480,177),(715,177),(715,222)],3)
        for j,x in enumerate([250,715]):
            box(x-187,212,374,215,rose if not j else ice,21,3)
            if j==0:
                envelope(x,302+8*sin(T*4),1.08,6*sin(T*4))
                if n>=26:heart(x+68,244,1.05*bounce(26))
            else:
                for h in range(5):
                    with at(x-114+h*57,281+21*sin(T*4+h),.21):face(0,0,'joy',T+h,h%2)
                if n>=27:
                    for l in range(4):envelope(x-100+l*65,338-58*((T*.82+l*.16)%1),.37,4)
            label(x,386,['보고 싶어서','다 같이 보내는 인사'][j],I,31,322)
            if (j==0 and n==26) or (j==1 and n>=27):streak(x+165,204,-48)
    elif n<31:
        bg('#c8e6ec')
        cast(263,237,1.63,True,'panic','read',6,8)
        shift=0 if n==29 else 1170*pair(30,31)
        for j in range(16):
            y=223+j*82-shift
            if -54<y<492:
                bubble(683+(-1)**j*39,y,['새해 복 많이 받아','잘 들어갔어?','잘 자~','내일 봐','나도!','어디야?','도착했어','고생했어'][j%8],270,56,[W,Y][j%2],I,0,24)
        tag(271,68,'한 줄' if n==29 else '1년 치 대화',185,berry)
    elif n<34:
        duo('huh','huh' if n!=33 else 'squint','ask' if n==32 else 'rest','show' if n!=33 else 'wow','b' if n==32 else 'c',.08)
        if n==32:bubble(339,66,'아직 좋아해?',243,57,W,I,-1,29,bounce(32))
        if n==33:bubble(642,72,'걔가 나를!',235,62,Y,I,1,33,bounce(33))
def rock(x,y,z,lift=0,snake=False):
    with at(x,y,z):
        el(0,49,87,13,'#80b298',0)
        if snake:
            curve([(-9,29),(34,19),(28,-7),(-6,-33),(1,-61)],22,I)
            curve([(-9,29),(34,19),(28,-7),(-6,-33),(1,-61)],16,'#7aca73')
            el(0,-62,31,22,'#88ce73',3)
            for s in [-1,1]:el(15*s,-64,4,5,I,0)
            line([(0,-50),(0,-35+sin(T*12)*4)],3,R)
        with at(-lift*88,-lift*93,1,-lift*47):
            curve([(-75,32),(-55,-23),(-32,-47),(14,-53),(56,-27),(79,27),(59,43),(-60,46)],4,I,'#9c99a3')
            line([(-42,-15),(-25,-32),(6,-35)],5,'#e1d9d7')
            if not lift:label(5,-2,'?',W,39)
def trial(n):
    if n<=35:
        room();cast(235,252,1.37,False,'joy','show');cast(689,239,1.5,True,'star','read',-4)
        calendar(466,192,'1월','1',.77)
        if n==35:
            for i in range(4):spark(145+i*196,83+26*sin(T*4+i),14,Y)
        tag(472,364,'신년운세',179,plum)
    elif n<=38:
        page('#fce7d4')
        label(480,99,'운세도 심리 테스트처럼?',navy,42,800)
        for i in range(10):
            x=143+i%5*96;y=211+i//5*119
            p=pop((dtime(36)-i*.14)/.37)
            el(x,y,45,45,W,2)
            if p>.01:
                with at(x,y,p*.31):face(0,0,'joy' if i<7 else 'ok',T+i*.43,i<7,5*sin(T*4+i))
            if i<7 and p>.8:smallmark(x+29,y+27)
        label(746,233,'69.4%',berry,84*bounce(36),276)
        label(748,306,'동의',navy,36)
        source('엠브레인 트렌드모니터  |  2026.1  운세 서비스 인식')
    elif n<41:
        room(True);close(True,'sleep','read',-3,-3,False,0,1+.33*cut(39,41))
        if n==40:comic(839,143,'재밌어?',46,berry,193)
    elif n<=45:
        page(ice)
        box(206,60,551,337,navy,16,4)
        box(226,77,511,287,'#bbdeb7',8,3)
        box(394,398,163,22,blue,5,3);box(362,416,225,19,navy,8,2)
        el(480,380,6,6,C,1)
        p=smooth((dtime(44)-.24)*1.92)
        for j,x in enumerate([310,479,652]):
            rock(x,274,.87,p if j==1 else 0,j==1)
        if n==41:tag(479,126,'영국 UCL의 실험',273)
        if n==43:comic(479,141,'뱀이 있을까?',36,sea)
        if n==44:streak(543,172,-38)
        if n==45:
            poly([(691,249),(650,304),(683,304),(662,351),(721,281),(690,281)],Y,3)
            streak(747,281,-12)
        source('UCL · Nature Communications  |  2016  참가자 45명')
    elif n<=49:
        page('#fff2d6')
        label(480,90,'어느 쪽이 더 스트레스였을까?',I,39,727)
        for j,x in enumerate([275,683]):
            box(x-181,139,362,293,'#ccebc7' if not j else '#ffd4bd',24,3)
            lift=.98*smooth((dtime(46+j)-.37)*2.3)
            if j==1 and n==48:lift=0
            if j==1 and n==49:lift=smooth(t*3)
            rock(x,305,.91,lift,not j or n==49)
            tag(x,389,['매번','반반'][j],151,berry if j and n==49 else navy)
        if n==49:
            with at(689,286,bounce(49)):el(0,0,181,149,None,7,berry);streak(176,-137,-34)
        source('UCL  |  전기 자극 확률과 스트레스 반응 실험')
    elif n<54:
        page('#ffdfce')
        cast(467,260,1.25+cut(50,54)*.24,True,'panic' if n<53 else 'sleep','worry',sin(T*5)*7)
        for j,x in enumerate([172,784]):
            bubble(x,137+14*sin(T*4+j*3),['그냥 인사','다시 만나고 싶어'][j],249,73,W,I,1-2*j,29)
            rock(x,312,.86)
        comic(477,86,'?'*min(3,1+int(dtime(50))),49,berry)
    elif n<58:
        if n<56:
            room(True);cast(323,236,1.5,True,'sad','rest',-5,-7)
            p=pair(54,56);handset(570+80*p,205+172*p,.71,85*p)
            bubble(723,118,'그냥 인사야',297,73,W,I,-1,32,bounce(54))
        else:
            rays(T,'#ffc5b8','#ffe2cb',480,232)
            cast(482,258,1.49,True,'star','hug',0,6)
            for j in range(8):heart(87+j*111,295+82*sin(T*3+j),.6+abs(cos(T+j))*.36) if j not in [3,4] else None
            bubble(480,69,'다시 만나고 싶대',367,61,W,I,-1,33,bounce(56))
    elif n<60:
        sleepcat(cut(58,60));tag(792,75,'밤 11시 48분',192)
    else:
        starfield()
        rowphone(290,239,1,'#e9d3fc','AI 사주')
        orb(290,192,.79)
        bubble(290,343,'새해에도 내 생각 할까?',278,69,Y,I,0,24,bounce(60))
        cast(684,237,1.49 if n!=62 else 1.67,True,'star' if n==62 else 'huh','read' if n!=62 else 'wow',-8,-6,n==62)
        if n==62:streak(871,118,-40);comic(664,68,'내 얘긴데?',39,R)
        else:ping(469,160,1.14)
        source('질문 예시 · 상황극')


def lovequestion(x,y,z=1):
    with at(x,y,z):
        box(-132,-54,264,109,Y,19,3)
        label(0,-21,'그 사람, 새해에도',I,27,245)
        label(0,20,'내 생각 할까?',berry,34,244)
def sale(n):
    if n<72:
        page(ice)
        for xx,cc,h in [(251,W,'ChatGPT'),(711,'#eadbff','AI 사주')]:
            rowphone(xx,246,.94,cc,h)
        orb(711,199,.62)
        lovequestion(711,323,1 if n<69 else 1+.055*sin(T*4))
        for i in range(3):el(228+i*23,181+6*sin(i+T*6),5,5,G,0)
        box(124,303,254,77,'#edf6f3',15,2)
        st=['','','','우리가 일 년 정도','일단 왜 헤어졌냐면','차단했다가 풀었는데'][n-63] if n<69 else ''
        a=st[:round(len(st)*sat(min(u*2.1,(1-u)*3.8)))]
        label(250,340,a+('│' if T%1<.65 else ''),I,22,245)
        if n in range(64,69):
            bubble(251,246,['뭐부터 쓰지?','음……','얼마나 만났지?','헤어진 이유?','차단한 얘기도?'][n-64],237,60,W,I,-1,26,bounce(n))
        if n>=69:
            spark(833,254,19,Y);spark(588,385,19,Y)
        cast(469,247,.78,True,'huh' if n<69 else 'star','read' if n<69 else 'wow',-7 if n<69 else 7,-4 if n<69 else 6)
        source('질문과 화면은 연출 예시')
    elif n<74:
        page(paper,True)
        cast(181,257,1.01,False,'ok','point',6,5)
        box(317,110,550,262,'#ffd8a7',11,2)
        box(308,101,550,262,W,11,3)
        tag(480,109,'타이트사주 기획팀',251,plum)
        for j,wrd in enumerate(['“저희는 깊은 층위의 고민을','질문으로 설계해 몰입할 수 있는','경험을 만들었다”']):
            label(579,172+j*55,wrd,I,32,522)
        line([(366,248),(366+171*pair(72,74),246)],6,berry)
        label(666,333,'이경원 최고제품책임자',sea,20,290)
        source('한국경제 인터뷰  |  2026.11.26')
    elif n<79:
        page('#ffe0cf',True)
        with at(480,100,1):
            heart(-133,0,.83);tag(0,0,'연애운',196,berry,W,30);heart(133,0,.83)
        p=pair(74,76)
        for j,x in enumerate([258,702]):
            xx=480+(x-480)*p
            line([(480,122),(480,146),(xx,146),(xx,185)],3)
            if p>.1:
                with at(xx,290,p):
                    box(-180,-101,360,232,Y if n==76+j or n==78 and j else W,20,4)
                    if j:
                        envelope(0,-26,.93,5*sin(T*3))
                        ping(67,-49,.74)
                    else:
                        with at(-45,-26,.42):face(0,0,'joy',T,True,0,3)
                        el(52,-23,45,42,lil,3);label(52,-20,'?',W,50)
                    label(0,75,['다음엔 누굴 만날까?','다시 만날 수 있을까?'][j],I,32,333)
        if n<75:cast(480,266,1,True,'huh','read',6,-6)
        if n==78:smallmark(845,220,G);streak(881,183,-30)
        source('타이트사주  |  주제별 상품 재구성')
    elif n<84:
        page('#e1eee9')
        label(480,91,'남성 대상 광고에서 먼저 꺼낸 말',I,37,801)
        for j,x in enumerate([270,690]):
            with at(x,253,bounce(79) if n==79 else 1):
                box(-176,-108,352,228,W if n<82 or not j else Y,22,4)
                if j:envelope(0,-27,.92,-6);ping(66,-64,.8)
                else:orb(0,-30,.79)
                label(0,72,['사주','연애 고민'][j],berry if j else I,38)
        if n>=82:tag(690,393,'반응이 더 좋았어요',287,berry);streak(870,179,-25)
        else:tag([480,270,690][n-79],398,['무슨 차이가 있었을까?','사주부터','내 고민부터'][n-79],299)
        source('타이트사주 운영사 설명  |  한국경제 2026.11.26')
    elif n<87:
        starfield()
        cast(257,243,1.44,True,'squint' if n==84 else 'panic','read',7,7)
        rowphone(675,248,.99,'#ead6fd','추천 게시물')
        if n==84:
            orb(676,219,.86)
            tag(676,337,'사주 보러 오세요',239,plum)
        else:
            ping(674,193,.95)
            lovequestion(676,307,bounce(85))
        q=70*sin(pi*u) if n==84 else 40*pair(85,86)
        paw(830,344-q,35,peach)
        if n==86:streak(868,266,-43);comic(406,89,'멈칫!',49,R,143)
        source('광고 문구 재구성')
    elif n<91:
        page('#ffe4c1')
        # Comic strip gutters slide into view from the right.
        p=pair(87,89)
        for j in range(3):
            x=153+j*316+303*(1-p)
            with at(x,219,1,0):
                box(-137,-148,276,275,[rose,ice,Y][j],6,4)
                if j==0:
                    heart(0,-75,.83+.12*sin(T*4))
                    for a in [-1,1]:
                        with at(58*a,35,.55):face(0,0,'joy',T,a==1,a*3,-a*5)
                if j==1:
                    box(-83,-71,167,111,W,10,4)
                    line([(-57,4),(-23,-30),(4,-15),(58,-56)],6,G)
                    box(-99,38,199,19,C,6,3);coin(65,43,38)
                if j==2:
                    with at(0,-3,.99):face(0,0,'star' if n>=90 else 'huh',T,True,6*sin(T*3),-5)
                    if n==90:streak(98,-83,-35)
                tag(0,129,['연애','일과 돈','주인공은 나!'][j],190,berry if j==2 else navy)
        if n<89:label(480,416,'“화면을 넘길 때마다 새로운 내용이 짧게 등장해 숏폼 콘텐츠를 보는 것처럼 재미가 있었다.”',I,21,905)
        else:comic(475,411,'다음 화는요?' if n==89 else '내 얘기잖아!',39,berry)
        source('이데일리 이소현 기자  |  2026.07.18  ·  그림 재구성')
    elif n<95:
        rays(T,'#ffe4ae','#fff1c4',471,272)
        cast(228,243,1.4,True,'huh' if n in [91,93] else 'star','ask' if n==93 else 'wow',6,4)
        if n<93:
            box(522,234,258,163,F,10,4);box(628,238,45,156,Y,0,3)
            with at(653,223-87*pair(91,93),1,-8*pair(91,93)):
                box(-143,-32,286,54,berry,12,3);box(-23,-32,46,54,Y,1,3)
                for i in [-1,1]:el(43*i,-55,46,22,Y,3)
            if n==92:spark(763,183,25);spark(508,142,21);heart(650,195,.98)
            tag(648,70,'결제 전',155)
        elif n==93:
            for j,s in enumerate(['그게 있잖아…','그러니까…','아니 그게…']):
                bubble(632+33*sin(T*3+j*3),114+j*113,s,286,72,W,I,-1,30,max(.01,pop((t-j*.53)*3)))
        else:
            lovequestion(643,239,1.53*bounce(94));spark(828,111,19);spark(458,355,19)
        source('질문 예시')
    elif n<98:
        starfield()
        tag(478,90,'타이트사주 운영사 발표 월매출',485,plum,W,30)
        if n==95:
            cast(476,245,1.11,False,'huh','wow',1,5)
            for j in [-1,1]:coin(478+244*j,246+22*sin(T*5+j),55)
        else:
            for j,x in enumerate([257,705]):
                if n<96+j:continue
                with at(x,263,bounce(96+j)):
                    box(-172,-104,344,223,[W,Y][j],17,4)
                    label(0,-50,['2024년','2025년'][j],navy,34)
                    label(0,34,['1천만 원','10억 원'][j],berry,60,316)
            line([(454,262),(512,262),(494,245)],6,W);line([(512,262),(494,278)],6,W)
            if n==96:comic(687,262,'?',93,berry)
            else:streak(874,155,-30)
        source('한국경제 인터뷰  |  2026.11.26')
    else:
        page(ice)
        p=pair(98,100)
        rowphone(271,230,.99,W,'결제 내역')
        box(146,162-70*p,250,229+50*p,paper,2,3)
        label(271,218-70*p,'점 · 사주',I,33)
        for j in range(4):line([(181,251+j*27-55*p),(364-34*(j%2),251+j*27-55*p)],3.5,oak)
        cast(664,254,1.41,False,'huh','ask',-7,-6)
        comic(737,49,'사람도 늘었을까?',37,berry)


def receipt(x,y,z=1):
    with at(x,y,z):
        box(-142,-152,284,311,W,2,3)
        for j in range(13):poly([(-140+j*22,157),(-130+j*22,144),(-119+j*22,157)],ice,1)
        label(0,-114,'점 · 사주',I,32)
        for j in range(6):line([(-127+j*42,-78),(-101+j*42,-78)],2)
        for j,name in enumerate(['유료 경험','횟수','금액']):
            label(-68,-23+j*60,name,navy,26,115)
            label(79,-23+j*60,'있음' if not j else '?',G if not j else berry,31,93)
def bar6(y,s,v,c,maxv,display,p):
    label(183,y,s,I,33,144)
    box(272,y-29,525,58,W,8,3)
    if p>.006:box(274,y-27,521*v*p/maxv,54,c,6,1.5)
    if p>.8:label(863,y,display,navy,34,131)
def again(n):
    if n==100:
        page(ice)
        receipt(264,248,1.1)
        cast(682,239,1.44,False,'panic','worry',-6,-5)
        streak(854,130,-35)
    elif n<105:
        page(paper,True)
        label(481,96,'돈 내고 점 · 사주를 본 적 있나요?',I,39,843)
        for j in range(5):
            x=272+525*j/4
            line([(x,155),(x,345)],1.75,'#bb9673')
            label(x,367,str(j*25)+'%',I,22)
        for j in [0,1]:
            p=smooth((dtime(102)-j*1.4)*.79)
            bar6(201+105*j,str(1994+32*j)+'년',38+2*j,[C,O][j],100,str(38+2*j)+'%',p)
        tag(482,416,'전체 응답자 기준  ·  두 시점 각기 다른 표본' if n!=103 else '두 번 다 약 10명 중 4명',474,sea)
        source('한국갤럽  |  점 · 사주 유료 이용 경험')
    elif n<107:
        page(ice)
        receipt(305,239,1.22)
        cast(675,241,1.31,False,'huh','ask',-6,-7)
        el(401,239+1.22*(37+60*(n-105)),40*bounce(n),33*bounce(n),None,4,berry)
    elif n<109:
        page(paper,True)
        a='이라도'[:int(3.99*sat(1.65-u*1.65))] if n==107 else ' 더'
        label(454,145,'한 번'+a,navy if n==107 else berry,74,556,True)
        line([(293,193),(293+319*(1 if n==107 else smooth(t*2)),190)],6,berry)
        cast(469,338,.95,True,'huh' if n==107 else 'star','read',3,-4)
        if n==108:ping(635,286,bounce(108));streak(562,93,-26)
    elif n==109:
        starfield()
        rowphone(264,240,.99,'#ead4fb','풀이 예시')
        orb(264,188,.68)
        bubble(264,304,'',263,89,W,I,0,24)
        for j,s in enumerate(['상대도 아직 마음이','남아 있습니다.']):label(264,285+33*j,s,I,24,244)
        cast(668,229,1.58,True,'joy','read',-7,-2,True)
    elif n<115:
        if n==110:
            duo('sleep','joy','rest','read','b',.12,True)
            comic(397,53,'자자…',36,sea)
        elif n==112:
            rays(T,'#ffe4be','#ffe889',480,220)
            close(False,'panic','wow',7,-4,True,0,1.08)
            comic(769,144,'어?',83,R)
        elif n==111:
            room(True);close(True,'huh','read',-6,-7,True,1,.96)
            bubble(289,224,'내가 먼저 답장해?',320,84,W,I,1,36,bounce(111))
        else:
            page('#ffd9c8')
            cast(271,249,1.55,True,'panic','worry',5,7,True)
            for j,s in enumerate(['지금?', '아침에?', '왜 헤어지자고 했지?']):
                q=t-.93*j if n==113 and j<2 else -1 if n==113 else t if j==2 else 2
                bubble(664,104+j*126,s,363,84,Y if j==2 else W,I,-1,34,max(.01,pop(q*2.9)))
    elif n<119:
        page(ice)
        cast(185,244,1.16,True,'huh','read',6,5)
        if n==115:
            tag(643,129,'극 중 풀이 예시',239,berry)
            for j,w in enumerate(['상대도 아직 마음이','남아 있습니다.']):
                label(640,221+54*j,w,navy,38,512)
        else:
            with at(638,244,.9+.1*bounce(116),-3):
                box(-230,-123,460,246,lil,20,4)
                box(-213,-106,426,212,'#fff4fd',16,2)
                for i in [-1,1]:el(i*230,0,27,28,ice,3)
                orb(-112,-2,.86)
                label(63,-37,'타이트사주',plum,27,218)
                label(64,24,'추가 질문권',navy,38,216)
                if n>=117:spark(175,-84,18);spark(-124,79,15)
        source('창작 상황극' if n==115 else '한국경제  |  질문권 이미지 재구성')
    elif n<122:
        page(paper)
        label(477,87,'타이트사주 구매자 약 3명 중 1명 재구매',navy,36,858)
        for j in range(3):
            x=185+283*j
            cast(x,235,.93,j!=1,'joy' if j==1 and n>=120 else 'ok','wow' if j==1 and n>=120 else 'rest',3*(1-j))
            if n>=120 and j==1:coin(x+96,153,36*bounce(120))
        if n==121:tag(480,406,'재구매 품목과 측정 기간은 미공개',407)
        elif n==120:tag(480,402,'한 번 더',143,berry)
        source('타이트사주 운영사 설명  |  한국경제 2026.11.26')
    elif n<126:
        page(rose,True)
        if n<124:
            p=pair(122,124)
            calendar(263,238,'신년운세',str(2027+int(p>.82)),1.32)
            if .70<p<.83:
                with at(264+134*p,241+175*p,1-p,-26*p):
                    box(-126,-74,252,178,W,6,3);label(0,10,'2027',I,73)
            cast(676,256,1.17,True,'sigh','read',-6,-5)
            if n==123:comic(652,82,'1년 뒤…',47,berry)
        else:
            with at(262,247,1):
                box(-25,-134,50,40,C,6,4)
                el(0,0,117,117,C,4);el(0,0,100,100,W,3)
                for i in range(12):el(85*sin(i*pi/6),85*cos(i*pi/6),4,4,I,0)
                line([(0,0),(74*sin(T*4),-74*cos(T*4))],6,berry);el(0,0,7,7,I)
            cast(659,261,1.18,True,'panic','ask',-5,-6)
            bubble(642,89,'그럼 답장은?',247,62,Y,I,1,29,bounce(124))
    elif n<131:
        page('#e2f2ed')
        label(475,87,'‘AI’와 ‘사주’ 동시 언급량',navy,39,751)
        label(480,135,'2026년 1~10월    블로그 · 커뮤니티 · 인스타그램',sea,25,835)
        if n<129:
            for j in range(10):
                x=189+143*(j%5);y=223+112*(j//5)
                with at(x,y,bounce(126)*.46):
                    calendar(0,0,'2026',str(j+1)+'월')
            if n==128:
                with at(476,278,bounce(128)):
                    el(0,0,73,73,Y,4);label(0,0,'?',berry,90)
        else:
            bar6(221,'1월',7193,C,10000,'7,193건',smooth(t*1.6) if n==129 else 1)
            if n==130:bar6(323,'10월',9253,O,10000,'9,253건',smooth(t*3))
            else:
                bar6(323,'?월',0,O,10000,'',0);label(528,322,'가장 많았던 달은?',I,27,419)
        tag(480,412,'온라인 동시 언급 건수  ·  결제 건수와 별개',463)
        source('아이지에이웍스 × 썸트렌드  |  TREND CROSS 2026')
    else:
        room(True)
        cast(254,246,1.26,False,'sleep','rest',0,-7)
        cast(704,239,1.29,True,'huh','read',-7,1)
        table()
        if n==131:envelope(480,157+8*sin(T*4),.93,-6)
        else:
            ping(486,138,.91);label(476,193,'…',W,38)


def last(n):
    if n<135:
        duo('huh','huh','ask','rest','b',.023*pair(133,135),True)
        p=smooth(dtime(133)*1.1)
        handset(425-38*p,301+133*p,.56+(.39-.56)*p,-8+96*p,blue)
        bubble(476,52,'그냥 단체 문자였대',359,63,W,I,1,30,bounce(133))
    elif n<138:
        if n==135:
            room(True);close(True,'squint','worry',-7,-4,True,1,.97)
            coin(232,211,63);comic(232,329,'아까워!',51,berry)
        elif n==136:
            room(True);close(False,'huh','ask',6,5,True,-1,.93)
            bubble(679,197,'맞을 수도 있잖아',335,80,W,I,-1,35,bounce(136))
        else:
            room(True);close(True,'huh','rest',-7,-7,True,0,1.04)
            comic(759,188,'…?',63,plum)
    elif n<140:
        starfield('#403554')
        rowphone(285,244,.98,'#575478','')
        label(284,96,'12월 31일',W,22)
        with at(284,264,.92):face(0,0,'joy' if n==138 else 'sad',T,True,6*sin(T*2),3)
        line([(187,184),(338,354)],3,'#ddb9d5')
        line([(194,173),(264,252)],2,'#ddb9d5')
        cast(687,261,1.42,True,'joy' if n==138 else 'sad','read',-5,-7)
        bubble(632,75,'걔도 나 보고 싶나 봐' if n==138 else '나만 그랬나…',350,62,W,I,1,30,bounce(n))
    elif n<142:
        page('#ffe2cf')
        cast(267,235,1.5,True,'huh' if n==140 else 'ok','hug',5,3)
        if n==140:
            orb(686,249,1.46);coin(731,149+35*pair(140,141),37)
        else:
            bubble(671,188,'걔도 네가 보고 싶었대',419,93,W,I,-1,37,bounce(141))
            envelope(661,328,1.09,-6*sin(T*2))
            for j in [-1,1]:spark(668+107*j,316+21*sin(T*2+j),14)
    elif n<144:
        starfield('#423857')
        with at(480,251,1-.13*pair(142,144)):
            envelope(0,0,2.36,-5+3*sin(T*2))
            for j in [-1,1]:comic(270*j,21*sin(T*3+j),'?',72,plum)
        bubble(480,75,'새해 복 많이 받아',354,70,W,I,-1,34)
    elif n<147:
        room(True)
        p=pair(144,147)
        cast(302-60*p,223,1.19,False,'ok','rest',6,5)
        cast(644-53*p,228+12*p,1.32+.35*p,True,'sad' if n!=146 else 'ok','read' if n==144 else 'hug',-6,-7+5*p)
        table()
        if n==144:bubble(473,49,'그냥 단체 문자였대',360,68,W,I,1,33,bounce(144))
        if n==146:heart(764,177+7*sin(T*3),1.02*bounce(146))
    elif n<149:
        if n==147:
            room(True)
            cast(665,246,1.48,True,'huh','read',-6,-7)
            rowphone(319,244,.96,'#ffddde','엄마')
            bubble(337,185,'나 몇 시에 태어났어?',224,51,Y,I,1,21)
            envelope(310,303,1.08,-5)
            ping(373,253,bounce(147))
        else:
            page('#ffd6ce')
            mom(251,216,1.55,True)
            bubble(684,222,'근데 왜? 무슨 일 있어?',409,96,W,I,-1,35,bounce(148))
    elif n<151:
        page('#ffe7c9',True)
        if n==149:
            calendar(255,245,'태어난 날','몇 시?',1.16)
            cast(658,237,1.35,True,'huh','read',-5,4)
        else:
            mom(232,225,1.25)
            calendar(663,241,'오늘','31',1.23)
            heart(759,330,1.0*bounce(150))
    else:
        q=pair(151,153)
        with at(-61*q,-22*q,1+.124*q):
            room(True)
            cast(482,234,1.64,True,'ok' if n==151 or u<.62 else 'joy','call',-4,-5+q*8,True)
            table()
            if n==151:tag(729,167,'엄마',115,sea)
            if n==152 and u>.51:heart(697,138+7*sin(T*3),.68*pop((u-.51)*8))


def frame(idx,s=2):
    global T,N,u,t,amp
    T=idx/12;N=max(bisect.bisect_right(starts,T)-1,0);N=min(N,152)
    k.T=T;k.S=s;k.M=(0,0,s,0);k.img=Image.new('RGB',(960*s,540*s),P);k.d=ImageDraw.Draw(k.img)
    a,b,c=D['cue'][N];u=sat((T-a)/(b-a));t=max(0,T-a);amp=D['mouth'][min(idx*2,len(D['mouth'])-1)]
    (first if N<34 else trial if N<63 else sale if N<100 else again if N<133 else last)(N)
    if 0<=N<=5 or 16<=N<=33 or 109<=N<=114 or 133<=N<=152:
        tag(867,37,'상황극',104,navy,W,19)
    if a<=T<b:
        length=font(32*s,False).getlength(c)/s; wid=min(872,length+50)
        box(480-wid/2,457,wid,58,navy,15,0)
        label(480,486,c,W,32,wid-32)
    if T>starts[-1]-.56:
        k.img=Image.blend(k.img,Image.new('RGB',k.img.size,navy),smooth((T-starts[-1]+.56)/.56))
    return k.img
def board(i,j,f):
    out=Image.new('RGB',(4*310,math.ceil((j-i)/4)*176),navy)
    for l in range(i,j):
        a,b,c=D['cue'][l];z=frame(round((a+(b-a)*.54)*12),1).resize((307,173),Image.Resampling.LANCZOS)
        out.paste(z,((l-i)%4*310,(l-i)//4*176))
    out.save(f+'.jpg',quality=90)
def render(i,j,name):
    start=round(starts[i]*12) if i else 0
    stop=round(starts[j]*12)
    print(name,start,stop,flush=True);tic=time.time()
    with subprocess.Popen([os.getenv('FFMPEG','ffmpeg'),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','12','-i','-','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p,fps=24','-threads','4','-c:v','libx264','-crf','21','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','96','-an',name+'.mp4'],stdin=subprocess.PIPE) as p:
        for n in range(start,stop):
            p.stdin.write(frame(n).tobytes())
            if n%300==0:print(n,round(time.time()-tic,2),flush=True)
        p.stdin.close()
        assert p.wait()==0
if __name__=='__main__':
    if len(sys.argv)>1:
        for z in sys.argv[2:]:
            i,j=[(0,34),(34,63),(63,100),(100,133),(133,153)][int(z)]
            if sys.argv[1]=='board':board(i,j,'panel'+z)
            else:render(i,j,'part'+z)
    else:
        for r in range(5):
            i,j=[(0,34),(34,63),(63,100),(100,133),(133,153)][r]
            render(i,j,'part'+str(r))
