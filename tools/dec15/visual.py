"""쇼츠와 본편의 카메라, 자막과 수치 그래픽."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, cv2, os, math, re
cv2.setNumThreads(2)
TOOLS=Path(__file__).parent
Y='#FFD400';W='#FFFFFF';K='#0B0C0F';B='#38BDF8'
@lru_cache(maxsize=140)
def font(size):
    return ImageFont.truetype(os.environ.get('YOJEUM_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),size,index=int(os.environ.get('YOJEUM_FACE','1')))
def fit(s,maxw,z):
    while z>17 and font(z).getlength(s)>maxw:z-=1
    return font(z)
def txt(d,x,y,s,z,fill=W,align='mm',width=1750,sw=0):
    f=fit(s,width,z)
    d.text((x,y),s,font=f,fill=fill,anchor=align,stroke_width=sw,stroke_fill=fill)
    return f.getlength(s)
def pill(d,x,y,s,fg,bg,z=32,h=62,pad=22):
    w=round(font(z).getlength(s))+pad*2
    d.rounded_rectangle((x,y,x+w,y+h),radius=h//2,fill=bg)
    txt(d,x+w/2,y+h/2-2,s,z,fg)
    return w
def rect(d,box,fill,r=16):d.rounded_rectangle(box,r,fill=fill)
def linebreak(s,z,maxw):
    if font(z).getlength(s)<=maxw:return [s]
    words=s.split()
    if len(words)<2:return [s]
    j=min(range(1,len(words)),key=lambda j:abs(font(z).getlength(' '.join(words[:j]))-font(z).getlength(' '.join(words[j:]))))
    return [' '.join(words[:j]),' '.join(words[j:])]
def caption(d,s,short):
    z=75 if short else 59
    w=880 if short else 1640
    lines=linebreak(s,z,w)
    mid=1466 if short else 943
    if not short:
        wide=max(fit(t,w,z).getlength(t) for t in lines)/2+36
        rect(d,(960-wide,mid-len(lines)*40-12,960+wide,mid+len(lines)*40+16),(4,6,12,214),18)
    keywords=['바나나우유랑','바나나 라떼','카페','35%','만들어요','직접','원정용','아빠 옷장','배색','러시아','패딩','치즈 플래터','7.5배','한 접시','친구','김에','고추참치','141%','양념','한국 요리','미리','대만','이미','100곳','일상템','한국 화장품','98만','CD','열두 가지','추첨','포토카드','추억','기회','하이터치','42%','응모','한 장','공동구매','전기로','여섯 가지','1,000원','700원','준비비','20만 원','50만 원','70만 원','몇 명','한 번에','1,500원','유리컵','100원','600원']
    best=next((k for k in keywords if any(k in l for l in lines)),None)
    for i,t in enumerate(lines):
        f=fit(t,w,z)
        y=mid+(i-(len(lines)-1)*.5)*(99 if short else 80)
        x=(513 if short else 960)-f.getlength(t)/2
        for q in (re.split('('+re.escape(best)+')',t) if best else [t]):
            d.text((x,y),q,font=f,fill=Y if q==best else W,anchor='lm',stroke_width=1 if short else 0)
            x+=f.getlength(q)
def tile(pic,k,num):
    x,y=pic.size[0]*(k%2)//2,pic.size[1]*(k//2)//num
    return pic.crop((x+6,y+6,x+pic.width//2-6,y+pic.height//num-6))
def credit(photo):
    if photo.isdigit() or photo.startswith('e'):return 'AI 재현'
    if photo.startswith('c1'):return '자료  ·  동묘시장'
    if photo.startswith('c5'):return '자료  ·  다이소 매장'
    if photo in ('d10','d17'):return '자료  ·  구성 예시'
    if photo.startswith('c4'):return '자료  ·  한국 화장품'
    if photo in ['c60','c61','c66']:return '자료  ·  일본 음반점'
    return '자료 사진'
def decor(d,w,h,i,plan,sh,first):
    if i<5:
        d.rectangle((0,0,w,18),fill=Y)
        d.rectangle((0,18,w,(407 if first else 214)),fill=K)
        d.rectangle((0,1320,w,h),fill=K)
        pill(d,68,87,('국내' if i==2 else '해외'),K,Y if i==2 else B,z=35,h=65,pad=27)
        txt(d,225,117,'요즘왜떠',39,W,'lm',sw=1)
        if first:
            for j,t in enumerate(plan['h']):txt(d,534,222+j*111,t,94,W,width=939,sw=2)
        else:txt(d,966,116,plan['k'],38,'#C9CBD0','rm',width=510)
        pill(d,52,439 if first else 248,credit(sh['photo']),W,(9,11,17,174),29,53,20)
    else:
        rect(d,(80,62,102,117),Y,4)
        label=plan['chapters'][sh['chapter']]
        r=round(font(32).getlength(label))+285
        rect(d,(102,62,r,117),(3,4,8,192),5)
        txt(d,127,88,'요즘왜떠',31,W,'lm')
        txt(d,271,88,label,32,Y,'lm',width=670)
        pill(d,1620,62,credit(sh['photo']),W,(3,4,8,184),26,55,18)
def graph(d,i,sh,phase):
    if not sh['info']:return
    cap,num,note=sh['info']
    a=Y if i in [2,6] else '#65DDFF'
    if i<5:
        rect(d,(55,586,972,964),(6,9,16,221),32)
        txt(d,514,660,cap,43,W,width=830)
        txt(d,514,782,num,109,a,width=828,sw=1)
        txt(d,514,891,note,38,'#ECEFF4',width=840)
        rect(d,(445,585,445+int(138*phase),594),a,3)
        return
    # 긴 영상의 수치는 왼쪽, 실제 사물의 질감은 오른쪽에 둔다.
    rect(d,(85,219,1108,795),(6,10,20,221),34)
    rect(d,(134,278,147,333),a,4)
    txt(d,177,302,cap,46,W,'lm',width=855)
    txt(d,134,461,num,107,a,'lm',width=905,sw=1)
    txt(d,134,717,note,37,'#F2F5F8','lm',width=905)
    if '가격대' in cap:
        for k,v in enumerate(['500','1,000','1,500','2,000','3,000','5,000']):
            x=135+k*151
            select=k<round(6*phase)
            rect(d,(x,563,x+133,635),a if select else '#424855',13)
            txt(d,x+67,597,v,36,K if select else W)
    elif '형태' in cap or '멤버별' in cap or '카드' in cap or '여덟' in cap:
        total,lit=(4,2) if '카드' in cap else ((8,8) if '여덟' in cap else (12,8 if '멤버별' in cap else 12))
        for k in range(total):
            x=135+int(895*k/total)
            rect(d,(x,557,x+58,641),a if k<round(lit*phase) else '#424855',8)
            d.line((x+9,562,x+9,635),fill=K,width=2)
            d.ellipse((x+21,580,x+47,606),fill=K)
    elif any(x in num for x in ['÷','%','원','장']):
        f=1
        if '42%' in num:f=.423
        if '1,500원' in num:f=.99
        if '700원' in num:f=700/1600
        if '50만 원' in num:f=5/7
        if '100원'==num:f=.1
        if '20만 원' in num:f=2/7
        rect(d,(136,598,1038,630),'#444956',16)
        rect(d,(136,598,136+max(4,round(902*f*phase)),630),a,16)
    else:
        for k in range(5):
            x=137+k*182
            d.line((x,611,x+160,611),fill=a if k<round(phase*5) else '#444956',width=8)
class Stage:
    def __init__(self,i,dir,plan):
        self.i=i;self.plan=plan;self.home=dir
        self.w,self.h=(1080,1920) if i<5 else (1920,1080)
        self.grid=Image.open(dir/'공통/장면재현_v1.png').convert('RGB')
        if i>=5:self.extra=Image.open(TOOLS/'long_v1.png').convert('RGB')
    @lru_cache(maxsize=16)
    def src(self,p):
        if p.isdigit():return tile(self.grid,int(p),2)
        if p.startswith('e'):return tile(self.extra,int(p[1:])+(self.i-5)*4,4)
        original=Image.open(TOOLS/'commons'/('pc'+p+'.jpg')).convert('RGB')
        if p=='c00':return original.crop((0,0,int(original.width*.49),original.height))
        return original
    def scene(self,sh,j):
        self.sh=sh;self.j=j;self.cached={}
        self.top=408 if j==0 and self.i<5 else (215 if self.i<5 else 0)
        self.hh=1320-self.top if self.i<5 else 1080
        src=self.src(sh['photo'])
        f=max(self.w/src.width,self.hh/src.height)*1.13
        self.pic=np.asarray(src.resize((math.ceil(src.width*f),math.ceil(src.height*f)),Image.Resampling.LANCZOS))
        self.out=Image.new('RGB',(self.w,self.h),K)
    def frame(self,u,s):
        p=self.pic
        # 원본 종횡비를 유지하며 팬과 돌리 인을 교차한다.
        m=(u if self.j%2==0 else 1-u)
        z=(1.00+.074*m+.021*(self.j%3==2))/1.13
        ax=.5
        if self.sh['photo']=='c00':ax=.023
        if self.sh['photo']=='d00':ax=.46
        if self.sh['photo']=='c51':ax=.42
        dx=(p.shape[1]*z-self.w)*(ax+.037*(u-.5))
        dy=(p.shape[0]*z-self.hh)*(.48+.09*(.5-u))
        if self.i>=5 and self.sh['photo']=='c51':dy=(p.shape[0]*z-self.hh)*.25
        mat=np.array([[z,0,-dx],[0,z,-dy]],dtype='f')
        fr=cv2.warpAffine(p,mat,(self.w,self.hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        self.out.paste(Image.fromarray(fr),(0,self.top))
        # 흰 자막은 고정, 비교 그래픽은 0.32초 안에 끝낸다.
        k=min(8,int((self.sh['end']-self.sh['at'])*u*25)) if self.sh['info'] else 8
        key=(s,k)
        if key not in self.cached:
            ov=Image.new('RGBA',self.out.size);d=ImageDraw.Draw(ov)
            decor(d,self.w,self.h,self.i,self.plan,self.sh,self.j==0)
            graph(d,self.i,self.sh,1-(1-k/8)**3)
            caption(d,s,self.i<5)
            layers=[]
            for box in ([(0,0,1080,self.top+140),(0,1320,1080,1650)] if self.i<5 else [(0,0,1920,137),(0,826,1920,1080)])+([] if not self.sh['info'] else [(48,568,980,979) if self.i<5 else (70,200,1122,806)]):
                layer=ov.crop(box)
                layers.append((layer.convert('RGB'),box[:2],layer.getchannel('A')))
            self.cached[key]=layers
        for layer,pos,mask in self.cached[key]:self.out.paste(layer,pos,mask)
        return self.out
    def cover(self):
        from PIL import ImageOps
        large=self.i>=5
        p=ImageOps.fit(self.src('1' if self.i==5 else 'e0'),(1920,1080),centering=(.4,.5))
        blend=Image.new('RGBA',p.size,(0,0,0,0));d=ImageDraw.Draw(blend)
        for x in range(1600):
            d.line((x,0,x,1080),fill=(4,7,18,int(246*min(1,1.52-x/1000))))
        rect(d,(104,148,344,227),Y,40)
        txt(d,224,185,'요즘왜떠',47,K)
        for j,t in enumerate(self.plan['h']):
            txt(d,96,428+j*204,t,158,Y if j==0 else W,'lm',width=1220,sw=3)
        p.paste(blend,(0,0),blend)
        p.thumbnail((1280,720))
        return p