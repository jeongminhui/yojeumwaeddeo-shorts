"""028 original animation using the 026 common 15 fps renderer."""
from pathlib import Path
import argparse, sys
from math import sin, cos, pi
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools/handdrawn_v3"))
import ink as k
from ink import at, oval, shape, ln, dot, txt, box, shine, hand, ease, bump, W, PAPER, INK
from sound import narration
from build import render

GOLD="#ffc45a"
TOAST="#e89a4a"
RUST="#ab522b"
TEAL="#236e70"
MINT="#c7e4cc"
NIGHT="#364052"
ROSE="#ed866c"
COAL="#514f55"
BONE="#fff2ca"

def toast(x,y,a=0,s=1,flat=1):
    with at(x,y,s,a,flat):
        shape([-99,66,-106,-25,-114,-45,-103,-79,-72,-102,-16,-106,34,-104,91,-91,110,-65,105,-35,95,68,71,81,-75,81],TOAST,5,RUST,.45)
        shape([-84,61,-91,-26,-97,-55,-82,-77,-47,-87,0,-91,61,-84,91,-66,91,-34,76,63],BONE,2,"#cf8142",.26)
        for i in range(31):
            x=((i*113+53)%151)-76
            y=((i*53+117)%141)-73
            oval(x,y,1+(i%4)*.48,1+(i%6)*.34,["#b96a36","#efb467","#fce0a1",ROSE][i%4],0,a=i*30)
        ln(-81,51,-45,67,28,69,64,58,w=4,col="#fff4ca")

def arm(x,y,a=0,s=1,sleeve=TEAL):
    with at(x,y,s,a):
        shape([-237,28,-80,-9,-7,-13,24,-2,42,20,29,41,-71,57,-220,78],sleeve,5,INK,.22)
        shape([-57,0,4,-13,25,-13,50,-7,64,7,61,25,41,39,0,41,-42,54], "#ffc895",4,INK,.32)
        ln(22,16,40,11,51,11,w=3,col="#af694b")
        ln(-82,-6,-65,52,w=4,col=INK)

def streaks(x,y,t,w=120):
    for i in range(5):
        u=(t*.8+i*.26)%1
        a=x+(i*29)%w
        z=y-u*(90+i*12)
        c=["#fbe7b8","#f8d698","#fff2cc"][i%3]
        ln(a,z+14,a+10*sin(u*4.7),z,a+16*sin(u*5.3),z-18,w=4*(.35+sin(u*pi)*.65),col=c)

def label(s,y,c=INK,size=26):
    txt(s,270,y,size,c,0,1,mw=500)

def grill(t,reverse=False):
    k.bg("#ffd991" if not reverse else "#edb575")
    shape([-30,200,515,160,592,694,-15,793],COAL,6,INK,.2)
    for i in range(9):
        ln(-31,255+i*55,560,210+i*54,w=5,col="#777270")
    shape([-9,767,553,695,565,806,1,895],"#865c4b",5,INK,.25)
    p=(t/1.25)%1
    flip=sin(pi*p)
    x=174+149*ease(p)
    y=514-216*flip
    a=-33+61*ease(p)
    with at(119+153*ease(p),590-146*flip,.91,35-53*ease(p)):
        ln(-200,95,-62,26,18,-30,w=29,col=INK)
        ln(-195,92,-62,26,18,-30,w=16,col="#cba47e")
        shape([5,-19,19,-70,107,-103,128,-69,95,-25,10,4],"#b8a8a0",4,INK,.2)
    toast(x,y,a,1.17,max(.24,abs(1-1.8*flip)))
    arm(92+103*ease(p),660-155*flip,-22,.92)
    streaks(x-44,y-68,t)
    if t>1.4 and not reverse:
        txt("2,400만 뷰",292,125,53,RUST,-7,1,4,PAPER)
        box(270,189,339,39,9,BONE,0)
        label("약 2,443만 · 12월 16일 연합뉴스",190,INK,25)
        label("장면 재현",823,INK,24)
    elif not reverse:
        txt("15분",395,114,58,RUST,6,1,4,PAPER)

def phone(t,camera=True):
    k.bg(MINT if camera else "#f8e0ba")
    d=.5-.5*cos(pi2(t,1.8))
    k.buddy(388-20*d,325+24*d,.86,-10-13*d,t,"wow" if d>.58 else "hmm",cat=True,p=.19*d)
    if not camera:
        k.buddy(132-14*d,392+9*d,.73,13-6*d,t,"hope" if d>.4 else "hmm",p=.23*d)
    with at(229,550,1,-12+6*d):
        box(0,0,238,399,32,INK)
        box(0,-11,214,345,24,"#fff0bb",3)
        shape([-104,-128,107,-114,111,103,-105,113],"#86716b",3,INK,.17)
        toast(-3+34*d,0-48*d,-23+37*d,.64,.9)
        sheet(7,54,.86,.45+.47*d)
        dot(6,179,8,GOLD)
    arm(433-145*d,622-73*d,158,.87,ROSE)
    if d>.52:
        shine(329,353,1.17,12)
    label("이삭토스트 알바생 ‘이순채’ · 장면 재현",841,INK,24) if camera else None

def sheet(x,y,s,p):
    with at(x,y,s,-8):
        shape([-112,9,-44,-83,91,-52,127,104,-69,123],"#fef4cf",4,INK,.27)
        for i in range(5):
            ln(-63+32*i,-32+11*i,-68+31*i,64+8*i,w=2.6,col="#dda468")
        shape([-114,9,-43+88*p,-82+83*p,52+64*p,-32+84*p,27,112,-73,121],"#fae3aa",4,INK,.34)

def pi2(t, period): return 2*pi*t/period
def worktables(t):
    k.bg("#b9d3c8")
    u=.5-.5*cos(pi2(t,1.52))
    shape([-17,208,540,149,562,492,-27,537],"#f8ca90",6,INK,.14)
    shape([-14,558,538,504,575,817,-21,861],"#768f97",5,INK,.24)
    with at(256-82*u,329+67*u,1,-11):
        oval(0,33,155,85,"#ae704e",4)
        oval(-8,13,134,73,"#ffd792",4)
        box(-24,-29,89,101,15,PAPER)
        oval(-24,-74,45,10,RUST,3)
        streaks(-38,-87,t,37)
    arm(385-100*u,409+51*u,166,.96,TEAL)
    with at(230,706,1,-9):
        box(0,0,373,110,17,NIGHT,5)
        for y in range(3):
            for x in range(11):
                box(-148+x*29,-30+y*29,23,20,4,GOLD if x==int(10*u) else "#dae2dc",2)
    arm(113+193*u,754-42*u,17,.78,ROSE)
    txt("카페",416,196,41,RUST,0,1,2,PAPER)
    txt("PC방",429,545,38,BONE,0,1,2,INK)
    txt("2024년 영상 재주목",373,588,26,BONE,0,1,2,INK)
    label("‘전국 알바대회’는 공식 행사가 아닌 보도 표현",879,INK,24)

def bonus(t):
    k.bg("#f4b990")
    d=.5-.5*cos(pi2(t,1.68))
    shape([-12,361,553,260,580,915,-17,979],"#e2a671",4,INK,.22)
    with at(244+85*d,516-113*d,1,-19+31*d):
        box(0,0,340,222,10,"#fff0bd",5)
        ln(-159,-96,-4,12,159,-96,w=4,col=RUST)
        ln(-150,98,-4,12,154,98,w=4,col=RUST)
        oval(0,15,24,24,ROSE,3)
        if d>.27:
            txt("500만 원",0,-23,64,RUST,0,1,3,PAPER)
    arm(133+159*d,709-157*d,26,.86)
    label("본사 일당백상 상금 · 실수령 기준",824,INK,25)

def wrapping(t):
    k.bg("#f6d8a2")
    d=.5-.5*cos(pi2(t,1.85))
    shape([-22,266,572,212,578,857,-20,917],"#c88256",4,INK,.25)
    for i in range(9):
        ln(50*i-5,307,66*i-20,863,w=3,col="#b87957")
    sheet(264+33*d,520+34*d,1.42,d)
    toast(258+43*d,497-45*d,-23+35*d,.85*(1-.42*d),.99)
    arm(132+116*d,515-42*d,-18,.96,TEAL)
    arm(436-96*d,624-60*d,158,.97,ROSE)

def home(t):
    k.bg("#b9b7ca")
    d=.5-.5*cos(pi2(t,1.68))
    box(381,131,220,208,16,NIGHT,6)
    oval(415,106,22,22,"#f8df94",0)
    for x in (328,383,468):
        ln(x,140,x,203,w=3,col="#8699aa")
    k.buddy(257-19*d,429+22*d,1.19,-11+18*d,t,"yum" if d>.46 else "hope",True,p=.36*d)
    shape([-27,674,540,617,562,900,-20,954],"#c98f72",5,INK,.18)
    with at(115-50*d,707,1,-19+23*d):
        box(0,0,130,65,12,INK)
        box(-1,-5,108,45,8,"#a1bfd4",1.7)
    oval(340,722,129,56,BONE,5)
    oval(340,714,109,37,"#e8c499",3)
    toast(320+34*d,607+82*d,-30+22*d,.73,.57)
    arm(433-90*d,683+24*d,150,.88,TEAL)
    if d>.5: shine(435,562,.85,15)

def scene(t):
    pts = [i/15 for i in (0,81,129,191,239,353,404,475)]
    j=next((i for i in range(6) if t < pts[i+1]),6)
    u=t-pts[j]
    [grill, phone, worktables, bonus, lambda t:phone(t,False), wrapping, home][j](u)

def cover(_):
    k.bg("#ffe9bf")
    ln(22,128,511,128,w=8,col=RUST)
    txt("토스트 굽는 손",270,181,59,INK,-2,1,2,PAPER)
    txt("왜 계속 보지?",270,258,69,RUST,1,1,3,PAPER)
    k.buddy(346,514,1.34,13,0,"wow",True)
    streaks(107,425,.39)
    toast(164,625,-26,1.32,.89)
    arm(146,684,-19,.92,TEAL)
    shine(459,425,1.29)
    txt("이삭토스트 알바 영상",273,824,39,TEAL,0,1,2,PAPER)

def music(m):
    bass=(45,48,41,43)
    motif=(69,72,76,74,72,67,69,64,65,69,72,69,67,71,74,71)
    for j in range(43):
        t=.3+j*.71
        if j%4==0: m.pluck(t,bass[(j//4)%4],.95,.038,0,1)
        m.pluck(t,motif[j%len(motif)],.28,.050 if j<35 else .031,(-1)**j*.29,0)
        if j%4 in (1,3): m.brush(t+.06,.032)
    m.bell(30.7,69,.65,.043,0)

BEATS=[(0,11,79,"철판 부감","뒤집개가 식빵을 들어 올려 굽힌 면을 내린다"),
       (81,92,127,"화면과 얼굴","넘기려던 손을 잠깐 올렸다 멈춘다"),
       (129,141,188,"두 작업대 사선","컵을 밀어 건네자 다른 손이 키를 누른다"),
       (191,205,236,"봉투 밀착","봉투를 펼쳐 일당백상 상금이 나타난다"),
       (239,252,351,"두 얼굴 대화","휴대폰 숫자에 놓인 시선이 손놀림으로 옮는다"),
       (353,366,402,"포장 손 부감","빵을 덮는 종이 한 귀퉁이를 손끝으로 접는다"),
       (404,421,467,"집의 접시와 창문","화면 대신 접시를 앞으로 당겼다가 천천히 놓는다")]

def foley(f):
    for a,b,c,_,_ in BEATS:
        f.brush(a/15+.13,.048)
        f.clink(b/15,.82)
        f.crisp(b/15+.03,.16,.22)
    for t in (1.8,2.9,7,9.7,10.25,10.7,14.4,18.8,20.1,22.1,24.5,25.31,28.7,29.8,30.6):
        f.crisp(t,.09,.17)

CAPS=[
    (0,36,"토스트 굽는 *15분 영상*이"), (36,72,"*2,400만 뷰*를 넘겼습니다."),
    (81,104,"이삭토스트 알바생"), (104,128,"‘이순채’ 영상이 뜨면서"),
    (129,155,"카페·PC방까지"), (155,187,"‘전국 알바대회’가 열렸는데요."),
    (191,233,"본사도 상금 *500만 원*을 줬고요."),
    (239,280,"AI로 뭐든 만드는 시대잖아요."),
    (284,311,"오히려 묵묵한 *손놀림*에"),
    (311,339,"위로받는다는 반응이 많습니다."),
    (353,372,"남의 성실함이"), (372,401,"퇴근 후 힐링이 된 셈인데,"),
    (404,433,"여러분도 멍하니 보게 되는"),(433,456,"작업 영상 있으신가요?")]

def main():
    p=argparse.ArgumentParser()
    for name in ("wav","fonts","out","story"): p.add_argument(name,type=Path)
    a=p.parse_args()
    n=475
    voice=narration(a.wav,n,[(4.8,5)])
    k.load_fonts(a.fonts)
    render(a.out,a.fonts,n,scene,CAPS,voice,music,foley,None,
           [(b,note) for _,b,_,_,note in BEATS],beats=BEATS,sample=False,story=a.story)
    k.frame(0,cover,"").save(a.out/"cover.png")
if __name__=="__main__":
    main()
