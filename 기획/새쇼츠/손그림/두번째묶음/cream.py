"""027 | 한국 크림의 바다 건너기, 현지 선입고와 재주문."""
from ink import *
def jar(x,y,s=1,lid=0,empty=False,col='#a9e4de',a=0):
    with at(x,y,s,a):
        box(-63,-24,126,83,col,20,4)
        el(0,-21,62,18,W,3.5);el(0,-21,52,12,'#869896' if empty else '#fff5d4',2)
        if not empty:curve([(-35,-21),(-6,-41),(0,-52),(19,-36),(32,-22)],2.6,I,W)
        box(-45,-1,90,47,W,9,0);txt(0,22,'크림',25,G,77)
        if lid<145:
            with at(lid*.26,-31-lid,1,-lid*.25):
                box(-65,-11,130,30,'#37968f',9,3)
                el(0,-10,64,14,'#b6f5e7',3.2)
                line([(-47,7),(-18,8)],3,W)
def carton(x,y,s=1,t=0,open=False):
    with at(x,y,s):
        box(-83,-59,166,128,'#db965c',5,4)
        box(-16,-57,32,84,'#ffdb91',2,1.6)
        box(-68,2,86,49,'#fff9da',6,2.7)
        txt(-25,26,'한국',25,I,73)
        for u in [39,59]:
            line([(u,42),(u,11)],3);line([(u-6,19),(u,11),(u+6,19)],3)
        if open:
            poly([(-82,-57),(-112,-97),(-41,-105),(0,-56)],'#efc074',4)
            poly([(0,-56),(55,-97),(108,-85),(83,-57)],'#efc074',4)
        else:line([(-80,-40),(80,-40)],2.6)
def ship(x,y,s,t):
    with at(x,y+6*sin(t*4),s,2.5*sin(t*4)):
        box(-114,-112,54,85,W,4,4);box(-122,-128,70,37,W,4,4)
        for k in range(3):box(-116+k*20,-121,13,18,B,2,2)
        for j in range(2):
            for k in range(3):carton(-27+62*k,-58-50*j,.37)
        poly([(-151,-35),(163,-35),(127,45),(-114,45)],'#366d9f',5)
        poly([(-124,24),(135,24),(126,45),(-114,45)],F,3)
        for k in range(5):el(-91+45*k,-6,10,10,W,3)
def ocean(t,y=586):
    for k,color in enumerate(['#a0dee8','#73bcd5','#479bc2']):
        ps=[(x,y+k*34+sin(x/25+t*(2+k))*8) for x in range(-10,554,7)]
        poly(ps+[(556,960),(-12,960)],color,0);line(ps,2.6,W)
def storehouse(t,x=267,y=451,s=1):
    with at(x,y,s):
        box(-191,-76,382,241,'#b8e5de',5,4)
        poly([(-213,-77),(-173,-145),(166,-145),(215,-77)],G,4)
        box(-153,-130,306,46,W,6,3)
        txt(0,-107,'대만 물류센터',29,I,281)
        box(-166,-54,332,215,'#7da5a7',5,3)
        for j in range(2):
            for i in range(4):
                if j==0 and i==3:continue
                carton(-113+i*76,28+j*91,.425)
            box(-162,61+j*89,324,9,W,1,2)
def cream(t):
    if t<2.54:
        rays(t,'#daf5ef','#bde8e5')
        header('대만에서 산 한국 크림','주문 전에 출발?',R,58)
        hero(174,449,1.11,'huh' if t<1.22 else 'panic',tilt=9,arms=((-81,73),(104,16)),look=5)
        floor(651)
        p=pop((t-1.19)/.43);jar(322,545,1.44,65*p,True)
        paw(240,565,30);paw(404,560,30)
        if t>1.27:note('텅!',424,324+7*sin(t*10),45,102,R);streak(431,422,-57)
        else:carton(429,350,.56,t)
    elif t<6.25:
        header('해외 주문이라면','한참 기다려야겠지?','#2e706f',49)
        phone(148,482,1.14,t,W);jar(147,442,.86)
        box(71,538,154,46,G,11,2)
        txt(148,561,'주문하기',24,W,138)
        paw(172,664-100*bump((t-3.56)*1.68),28)
        el(377,382,87,87,W,4)
        for i in range(12):
            a=i*pi/6;line([(377+72*cos(a),382+72*sin(a)),(377+80*cos(a),382+80*sin(a))],3)
        for rad,ang in [(62,6*t),(40,t*.51)]:line([(377,382),(377+rad*sin(ang),382-rad*cos(ang))],5)
        el(377,382,7,7,R,2)
        hero(371,577,.76,'huh' if t<4.52 else 'squint',tilt=8*sin(4*t))
    elif t<11.84:
        rays(t,'#e6f7fc','#d0eff3')
        header('한국에서 대만으로','일부 제품은 미리!' if t<9.6 else '주문보다 먼저',G)
        p=smooth((t-6.3)/5.32);x=152+206*p
        for i in range(10):
            u=68+i*43
            if i/10<=p:el(u,360-50*sin(i*pi/9),5,5,'#458a9d',0)
        txt(74,314,'한국',34,I,91,outline=3);txt(451,315,'대만',34,I,91,outline=3)
        ship(x,557,1,t);ocean(t)
        jar(x+15,403+6*sin(t*4),.78)
        if t>9.6:spark(x+92,392,19);streak(x-57,390,202)
    elif t<16.13:
        header('쿠팡이 미리 매입','현지에 보관해요',G,54)
        storehouse(t,267,465,1.04)
        p=smooth((t-11.88)/1.66);q=smooth((t-13.54)/1.39)
        x=171+215*p;y=615-121*q
        hero(93+155*p,548,.78,'smile' if q<.95 else 'joy',True,2,((-77,86),(121,49-78*q)),sin(t*7)*(1-q))
        carton(x,y,.81-.37*q)
        if q>=1:streak(418,459,-43);note('입고 완료!',283,708,34,340,G)
    elif t<20.53:
        txt(267,128,'쿠팡 대만과 손잡은',41,G);txt(267,197,'한국 뷰티 브랜드',53,I)
        p=smooth((t-18.39)/1.06)
        for j in range(2):
            for k in range(5):
                q=pop((t-16.12-.21*k)/.6) if not j else pop(2.3*p-.29*k)
                if q>0:jar(84+k*88,368+120*j-q*14+8*sin(4.8*t-.95*k+j),.56*q,col=[F,C,Y,'#b3c1ff','#ffd4ce'][(k+j)%5])
        note('석 달 만에',263,550,34)
        txt(267,633,'약 50곳' if p<.96 else '100곳 돌파',66,R,432,outline=4)
        if p>.7:spark(61,618);spark(468,616)
    elif t<22.39:
        header('여행 때 사 온','한국 기념품',G)
        hero(174,457,1.12,'joy',True,6,((-89,81),(113,42)))
        box(278,397,142,215,Y,28,4);box(309,369,76,36,Y,10,4)
        for j in [-1,1]:el(348+j*49,619,12,12,I,3)
        line([(300,415),(300,587)],4);line([(397,415),(397,587)],4)
        jar(333,474-94*pop((t-20.56)*1.69),.95,a=-7)
        heart(422,342);note('또 사고 싶다!',262,699,35)
    else:
        rays(t,'#e4f5e9','#cceddf')
        header('다 쓴 날 다시 주문하면','기념품이 일상템으로',R,51)
        hero(253,425,1.16,'huh' if t<24.49 else 'joy',tilt=6)
        floor(571)
        if t<24.52:
            phone(268,583,.77,t,W);jar(268,548,.52)
            box(210,595,116,40,G,10,2);txt(268,614,'다시 주문',21,W,112)
            paw(190,579);paw(347-48*bump((t-23.35)*1.8),646-31*bump((t-23.35)*1.8))
            jar(96,612,.76,150,True)
        else:
            carton(124,614,.72,t,True);jar(299,594-30*pop((t-24.5)*2.15),1.08)
            paw(228,558,25);paw(371,553,25)
            heart(414,405+9*sin(6*t));spark(398,539);spark(90,404)
