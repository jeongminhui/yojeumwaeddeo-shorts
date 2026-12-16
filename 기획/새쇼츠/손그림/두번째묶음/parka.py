"""024 | 동묘 옷걸이에서 모스크바 쇼윈도까지."""
from ink import *

def coat(x,y,s=1,a=0,wear=False,t=0,muted=False):
    c='#ed522b' if not muted else '#89a293';night='#304965'
    with at(x,y,s,a):
        if not wear:
            curve([(-9,-162),(0,-172),(12,-165),(0,-150),(0,-138)],4)
            line([(-68,-80),(0,-138),(69,-80)],5)
        for side in [-1,1]:
            with at(66*side,-48,1,-side*(19+3*sin(t*6) if not wear else 27+9*sin(t*4))):
                box(-28,-31,56,178,c,25,4)
                box(-23,124,46,25,night,6,3)
                for yy in [10,40,70,100]:curve([(-26,yy),(0,yy+6),(27,yy)],2.8)
                if wear:paw(0,155,20)
        curve([(-67,-78),(-73,-16),(-77,122),(-56,135),(59,135),(77,119),(72,-25),(62,-79),(0,-105)],4,I,c)
        for v in [3,38,73,106]:
            curve([(-73,v),(0,v+6),(73,v)],2.6)
        curve([(-70,-76),(-70,-25),(0,-10),(71,-26),(64,-76),(0,-108)],3.6,I,night)
        for side in [-1,1]:
            line([(side*35,87),(side*60,57)],8,night)
            line([(side*36,86),(side*57,60)],2,W)
        box(-6,-36,12,169,night,4,2);line([(0,-6),(0,125)],1.8,W)
        line([(27,-32),(37,-45),(48,-32)],3,W)
        if wear:
            el(0,-91,111,98,c,4);el(0,-88,98,85,night,4)
            with at(0,-83,.76):face(0,0,'star' if t>18.6 else 'huh',t,False,6*sin(4*t))
            box(-82,-35,164,32,c,14,4)
        else:
            curve([(-64,-98),(-44,-133),(30,-137),(63,-112),(66,-61),(0,-32),(-61,-54)],3.7,I,c)
            el(0,-86,52,40,night,3.4);curve([(-65,-74),(0,-45),(65,-74),(55,-31),(0,-22),(-56,-32)],3,I,c)
        box(-6,-10,13,22,Y,3,2)
def tag(x,y,city,price,color):
    with at(x,y):
        box(-98,-54,196,108,W,14,3.7);box(-96,-52,192,42,color,11,0)
        txt(0,-30,city,23,W,177);txt(0,19,price,33,I,180)
def snow(t):
    for j in range(42):
        x=(j*179+26*t+11*sin(j+t*3))%560-10
        y=(j*107+t*(56+7*(j%7)))%740
        el(x,y,2+j%3,2+j%3,W,0)
def mountain(t):
    for u,v,s in [(66,390,.87),(444,370,.93),(286,266,1.24)]:
        with at(u,v,s):
            poly([(-250,405),(0,0),(236,405)],'#93bed0',3)
            poly([(0,0),(41,166),(-12,257),(48,405),(236,405)],'#557d9c',0)
            poly([(-95,153),(0,0),(102,175),(35,122),(6,154),(-33,107)],W,3)
def rack(t):
    box(18,257,500,467,'#edc594',13,4);box(37,277,460,424,'#ad7151',4,4)
    for k in range(3):coat(104+151*k,480,.8,sin(t*6+k)*3,False,t,k!=1)
    line([(45,340),(490,340)],8);line([(45,340),(490,340)],3,W)
def parka(t):
    if t<2.35:
        rays(t,'#fff1c7','#ffdf92');header('동묘 2만 원대 패딩','러시아에선 얼마?')
        hero(115,457,.88,'huh',tilt=11,arms=((-77,98),(119,-12)),look=4)
        coat(338,470,1.13,4*sin(t*4),False,t)
        tag(306,650,'동묘','2만 원대',G);glints(t)
    elif t<5.64:
        rays(t,'#e3f6f6','#c1e8f3');header('모스크바 판매 게시가','약 26만~32만 원',R,56)
        p=pop((t-2.35)*2.7);coat(267,465,1.21,9-10*p,False,t);snow(t)
        if p>.2:
            tag(131,605,'동묘 사례','2만 원대',G);tag(382,605+140*(1-p),'모스크바','30만 원 안팎',R)
        note('실거래가나 차익은 알 수 없어요',262,703,26,428)
    elif t<8.83:
        header('빈티지숍에서 옷 사러','동묘까지?',G)
        rack(t);floor(668)
        p=smooth((t-5.64)/1.95);x=-124+276*p
        hero(x,493-8*abs(sin(t*9)),1,'star' if p>.74 else 'smile',True,7,((-88,85),(114,18)),sin(t*8))
        if p>.86:streak(248,403,-44);note('찾았다!',373,643,41,198,R)
    elif t<11.7:
        header('이 패딩의 원래 용도','어디 갈 때 입을까?',G,48)
        coat(165,481,.89,-5+sin(t*4)*3,False,t)
        hero(373,504,.94,'huh',tilt=-16*smooth((t-9.01)/1.22),arms=((-101,43),(61,71)),look=-5)
        note('?',368,338+9*sin(t*7),77,128,R)
    elif t<17.15:
        rays(t,'#c8e9f3','#c8e9f3');mountain(t)
        p=smooth((t-11.7)/4.95);x=118+222*p;y=574-174*p-6*abs(sin(t*7))
        poly([(0,695),(465,424),(542,414),(542,970),(0,970)],W,4)
        for j in range(6):
            u=x-65-j*39;v=y+125+j*22;el(u,v,11,4,'#abcddd',0)
        line([(x+79,y+18),(x+107,y+75+7*sin(7*t))],5)
        for side in [-1,1]:el(x+side*28,y+103+side*6*sin(t*7),23,12,I,2)
        coat(x,y,.72,10,True,t);snow(t)
        if t<14.86:header('히말라야 같은','높은 산으로',G)
        else:header('블랙야크','원정용 등산복',R)
    elif t<20.05:
        rays(t);header('얼굴을 폭 감싸는' if t<18.95 else '한눈에 띄는','커다란 후드' if t<18.95 else '쨍한 배색!')
        coat(263,557,1.24+.12*bump((t-17.15)*1.75),0,True,t)
        if t>18.95:glints(t)
    elif t<22.2:
        header('우리 집에선…','아빠 등산복')
        rack(t);hero(132,569,.76,'smile',tilt=6,look=4)
        note('아빠 옷이다!',343,634,37,240)
    elif t<24.27:
        rays(t,'#fae2d3','#ffcfb2');header('모스크바에선','빈티지 패션!',G)
        coat(258,509,1.14,6*sin(4*t),True,t);glints(t)
        heart(94,385);heart(410,337,.8)
    else:
        header('잠깐…','아빠 옷장 좀 볼까?',R,50);rack(t)
        p=smooth((t-24.31)/.83)
        for j in [-1,1]:
            x=265+239*j*p+(0 if j>0 else -238)
            box(x,262,242,457,'#f7c998',9,4)
            line([(x+38,290),(x+38,672)],2,'#d7905d')
            el(x+(27 if j>0 else 213),509,11,11,Y,3)
        if p>.62:
            hero(lerp(-120,169,pop((t-24.82)/.72)),548,.89,'star',tilt=13,arms=((-102,35),(122,-28)))
            if t>25.72:streak(256,464,-31);spark(349,389,19);heart(368,573+12*sin(t*4),1.24)
