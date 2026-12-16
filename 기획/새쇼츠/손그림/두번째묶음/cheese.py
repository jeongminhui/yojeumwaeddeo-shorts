"""025 | 다섯 팩에서 둘이 먹을 한 접시로."""
from ink import *
def wedge(x,y,s=1,c=Y,a=0):
    with at(x,y,s,a):
        poly([(-42,-3),(35,-24),(44,10),(40,35),(-42,22)],'#ef9e36',3.7)
        poly([(-42,-3),(18,-37),(40,-24),(44,10)],c,3.4)
        for u,v,r in [(16,-17,7),(30,-3,4),(-7,12,4),(24,21,7)]:el(u,v,r,r*.78,'#bd6b2c',0)
def pack(x,y,s,k,a=0):
    with at(x,y,s,a):
        box(-54,-66,108,132,[C,F,'#96ceec','#efadbc','#f2c164'][k],10,4)
        box(-45,-42,90,91,W,10,2)
        wedge(0,12,.82,[Y,'#ffe999','#ffbf45','#fff5cb','#ffb527'][k])
        txt(0,-26,['고다','체다','에멘탈','브리','콜비'][k],22,I,76)
        for j in [-1,1]:line([(-46,57*j),(45,57*j)],2.5)
def platter(x,y,s,t,reveal=1):
    with at(x,y,s):
        el(0,7,173,78,'#8bbfc4',4)
        el(0,-5,172,76,W,4)
        el(0,-6,154,62,'#fff2c7',2)
        if reveal>.05:
            for i in range(4):
                with at(-120+i*15,-13-125*(1-pop((reveal-i*.06)*3)),1,-12):
                    box(-17,-30,36,65,'#d88840',7,2.5)
                    for j in range(3):el(0,-16+j*14,2,2,'#8d5325',0)
        if reveal>.25:wedge(-25,-33-114*(1-pop((reveal-.25)*3)),1.18,Y,-9)
        if reveal>.4:
            for k in range(4):
                u=36+k*21;v=-24+sin(k)*11-120*(1-pop((reveal-.4)*3))
                el(u,v,23,25,'#e35549',2.5)
                for j in range(3):el(u+sin(j*3)*9,v+cos(j*2)*9,3,3,'#ffb9a3',0)
        if reveal>.53:wedge(54,19-117*(1-pop((reveal-.53)*3)),.94,'#fff9d8',9)
        if reveal>.68:
            for k in range(8):
                u=-77+k%4*19+(k//4)*9;v=14+k//4*19-94*(1-pop((reveal-.68)*3.1))
                el(u,v,12,13,'#9ec94d',2.4);el(u-4,v-4,3,3,W,0)
        if reveal>.94:
            for i in range(4):
                el(118,21-i*7,20,9,'#ffd587',2.1)
def garland(t):
    curve([(0,49),(265,92),(545,51)],2.6)
    for k in range(9):
        u=31+59*k;v=54+38*sin(pi*u/540)
        el(u,v,7,9,Y if k%2 else F,1.7)
def cheese(t):
    if t<2.53:
        rays(t);header('친구 한 명 오는데','치즈 다섯 팩?')
        hero(186,467,1.28,'panic',tilt=-6,arms=((-76,51),(111,83)))
        floor(669)
        for k in range(5):pack(342+13*sin(k*3+t*3),611-k*61+4*cos(k+t*6),.71,k,(k-2)*3)
        paw(289,568,26);streak(433,324,-40)
        if t>.84:note('딩동!',93,313+5*sin(t*7),39,129,R)
    elif t<4.82:
        header('조금씩 골고루','이렇게 차려 볼까?',G,49);garland(t)
        hero(267,426,1.17,'star',tilt=3,arms=((-98,33),(98,33)))
        floor(540);platter(264,613,1.12,t,sat(.13+(t-2.53)*.59));spark(465,548);spark(61,564)
    elif t<7.84:
        header('한 종류에 한 팩씩','언제 다 먹지?' if t>6.37 else '하나, 둘… 다섯!')
        hero(260,431,1.29,'panic' if t>6.25 else 'huh',tilt=-6+8*sin(t*6))
        floor(636)
        for i in range(5):
            p=pop((t-4.785-i*.27)/.37)
            if p>0:pack(88+i*89,605-290*(1-p)+9*cos(3*i),.85,i,4*sin(t*6+i))
        if t>6.42:streak(420,357,-38)
    elif t<11.97:
        if t<9.1:
            awning('편의점',t,'#73549d',335);floor(670);header('편의점에서 발견','둘이 먹을 만큼!',G)
            hero(119+125*smooth(t-7.84),469,.98,'star',True,6,((-78,33),(102,21)),sin(t*10))
            platter(336,603,.67,t)
        else:
            rays(t,'#fff2e0','#ffdfc9');header('한 접시에 골고루','치즈 플래터',R)
            with at(264,464,1.25,2*sin(t*4)):platter(0,0,1,t,sat(.12+(t-9.08)*.62))
            for a in [-1,1]:paw(264+a*169,550,39)
            note('두 사람 몫이면 충분해',265,662,36,445);glints(t)
    elif t<16.71:
        txt(265,137,'CU 플래터 전체 매출',42,G)
        note('1~11월 같은 기간 비교',266,202,34,441)
        floor(645)
        for j in range(2):
            u=128+249*j
            p=smooth((t-13.46)/1.79) if j else 0
            h=43+280*p
            box(u-86,641-h,172,h+3,[C,Y][j],8,4)
            platter(u,612-h,.54,t);txt(u,691,['2025년','2026년'][j],30)
        if t>=15.18:
            txt(378,451,'약 7.5배',43,R,164,outline=3)
            spark(256,340);spark(483,290)
        hero(146,377,.71,'star' if t>15.15 else 'huh',tilt=-7,look=5)
    elif t<20.79:
        header('외식은 비싸고' if t<18.1 else '집에서 다 만들기엔','텅…' if t<18.1 else '설거지가 산더미')
        hero(264,432,1.21,'panic' if t<18.1 else 'squint',tilt=6)
        floor(584)
        if t<18.1:
            box(180,531,176,123,'#b5694d',16,4);box(174,557,175,104,'#ef9161',14,4)
            box(295,583,69,36,'#aa563a',8,4);el(321,600,7,7,Y,1.8)
            p=smooth((t-16.75)/1.26);el(270+152*p,558-196*sin(pi*p)+88*p,20,20,Y,3);txt(270+152*p,558-196*sin(pi*p)+88*p,'₩',21)
        else:
            for j in [-1,1]:
                for k in range(3+int(4*sat((t-18.1)*.55))):
                    u=269+129*j+6*sin(k+t*6);v=637-k*25
                    el(u,v,95,27,'#b7d6e3',3);el(u,v-9,97,20,W,3)
    elif t<23.28:
        header('오늘 필요한 건','치즈 다섯 팩?')
        for i in range(5):
            p=smooth((t-22.05-i*.08)/.73);pack(90+i*88-538*p,456-42*sin(i*.94)-14*sin(t*6-i),.9,i,-9+4*i-14*p+5*sin(7*t+i))
        if t<22.4:
            for a in [-1,1]:
                v=smooth((t-20.84-(a+1)*.13)*3.7)
                if v>0:line([(185,423+a*83),(185+159*v,423+a*(83-166*v))],14,R)
        note('다 먹으려면 며칠인데…',262,620,37,430)
    else:
        rays(t,'#ffefdb','#ffdebf');garland(t);header('친구랑 오늘','딱 한 접시!',R)
        hero(147,441,.99,'joy',tilt=6,arms=((-73,66),(103,36)))
        hero(386,439,.94,'star' if t<24.12 else 'joy',True,-7,((-98,36),(82,91)))
        floor(557);platter(264,618-9*bump((t-23.31)*2),1.03,t)
        heart(265,339+8*sin(t*6));spark(62,541);spark(448,566)
