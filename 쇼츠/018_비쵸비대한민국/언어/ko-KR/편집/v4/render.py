"""Render the 018 Korean short. Run in this folder after prepare.py."""
from pathlib import Path
import json, math, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import numpy as np
import cv2
cv2.setNumThreads(1)
W,H=1080,1920
A=Path('assets')
plan=json.loads(Path('shots.json').read_text(encoding='utf8'))
cuts=plan['cuts']
blue='#38BDF8'
paper='#FFF4DB'
ink='#16111A'
red='#BE3033'
white='#FFFEF9'
muted='#ADB3BC'
black='#090A0C'
@lru_cache(None)
def font(px,w):
    return ImageFont.truetype(str(A/f'Pretendard-{w}.otf'),px)
def txt(x,y,s,px,fill=white,w='Black',anchor='mm',limit=960):
    f=font(px,w)
    while f.getlength(s)>limit:
        px-=1
        f=font(px,w)
    d.text((int(x),int(y)),s,font=f,fill=fill,anchor=anchor)
def clamp(q):return min(1,max(0,q))
def ease(q):return 1-(1-clamp(q))**3
def rect(x,y,r,b,c,rad=0):
    d.rounded_rectangle((round(x),round(y),round(r),round(b)),radius=rad,fill=c)
def crop(file,box=None):
    im=Image.open(A/file)
    if box: im=im.crop(box)
    if im.mode=='RGBA':im=im.crop(im.getbbox())
    return im
def fit(i,w):
    return i.resize((w,round(i.height*w/i.width)),Image.Resampling.LANCZOS)
def put(i,x,y):
    im.paste(i,(round(x-i.width/2),round(y-i.height/2)),i if i.mode=='RGBA' else None)
def scaled(i,x,y,width,angle=0):
    z=width/i.width
    a=cv2.getRotationMatrix2D((i.width/2,i.height/2),angle,z)
    a[:,2]+=[x-i.width/2,y-i.height/2-390]
    b=cv2.warpAffine(np.asarray(i),a,(1080,936),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    out=Image.fromarray(b)
    im.paste(out,(0,390),out)
def cutout(i):
    b=np.asarray(i.convert('RGB'))
    mask=(b.min(-1)>239).astype('uint8')
    pad=np.pad(mask,1,constant_values=1)
    cv2.floodFill(pad,None,(0,0),2)
    alpha=Image.fromarray(np.uint8(pad[1:-1,1:-1]!=2)*255)
    i=i.convert('RGBA')
    i.putalpha(alpha.filter(ImageFilter.GaussianBlur(.6)))
    return i.crop(i.getbbox())
def shadow(i,p=40):
    b=Image.new('RGBA',(i.width+p*2,i.height+p*2))
    s=Image.new('RGBA',b.size)
    s.paste((62,25,4,58),(p+5,p+14,i.width+p+5,i.height+p+14),i.getchannel('A'))
    b=s.filter(ImageFilter.GaussianBlur(15))
    b.alpha_composite(i,(p,p))
    return b
def grain(c1,c2):
    a,b=(np.array(list(bytes.fromhex(c[1:]))) for c in (c1,c2))
    y,x=np.ogrid[0:936,0:W]
    f=np.clip(((x-480)/970)**2+((y-315)/850)**2,0,1)
    t=a+(b-a)*f[:,:,None]+np.random.default_rng(53).normal(0,1.8,(936,W,1))
    return Image.fromarray(np.uint8(t.clip(0,255)))
cream=grain('#FFF9EC','#F1D7A8')
ice=grain('#F0FBFF','#B7E4F8')
kok=shadow(fit(cutout(crop('bichobi-lotte.jpg')),880))
normal=shadow(fit(crop('4e3a94acf7418f4df7aae8caf485165c.png'),640))
hero=fit(crop('7866614315.jpg'),1080)
seoul=fit(crop('Seoul-station-20181122-072342.jpg'),1080)
busan=fit(crop('Jagalchi_Market_20200523_019.jpg'),1080)
biscuit=crop('8271383111.jpg',(0,325,1154,1325)).convert('RGB')
wrappers=crop('bichobi-korea.jpg')
pack=[]
for l,r in [(831,1064),(1068,1299),(1304,1535),(1540,1766),(2007,2223)]:
    pack.append(shadow(fit(wrappers.crop((l,832,r,1480)).convert('RGBA'),300),40))
def pin(x,y,r,col):
    d.ellipse((x-r,y-r,x+r,y+r),fill=col)
def badge(x,y,s,c=blue):
    m=font(36,'ExtraBold').getlength(s)/2+24
    rect(x-m,y-32,x+m,y+32,c,12)
    txt(x,y,s,36,black,'ExtraBold')
def picrank(pic,subtitle):
    put(pic,540,824 if pic is seoul else 878)
    rect(0,(824 if pic is seoul else 878)+pic.height//2,1080,1340,black)
    txt(510,1281,subtitle,43,'#D3D7DE','Bold')
def head(t,s):
    rect(62,140,194,208,blue,12)
    txt(128,174,'해외',42,black,'ExtraBold')
    txt(224,175,'요즘왜떠',42,white,'ExtraBold','lm')
    if t<50:
        txt(64,299,'비쵸비 매출 1위,',93,blue,'Black','lm')
        txt(64,404,'어디일까?',90,white,'Black','lm')
    else:
        txt(64,305,s,86,white,'Black','lm',888)
def cap(row):
    lines=row['line'].split('|')
    for j,s in enumerate(lines):
        txt(502,1460+(j-(len(lines)-1)/2)*95,s,74,white if j==0 and len(lines)>1 else '#FDFBF6','ExtraBold','mm',870)
    txt(500,1628,row['credit'],31,muted,'SemiBold','mm',875)
def mapbase():
    bg=ice.copy()
    z=ImageDraw.Draw(bg)
    for ring in json.loads(Path('coast.json').read_text()):
        pts=[(493+125*(x-127.72),66+153*(38.62-y)) for x,y in ring]
        z.polygon(pts,'#FAFCFB',outline='#80A6AC')
    return bg
geo=mapbase()
def frame(t):
    global im,d
    im=Image.new('RGB',(W,H),black)
    d=ImageDraw.Draw(im)
    row=next(r for r in cuts if r['start']<=t<r['end'])
    if t<50:
        head(t,'')
        im.paste(cream.crop((0,0,1080,812)),(0,506))
        scaled(kok,520,880,962+40*ease(t/34),-5+3*ease(t/28))
        txt(525,1257,'2026년 1~8월  ·  국내 판매점 기준',37,ink,'Bold')
    elif t<193:
        a=t<99
        q=t-(50 if a else 99)
        head(t,'비쵸비 판매점별 매출')
        pic=seoul if a else busan
        picrank(pic,'2026년 1~8월 누적  ·  오리온 집계')
        rect(0,391,1080,504,black)
        txt(67,450,'1위' if a else '2위',84,blue,'Black','lm')
        if a or t>=135:
            txt(245,450,'서울역' if a else '부산 자갈치시장',80,white,'Black','lm')
        else:
            for j in range(3): pin(280+53*j,449,12,blue if q>=3*j else muted)
        rect(68,507,68+int(129*ease(q/9)),515,blue)
    elif t<277:
        head(t,'한국 여행 선물이 된 과자')
        put(hero,540,856)
        txt(505,1268,'2022년 출시 당시 포장',44,blue,'ExtraBold')
    elif t<361:
        head(t,'비스킷 사이, 초콜릿 한 장')
        put(biscuit.crop((0,12,1080,948)),540,858)
        if t>=298:
            p=ease((t-298)/11)
            x,y=492+179*p,1144-474*p
            d.line((492,1144,x,y),fill='#6B2111',width=9)
            pin(492,1144,18,white)
            pin(492,1144,10,red)
            if p==1:
                rect(580,553,920,686,'#391A13',15)
                txt(750,620,'통초콜릿',66,paper)
    elif t<483:
        head(t,'같은 과자, 다른 포장')
        im.paste(cream,(0,390))
        d.line((72,854,1000,854),fill='#D0B88C',width=3)
        txt(75,604,'일반판',58,ink,'Black','lm')
        txt(75,1050,'코리아',58,red,'Black','lm')
        txt(75,1115,'에디션',58,red,'Black','lm')
        scaled(normal,620+70*(1-ease((t-361)/9)),624,638)
        scaled(kok,620+110*(1-ease((t-368)/12)),1081,622)
        if t>=443:
            w=int(158*ease((t-443)/9))
            rect(77,1166,77+w,1177,red)
    elif t<563:
        head(t,'한복 입은 비쵸비')
        im.paste(ice,(0,390))
        for k in range(3):
            z=ease((t-483-k*4)/14)
            scaled(pack[k+1],231+k*283,799+30*(1-z),288+12*z,(1-k)*5*z)
        txt(510,1246,'코리아 에디션  ·  낱개 포장',43,ink,'Bold')
    elif t<675:
        head(t,'매출 상위 10곳의 공통점')
        im.paste(geo,(0,390))
        for j,(x,y,tx,ty,name,n) in enumerate([(388,616,194,788,'수도권',6),(662,993,792,801,'부산',3),(395,1248,683,1216,'제주',1)]):
            p=ease((t-563-6*j)/12)
            if p<=0:continue
            d.line((x,y,round(x+(tx-x)*p),round(y+(ty-y)*p)),fill=ink,width=4)
            pin(x,y,int(24*p),ink)
            pin(x,y,int(13*p),blue)
            if p>=.95:
                rect(tx-142,ty-55,tx+142,ty+55,ink,19)
                txt(tx,ty,f'{name} {n}곳',48,white,'ExtraBold')
        txt(514,453,'2026년 1~8월  ·  판매점 소재지별 집계',36,ink,'Bold')
    elif t<799:
        head(t,'비쵸비 전체 매출은?')
        im.paste(ice,(0,390))
        txt(510,486,'1~8월 누적 매출 비교',54,ink)
        txt(510,569,'2025년 같은 기간을 100으로 환산',35,'#315264','Bold')
        for i,(y,v,c) in enumerate([(753,100,'#446478'),(990,153,'#0075A7')]):
            progress=ease((t-675-i*33)/29)
            txt(84,y-77,f'{2025+i}년',43,ink,'ExtraBold','lm')
            length=round(5.3*v*progress)
            if length:rect(84,y-33,84+length,y+68,c,7)
            if progress==1:txt(84+length-24,y+17,str(v),64,white,'Black','rm')
        if t>=738:
            txt(510,1187,'전년 대비  +53%',96,'#005B89')
    else:
        head(t,'한 상자에 기념품 다섯 개')
        im.paste(cream,(0,390))
        txt(510,519,'코리아 에디션   125g',49,ink,'Bold')
        for j in [0,4,1,3,2]:
            p=ease((t-799-2*j)/22)
            x=504+(j-2)*(45+119*p+9*ease((t-841)/16))
            y=846+abs(j-2)*23-26*(1-p)-28*math.sin(math.pi*clamp((t-840-j*4)/14))
            scaled(pack[j],x,y,217,(2-j)*5*p)
        txt(512,1243,'25g × 5봉지',61,red)
    cap(row)
    return im
if __name__=='__main__':
    if '--preview' in sys.argv:
        out=Image.new('RGB',(270*4,480*4))
        for j,t in enumerate([14,77,116,156,230,324,401,462,525,586,630,697,735,765,824,898]):
            out.paste(frame(t).resize((270,480),Image.Resampling.LANCZOS),(270*(j%4),480*(j//4)))
        out.save('preview.jpg',quality=93)
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-threads','5','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','Bichobi_ko-KR_v4.mp4'],stdin=subprocess.PIPE)
        for t in range(plan['frames']):
            p.stdin.write(frame(t).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
