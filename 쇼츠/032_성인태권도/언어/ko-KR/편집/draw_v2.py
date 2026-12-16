"""032 • 노란 차와 흰 띠. 540×960 logical px, ink.py is the channel's drawing kit."""
from pathlib import Path
import os,sys,subprocess as sp,json,math
import ink
from ink import *
import numpy as np
import bisect
from PIL import Image, ImageDraw
spec=json.loads(Path('timing_v2.json').read_text(encoding='utf8'))
cues=spec['cues']; frames=spec['frames']
FF=os.getenv('FFMPEG','ffmpeg')
blue='#275486';teal='#176d69';aqua='#b8ebdd';wine='#b83929';gold='#ffcb28'; dark='#382235'
def fill(c):ink.d.rectangle((0,0,ink.img.width,ink.img.height),fill=c)
def sky(c,d):
    im=Image.new('RGB',(1,2));im.putdata([tuple(bytes.fromhex(k[1:])) for k in(c,d)])
    ink.img.paste(im.resize(ink.img.size),(0,0))
def title(a,b,c=R,sz=57,t=1):
    txt(263,128,a,44,I,440,True,4,W)
    txt(262,202,b,sz*(.9+.1*pop(t*4)),c,456,False,5,W)
def tag(x,y,s,sz=23,bg=I,fg=W,width=None):
    w=width or font(round(sz*scale()),False).getlength(s)/scale()+32
    box(x-w/2,y-sz*.78,w,sz*1.58,bg,sz*.77,0)
    txt(x,y,s,sz,fg,w-14)
def mat(t):
    fill('#fff7e5');box(-20,275,580,366,'#ffe5b5',0,0)
    for j in range(12):
        box(j*50-8,301,47,244,'#ffedcc',6,0)
    box(-6,522,560,88,'#90bbca',0,0)
    for i in range(9):line([(i*70,525),(i*70,604)],2.2,'#6797aa')
    box(-10,605,570,400,'#abdcd4',0,0)
    for i in range(-4,6):
        line([(270+i*66,608),(270+i*255,963)],2,'#8ec9c0')
    for y in (630,683,790):line([(0,y),(540,y)],2,'#8ec9c0')
    box(0,600,550,11,'#477689',0,0)
def ground(x,y,rx):el(x,y,rx,11,'#79b9ac',0)
def badge(x,y,s=1,ang=0):
    with at(x,y,s,ang):
        line([(-29,-52),(0,0),(27,-52)],7,blue)
        box(-23,-5,46,53,W,4,3)
        box(-19,-1,38,9,B,1,0)
        el(0,21,9,8,'#ffb599',0)
        line([(-10,36),(10,36)],3,blue)
def dob(x,y,s,m='joy',cat=False,belt=W,angle=0,wave=0,tilt=0,kick=0,look=0,arms=None):
    # Head anchor. Ground is y + 196*s
    t=ink.T
    with at(x,y,s,angle):
        skin='#ffca8d' if cat else W
        for side in [-1,1]:
            if side==1 and kick:
                with at(39,133,1,-118*kick):
                    box(-24,19,53,42,skin,18,4)
                    box(-30,-12,60,57,W,10,4)
                    line([(-24,34),(21,34)],2.4,'#b3cbd6')
            else:
                box(side*41-24,155,51,41,skin,17,4)
                box(side*39-32,118,64,58,W,10,4)
                line([(side*39-25,166),(side*39+26,166)],2.4,'#b3cbd6')
        curve([(-66,46),(-79,72),(-78,141),(0,148),(79,141),(76,73),(63,46)],4,I,W)
        line([(-44,58),(0,99),(47,56)],14,'#b0c9db')
        line([(-44,56),(0,96),(42,56)],7,blue)
        el(41,88,9,9,R,2)
        curve([(34,89),(40,88),(47,91)],6,B)
        for side,(u,v) in zip([-1,1],arms or ((-91,109),(100-10*wave,105-110*wave))):
            q=[(side*62,84),(side*84+(u-side*70)*.44,(v+93)*.5),(u,v)]
            curve(q,45);curve(q,37,W)
        box(-82,104,164,20,belt,6,3.7)
        for side in [-1,1]:
            with at(0,115,1,side*(26+8*sin(t*7))):
                box(-8,0,16,48,belt,4,3)
        box(-14,103,28,27,belt,6,3.6)
        face(0,1.6*sin(t*7),m,t,cat,tilt+1.6*sin(t*5),look)
        for u,v in arms or ((-91,109),(100-wave*10,105-110*wave)):
            if not (s==1.48 and not cat):paw(u,v,20,skin)
def city(t,dist=1,night=False):
    sky('#273d68' if night else '#80cfd9','#faac81' if night else '#fff6c7')
    if night:
        el(420,304,37,37,'#fff6c7',0);el(401,294,32,32,'#6d6581',0)
        for j in range(15):
            spark((j*91+9)%540,60+173*j%285,3+j%4,W)
    else:
        for j in range(4):
            u=(j*211+72-t*22)%740-100
            for i in range(3):el(u+i*30,264+j%2*55-(i%2)*12,28,17,W,0)
    for r in [0,1]:
        width=[74,117][r];num=10 if r==0 else 7
        for j in range(num):
            x=(j*width+45-r*72-t*dist*(37+95*r))%(num*width)-width
            top=325+(j*37+5*r)%82+r*65
            c=(['#625e80','#414668'] if night else ['#84bdb9','#428490'])[r]
            box(x,top,width-6,625-top,c,2,0)
            for i in range(3):
                for k in range(5):
                    if top+27+32*k>575:break
                    color=('#ffdda1' if (j+k+i*5)%3 else '#8586a2') if night else '#e8f3d2'
                    box(x+10+i*(width-20)/3,top+15+32*k,(width-29)/4,16,color,2,0)
    box(-9,571,560,460,'#5a596c' if night else '#749694',0,0)
    box(-9,550,560,37,'#bdacaf' if night else '#ffdc91',0,0)
    for j in range(6):
        u=(j*132-t*328*dist)%792-130;box(u,697,81,7,W,3,0)
def van(x,y,s,tm,full=True,go=1):
    with at(x,y,s):
        for X in [-135,137]:
            el(X,76,44,44,'#3e3436',5);el(X,76,26,26,'#e7e3db',4)
            with at(X,76,1,go*tm*420):
                for a in range(4):
                    with at(0,0,1,a*90):line([(0,9),(0,18)],5,'#938f89')
                el(0,0,6,6,I,0)
        with at(0,-2+sin(tm*10)*2,1,cos(tm*7)*.7):
            curve([(-209,60),(-216,-76),(-185,-116),(93,-113),(133,-92),(166,-19),(212,-3),(223,38),(216,64),(183,66),(164,42),(137,32),(103,45),(91,71),(-90,71),(-106,43),(-136,32),(-168,45),(-181,72)],5,I,gold)
            box(-205,-100,251,93,'#b0dbde',14,4)
            poly([(59,-99),(111,-97),(127,-81),(151,-13),(59,-13)],'#b0dbde',4)
            line([(-93,-96),(-93,-13)],6)
            if full:
                with at(-149,-56,.405):face(0,0,'joy',tm,True,3)
                with at(-22,-53,.516):face(0,0,'star',tm,False,-5*sin(tm*6))
                with at(98,-54,.315):face(0,0,'plain',tm,True,2,6)
                paw(9,-19+6*sin(tm*12),12)
            for j in [-184,-63,78]:
                line([(j,-88),(j-8,-68)],4,W)
            box(77,3,24,6,I,3,1)
            box(-78,1,156,60,'#fff9de',10,3)
            txt(0,31,'태권도',45,I,143)
            box(185,13,34,24,W,8,3)
            box(186,47,41,19,'#fb8b46',6,4)
            box(-218,0,22,38,R,7,3)
            for side in (-1,1):
                box(side*130-12,-127,25,17,R,6,3)
def signroof(name,y):
    box(36,y,461,87,W,16,5)
    txt(266,y+41,name,52,teal,423)
    for j in range(9): box(38+j*51,y+81,53,40,F if j%2==0 else W,11,3.4)
def office(u):
    city(u,.04);box(0,0,545,65,'#ffecae',0,0)
    for x in (25,286,504):box(x,48,10,550,'#fff0cf',2,0)
    box(-4,270,556,12,'#fff0cf',1,0)
    # The shuttle is a graphic in the foreground of the question.
    with at(0,0,1+.025*u):
        box(69,347,295,311,'#66969d',48,4)
        hero(196,414,1.17,'huh' if u<1.44 else 'star',False,-8+sin(u*4)*5,((-95,65),(90,89)),0,7)
        badge(185,541,.92,9*sin(u*5))
        with at(308,474, .39,10+8*sin(6*u)):
            phone(0,0,1,u,'#97cbd3')
            box(-68,-111,52,54,blue,12,3)
            for p in (-54,-30):el(p,-90,8,8,I,1)
        paw(311,503,21)
        box(-10,596,575,406,'#f6c88b',4,4)
        with at(8,500,.95):
            box(-25,0,164,110,blue,10,5);el(63,55,14,13,'#fdd774',3)
            box(-19,106,199,13,W,4,4)
    tx=287+57*smooth((u-.49)/.53)+20*sin(3*u)
    with at(tx,638+5*sin(6*u),.81,-5):
        van(0,0,1,u,False)
    title('관장님, 태권도 차','회사로도 와요?',wine,61)
    tag(394,318,'퇴근 직전',24,teal)
    if u>1.39:streak(386,429,-22,pop((u-1.39)*8))
    if u<1.28:
        for k in range(3):line([(371,401+k*21),(397+4*sin(11*u),387+24*k)],4,W)
def ride(u):
    city(u if u<2.7 else 2.7+(u-2.7)*.11,1,True)
    if u<2.72:
        x=265-310*(1-smooth((u+.18)/.79))+29*sin(3*u)+410*smooth((u-2.13)/.75)
        el(x,660,197,14,'#433648',0)
        van(x,546,.99+sin(2*u)*.025,u)
        txt(263,128,'여긴 진짜 탑니다',42,W,445,True,3,I)
        txt(264,207,'어른도 하원!',61,Y,453,False,4,I)
        tag(227,304,'대구 달서구  /  한 도장 사례',22,'#fff9e7',I)
        for j in range(3):line([(x-228,508+21*j),(x-250-8*sin(u*15+j),508+21*j)],3,W)
        if 1.1<u<2.12:note('집에 간다~',338,382,31,248,wine)
    else:
        v=u-2.72
        van(-26-v*78,555,.92,u,False)
        x=282+26*smooth(v*2.1)
        el(x,684,104,12,'#403953',0)
        bow=bump((v-.32)/.83)
        dob(x,479+bow*39-39*bump(v*2.8),1.02,'joy',False,W,0,0,-5-bow*12)
        if v>.12:
            box(69,178,386,105,W,46,4)
            poly([(285,278),(309,315),(328,276)],W,3)
            line([(285,276),(329,276)],8,W)
            txt(262,228,'안녕히 계세요!',44,I,336,True)
        for j in range(3):spark(178+j*115,384+27*sin(j*5),11,W)
def memory(u):
    fill('#ffe8bd')
    for j in range(16):
        x=(163*j+13)%521
        y=70+(221*j)%773
        with at(x,y,1,sin(j+u*2)*14):line([(-4,-4),(6,5)],5,'#ffc386')
    title('다들 그리운 걸까?','그때 그 시절',wine,59)
    for i in range(2):
        with at(205+i*113,428+i*26,1,(-13 if i==0 else 10)+2*sin(u*3+i)):
            box(-152,-151,310,328,W,4,4);box(-137,-135,279,249,'#a4d9cc' if i else '#ffe698',3,3)
            if not i:dob(0,-24,.58,'joy',True,R)
            else:
                dob(-66,-16,.53,'joy',False,gold,0,.62);dob(68,-14,.51,'joy',True,R,0,.79)
                box(-135,43,274,70,'#ecaa64',2,2)
                for a in range(3):
                    with at((a-1)*74,42+6*sin(a+u*5),1,10-12*a):
                        box(-30,-29,59,74,[R,Y,blue][a],2,3)
                        for k in [0,1]:line([(-26,-22+k*60),(26,-22+k*60)],2,W)
                        el(0,6,18,16,'#f8dda3',2);txt(0,5,'콩',18,I,30)
                txt(-3,144,'과자 파티',32,I,202,True)
                box(-55,-159,117,28,'#ffca58',2,1)
    v=pop((u-.24)*2.3)
    with at(116,621,.83,-4):
        face(0,0,'huh',u,tilt=-8+19*v,look=5)
        paw(22,64,20)
    if u>.9:txt(335,659,'추억 때문에?',33,blue,248,True,3)
def classday(u):
    mat(u)
    title('한 도장의 성인 수련생','태권도 해본 분?' if u<1.37 else '절반가량이 처음',teal if u<1.37 else wine,51)
    if u<3.06:
        for j in range(6):
            r,k=divmod(j,3)
            x=106+k*163+(r*2-1)*8;y=364+r*186;cat=j in [0,2,4]
            m=pop((u-.12-j*.081)*3.4)
            isnew=j in [1,3,5]
            f=pop((u-1.27-.055*j)*5)
            hand=smooth((u-.37-j*.12)*4)*(not isnew)
            if not isnew:hand*=1-smooth((u-1.25)*3)
            ground(x,y+128,52)
            dob(x,y+10-10*m-12*f*isnew,.58+.073*f*isnew,'star' if f>.4 and isnew else ('plain' if isnew else 'joy'),cat,W if isnew else [R,G,blue,O,Y,I][j],-2+sin(j+3*u)*2,hand,6*sin(3*u+j))
            if isnew and f>.1:
                tag(x,y-91,'처음!',20,teal,W,88)
                spark(x+63,y-54,11)
            if not isnew and hand>.7:streak(x+50,y-47,-50,.64)
        tag(257,700,'해당 도장 관계자 추산  /  뉴스핌',19,I)
    else:
        v=u-3.06
        rays(u,'#fff3cf','#ffde7c',269,556)
        title('첫 수업엔 역시','흰 띠부터!',teal,56)
        k=pop((v-.21)*4)
        ground(259,686,120)
        dob(244,392,1.48,'huh' if v<.25 else 'star',False,W,0,0,-6*(1-k),0,6,((-47,112),(49,112)))
        with at(244,541,1.48):
            for side in [-1,1]:
                line([(0,15),(side*(16+58*k),35-k*22)],19,I);line([(0,15),(side*(16+58*k),35-k*22)],13,W)
                paw(side*(16+60*k),35-k*22,16)
            box(-14,2,28,24,W,5,3)
        if v>.42:
            spark(103,526,20);spark(421,481,21,W);streak(395,531,0,.9)
            note('질끈!',411,608,32,95,wine)
def register(u):
    fill('#e1f3ec');floor(659,'#f6cb8b')
    signroof('성인 태권도',262)
    box(59,384,413,279,'#a7d7d7',8,5)
    for x in [77,269]:
        box(x,399,183,254,'#cbebef',3,3)
        for j in range(2):line([(x+27+21*j,485),(x+77+21*j,428)],6,W)
    title('서울에서 퇴근 후','성인반 등록!',blue,54)
    if u<1.38:
        t=smooth(u/.97);x=65+186*t
        shadow(x,690,103)
        hero(x,515,.94,'star' if u>.4 else 'plain',False,-4+8*sin(u*7),((-92,82),(99,98-119*t)),sin(u*19)*(1-t),7)
        badge(x,611,.8,14*cos(u*13))
        if u>.6:
            box(298,371,176,67,W,32,4);txt(388,410,'저요!',40,wine,150,True)
    else:
        v=u-1.38;fill('#f6c181')
        for j in range(31):
            x=(j*179+23)%585-40;y=(j*79)%890
            line([(x,y),(x+29,y+1)],2,'#eaa565')
        with at(251,453,.94,-5):
            box(-182,-264,371,528,'#488884',21,4)
            box(-157,-240,318,475,W,3,4)
            box(-74,-279,148,58,'#c0d0da',8,4)
            txt(0,-151,'수 강 신 청 서',39,I,267)
            for i,(key,value) in enumerate([('수업','태권도'),('시간','퇴근 후'),('이름','왜콩')]):
                y=-73+i*71
                line([(-134,y+33),(134,y+32)],2,'#adbbbd')
                txt(-87,y,key,25,blue,77)
                txt(49,y,value,34,I,149,True)
            g=pop((v-.32)*3.9)
            with at(59,155,.06+g*.94,11):
                if v>.33:
                    el(0,0,64,59,None,5,R);txt(0,0,'등록',37,R,105)
        if v>.32:streak(404,614,7)
        with at(320+154*(1-bump(v/.67)),598-230*(1-bump(v/.67)),1,16):
            if v<.62:
                box(-52,-14,111,44,redwood,7,4);box(-25,-97,52,90,R,10,4);paw(0,-68,42)
        tag(252,126,'서울  /  직장인 사연 재구성',24,I)
redwood='#c26b4c'
def keys(x,y,s,u,child=True):
    with at(x,y,s):
        box(-180,7,368,149,'#643f3b',14,5)
        box(-170,22,346,31,'#ad6647',6,3)
        box(-178,-30,362,111,'#482b2d',12,5)
        for k in range(11):
            down=k in [2,4,7] and (int(u*4)%3)==[2,4,7].index(k)
            box(-163+k*30,-18+6*down,31,79,('#ffcb41' if down else W),4,2.3)
        for k in [1,2,4,5,6,8,9]:
            box(-171+30*k,-23,18,51,I,4,1)
        box(-188,-44,381,24,'#a46244',5,4)
        for x in [-147,145]:box(x,106,12,36,'#432323',6,2)
        if child:
            paw(-63+26*sin(6*u),-16+7*cos(15*u),26)
            paw(63+23*cos(5*u),-15-7*sin(14*u),26)
def noteicon(x,y,a,col):
    with at(x,y,.83,a):
        el(-9,20,13,10,col,3)
        line([(3,18),(3,-25),(23,-32),(24,-19),(5,-13)],4)
        poly([(3,-25),(23,-32),(24,-19),(3,-13)],col,3)
def flash(u):
    sky('#f5ae8d','#ffedc2')
    box(18,44,499,855,None,38,3,W)
    if u<2.2:
        title('어릴 때','나는 피아노',wine,57)
        for i in range(4):
            x=95+i*114+13*sin(u*3+i)
            y=290+25*sin(5*u+i*3)
            noteicon(x,y,-4+i*7,[Y,G,W,B][i])
        box(83,350,363,272,'#c48a60',22,4)
        hero(259,438,1.11,'joy' if u<1.32 else 'huh',False,-2+6*cos(6*u),((-67,103),(58,100)),0,7)
        keys(258,566,1.11,u)
    else:
        v=u-2.2
        title('그때 우리 집','오빠는 태권도',blue,56)
        # A different plane, in the practice room across the street.
        box(203,271,278,354,'#c3e6de',13,5)
        box(207,540,270,83,'#71b9b6',4,0)
        box(202,612,284,18,'#bb744f',5,4)
        spin=bump((v-.18)/.93)**1.8
        ground(347,588,74)
        dob(354-11*spin,422-17*spin,.83,'joy',True,Y,-11*spin,0,3,spin)
        if spin>.34:
            for z in range(3):curve([(414+z*7,548),(450+6*z,509),(456+5*z,467)],3,W)
        faceZoom=smooth((v-.63)/.84)
        with at(135+31*faceZoom,531-11*faceZoom,.9+faceZoom*.33):
            face(0,0,'star' if v>.57 else 'huh',u,False,-10+5*sin(u*5),8)
            keys(-25,102,.91,.12,False);paw(1,71,20);paw(61,80,19)
        if v>.65:
            heart(276,464,1.01)
            note('나도…',109,354,41,142,wine)
        if v>1.31:
            spark(77,443,15);spark(460,341,13,W)
def ending(u):
    if u<2:
        rays(u,'#fff4bf','#ffdf8b',256,511)
        title('어른이 되면','이게 좋더라고요',wine,51)
        hero(260,410,1.23,'plain' if u<.73 else 'joy',False,-8+7*smooth(u),((-66,120),(66,120)))
        badge(258,565,.98)
        z=pop((u-.19)*1.52)
        with at(256,622-45*z,1,-4+6*z):
            box(-148,-72,299,142,W,15,5)
            line([(-127,-70),(-40,39),(34,-71)],15,blue)
            box(-146,-6,293,46,W,7,4)
            for i in [-1,1]:line([(53,7),(51+30*i,67)],21,I);line([(53,7),(51+30*i,67)],14,W)
            box(28,-13,46,48,W,10,4)
            for side in [-1,1]:paw(side*147,13,31)
        if u>.7:
            glints(u);heart(423,335,.78)
    elif u<3.8:
        t=u-2
        mat(u)
        title('그때 가고 싶었던','바로 그 학원',teal,56)
        box(47,287,426,380,'#ebb47c',17,5)
        box(62,301,397,372,'#ffefbe',10,5)
        for j in range(11):
            a=j*pi*2/11
            poly([(262,524),(262+180*cos(a),524+140*sin(a)),(262+181*cos(a+.18),524+144*sin(a+.18))],'#ffdc89',0)
        g=smooth((t+.04)/1.02)
        box(47-368*g,287,427,385,'#74bfb6',12,4)
        box(65-368*g,307,327,284,'#ceefea',8,4)
        for j in range(2):
            line([(126+45*j-368*g,472),(240+45*j-368*g,353)],15,W)
        box(403-368*g,415,35,130,'#fff3be',14,5)
        x=264+22*sin(t*5)
        if g>.3:
            with at(x,677,.24+.58*g):
                dob(0,-194-26*bump((t-.61)*2),1,'star',False,W,-5,1,3,0,5)
            spark(330,385,15);spark(177,432,19,W)
        tag(263,322,'성인반',31,teal)
        if t>1.01:note('저 왔어요!',352,406,30,183,wine)
    else:
        t=u-3.8
        rays(u,'#fff5d9','#ffe6b9',265,459)
        q=smooth((t-.18)/.45)
        title('나도 드디어','태권도 간다!',wine,58)
        lift=39*bump((t-.29)/.75)
        ax=148-14*q;ay=475-lift
        cx=390-19*q;cy=536-lift*1.36
        el(ax,678,87-12*lift/39,12,'#f3c284',0);el(cx,677,68-9*lift/39,9,'#f3c284',0)
        contactY=429+9*sin(t*6) if t<1.1 else 437+4*cos(4*t)
        tx=259; a=1.005;b=.74
        hit=smooth((t-.14)/.47)
        handA=lerp(87,(tx-17-ax)/a,hit),lerp(89,(contactY-ay)/a,hit)
        handB=lerp(-83,(tx+17-cx)/b,hit),lerp(58,(contactY-cy)/b,hit)
        dob(ax,ay,a,'joy' if hit>.57 else 'plain',False,W,0,0,-7,0,9,((-103,93),handA))
        with at(cx,cy,b):
            hero(0,0,1,'joy' if hit>.69 else 'star',False,7,(handB,(103,83)),sin(t*9),-7)
        if .45<t<.96:
            with at(tx,contactY,pop((t-.45)*7)*(1-smooth((t-.77)*5))+.01):
                for k in range(8):
                    with at(0,0,1,45*k):
                        poly([(-5,-33),(0,-63-6*(k%2)),(6,-33)],Y,2)
        if t>.58:
            heart(258,310+14*sin(6*t),1.34*pop((t-.58)*4)+.01)
            for j in range(20):
                x=(71*j+6+16*cos(4*t+j))%525;y=243+(j*151+118*(t-.61))%452
                if abs(x-250)<180 and 338<y<671:continue
                with at(x,y,1,120*t+j*20):poly([(-5,-8),(4,-8),(4,9),(-5,9)],[Y,F,G,B][j%4],1.4)
        if t>1.99:note('같이 가자!',267,683,34,228,teal)
def party(u):
    mat(u)
    title('전국 성인 태권도반','피구에 분식 파티까지?',wine,51)
    for i in range(7):
        x=i*87+13;y=260-13*cos(i+.2)
        poly([(x-24,y),(x+24,y),(x,y+35)],(R,Y,teal)[i%3],2.6)
    if u<1.45:
        t=u/1.45
        for j in range(2):
            x=[116,405][j];jump=bump((t-.36*j)/.53)
            ground(x,679,93-18*jump)
            dob(x,482-60*jump,1,'joy' if jump<.5 else 'star',bool(j),W if not j else Y,6*(1-2*j)*jump,jump*1.2,-6+j*14,0,6-12*j)
        x=-85+706*t
        y=343+218*(2*t-1)**2
        for j in range(3):
            line([(x-65,y+16*(j-1)),(x-113-14*(j%2),y+10*(j-1)+23-59*t)],6,W)
        with at(x,y,1,490*t):
            el(0,0,46,46,'#fa6b41',5)
            curve([(-35,-28),(-10,-2),(-22,38)],4,'#ad3024')
            curve([(19,-39),(15,-12),(38,17)],4,'#ad3024')
            el(-11,-21,9,6,W,0)
    else:
        t=u-1.45
        dob(127,424+5*sin(6*t),.84,'joy',True,Y,0,.9,4)
        dob(396,405+4*cos(7*t),.92,'star',False,W,0,.9,-7)
        box(-19,521,587,172,'#edb371',5,4)
        el(251,654,166,25,'#c18158',0)
        curve([(88,567),(147,654),(353,655),(417,567)],5,I,W)
        el(252,563,165,63,'#ffe9c4',5)
        el(252,563,154,56,'#bc3527',3)
        for i in range(14):
            r,j=divmod(i,5)
            with at(146+51*j+10*r,532+27*r+9*cos(j*2+r),.88,(-32,26,-13,17,-22)[j]):
                box(-29,-12,59,26,'#ff8141',12,3)
                line([(-17,-5),(9,-5)],4,'#ffe2a7')
        for i in range(7):
            line([(132+i*39,561+23*sin(i*17)),(142+i*39,555+23*sin(i*17))],7,'#8cba59')
        lift=smooth(t/.62); yy=542-141*lift
        with at(245+4*sin(t*8),yy,1,-16):
            box(-15,-37,31,76,'#ff8141',13,4);line([(-6,-24),(-6,18)],4,W)
        for j in range(2):line([(238+11*j,yy+3),(395+16*j,yy-52)],7,I);line([(238+11*j,yy+3),(395+16*j,yy-52)],3,'#f9cb8a')
        paw(403,yy-48,20)
        if lift>.9:spark(209,368,14);spark(263,345,10,W)
def signup(u):
    rays(u,'#fff0bb','#ffda85',268,409)
    tag(258,119,'전국 성인 태권도반',30,teal)
    txt(258,206,'닷새 만에',52,I,432,True,4,W)
    z=smooth(u/.54)
    count=2500 if z>=1 else 50*int(50*z)
    txt(258,311,f'{count:,}여 명' if z>=1 else f'{count:,}',86+9*bump((u-.46)/.36),wine,442,False,6,W)
    txt(258,404,'사전 신청',52,I,403,False,4,W)
    for i in range(5):
        t=max(0,u-i*.135);x=59+101*i
        jump=bump((t%1.72)/.68)
        ground(x,630,38)
        dob(x,542-34*jump,.44,'star' if i%2==0 else 'joy', i%2!=0,[Y,W,R,W,B][i],5*cos(t*6),jump,3)
    tag(257,685,'생활건강체육진흥회  /  연합뉴스 12.8',19,I)
    for i in range(26):
        x=(i*117+22+14*sin(5*u))%534
        y=(327*i+190*u)%653
        if 48<x<471 and y<433:continue
        with at(x,y,.83,i*23+117*u):poly([(-5,-9),(5,-9),(5,9),(-5,9)],[teal,R,B,W][i%4],1)
def cover():
    ink.begin(1.1,2)
    sky('#73c7d6','#ffedac')
    for i in range(8):
        x=78*i-22;y=356+36*sin(i*2)
        box(x,y,76,414,['#658ea1','#7aabc0','#639fa0'][i%3],4,3)
        for k in range(8):
            for j in range(2):box(x+11+32*j,y+17+39*k,20,23,'#ffecad' if (i+k+j)%3==0 else '#406784',3,0)
    box(-10,690,576,277,'#37617d',0,0)
    for x in range(-80,620,178):poly([(x,811),(x+107,811),(x+84,828),(x-23,828)],W,0)
    rays_col='#fff7df'
    box(18,83,504,241,rays_col,50,6)
    poly([(105,309),(156,365),(198,309)],rays_col,6)
    line([(106,313),(193,313)],23,rays_col)
    txt(265,157,'관장님,',61,I,429,False,0)
    txt(267,246,'회사로도 와요?',71,wine,469,False,2,W)
    hero(195,486,1.43,'star',False,-9,((-92,65),(98,-17)),.25,7)
    badge(126,611,1.21,11)
    streak(384,408,-25,1.14)
    with at(327,727,.93,-7):van(0,0,1,1.1,True)
    spark(440,489,25,W);spark(75,717,22);spark(63,362,17,W)
    tag(261,878,'성인 태권도',34,I,W)
    ink.img.save('032_handdrawn_cover_v2.jpg',quality=96,subsampling=0)
    ink.img.resize((144,256),Image.Resampling.LANCZOS).save('small.jpg',quality=95)
def paint(t,n=2):
    ink.begin(t,n)
    idx=bisect.bisect_right([round(a*15) for a,b,c in cues],round(t*15))-1
    partyStart=cues[4][1]
    numberStart=partyStart+2
    if idx<2:office(t)
    elif t<partyStart:ride(t-cues[2][0])
    elif t<numberStart:party((t-partyStart)*1.42)
    elif t<cues[5][0]+1:signup(t-numberStart)
    elif idx==5:memory(t-cues[5][0]-.99)
    elif idx<=8:classday(t-cues[6][0])
    elif idx==9:register(t-cues[9][0])
    elif idx<=12:flash(t-cues[10][0])
    else:ending(t-cues[13][0])
    if idx>=2 and t<cues[idx][1]:
        sub=cues[idx][2]
        cuts={5:('다들 어릴 때가','그리운가 했거든요?'),9:('서울에서 성인반에 등록한','한 직장인은요.'),10:('어릴 때 자긴','피아노를 배웠는데,'),15:('이제 내가 날','보내줄 수 있잖아요.') }
        if idx in cuts:
            p,q=cuts[idx]
            txt(252,747,p,34,I,437,False,4,W)
            txt(252,792,q,36,wine if idx==15 else I,439,False,4,W)
        else:txt(251,760,sub,36,I,437,False,4,W)
    if idx<=1:tag(256,774,'퇴근길  /  성인 태권도',26,I)
    return ink.img
def sheet():
    times=[0,.9,1.8,2.59,3.4,4.7,5.4,6.52,7.6,8.03,8.86,9.32,9.91,11.3,12.2,13.7,14.8,15.9,16.83,18.12,19.98,20.9,22.5,23.1,24.71,25.65,27,28.28,29.88,32.1]
    out=Image.new('RGB',(220*6,392*5))
    for k,t in enumerate(times):
        im=paint(round(t*15)/15).resize((218,388),Image.Resampling.LANCZOS)
        out.paste(im,((k%6)*220,(k//6)*392))
    out.save('stages.jpg',quality=92)
def render():
    output='032_성인태권도_손그림_v2.mp4'
    with sp.Popen([FF,'-v','error','-y','-f','rawvideo','-s','1080x1920','-pixel_format','rgb24','-framerate','15','-i','-','-i','mix.wav','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,fps=30,setsar=1','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-threads','3','-preset','veryfast','-c:a','aac','-b:a','192k','-movflags','+faststart',output],stdin=sp.PIPE) as p:
        for k in range(frames):
            im=paint(k/15)
            p.stdin.write(im.tobytes())
        p.stdin.close();assert p.wait()==0
    print(output,Path(output).stat().st_size)
if __name__=='__main__':
    cover()
    (render if 'render' in sys.argv else sheet)()
