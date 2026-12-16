"""Original linework for the four gym stories. Uses the channel's own Ink drawing primitives."""
import ink as k
from ink import at,xy,txt,curve,line,poly,box,el,heart,note,sat,smooth,pop,bump,lerp,hero,face,paw,spark,shadow,streak,sin,cos,sqrt,pi,I,W,P,R,Y,B,C,O,G,F
from PIL import Image,ImageDraw
import math
N='#203A50';D='#285784';M='#bce8dc';H='#ffe4b3';A='#9edbec';L='#efc391';V='#8875be';U='#fbefcd'
def stroke(p,r,fill,w=3):
    line(p,r+w*2,I);line(p,r,fill)
def badge(x,y,w,s,bg=Y,size=26):
    box(x-w/2,y-size*.75-2,w,size*1.5+4,bg,13,3);txt(x,y,s,size,W if bg in (G,N,R,D,V) else I,w-14)
def coin(x,y,z=1,a=0):
    with at(x,y,z):
        w=28*(.46+.54*abs(cos(a)));el(0,3,w,28,O,3)
        el(0,0,w,27,Y,3);el(0,0,w*.76,21,'#ffe98d',1.8,'#da882c')
        if w>16:txt(0,0,'W',27,'#9c4d21',w*1.25)
def barbell(x,y,z=1,a=0):
    with at(x,y,z,a):
        box(-95,-7,190,14,'#9aa9b0',3,3)
        for j in [-1,1]:
            box(j*58-12,-48,24,96,N,6,3);box(j*77-8,-37,16,74,B,5,3);line([(j*58-4,-38),(j*58-4,-13)],4,'#7ca0b4')
def plant(x,y,z=1):
    with at(x,y,z):
        for j in [-1,0,1]:
            with at(0,-38,1,31*j+3*sin(t*2)):
                el(0,-36,15,44,C if j else G,3);line([(0,0),(0,-60)],2,I)
        poly([(-30,-42),(30,-42),(23,0),(-22,0)],F,3);box(-35,-50,70,11,H,3,3)
def stars(x,y,n=6):
    for j in range(n):
        a=j*pi*2/n+.12*t;spark(x+191*cos(a),y+130*sin(a),8+3*sin(t*7+j),W if j%2 else Y)
def clock(x,y,z=1,fast=False):
    with at(x,y,z):
        el(0,0,62,62,W,4)
        for i in range(12):
            a=i*pi/6;line([(49*cos(a),49*sin(a)),(55*cos(a),55*sin(a))],2)
        a=.32+t*(2.4 if fast else .21);line([(0,0),(41*sin(a),-41*cos(a))],4,R);line([(0,0),(-31*cos(a/12),-31*sin(a/12))],6);el(0,0,5,5,I,0)
def decor(kind):
    # Draw full background, visible in both aspect ratios.
    if kind in ['burst','idea','worry','end']:
        c1,c2={'burst':('#fff1af','#ffdd6c'),'idea':('#dff7ed','#b6eddc'),'worry':('#ffe3c6','#ffc6a5'),'end':('#fff1c9','#ffe58c')}[kind]
        k.img.paste(c1,(0,0,k.img.width,k.img.height))
        x,y=(270,490) if short else (640,250)
        for j in range(18):
            a=j*math.tau/18+t*.05
            poly([(x,y),(x+1200*cos(a),y+1200*sin(a)),(x+1200*cos(a+.17),y+1200*sin(a+.17))],c2,0)
        return
    if kind in ('data','paper','night'):
        k.img.paste({'data':'#fcf7e8','paper':'#fff6e0','night':N}[kind],(0,0,k.img.width,k.img.height))
        for j in range(0,1000,25):
            c='#f6ead2' if kind!='night' else '#29455b'
            line([(j,0),(j,970)],1,c);line([(0,j),(970,j)],1,c)
        return
    y=656 if short else 397
    k.img.paste({'room':'#ffe5ca','gym':'#c6e8e6','office':'#c8d9eb','party':'#ffddc2','home':'#fce5cf'}.get(kind,'#ffead2'),(0,0,k.img.width,k.img.height))
    box(-9,y,1010,400,L,0,0);line([(-3,y),(988,y)],3,I)
    for j in range(0,20):
        x=(j*373)%970;line([(x,y+18+j*37%220),(x+72,y+18+j*37%220)],2,'#e6ae77')
    if kind in ('gym','office','room','party','home'):
        for x in range(-48,1000,326):
            sky=kind in ('office','party')
            box(x,y-362,306,286,W,12,3,'#735747')
            box(x+10,y-352,286,262,'#6880a6' if sky else '#bce8f7',7,2,'#8c8279')
            if sky:
                el(x+220,y-305,23,23,H,0)
                for j in range(6):el(x+28+j*30,y-327+j*j%53,2,2,W,0)
            else:
                for c in [0,1]:
                    u=x+75+c*122+13*sin(.3*t+c);v=y-298+c*28
                    for a,b,r in [(-21,0,13),(0,-6,21),(22,0,13)]:el(u+a,v+b,r,r,W,0)
                    box(u-32,v,64,11,W,2,0)
            for j in range(5):
                h=53+(j*j*31+x)%84
                box(x+13+j*56,y-91-h,55,h,'#3d5875' if sky else '#9bd0da',1,0)
                for a in [0,1]:
                    for b in range(h//27):
                        box(x+24+j*56+a*20,y-109-24*b,10,12,H if sky and (j+a+b)%3 else '#cbebec' if not sky else '#637897',1,0)
            box(x+147,y-355,12,268,W,1,2,'#94857a');box(x+9,y-176,288,10,W,1,1,'#94857a')
        box(-4,y-25,985,25,U,0,2)
        if short:plant(493,y-1,.7)
        else:plant(900,y-2,.9);plant(44,y-2,.78)
    if kind=='party':
        for j in range(0,1000,245):
            curve([(j-70,0),(j+52,63),(j+175,0)],3)
            for q in range(5):
                x=j-42+q*46;v=61-(x-j-53)**2*.0037
                poly([(x-13,v),(x+13,v),(x+3*sin(t*4+q),v+31)],[R,Y,C,B,W][q],2)
def eyeskin(m='huh',cat=False,z=1,x=0,y=0):
    hero(x,y,z,m,cat,6*sin(t*3),((-106,75+20*sin(t*4)),(90,57-34*cos(t*4))),0,3)
def runner(x,y,z=1,cat=True,m='joy',belt=True,move=1):
    with at(x,y,z):
        a=t*11;bob=abs(sin(a))*10*move;v=76-bob
        if belt:
            box(-152,118,310,25,N,11,4);box(-143,111,292,13,'#859699',6,3)
            for j in range(6):
                q=-127+(j*45-t*135)%270;line([(q,117),(q+10,117)],2,W)
            for j in [-1,1]:el(127*j,133,8,8,Y,2)
        for j in [-1,1]:
            u=cos(a)*j*45*move; yy=98+min(sin(a)*j,0)*27*move
            stroke([(j*21,v-27),(j*21+u*.32+12,v+5),(u+12*j,yy)],20,W)
            box(u+12*j-14,yy-9,41,21,R if cat else D,8,3);line([(u+12*j-12,yy+7),(u+12*j+23,yy+7)],3,W)
        with at(-8,v-115,.77):
            box(-71,21,144,119,C if cat else F,37,4)
            if not cat:line([(-66,107),(66,107)],10,W)
            for j in [-1,1]:
                u=cos(a)*j*38*move; yy=89+sin(a)*j*17*move
                stroke([(j*60,82),(j*89-u,110),(j*100-u,yy)],23,C if cat else F)
                paw(j*100-u,yy,19,W if not cat else O)
            face(5,0,m,t,cat,-4+3*sin(a),5)
        if belt:
            stroke([(142,118),(145,61),(167,-59)],13,B)
            stroke([(89,-26),(155,-26)],11,N)
            with at(165,-68,1,13):
                box(-34,-29,68,63,I,8,3);box(-27,-22,54,32,G,3,2);txt(0,-4,'GO!',21,W,45)
                for j in [-1,0,1]:el(j*16,22,4,4,F if j else Y,0)
def pig(x,y,z=1):
    with at(x,y,z):
        for j in [-1,1]:box(52*j-14,43,28,36,F,9,4)
        el(0,0,106,67,'#ff9f98',4)
        poly([(-78,-29),(-98,-82),(-44,-57)],F,4);el(-94,10,25,21,'#fb7d83',4)
        for j in [-1,1]:el(-94+8*j,9,3,8,I,0)
        el(-63,-9,5,7,I,0);el(-42,5,13,7,F,0)
        line([(-10,-55),(38,-55)],6)
        curve([(107,1),(122,-11),(124,-26),(111,-23),(119,-13),(138,-18)],4)
def calc(x,y,z,words):
    with at(x,y,z):
        box(-119,-159,238,328,G,18,5);box(-119,-168,238,325,M,19,5);box(-103,-149,206,70,'#fbffda',7,3)
        txt(0,-110,words,36,I,191)
        for i,ch in enumerate('789÷456×123-0C=+'):
            a,b=i%4,i//4;u=-100+a*52;v=-61+b*53
            hit=int(t*5)%16==i
            box(u,v+4,43,45,N,9,2);box(u,v+hit*5,43,45,Y if hit else (O if a==3 else W),9,3)
            txt(u+21,v+23+hit*5,ch,26,I,35)
        a,b=(1.6+1.36*sin(t*5)),(1.6+1.33*cos(t*3))
        u=-78+a*52;v=-37+b*53
        paw(u+2,v+4,17)
def phone(lines,p,reply=False,erase=False):
    with at(74,2,1):
        box(-153,-195,306,390,I,29,4)
        box(-145,-187,290,372,'#c5e4ef',23,0)
        box(-39,-181,78,12,I,6,0);txt(0,-143,'우리 동네 헬스장',21,I,228)
        for i,s in enumerate(lines):
            if p<.16*i:continue
            yy=-79+i*66+16*(1-smooth((p-.16*i)*6))
            r=(i==len(lines)-1 and reply)
            if erase and r:s=s[:max(0,int(len(s)*(1-smooth((p-.18)/.62))))]
            box(-126+(16 if r else 0),yy-28,235,54,Y if r else W,15,2)
            txt(-9+(16 if r else 0),yy,s,26,I,214)
        box(-126,124,253,41,W,17,2)
        txt(-29,144,'답장하기',18,'#7c8d95',164)
        el(99,144,15,15,Y,1);line([(92,144),(99,137),(106,144)],2);line([(99,139),(99,152)],2)
    hero(-154,43,.81,'joy' if reply and not erase else 'huh',False,7*sin(3*t),((-90,103),(68,53)),0,5)
    if p<.38:streak(-63,-164,-135,.83)
def cal(p,action):
    box(-234,-173,468,350,W,15,4)
    box(-233,-179,466,55,G,11,4)
    txt(0,-150,'출석 달력    ·    24회' if action!='last' else '마지막 출석일은?',29,W,370)
    for u in [-183,183]:box(u-7,-192,14,29,Y,6,3)
    for i in range(12):
        u=-218+i%4*111;v=-112+i//4*92
        box(u,v,103,84,'#fff5cc' if i<3 and action in ['cluster','last'] else '#fbf8f0',8,2.2,'#cbbda4')
        txt(u+51,v+15,str(i+1)+'월',18,I,65)
    for i in range(24):
        old=i//2;new=i//8
        if action=='fill' and p<(i*.027):continue
        f=smooth((p-.008*i)/.66) if action=='move' else int(action in ['cluster','last'])
        x=lerp(-218+old%4*111+35+i%2*34,-218+new*111+18+i%4*22,f)
        y=lerp(-61+old//4*92,-73+(i//4%2)*25,f)-45*sin(pi*f)
        r=lerp(12,9,f)
        el(x,y,r,r,'#ffebe1',2.5,R);line([(x-r*.56,y),(x-r*.18,y+r*.35),(x+r*.5,y-r*.43)],2,R)
    if action=='last':
        with at(84,0,1+.05*sin(t*6)):
            el(0,0,51,51,None,6);line([(38,39),(89,89)],11);el(0,0,44,44,Y,0);txt(0,0,'3월',31,R)
def paint(s,p):
    f=smooth(p*3);q=sin(t*4);w=cos(t*6);u=t*2
    if s in ('risk','paid','friend','app','blank','card','missed'):
        if s in ('blank','missed'):
            box(-214,-135,428,265,W,18,4);box(-214,-151,428,62,F,13,4)
            txt(0,-119,'이번 주' if s=='missed' else '마지막 출석 이후',35,I,402)
            n=3 if s=='missed' else 7
            for i in range(n):
                x=(i-(n-1)/2)*(375/n)
                if n==7:
                    txt(x,-58,'월화수목금토일'[i],22,I)
                    for j in range(2):
                        y=-6+j*65;box(x-22,y-23,45,49,P,6,2)
                        if i+j*7<14*min(1,p*1.65):
                            line([(x-11,y),(x+10,y)],4,R)
                else:
                    txt(x,-43,'월수금'[i],32,I);box(x-52,-12,104,118,U,12,3)
                    if i==0 or i==2 and p>.53:
                        el(x,43,31,31,'#ffe0d4',4,R);txt(x,45,'출석',24,R,57)
                    if i==2 and p>.54:spark(x+25,8,24+3*q)
            if n==7 and p>.58:badge(0,105,204,'14일 미출석',R,27)
            return
        if s in ('app','risk'):
            box(-220,-153,391,264,N,16,4);box(-207,-140,365,228,W,10,3);box(-45,110,51,40,N,3,3);box(-92,143,142,10,N,4,3)
            txt(-100,-106,'출석 관리',29,N,285);line([(-185,-82),(142,-82)],2)
            for j in range(3):
                y=-51+j*51;el(-163,y,15,15,[C,Y,F][j],2)
                txt(-47,y,['운동 중','회원권 만료 예정','14일 미출석'][j],23,R if j==2 else I,168)
                line([(65,y),(122,y)],8,H if j!=2 else F)
            hero(133,47,.76,'panic' if s=='risk' else 'huh',False,-7+q*6,((-96,14),(82,94)),0,-4)
            if s=='risk':badge(120,-89+q*3,210,'위험 회원',R,37);streak(202,-129,-25)
        elif s=='paid':
            hero(95,-25,1.08,'joy',False,3*q,((-110,64),(88,35)))
            with at(-101,-6+q*7):
                box(-108,-108,208,233,W,8,4);txt(-4,-72,'헬스 회원권',31,I,180)
                for j in range(3):line([(-82,-29+30*j),(72-13*j,-29+30*j)],4,'#b9c4bd')
                badge(2,69,196,'결제 완료',G,33)
            stars(0,-4)
        elif s=='card':
            hero(97,0,.92,'star',False,q*4,((-92,98),(83,30)))
            with at(-88+23*q,48,1,-10):
                box(-111,-62,222,137,D,12,4);box(-90,-21,46,34,Y,6,2)
                for a in range(4):line([(-87+44*a,38),(-62+44*a,38)],5,W)
                txt(48,-34,'GYM',26,W,84)
            coin(55,-118+10*q,1.4,t*2)
        else:
            hero(-109,-16,.92,'joy',False,-8,((-86,92),(96,28+18*q)))
            hero(113,-15,.91,'joy',True,7,((-101,42-24*q),(100,77)));heart(0,-111,1.43)
    elif s in ('huh','star','shock','zoom','flex','lift','shrug','idea','cheer','laugh'):
        m={'shock':'panic','zoom':'panic','lift':'squint','flex':'joy','idea':'star','cheer':'joy','laugh':'joy'}.get(s,s)
        if s=='zoom':
            with at(0,20,1.64+.16*f):face(0,0,m,t,False,q*3)
        elif s in ('flex','lift'):
            h=-168+86*(1+cos(t*4))/2;hero(0,-20,.98,m,False,q*4,((-92,h+20),(92,h+20)));barbell(0,h,1.49,q*3)
        else:
            y=-9-12*abs(q) if m=='joy' else -21
            hero(0,y,1.08,m,False,q*7,((-128,48+22*q),(128,46-20*q)))
            if s in ('huh','shock','shrug'):txt(159,-108+q*11,'?!' if s=='shock' else '?',80,R,112,False,4)
            else:stars(0,-8)
    elif s in ('queue','run','solo','empty','pair','walk'):
        if s=='queue':
            runner(-79,4,.94,True);hero(158,33,.7,'squint',False,7*q,walk=q*.6)
            txt(161,-78,'...',43,N)
        elif s=='pair':
            runner(-124,55,.64,False);runner(103,51,.65,True);heart(-10,-111,1.6)
        elif s=='empty':
            box(-187,94,342,26,N,12);stroke([(135,106),(160,-69)],14,B);stroke([(65,-58),(158,-58)],14,B);box(113,-130,92,80,N)
            txt(158,-90,'OFF',23,W)
            for i in range(3):line([(-196+i*73+q*11,8+i*17),(-125+i*73+q*11,8+i*17)],4,'#77adac')
        else:
            runner(-18+((p-.55)*170 if s=='walk' else 0),5,1.15,s=='run','joy' if s!='walk' else 'huh',s!='walk',.65 if s=='walk' else 1)
            streak(-163,-77,184,.95)
    elif s=='timer':
        box(-216,-106,432,243,N,20,5);box(-186,-79,372,118,'#163031',17,3)
        txt(0,-15,'00:0'+str(int(p*5)),88,'#a3ffb1',343)
        for j in [-1,0,1]:box(-27+j*115,64,54,35,[C,Y,R][j+1],10)
        txt(0,-143,'운동 시간',36,I,330,False,3)
    elif s in ('towel','water','soap'):
        if s=='water':
            box(-106,-165,33,50,B);stroke([(-90,-122),(32,-122),(33,-71)],26,A)
            box(-9,-96,87,28,N);box(-33,-75,135,26,A)
            for j in range(7):
                for z in range(3):
                    r=(t*2.3+j*.13+z*.32)%1
                    line([(34+(j-3)*(18+r*15),-39+180*r),(34+(j-3)*(18+r*15)+2*j-6,-25+180*r)],4,B)
            hero(-109,33,.7,'joy')
        else:
            hero(106,-8,.9,'joy',False,6*q,((-95,41),(97,97)))
            with at(-110,0):
                for j in range(3):
                    y=-174+245*((p*1.2+j/3)%1)**2
                    with at(12*q,y,1,10*w):box(-61,-23,122,46,[W,C,Y][j],12,3);line([(-39,-10),(-39,10)],4,F)
                poly([(-115,3),(117,3),(90,153),(-87,153)],C,4)
                box(-120,-6,240,28,M,7,4)
                txt(0,83,'수건 반납',34,I,163)
    elif s in ('donate','money','noextra','bill','salary','lastpay','payagain','stop'):
        if s in ('donate','money'):
            pig(61,51,1.27);hero(-162,57,.6,'panic' if s=='donate' else 'joy',False,4*q,((-93,89),(78,3)))
            for j in range(3):
                f0=(p*1.1+j/3)%1;coin(73,-176+142*f0**2,.98,6*f0)
        elif s in ('bill','salary'):
            box(-151,-139,302,286,W,9,4);txt(0,-99,'운영비',39,I)
            for j,a in enumerate(['임대료','인건비','수도 요금']):
                y=-36+62*j;txt(-53,y,a,28,I);txt(75,y,'↓' if j==2 else '=',33,B if j==2 else R)
                line([(-121,y+27),(121,y+27)],1,L)
        else:
            box(-201,-127,402,256,W,17,4);box(-200,-128,400,61,N,15,4);txt(0,-96,'피트니스  ·  회비 내역',26,W)
            for j in range(2):
                y=-16+83*j
                txt(-106,y,['출석','결제'][j],31,I)
                for i in range(4):
                    x=-14+i*54
                    ok=i==0 or j==1 and (s!='stop' or i<3)
                    el(x,y,21,21,'#e6f5e7' if ok else '#fff3e0',2)
                    if ok and j:coin(x,y,.67,t*.65)
                    elif ok:line([(x-10,y),(x-4,y+7),(x+10,y-8)],4,G)
                    else:line([(x-9,y),(x+9,y)],3,R)
            if s=='noextra':badge(0,137+3*q,205,'회비 그대로',Y,27)
    elif s in ('cost','visits','amount','button'):
        calc(61,0,.99,{'cost':'총액 ÷ 개월','visits':'총액 ÷ 횟수','amount':'₩ 300,000','button':'?  ?  ?'}[s])
        hero(-144,62,.65,'panic' if s in ('amount','visits') else 'huh',False,4*q,((-90,105),(82,14)),0,4)
    elif s in ('fill','move','cluster','last','all'):
        cal(p,s)
    elif s in ('price','daily','qtr','discount','shorter','diff','annual'):
        data={'price':('비앤핏  상시 요금','1개월','110,000원','12개월','479,000원','2026. 10. 27. 기준'),
              'discount':('한 달로 나누면','1개월권','110,000원','연간권','약 39,917원','연간권 총 479,000원'),
              'daily':('매달 2회씩  ·  1년','일일권','528,000원','연간권','479,000원','연간권 49,000원 절약'),
              'qtr':('1~3월  ·  매달 8회','연간권','479,000원','3개월권','179,000원','같은 24회  ·  30만 원 차이'),
              'diff':('똑같이 24회','연간권','479,000원','3개월권','179,000원','차액 300,000원'),
              'annual':('비앤핏  상시 요금','일일권','22,000원','연간권','479,000원','운동복 · 사물함 별도'),
              'shorter':('회원권이 끝나는 날','연장','운동 계속','보류','회비도 휴식','그때 다시 결정할 수 있다')}[s]
        box(-221,-163,442,334,W,16,4);box(-220,-164,440,78,N,13,4);txt(0,-124,data[0],32,W,405)
        for j in range(2):
            y=-37+81*j
            if j:box(-204,y-35,408*smooth(p*3)+.1,70,'#fff0a3',9,0)
            txt(-128,y,data[1+j*2],30,I,138);txt(78,y,data[2+j*2],39,G if j else I,246)
        line([(-194,92),(194,92)],2);txt(0,133,data[-1],27,R,393)
    elif s in ('ret','ret2','growth','gap'):
        grow=s=='growth'
        info=[('23년 12월','100',.74),('24년 1월','133.23',1)] if grow else [('주 0.8회 미만','11.4개월',.52),('주 2회 이상','21.9개월',1)]
        box(-231,-165,462,333,W,19,3)
        txt(0,-127,'다짐  ·  회원권 구매자 지수' if grow else '회원 유지 기간  ·  중앙값',30,N,425)
        for j,(name,num,factor) in enumerate(info):
            y=-77+111*j;txt(-111,y,name,25,I,192)
            txt(112,y,num,31,G if j else R,185)
            box(-201,y+23,402,38,'#ede9de',11,0)
            box(-201,y+23,max(4,402*factor*smooth(p*3-.33*j)),38,G if j else O,11,0)
        txt(0,132,'전월 대비 +33.23%' if grow else '가입 첫 12주  ·  주 평균 방문',22,I,395)
    elif s in ('party','duck','cook','movie','share'):
        if s=='movie':
            box(-198,-159,396,187,I,14,5);box(-181,-143,362,152,N,6,1);el(0,-68,56,56,W,0);txt(0,-66,str(3-int(p*2.99)),63,I)
            for i in range(6):box(-242+81*i,42,78,123,'#ce5153',20)
        hero(-111,-26+q*6,.86,'joy',False,q*5,((-96,52),(82,56)))
        hero(106,-25+w*5,.88,'joy',True,-q*4,((-79,49),(105,71)))
        box(-251,80,502,70,L,8,3);box(-251,80,502,28,H,7,3)
        if s=='party':
            for i in range(17):
                x=(i*137%440)-220;y=-195+(i*79+t*120)%270
                line([(x,y),(x+7*cos(i+t),y+9)],5,[C,R,Y,B][i%4])
        if s=='cook':
            el(0,64,102,33,N)
            for i in range(5):el(-67+i*33,56+8*sin(i*4),23,14,O,2)
            for i in range(7):el(-69+i*22,54+q*5,3,3,I,0)
        elif s=='movie':
            box(-45,17,90,87,F)
            for i in range(12):el(-39+i%4*25,10-(i//4)*13+q*3,15,13,Y,2)
        else:
            with at(0,69,1.44 if s=='duck' else 1.08):
                el(0,0,120,38,W,4);el(0,-7,104,30,C,2)
                for i in range(7):
                    with at(-76+24*i,-11+4*sin(i),1,-21):
                        el(0,0,21,25,'#a64a32',2.4);el(0,0,16,19,'#ec9a7d',1.8);line([(-8,-12),(0,-15),(9,-13)],3,'#ffe6ad')
                if s=='duck':
                    for i in [-1,0,1]:curve([(i*36,-44),(i*36-6*q,-60),(i*36+5*q,-75),(i*36,-88)],3,W)
    elif s in ('office','desk','work','late','home','door','laptop'):
        if s in ('door','home'):
            box(-103,-171,206,318,N,8,4);box(-89,-155,178,296,G,3,3)
            box(-63,-134,129,95,M,3,3);txt(0,-85,'GYM',39,N)
            el(54,11,12,12,Y,3)
            hero(-167+112*f,39,.72,'joy',False,q*4,walk=sin(t*11))
            if s=='door':heart(118,-106,1.25)
        else:
            clock(164,-114,.65,s=='late')
            hero(-45,-18,1,'panic' if s in ['work','late'] else 'joy',False,q*5)
            box(-233,85,466,81,L,8,4)
            h=89*(1-.9*(smooth((p-.2)*2) if s=='laptop' else 0))
            box(-161,93-h,239,h,'#899dad',8,4)
            if h>65:el(-43,91-h*.5,12,12,U,0)
            box(-171,90,280,13,N,4,2)
            box(124,26,50,62,W);el(149,29,23,6,'#815339',2)
            if s=='work':badge(-57,-151+5*q,315,'잠깐 같이 볼까요?',Y,28)
    elif s in ('welcome','txt','reply','sorry','delete','invite','send'):
        phone({'welcome':['요즘 센터에서','뵙기 어려워','안부 여쭙니다.'],'txt':['오랜만이에요!','잘 지내시죠?'],'reply':['잘 지내시죠?','저 오늘 가요!'],'sorry':['잘 지내시죠?','죄송해요…'],'delete':['잘 지내시죠?','죄송해요…'],'invite':['저 오늘 가는데','같이 가실래요?'],'send':['잘 지내시죠?','오늘 몇 시까지 하세요?']}[s],p,s in ['reply','sorry','delete','send'],s=='delete')
    elif s in ('prize','bonus','champ','reward'):
        hero(-94,-17,.93,'star',False,-5*q,(( -92,51),(79,36)))
        with at(100,-4+9*q):
            if s=='bonus':
                coin(0,0,3.4,0);badge(0,108,158,'+ 9센트',G)
            else:
                for i in [-1,1]:el(i*62,-39,42,49,Y,4);el(i*62,-40,28,35,U,3)
                box(-16,4,32,90,Y);box(-63,78,126,24,N)
                curve([(-75,-99),(75,-99),(68,-18),(38,21),(0,32),(-38,21),(-68,-18)],4,I,Y)
                spark(0,-44,34,W)
        stars(0,-19)
    elif s in ('clock','next'):
        clock(67,-14,2.08,True);hero(-117,45,.73,'huh',False,5*q,walk=q)
    else:raise ValueError(s)
def frame(ch,scene,time,progress,sub='',sz=2,thumb=False):
    global short,t
    short=ch>6;t=time
    kind,first,second,fx,bg,source=scene
    x,y=(540,960) if short else (960,540)
    k.begin(time,sz)
    if not short:k.img=Image.new('RGB',(x*sz,y*sz),P);k.d=ImageDraw.Draw(k.img)
    decor(bg)
    cc=W if bg=='night' else I
    c0=N if bg!='night' else W
    def headline(xx,yy,mw,a,b,secondary):
        if not a:return
        txt(xx,yy-48,a,42,c0,mw,True,3,W if bg!='night' else N)
        txt(xx,yy+20,b,59 if short else 53,secondary,mw,False,5,W if bg!='night' else N)
        curve([(xx-mw*.32,yy+66),(xx,yy+61),(xx+mw*.31,yy+63)],6,Y)
    pal=G if bg in ('worry','data') else R if bg!='night' else Y
    if short:
        headline(260,177,472,first,second,pal)
        with at(257,486,1+.017*sin(pi*progress)):paint(kind,progress)
        if source:txt(250,710,source,18,N,455,False,2,W)
        if sub:txt(250,771,sub,34,I,440,False,4,W)
    else:
        rev=kind in ('paid','donate','queue','cost','visits','app','office','ret2','party','friend','water','pair','move','welcome','laptop','card','late','idea','invite','delete','send')
        action=kind in ('queue','run','walk','door','party','duck','solo','share','lift','empty','pair','desk','work','late','cook','movie','timer','water','towel','zoom','laptop')
        if thumb:rev=True;action=False
        xx=683 if rev else 256;center=269 if rev else 689
        if thumb:
            with at(272,259,1.13):paint('donate',progress)
            txt(688,197,'올해도',80,N,410,True,6)
            txt(688,299,'기부했습니다',92,R,476,False,7)
            curve([(504,366),(683,355),(875,365)],10,Y);return k.img
        if action:
            if bg in ('gym','room','home','office','party'):
                box(xx-191,109,382,167,'#fffcf0',28,3)
                poly([(xx-21,272),(xx-4,298),(xx+12,272)],'#fffcf0',0)
                line([(xx-21,275),(xx-4,298),(xx+12,275)],3)
            headline(xx,191,351,first,second,pal)
            if kind in ('queue','run','solo','walk','pair','empty'):
                barbell(xx,368,1.03,-5)
                with at(xx-124,348,.64):box(-22,-39,46,82,C,8);box(-15,-54,32,17,N,5)
            else:
                for j in [-1,1]:spark(xx+j*79,324+8*sin(t*4+j),17,Y)
        else:
            headline(xx,157,380,first,second,pal)
            if kind in ('clock','next','laugh'):
                if kind=='laugh':heart(xx,345,1.6)
                else:barbell(xx,340,.94,4*sin(t*4))
            elif kind in ('risk','paid','friend','money','button','calc','cost','visits','amount','card','send','delete','invite','txt','welcome','sorry','app','huh','star','idea','shock','donate'):
                if kind in ('friend','invite','welcome','send','txt','sorry','delete'):
                    heart(xx,335,2+.18*sin(t*3));spark(xx-85,304,15);spark(xx+90,367,12,W)
                elif kind in ('cost','visits','card','money','amount','donate','paid','button'):
                    for j in [-1,0,1]:coin(xx+70*j,336+14*sin(t*4+j),1.09,t+j)
                else:
                    barbell(xx,335+sin(t*3)*3,1.03,7*sin(t*2));spark(xx-125,289,13);spark(xx+125,366,12,W)
            else:
                hero(xx,315,.67,'star' if pal==G else 'huh',False,4*sin(t*3),((-105,81),(122,11+22*sin(t*5))),0,-4 if rev else 4)
        with at(center+(progress-.5)*7,243,1.03+.022*sin(pi*progress)):paint(kind,progress)
        if source:
            mw=min(814,24+len(source)*16)
            box(480-mw/2,8,mw,29,W,10,1.6);txt(480,22,source,16,N,mw-10)
        if sub:
            tw=min(889,k.font(round(32*sz),False).getlength(sub)/sz+52)
            box(480-tw/2,455,tw,58,N,17,0);txt(480,484,sub,32,W,tw-24)
    return k.img
