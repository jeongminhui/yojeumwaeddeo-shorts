"""018 v2: large real-product cuts and speech-synchronized motion, 1080×1920/30fps.

No generated store footage. Exact product photos are quoted with credit. Assets are
restored through prepare.py; all source crops and motion stay reproducible here.
The complete scene/caption timing is in timeline.json. Audio is mixed by audio_mix_v2.py.
"""
from __future__ import annotations
import argparse
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920
SKY = '#38BDF8'
WHITE = '#FAFAF7'
INK = '#070A0E'
MUTED = '#A5B0BB'
CREAM = '#FFF5DB'
BURGUNDY = '#860B35'

def clamp(v,a=0.,b=1.): return max(a,min(b,v))
def ease(v): return 1-(1-clamp(v))**3
def smooth(v):
    v=clamp(v);return v*v*(3-2*v)

@lru_cache(maxsize=256)
def font(size,weight='Bold'):
    return ImageFont.truetype(str(HERE/'work/fonts'/f'Pretendard-{weight}.otf'),int(size))

def tw(s,size=50,weight='Bold'): return font(size,weight).getlength(s)

def text(d,xy,s,size=50,fill=WHITE,weight='Bold',anchor='lt',maxw=None,stroke=0):
    if maxw:
        while tw(s,size,weight)>maxw and size>18: size-=1
    d.text(xy,s,font=font(size,weight),fill=fill,anchor=anchor,
           stroke_width=stroke,stroke_fill=INK)

def center(d,y,s,size=68,fill=WHITE,weight='ExtraBold',maxw=900):
    text(d,(510,y),s,size,fill,weight,'mt',maxw)

def rounded(d,box,fill,r=20,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

def label(d,xy,s,fill=SKY,color=INK,size=31):
    x,y=xy;w=tw(s,size)+40
    rounded(d,(x,y,x+w,y+size+30),fill,10)
    text(d,(x+20,y+12),s,size,color,'ExtraBold')
    return w

def arrow(d,a,b,color=SKY,width=7):
    x0,y0=a;x1,y1=b
    d.line((x0,y0,x1,y1),fill=color,width=width)
    ang=math.atan2(y1-y0,x1-x0)
    d.polygon([(x1,y1),(x1-25*math.cos(ang-.45),y1-25*math.sin(ang-.45)),
               (x1-25*math.cos(ang+.45),y1-25*math.sin(ang+.45))],fill=color)

def photo_into(im,pic,box,crop=None,mode='contain',bg='white',angle=0):
    x,y,w,h=map(int,box)
    if crop:pic=pic.crop(tuple(map(int,crop)))
    k=min(w/pic.width,h/pic.height) if mode=='contain' else max(w/pic.width,h/pic.height)
    p=pic.resize((max(1,round(pic.width*k)),max(1,round(pic.height*k))),Image.Resampling.LANCZOS)
    out=Image.new('RGB',(w,h),bg)
    out.paste(p,((w-p.width)//2,(h-p.height)//2))
    if angle:
        rot=out.convert('RGBA').rotate(angle,Image.Resampling.BICUBIC,expand=True)
        im.paste(rot,(int(x+(w-rot.width)/2),int(y+(h-rot.height)/2)),rot)
    else:im.paste(out,(x,y))

@lru_cache(maxsize=1)
def background():
    a=np.zeros((H,W,3),dtype=np.uint8);a[:]=[7,10,14]
    im=Image.fromarray(a,'RGB');d=ImageDraw.Draw(im)
    # Quiet edge texture, with no permanent title or content panel.
    for i in range(12):
        y=250+i*96;d.line((1000,y,1080,y-45),fill='#111D26',width=2)
    return im

def brand(d):
    label(d,(72,147),'해외',SKY,INK,30)
    # Channel identity is deliberately small; no permanent episode headline.
    text(d,(190,162),'요즘왜떠',29,WHITE,'ExtraBold')

def credit(d,lines,top=1246):
    if isinstance(lines,str):lines=[lines]
    for i,line in enumerate(lines):
        text(d,(72,top+i*31),line,24,MUTED,'SemiBold',maxw=890)

def luggage(d,x,y,w,h,fill='#173849',detail=SKY):
    rounded(d,(x+w*.34,y-72,x+w*.66,y+20),None,16,detail,9)
    rounded(d,(x,y,x+w,y+h),fill,38,detail,4)
    for r in (.2,.4,.6,.8):
        d.line((x+w*r,y+45,x+w*r,y+h-45),fill='#315C70',width=7)
    for r in (.2,.8):
        rounded(d,(x+w*r-18,y+h-8,x+w*r+18,y+h+34),detail,10)

class Renderer:
    def __init__(self,timeline):
        self.timeline=timeline;self.duration=timeline['duration'];self.scenes=timeline['scenes']
        self.assets={k:Image.open(HERE/v).convert('RGB') for k,v in timeline['assets'].items()}
        self.packet_crops=[(831,824,1065,1490),(1067,824,1301,1490),
                           (1304,824,1536,1490),(1539,824,1772,1490),
                           (1777,824,2001,1490),(2008,824,2226,1490)]

    def frame(self,t,caption=True):
        s=next((s for s in self.scenes if s['start']<=t<s['end']),self.scenes[-1])
        im=background().copy()
        getattr(self,'scene_'+s['id'])(im,t-s['start'],s)
        d=ImageDraw.Draw(im);brand(d)
        if caption:self.caption(im,t)
        d=ImageDraw.Draw(im)
        d.line((72,1568,958,1568),fill='#26313B',width=4)
        d.line((72,1568,72+886*clamp(t/self.duration),1568),fill=SKY,width=4)
        return im

    def caption(self,im,t):
        c=next((c for c in self.timeline['captions'] if c['start']<=t<c['end']),None)
        if not c:return
        lines=c['text'].split('\n');size=57
        while max(tw(l,size,'ExtraBold') for l in lines)>876 and size>43:size-=1
        d=ImageDraw.Draw(im)
        top=1370 if len(lines)==2 else 1404
        # Fixed caption-safe band; never covers an image/detail or source label.
        rounded(d,(49,top-20,981,top+len(lines)*(size+15)+12),INK,14)
        for i,l in enumerate(lines):text(d,(515,top+i*(size+15)),l,size,WHITE,'ExtraBold','mt')

    def scene_hook(self,im,e,s):
        d=ImageDraw.Draw(im)
        folded=e+s['start']>=s['fold_title_at']
        if not folded:
            center(d,272,'서울역 마트',84,SKY)
            center(d,378,'외국인 1위 기념품?',79)
        else:
            text(d,(75,266),'제일 많이 사 가는 기념품은?',47,WHITE,'ExtraBold')
        # A generic receipt is our graphic, not a recreated shop or transaction.
        receipt=Image.new('RGBA',(640,640),(0,0,0,0));r=ImageDraw.Draw(receipt)
        pts=[(0,0),(640,0),(640,610)]+[(640-i*32,610+(20 if i%2 else 0)) for i in range(21)]+[(0,0)]
        r.polygon(pts,fill=CREAM)
        text(r,(45,38),'SOUVENIR',38,INK,'Black')
        r.line((45,106,595,106),fill=INK,width=3)
        text(r,(45,132),'기념품  1위',43,INK,'ExtraBold')
        mystery='?' if e+s['start']<s['category_at'] else '과자'
        text(r,(320,315),mystery,240 if mystery=='?' else 146,INK,'Black','mm')
        for n in range(58):
            xx=48+n*9;r.rectangle((xx,526,xx+(4 if n%3 else 7),576),fill=INK)
        tilt=-7+1.4*math.sin(e*.9)
        receipt=receipt.rotate(tilt,Image.Resampling.BICUBIC,expand=True)
        y=550 if not folded else 464
        im.paste(receipt,(int((W-receipt.width)/2)-18,int(y+20*(1-ease(e/.45)))),receipt)
        d=ImageDraw.Draw(im)
        if e+s['start']>=s['contrast_at']:
            label(d,(85,1112),'부채',fill='#22323D',color=WHITE,size=42)
            label(d,(760,1112),'인삼',fill='#22323D',color=WHITE,size=42)
            if e+s['start']>=s['contrast_cross_at']:
                d.line((81,1148,210,1148),fill=SKY,width=7)
                d.line((756,1148,885,1148),fill=SKY,width=7)
        credit(d,['롯데마트 제타플렉스 서울역점 · 외국인 판매량',
                  '2025·2026년 각 1~5월 집계 · 도입 그래픽'])

    def scene_reveal(self,im,e,s):
        # The entire product appears only after the spoken product-name cue.
        d=ImageDraw.Draw(im)
        label(d,(73,254),'정답',size=31)
        text(d,(74,344),'비쵸비',132,WHITE,'Black')
        text(d,(487,382),'대한민국',71,SKY,'ExtraBold',maxw=465)
        # Large photograph, with white background retained as a quotation frame.
        k=1+.045*ease(e/.65)
        ww=round(1010*k);hh=round(716*k)
        photo_into(im,self.assets['product'],((W-ww)//2,480,ww,hh),(40,90,468,391))
        d=ImageDraw.Draw(im)
        label(d,(73,1150),'대한민국 125g · 코리아 에디션',CREAM,INK,31)
        credit(d,'제품 사진: 롯데마트 제타 상품정보 / 오리온')

    def scene_share40(self,im,e,s):
        d=ImageDraw.Draw(im)
        text(d,(75,268),'서울역점 매출 비중',48,WHITE,'ExtraBold')
        text(d,(74,362),'외국인',65,SKY,'Black')
        # One continuous bar rather than a decorative card/donut.
        num=e>=s['number_at']-s['start']
        text(d,(67,441),'40' if num else '—',253,WHITE,'Black')
        if num:text(d,(425,535),'%',118,SKY,'Black')
        x,y,w,h=74,776,884,296
        d.rectangle((x,y,x+w,y+h),fill='#28323C')
        fillp=ease((e-(s['number_at']-s['start']))/.35)*.4
        d.rectangle((x,y,x+w*fillp,y+h),fill=SKY)
        for i in range(1,10):d.line((x+w*i/10,y,x+w*i/10,y+h),fill=INK,width=7)
        text(d,(x,1107),'2025년',38,MUTED,'SemiBold')
        text(d,(x+w,1107),'전체 매출 = 100%',38,MUTED,'SemiBold','rt')
        credit(d,['롯데마트 제타플렉스 서울역점 한 지점 기준',
                  '자료: 컨슈머뉴스, 2026.12.11'])

    def scene_rank(self,im,e,s):
        d=ImageDraw.Draw(im)
        text(d,(73,260),'외국인 판매량',46,WHITE,'ExtraBold')
        # All ten monthly observations stay on screen together.
        for row,year in enumerate([2025,2026]):
            yy=389+319*row
            text(d,(73,yy-43),f'{year}년',33,MUTED,'ExtraBold')
            for col in range(5):
                x=73+col*179;w=160;rank=(row==0 or col!=0)
                d.rectangle((x,yy,x+w,yy+228),fill='#17222B')
                text(d,(x+w/2,yy+21),f'{col+1}월',32,MUTED,'SemiBold','mt')
                show=e>=.15+(row*5+col)*.056
                if show:
                    d.rectangle((x+10,yy+80,x+w-10,yy+210),fill=SKY if rank else '#33404A')
                    text(d,(x+w/2,yy+141),'1위' if rank else '—',58,INK if rank else MUTED,'Black','mm')
        if e>=s['summary_at']-s['start']:
            text(d,(73,1052),'9',154,SKY,'Black')
            text(d,(184,1125),'/ 10개월  판매량 1위',51,WHITE,'ExtraBold')
        credit(d,['2025·2026년 각 1~5월 · 2026년 1월은 다른 제품 1위',
                  '롯데마트 제타플렉스 서울역점 / 컨슈머뉴스, 2026.12.11'])

    def scene_three(self,im,e,s):
        d=ImageDraw.Draw(im)
        text(d,(74,274),'이유는 딱',67,WHITE,'ExtraBold')
        text(d,(32,380),'3',730,SKY,'Black')
        labels=['나누기','한국 여행','가격']
        for i,lab in enumerate(labels):
            yy=550+i*194
            xx=500+int((1-ease((e-.14*i)/.32))*210)
            text(d,(xx,yy),f'0{i+1}',31,SKY,'Black')
            text(d,(xx,yy+49),lab,58,WHITE,'ExtraBold',maxw=430)

    def scene_share(self,im,e,s):
        # Three actual individual packs pull apart, visibly explaining sharing.
        d=ImageDraw.Draw(im);d.rectangle((0,234,1080,1230),fill='white')
        label(d,(73,267),'01  한 사람씩',INK,WHITE,36)
        center(d,360,'낱개 포장',62,INK)
        targets=[103,392,681];indices=[0,2,4]
        for i,(xx,idx) in enumerate(zip(targets,indices)):
            p=ease((e-i*.11)/.55)
            x=392+(xx-392)*p
            yy=488+(1-p)*65
            photo_into(im,self.assets['packages'],(x,yy,242,689),self.packet_crops[idx])
        d=ImageDraw.Draw(im)
        credit(d,'제품 사진: 오리온 · 코리아 에디션(2024년 자료)')

    def scene_korea(self,im,e,s):
        # Product details, not an abstract Korean flag or a fabricated scene.
        # A wider crop moves toward the traditional ornament; a second crop
        # shows the hanbok wrapper below. Both remain the original photograph.
        p=ease(e/1.8)
        crop=(1235+95*p,35,1793,735)
        photo_into(im,self.assets['packages'],(0,234,1080,592),crop,mode='cover')
        photo_into(im,self.assets['packages'],(0,831,1080,399),(829,855,1772,1200),mode='cover')
        d=ImageDraw.Draw(im)
        label(d,(73,267),'02  한국적인 포장',INK,WHITE,36)
        label(d,(73,715),'전통 문양',CREAM,INK,35)
        label(d,(73,1132),'전통 의상',CREAM,INK,35)
        credit(d,'제품 사진: 오리온 · 코리아 에디션(2024년 자료)')

    def scene_price(self,im,e,s):
        d=ImageDraw.Draw(im)
        label(d,(73,267),'03  선물하기 좋은 가격',size=36)
        text(d,(73,378),'가격은',72,WHITE,'ExtraBold')
        text(d,(73,465),'가볍게',127,SKY,'Black')
        # Photo floats up toward a simple weight line. No invented price/offer.
        shift=(1-ease(e/.6))*65
        photo_into(im,self.assets['product'],(201,682+shift,750,526),(40,90,468,391),angle=-5+3*ease(e/1.5))
        d=ImageDraw.Draw(im)
        d.line((73,1120,152,1120),fill=SKY,width=7)
        arrow(d,(110,1105),(110,901),SKY,8)
        credit(d,'제품 사진: 롯데마트 제타 상품정보 / 오리온')

    def scene_exports(self,im,e,s):
        d=ImageDraw.Draw(im)
        label(d,(73,254),'2026년 1~10월',size=35)
        text(d,(73,351),'과자류 전체 수출',70,WHITE,'Black')
        growth=e>=s['growth_at']-s['start']
        amount=e>=s['amount_at']-s['start']
        # Number is revealed at the spoken cue, then kept complete and still.
        text(d,(67,488),'+7.7%' if growth else '전년 동기 대비',172 if growth else 61,
             SKY if growth else MUTED,'Black')
        text(d,(73,698),'전년 같은 기간 대비' if growth else '수출 증가',37,MUTED,'SemiBold')
        if amount:
            text(d,(73,797),'6억 7,710만',107,WHITE,'Black',maxw=886)
            text(d,(73,927),'달러',58,WHITE,'ExtraBold')
        # Exact comparison of export indexes; base is 100, current is 107.7.
        text(d,(73,1051),'2025',29,MUTED,'SemiBold')
        text(d,(73,1132),'2026',29,SKY,'ExtraBold')
        d.rectangle((192,1052,192+650/1.077,1091),fill='#44515D')
        text(d,(862,1052),'100',27,MUTED,'SemiBold')
        if growth:
            d.rectangle((192,1133,842,1172),fill=SKY)
            text(d,(862,1133),'107.7',27,SKY,'SemiBold',maxw=96)
        else:
            d.rectangle((192,1133,842,1172),outline='#253946',width=2)
            text(d,(862,1133),'?',27,SKY,'SemiBold')
        credit(d,['금액은 과자류 전체 기준 · 비교 막대는 전년=100 지수',
                  '자료: 농림축산식품부, 2026.11.19'])

    def scene_ending(self,im,e,s):
        d=ImageDraw.Draw(im)
        text(d,(73,266),'관광객의 캐리어',63,WHITE,'ExtraBold')
        # A photo is placed in our editorial suitcase illustration. This does
        # not depict any actual tourist, store, or transaction.
        luggage(d,105,526,442,534)
        photo_into(im,self.assets['product'],(142,640,369,273),(40,90,468,391))
        d=ImageDraw.Draw(im)
        arrow(d,(597,782),(891,782),SKY,9)
        text(d,(606,675),'여행 선물',40,WHITE,'ExtraBold')
        text(d,(610,833),'해외 수요',43,SKY,'ExtraBold')
        if e>=s['punch_at']-s['start']:
            label(d,(73,1106),'K푸드 수출의 씨앗',SKY,INK,53)
        credit(d,['관광 소비가 해외 수요로 이어지는 흐름에 대한 해설',
                  '제품 사진: 롯데마트 제타 상품정보 / 오리온'])

def preview(renderer,out_dir):
    out_dir.mkdir(parents=True,exist_ok=True);frames=[]
    for s in renderer.scenes:
        t=s.get('preview_at',min(s['end']-.06,s['start']+.72*(s['end']-s['start'])))
        f=renderer.frame(t);f.save(out_dir/f"018_v2_{s['id']}.jpg",quality=93)
        frames.append((s['id'],t,f.resize((270,480),Image.Resampling.LANCZOS)))
    sheet=Image.new('RGB',(1350,1040),'#19212A');d=ImageDraw.Draw(sheet)
    for i,(sid,t,f) in enumerate(frames):
        x=(i%5)*270;y=(i//5)*520
        sheet.paste(f,(x,y+40));text(d,(x+10,y+10),f'{sid} · {t:.2f}s',19)
    p=out_dir/'018_v2_contact.jpg';sheet.save(p,quality=94);print(p)

def video(renderer,path):
    path=path.resolve()
    path.parent.mkdir(parents=True,exist_ok=True);fps=renderer.timeline['fps']
    n=math.ceil(renderer.duration*fps)
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24',
         '-video_size',f'{W}x{H}','-framerate',str(fps),'-i','pipe:0','-an','-c:v','libx264',
         '-preset','fast','-crf','18','-pix_fmt','yuv420p','-threads','4','-movflags','+faststart',str(path)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(n):
            p.stdin.write(renderer.frame(i/fps).tobytes())
            if i%150==0:print(f'{i}/{n} frames',flush=True)
        p.stdin.close();result=p.wait()
    except BaseException:p.kill();raise
    if result:raise RuntimeError(f'ffmpeg exited {result}')
    report={'file':str(path.relative_to(HERE)),'width':W,'height':H,'fps':fps,'frames':n,
            'duration':n/fps,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'product_name_first_frame':math.ceil(renderer.timeline['product_reveal']*fps),
            'export_final_number_hold_seconds':renderer.timeline['export_amount_hold'],
            'audio':'none; root mixes final narration and BGM'}
    (HERE/'silent_render_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(path)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--timeline',type=Path,default=HERE/'timeline.json')
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--preview-dir',type=Path,default=HERE.parent.parent/'미리보기/v2')
    ap.add_argument('--frame',type=float)
    ap.add_argument('--no-captions',action='store_true')
    ap.add_argument('--output',type=Path)
    a=ap.parse_args();r=Renderer(json.loads(a.timeline.read_text()))
    if a.frame is not None:
        dest=a.output or HERE/'work/frame.png';dest.parent.mkdir(parents=True,exist_ok=True)
        r.frame(a.frame,not a.no_captions).save(dest);print(dest)
    elif a.preview:preview(r,a.preview_dir)
    elif a.output:video(r,a.output)
    else:ap.error('Use --preview, --frame, or --output.')

if __name__=='__main__':main()
