"""012 / v3. Frames and mixes are time-locked to the edited Korean take."""
import subprocess as sp,os,sys,math,json
from functools import lru_cache
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parent)
cv2.setNumThreads(2)
A=Path('../assets')
tl=json.loads(Path("timeline.json").read_text(encoding="utf-8"))
W,H=1080,1920
ice='#38BDF8'; white='#FFFFFF'; ink='#070B12'; leaf='#CDF7FF'; red='#FF635C'
def cap(t):return max(0.,min(1.,t))
def ease(t):return 1-(1-cap(t))**3
def smooth(x):x=cap(x);return x*x*(3-2*x)
@lru_cache(None)
def font(sz,w='Black'):return ImageFont.truetype(str(A/('Pretendard-'+w+'.otf')),sz)
def tx(im,xy,s,sz,fill=white,w='Black',anchor='mm',stroke=0,maxw=924):
    f=font(sz,w)
    while f.getlength(s)>maxw and sz>18:
        sz-=1;f=font(sz,w)
    ImageDraw.Draw(im).text(xy,s,font=f,anchor=anchor,fill=fill,stroke_width=stroke,stroke_fill=ink)
def pill(im,x,y,s,c=ice,fg=ink,sz=34):
    d=ImageDraw.Draw(im);wid=int(font(sz,'ExtraBold').getlength(s))+42
    d.rounded_rectangle((x,y,x+wid,y+sz+24),radius=14,fill=c)
    tx(im,(x+wid//2,y+sz//2+11),s,sz,fg,'ExtraBold')
def lines(im,arr,c,w=7):
    ImageDraw.Draw(im).line(arr,fill=c,width=w,joint='curve')
@lru_cache(None)
def still(name):return np.array(Image.open(A/(name+'.jpg')).convert('RGB'))
def cover(arr,w=W,h=H,x=.5,y=.5,z=1):
    ih,iw=arr.shape[:2]
    scale=max(w/iw,h/ih)*z
    a=round((iw-w/scale)*x);b=round((ih-h/scale)*y)
    return Image.fromarray(cv2.resize(arr[b:b+round(h/scale),a:a+round(w/scale)],(w,h),interpolation=cv2.INTER_LINEAR))
players={}
def vid(n,t,w=W,h=H,x=.5,y=.5):
    if n not in players:
        v=cv2.VideoCapture(str(A/(str(n)+'.mp4')));players[n]=[v,-1,None]
    v,fi,data=players[n]; idx=round(v.get(cv2.CAP_PROP_FPS)*t)
    if idx<fi or idx-fi>8:v.set(cv2.CAP_PROP_POS_FRAMES,idx);fi=idx-1
    while fi<idx:
        ok,b=v.read()
        if not ok:raise ValueError((n,t))
        fi+=1;data=cv2.cvtColor(b,cv2.COLOR_BGR2RGB)
    players[n]=[v,fi,data]
    return cover(data,w,h,x,y)
@lru_cache(None)
def shade(top,bottom):
    a=np.arange(H,dtype=np.float32)
    alpha=np.maximum(np.interp(a,[0,180,top],[.94,.81,0]) if top else a*0,np.interp(a,[bottom,1470,1690,H],[0,.75,.94,1]))
    return Image.fromarray(np.clip(alpha*255,0,255).astype('uint8').reshape(-1,1)).resize((W,H))
def gradient(im,top=620,bottom=1100):
    im.paste(ink,(0,0,W,H),shade(top,bottom))
def badge(im,sub='한국 화장품'):
    pill(im,68,168,"해외",ice,ink,34)
    tx(im,(203,195),sub,36,white,'ExtraBold','lm')
def credit(im,s):
    tx(im,(70,1532),s,29,'#D5DCE5','SemiBold','lm',1,850)
def sub(im,t):
    row=next(c for c in tl['captions'] if c['start']<=t<c['end'])
    p=ease((t-row['start'])/.115);parts=row['text'].split('**')
    sz=82;f=font(sz)
    while sum(f.getlength(z) for z in parts)>879:sz-=1;f=font(sz)
    xx=507-sum(f.getlength(z) for z in parts)/2;d=ImageDraw.Draw(im)
    for i,z in enumerate(parts):
        d.text((xx,1404+round((1-p)*14)),z,font=f,anchor='lm',stroke_width=7,fill=ice if i%2 else white,stroke_fill=ink)
        xx+=f.getlength(z)
    d.rounded_rectangle((70,1484,925,1490),radius=3,fill='#64707B')
    d.rounded_rectangle((70,1484,75+int(850*t/tl['duration']),1490),radius=3,fill=ice)
def face():
    return cover(still('ht1'),1080,1920,.5,0,1.02)
def trace(im,t):
    d=ImageDraw.Draw(im)
    # Right edge of the sheet along the jaw in the manufacturer's wear photo.
    p=cap((t-3.27)/.38)
    if p>0:
        x,y=676,1086
        for width,col in [(16,ink),(9,ice)]:
            d.arc((x-130,y-82,x+130,y+82),start=-108,end=-108+round(355*p),fill=col,width=width)
        if p>=1:
            lines(im,[(862,921),(809,958),(775,1013)],ink,21)
            lines(im,[(862,921),(809,958),(775,1013)],ice,11)
            d.polygon([(754,1043),(767,983),(811,1016)],ice)
            pill(im,716,840,'팩 경계',ice,ink,37)
def compare(t):
    im=Image.new('RGB',(W,H),ink)
    badge(im,'마스크팩의 변화')
    tx(im,(63,325),'몇 시간 뒤엔?',92,white,'Black','lm')
    a=cover(still('ht0'),500,779,.44,0,1.15)
    b=cover(still('ht1'),500,779,.50,0,1.13)
    im.paste(a,(34,470));d=ImageDraw.Draw(im)
    drawclock(im,800,865,140,t)
    p=ease((t-8.46)/.34)
    if p:
        h=round(779*p)
        im.paste(b.crop((0,0,500,h)),(546,470))
    pill(im,54,487,'처음',ink,white)
    if t>8.54:pill(im,566,487,'착용 후')
    if 8.46<t<8.79:d.rectangle((546,465+h,1046,470+h),fill=ice)
    tx(im,(525,1299),'바이오 콜라겐  ·  변하는 건 시트의 투명도',36,'#D7E2EE','Bold')
    return im
def drawclock(im,x,y,r,t):
    d=ImageDraw.Draw(im)
    d.ellipse((x-r,y-r,x+r,y+r),outline='#3E4C60',width=7)
    def point(deg,rad):
        a=deg*math.pi/180
        return (int(x+math.sin(a)*rad),int(y-math.cos(a)*rad))
    for i in range(12):d.line([point(i*30,r-15),point(i*30,r-29)],fill=white,width=6)
    angle=cap((t-7.43)/1.1)*360
    d.line([(x,y),point(70+angle/5,r*.47)],fill=white,width=14)
    d.line([(x,y),point(angle,r*.72)],fill=ice,width=10)
    d.ellipse((x-11,y-11,x+11,y+11),fill=ice)
def reveal(t):
    im=Image.new('RGB',(W,H),ink)
    badge(im,'한국 화장품')
    tx(im,(62,315),'이 마스크팩의 정체',80,white,'Black','lm')
    arr=still('pd0');p=ease((t-9.66)/.38)
    block=cover(arr,980,890)
    im.paste(block,(50,int(442+(1-p)*68)))
    d=ImageDraw.Draw(im)
    if t>=10.53:
        k=ease((t-10.53)/.29)
        lines(im,[(480,730),(480+round(156*k),730)],'#E94C5F',8)
    if t>=11.48:pill(im,105,1230,'바이오 콜라겐 리얼 딥 마스크',ink,white,37)
    return im
def film(t):
    if t<13.6666:
        im=vid(50410,1.4+(t-12.70),1080,1640,.012)
    elif t<14.9333:
        im=vid(50412,1.68+(t-13.666)*1.42,1080,1500,.50)
    elif t<16.2666:
        im=cover(still('ht2'),1080,1510,.5,.32)
    else:im=vid(50406,1.07+(t-16.266),1080,1470,.129)
    whole=Image.new('RGB',(W,H),ink)
    whole.paste(im,(0,225));im=whole
    gradient(im,590,1070);badge(im,'숏폼에 담긴 사용 과정')
    d=ImageDraw.Draw(im)
    if t<13.6666 or t>=16.2666:
        d.ellipse((71,297,103,329),fill=red)
        tx(im,(123,313),'REC',48,white,'Black','lm')
    else:
        night=t<14.9333
        pill(im,70,277,'잠들기 전' if night else '다음 날 아침',ink if night else ice,white if night else ink,48)
        if not night:
            alpha=round(180*(1-cap((t-14.9333)/.12)))
            if alpha:im.paste(white,(0,0,W,H),Image.new('L',(W,H),alpha))
    for x,y,dx,dy in [(65,413,1,1),(946,413,-1,1),(65,1260,1,-1),(946,1260,-1,-1)]:
        lines(im,[(x+dx*62,y),(x,y),(x,y+dy*62)],white,6)
    return im
def ranking(t):
    im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im)
    badge(im,'미국 아마존')
    tx(im,(65,337),'2024 블랙프라이데이',83,white,'Black','lm')
    tx(im,(69,438),'~ 사이버먼데이 행사 기간',49,'#B8C6D5','Bold','lm')
    # An original calendar-to-rank animation. No imitation Amazon UI.
    u=t-17.6
    label='뷰티·퍼스널케어'
    for j in range(3):
        y=567-16*j+round((1-ease((u-.04*j)/.3))*95)
        d.rounded_rectangle((85-j*9,y,932+j*9,1222),radius=44,fill=['#35414D','#687888','#EEF5FA'][j])
    y=535+round((1-ease((u-.08)/.3))*95)
    d.rounded_rectangle((67,y,950,y+127),radius=36,fill=ice)
    d.rectangle((67,y+63,950,y+127),fill=ice)
    for x in [196,818]:
        d.rounded_rectangle((x-15,y-29,x+15,y+35),radius=13,fill='#35414D')
    tx(im,(508,y+65),'미국  ·  Amazon',51,ink,'ExtraBold')
    if t<20.13:
        tx(im,(345,776),'11월',62,ink)
        for j,day in enumerate(['목','금','토','일','월']):
            x=182+163*j
            tx(im,(x,899),day,43,'#505A65','Bold')
            tx(im,(x,1033),str([28,29,30,1,2][j]),80,ink)
        tx(im,(753,776),'12월',60,'#566170','ExtraBold')
        p=ease((t-18.52)/.35)
        if p>0:
            d.arc((263,946,425,1120),start=-110,end=-110+350*p,fill='#EF545D',width=12)
            tx(im,(508,1169),'블랙프라이데이  →  사이버먼데이',38,'#3E4D5B','ExtraBold')
    else:
        tx(im,(508,773),label,69,ink)
        p=ease((t-20.39)/.21)
        if p:
            tx(im,(508,994+int(37*(1-p))),'1위',int(202+100*p),'#006C98')
        else:
            d.rounded_rectangle((253,926,758,1030),radius=50,fill='#CDDCE5')
        tx(im,(508,1154),'바이오 콜라겐 리얼 딥 마스크',40,ink,'ExtraBold')
    tx(im,(508,1292),'바이오던스 발표 기준',38,'#D2DCE7','Bold')
    return im
def frame(f):
    t=f/30
    if f<147:
        im=face()
        gradient(im,585,1140)
        if f<93:
            badge(im,'미국에서 뜬 한국 팩')
            tx(im,(63,316),'팩이 보이세요?',96,white,'Black','lm')
            if f>10:
                x=int(571*ease((t-.33)/.38))
                lines(im,[(70,394),(70+x,394)],ice,9)
        else:
            badge(im,'정답 공개')
            tx(im,(65,315),'붙어 있어요',94,ice,'Black','lm')
            trace(im,t)
        src='착용 사진 인용  ·  BIODANCE'
    elif f<181:
        im=vid(51186,2.71+(t-4.9)*1.23)
        gradient(im,500,1160);badge(im,'붙이는 순간')
        src='자료화면  ·  일반 시트 마스크 착용 예시'
    elif f<223:
        im=cover(still('ht0'),W,H,.43,0,1.02)
        gradient(im,515,1070);badge(im,'바이오 콜라겐')
        pill(im,68,291,'처음엔 흰색',white,ink,52)
        src='착용 사진 인용  ·  BIODANCE'
    elif f<290:
        im=compare(t);src='착용 사진 인용  ·  BIODANCE   /   착용 환경에 따라 차이'
    elif f<381:
        im=reveal(t);src='제품 사진 인용  ·  BIODANCE'
    elif f<528:
        im=film(t);src='착용 사진 인용  ·  BIODANCE' if 448<=f<488 else '자료화면  ·  스킨케어 촬영 예시'
    elif f<666:
        im=ranking(t);src='자료  ·  바이오던스 발표, 베이비뉴스 2024.12'
    elif f<724:
        im=vid(50412,.46+(t-22.2)*1.22,1080,1430,.495)
        panel=Image.new('RGB',(W,H),ink);panel.paste(im,(0,262));im=panel
        gradient(im,550,1060);badge(im,'붙일 때와 뗄 때의 반전')
        src='자료화면  ·  일반 시트 마스크 촬영 예시'
    elif f<763:
        im=vid(50406,2.74+(t-24.133)*1.05,1080,1540,.145)
        panel=Image.new('RGB',(W,H),ink);panel.paste(im,(0,175));im=panel
        gradient(im,550,1080);badge(im,'붙일 때와 뗄 때의 반전')
        p=cap((t-24.13)/1.13)
        d=ImageDraw.Draw(im)
        d.ellipse((393,665,635,907),fill='#0D1724',outline='#93A3B3',width=3)
        d.polygon([(484,727),(484,845),(578,786)],fill='white')
        d.arc((393,665,635,907),start=-90,end=-90+p*360,fill=ice,width=13)
        src='자료화면  ·  스킨케어 촬영 예시'
    else:
        im=face();gradient(im,585,1140);badge(im)
        tx(im,(64,313),'그대로 붙어 있어요',88,white,'Black','lm')
        src='착용 사진 인용  ·  BIODANCE'
    sub(im,t);credit(im,src)
    return im
if __name__=='__main__':
    if '--preview' in sys.argv:
        m=Image.new('RGB',(1200,5*532))
        for i,f in enumerate([9,65,121,162,201,246,273,320,365,393,425,463,505,574,611,642,680,717,742,799]):
            m.paste(frame(f).resize((300,532),Image.Resampling.LANCZOS),(i%4*300,i//4*532))
        m.save('build/preview.jpg',quality=92)
    else:
        proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','build/mix.wav','-c:v','libx264','-preset','medium','-threads','5','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','../../영상/KBeauty_ko-KR_v3.mp4'],stdin=sp.PIPE)
        for f in range(round(tl['duration']*30)):proc.stdin.write(frame(f).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
