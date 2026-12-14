"""비쵸비 018: 실물 인용·순위·포장·수출의 서로 다른 장면을 렌더한다.

python render.py --preview
python render.py --output work/silent.mp4
python render.py --audio ../../내레이션/Bichobi_ko-KR_v1.wav --output ../../영상/Bichobi_ko-KR_v1.mp4
타이밍과 자막은 timeline.json이 단일 기준이다. --audio는 이미 믹스한 음성을 그대로 붙인다.
"""
from __future__ import annotations
import argparse
from functools import lru_cache
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1080, 1920
SKY = '#38BDF8'
WHITE = '#F6F8FB'
MUTED = '#9AAABF'
INK = '#101B2B'
GOLD = '#F7CF80'
PANEL = '#132033'

def clamp(v, a=0., b=1.):
    return max(a, min(b, v))

def ease(v):
    return 1 - (1-clamp(v))**3

@lru_cache(maxsize=256)
def font(size, weight='Bold'):
    return ImageFont.truetype(str(HERE / 'work/fonts' / f'Pretendard-{weight}.otf'), int(size))

def width(text, size=50, weight='Bold'):
    return font(size,weight).getlength(text)

def text(d, xy, value, size=50, fill=WHITE, weight='Bold', anchor='lt', max_width=None):
    if max_width:
        while size>20 and width(value,size,weight)>max_width:
            size-=1
    d.text(xy, value, font=font(size,weight), fill=fill, anchor=anchor,
           stroke_width=0)

def center(d, y, value, size=70, fill=WHITE, weight='ExtraBold', max_width=904):
    text(d,(540,y),value,size,fill,weight,'mt',max_width)

def pill(d, box, label, fill=PANEL, color=WHITE, size=30):
    d.rounded_rectangle(box, radius=(box[3]-box[1])/2, fill=fill)
    text(d,((box[0]+box[2])/2,(box[1]+box[3])/2),label,size,color,anchor='mm')

def arrow(d, start, end, fill=SKY, stroke=7):
    x0,y0=start; x1,y1=end
    d.line((x0,y0,x1,y1), fill=fill, width=stroke)
    ang=math.atan2(y1-y0,x1-x0)
    pts=[(x1,y1),(x1-24*math.cos(ang-.48),y1-24*math.sin(ang-.48)),
         (x1-24*math.cos(ang+.48),y1-24*math.sin(ang+.48))]
    d.polygon(pts, fill=fill)

def dotline(d,start,end,fill='#34516C',step=22,r=3):
    x0,y0=start; x1,y1=end
    length=math.hypot(x1-x0,y1-y0)
    for i in range(max(1,int(length/step))):
        p=i/max(1,int(length/step));x=x0+(x1-x0)*p;y=y0+(y1-y0)*p
        d.ellipse((x-r,y-r,x+r,y+r),fill=fill)

def person(d,x,y,r=27,color=SKY):
    d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    d.rounded_rectangle((x-r*1.65,y+r*1.25,x+r*1.65,y+r*3.0),radius=r,fill=color)

def suitcase(d,box,color='#173752',detail=SKY,question=False):
    x,y,w,h=box
    d.rounded_rectangle((x+w*.34,y-h*.16,x+w*.66,y+h*.06),radius=22,outline=detail,width=12)
    d.rounded_rectangle((x+14,y+15,x+w+14,y+h+15),radius=46,fill='#02070C')
    d.rounded_rectangle((x,y,x+w,y+h),radius=44,fill=color,outline=detail,width=4)
    for xx in [.2,.4,.6,.8]:
        d.rounded_rectangle((x+w*xx-5,y+h*.15,x+w*xx+5,y+h*.84),radius=5,fill='#2D536B')
    for xx in [.18,.82]:
        d.rounded_rectangle((x+w*xx-22,y+h-3,x+w*xx+22,y+h+50),radius=16,fill=detail)
    if question:
        d.rounded_rectangle((x+w*.19,y+h*.31,x+w*.81,y+h*.70),radius=26,fill=GOLD)
        text(d,(x+w/2,y+h*.48),'?',190,'#122335','Black','mm')

def gift(d,x,y,s=1,color=SKY):
    w,h=190*s,155*s
    d.rounded_rectangle((x,y,x+w,y+h),radius=13*s,fill=color)
    d.rounded_rectangle((x-9*s,y-24*s,x+w+9*s,y+18*s),radius=8*s,fill=color)
    d.rectangle((x+w*.43,y-24*s,x+w*.57,y+h),fill=INK)
    d.ellipse((x+w*.2,y-77*s,x+w*.52,y-23*s),outline=color,width=max(2,int(10*s)))
    d.ellipse((x+w*.48,y-77*s,x+w*.8,y-23*s),outline=color,width=max(2,int(10*s)))

@lru_cache(maxsize=1)
def base_background():
    yy,xx=np.mgrid[0:H,0:W]
    glow=np.exp(-(((xx-800)/950)**2+((yy-580)/1050)**2)*2.1)
    base=np.zeros((H,W,3),dtype=np.uint8)
    for c,(a,b) in enumerate([(7,8),(11,17),(17,27)]):
        base[:,:,c]=a+glow*b
    im=Image.fromarray(base,'RGB')
    d=ImageDraw.Draw(im)
    for y in range(240,1320,64):
        for x in range(48,1080,64):
            d.ellipse((x,y,x+2,y+2),fill='#172434')
    return im

def header(d,t,chapter):
    text(d,(72,148),'요즘왜떠',36,WHITE,'ExtraBold')
    pill(d,(854,137,1008,199),'해외','#12394D',SKY,30)
    d.line((72,226,1008,226),fill='#243244',width=2)
    if chapter:
        text(d,(73,254),chapter,28,MUTED,'SemiBold')

def source(d,lines):
    if isinstance(lines,str):lines=[lines]
    for i,line in enumerate(lines):
        text(d,(77,1233+i*32),line,25,MUTED,'SemiBold',max_width=912)

@lru_cache(maxsize=16)
def photo(path):
    return Image.open(path).convert('RGB')

def image_panel(im,img,box,crop=None,mode='contain',radius=26):
    x,y,w,h=map(int,box)
    if crop:
        img=img.crop(tuple(map(int,crop)))
    ratio=min(w/img.width,h/img.height) if mode=='contain' else max(w/img.width,h/img.height)
    out=img.resize((max(1,round(img.width*ratio)),max(1,round(img.height*ratio))),Image.Resampling.LANCZOS)
    surface=Image.new('RGB',(w,h),'white')
    surface.paste(out,((w-out.width)//2,(h-out.height)//2))
    mask=Image.new('L',(w,h),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=radius,fill=255)
    im.paste(surface,(x,y),mask)

class Renderer:
    def __init__(self,timeline):
        self.timeline=timeline
        self.duration=float(timeline['duration'])
        self.scenes=timeline['scenes']
        self.assets={k:photo(str((HERE/Path(v)).resolve())) for k,v in timeline['assets'].items()}

    def frame(self,t,caption=True):
        scene=next((s for s in self.scenes if s['start']<=t<s['end']),self.scenes[-1])
        im=base_background().copy();d=ImageDraw.Draw(im)
        sid=scene['id'];elapsed=t-scene['start'];p=clamp(elapsed/.65)
        getattr(self,'scene_'+sid)(im,d,elapsed,p,scene)
        if caption:self.caption(im,t)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((72,1582,1008,1586),radius=2,fill='#253344')
        d.rounded_rectangle((72,1582,72+936*clamp(t/self.duration),1586),radius=2,fill=SKY)
        return im

    def caption(self,im,t):
        cap=next((c for c in self.timeline['captions'] if c['start']<=t<c['end']),None)
        if not cap:return
        lines=cap['text'].split('\n')
        d=ImageDraw.Draw(im)
        maxw=max(width(line,56) for line in lines)
        size=56
        while maxw>922 and size>42:
            size-=1;maxw=max(width(line,size) for line in lines)
        height=len(lines)*(size+16)+38
        top=1394-(height-96)/2
        d.rounded_rectangle((49,top-17,1031,top+height-8),radius=25,fill='#02050A')
        for i,line in enumerate(lines):
            text(d,(540,top+7+i*(size+16)),line,size,WHITE,'ExtraBold','mt')

    def scene_hook(self,im,d,e,p,s):
        header(d,e,'한국 여행의 마지막 쇼핑')
        center(d,328,'서울역 마트',83,SKY)
        center(d,437,'외국인 1위 기념품?',77)
        shift=round((1-ease(e/.48))*65)
        suitcase(d,(284+shift,694,490,420),question=True)
        if e >= float(s.get('category_reveal',999))-float(s['start']):
            d.rounded_rectangle((377,824,681,988),radius=26,fill=GOLD)
            text(d,(529,896),'과자',87,INK,'Black','mm')
        d.ellipse((117,681,315,879),fill=SKY)
        text(d,(216,779),'1',132,INK,'Black','mm')
        if e >= float(s.get('contrast_start', 4.2))-float(s['start']):
            pill(d,(85,1110,371,1183),'부채?',PANEL,WHITE,37)
            pill(d,(704,1110,990,1183),'인삼?',PANEL,WHITE,37)
        else:
            pill(d,(623,1072,957,1150),'뭘 사 갈까요?',GOLD,INK,35)
        source(d,['롯데마트 제타플렉스 서울역점 · 외국인 판매량',
                  '2025·2026년 각 1~5월 집계'])

    def scene_reveal(self,im,d,e,p,s):
        header(d,e,'외국인 장바구니 속 정답')
        center(d,343,'비쵸비 대한민국',82,SKY)
        center(d,447,'과자 한 상자였어요',48)
        yy=round(590+12*(1-ease(e/.42)))
        image_panel(im,self.assets['product'],(78,yy,924,622),crop=(35,82,480,410))
        d=ImageDraw.Draw(im)
        pill(d,(729,548,995,617),'코리아 에디션',GOLD,INK,27)
        source(d,['제품 사진: 롯데마트 제타 상품정보 / 오리온'])

    def scene_share40(self,im,d,e,p,s):
        header(d,e,'그만큼 관광객이 많이 찾는 매장')
        center(d,340,'서울역점 매출의',61)
        center(d,433,'약 40%가 외국인',74,SKY)
        box=(287,659,793,1165)
        d.arc(box,0,360,fill='#26354A',width=82)
        d.arc(box,-90,-90+144*ease(e/.6),fill=SKY,width=82)
        text(d,(540,908),'40%',147,WHITE,'Black','mm')
        text(d,(540,1012),'2025년 매출 비중',30,MUTED,anchor='mm')
        source(d,['롯데마트 제타플렉스 서울역점 한 지점 기준',
                  '자료: 컨슈머뉴스, 2026.12.11'])

    def scene_rank(self,im,d,e,p,s):
        header(d,e,'외국인 판매량으로 보면')
        center(d,342,'10개월 중 9개월',78)
        center(d,437,'비쵸비가 1위',88,SKY)
        xs=[230+150*i for i in range(5)]
        for row,year in enumerate([2025,2026]):
            yy=686+268*row
            text(d,(74,yy+81),str(year),35,WHITE,'ExtraBold')
            for col,xx in enumerate(xs):
                rank=(row==0 or col!=0)
                d.rounded_rectangle((xx-5,yy,xx+125,yy+171),radius=20,fill=PANEL)
                text(d,(xx+60,yy+20),f'{col+1}월',31,MUTED,anchor='mt')
                shown=e>.12+(row*5+col)*.065
                if shown:
                    d.rounded_rectangle((xx+8,yy+70,xx+112,yy+148),radius=15,fill=SKY if rank else '#293546')
                    text(d,(xx+60,yy+108),'1위' if rank else '—',45,INK if rank else MUTED,'Black','mm')
        source(d,['롯데마트 제타플렉스 서울역점 · 외국인 판매량',
                  '2025·2026년 각 1~5월 / 자료: 컨슈머뉴스, 2026.12.11'])

    def scene_three(self,im,d,e,p,s):
        header(d,e,'왜 여행 선물로 고를까?')
        center(d,355,'이유는 딱',79)
        center(d,523,'3',430,SKY,'Black')
        labels=['나누기','한국 여행','가격']
        for i,label in enumerate(labels):
            x=96+i*310
            pill(d,(x,1057,x+278,1142),label,PANEL,WHITE,37)

    def scene_share(self,im,d,e,p,s):
        header(d,e,'01  나눠 주기 쉬운 구조')
        center(d,342,'낱개 포장이라',77,SKY)
        center(d,441,'한 사람씩 건네기 좋아요',57)
        yy=round(620+22*(1-ease(e/.4)))
        image_panel(im,self.assets['packages'],(87,yy,906,423),crop=(818,805,2244,1515),mode='cover')
        d=ImageDraw.Draw(im)
        for i,label in enumerate(['가족','친구','직장 동료']):
            x=251+i*289
            arrow(d,(x,1052),(x,1102),SKY,6)
            pill(d,(x-118,1121,x+118,1186),label,PANEL,WHITE,31)
        source(d,['제품 사진: 오리온 · 코리아 에디션(2024년 자료)'])

    def scene_korea(self,im,d,e,p,s):
        header(d,e,'02  포장부터 한국 여행 기념품')
        center(d,340,'한국적인 포장',83,SKY)
        center(d,442,'여행의 기억을 담아요',59)
        image_panel(im,self.assets['korea'],(82,606,916,589),crop=(44,91,470,391),mode='contain')
        d=ImageDraw.Draw(im)
        pill(d,(153,1097,927,1180),'전통 문양 + 한국 전통 의상',GOLD,INK,36)
        source(d,['제품 사진: 롯데마트 제타 상품정보 / 오리온'])

    def scene_price(self,im,d,e,p,s):
        header(d,e,'03  여러 사람에게 선물하기')
        center(d,341,'부담은 가볍게',81,SKY)
        center(d,442,'선물은 여러 사람에게',62)
        for i,(x,y,col,sz) in enumerate([(127,783,GOLD,1.0),(445,706,SKY,1.13),(779,825,'#BCD9E7',.85)]):
            yy=y+45*(1-ease((e-i*.14)/.5))
            gift(d,x,yy,sz,col)
            person(d,x+95*sz,yy+248*sz,24*sz,col)
        source(d,['자료: 컨슈머뉴스, 2026.12.11'])

    def scene_exports(self,im,d,e,p,s):
        header(d,e,'한국 과자 전체의 수출 흐름')
        center(d,339,'2026년 1~10월',56,MUTED)
        center(d,431,'과자류 전체 수출',68)
        d.rounded_rectangle((90,609,990,1116),radius=30,fill='#132C40')
        text(d,(540,663),'6억 7,710만',108,WHITE,'Black','mt',858)
        text(d,(540,800),'달러',59,WHITE,'ExtraBold','mt')
        d.line((152,912,928,912),fill='#31546B',width=2)
        text(d,(540,948),'+7.7%',119,SKY,'Black','mt')
        text(d,(540,1084),'전년 같은 기간 대비',31,MUTED,'SemiBold','mt')
        source(d,['과자류 전체 수출액 / 자료: 농림축산식품부, 2026.11.19'])

    def scene_ending(self,im,d,e,p,s):
        header(d,e,'여행에서 시작되는 다음 수요')
        center(d,341,'캐리어에 담긴',73)
        center(d,437,'K푸드 수출의 씨앗',75,SKY)
        suitcase(d,(115,774,327,310),color='#173752')
        pill(d,(149,891,409,959),'한국 과자',GOLD,INK,35)
        dotline(d,(472,935),(623,935),SKY,21,5)
        arrow(d,(587,935),(648,935),SKY,7)
        d.ellipse((665,759,977,1071),outline=SKY,width=6)
        d.arc((716,759,927,1071),90,270,fill='#537C95',width=4)
        d.arc((716,759,927,1071),-90,90,fill='#537C95',width=4)
        d.arc((665,798,977,1009),0,180,fill='#537C95',width=4)
        d.arc((665,824,977,1035),180,360,fill='#537C95',width=4)
        pill(d,(663,876,981,953),'해외 수요',SKY,INK,39)
        text(d,(285,1155),'여행 선물',39,WHITE,'ExtraBold','mt')
        text(d,(825,1155),'맛본 뒤 다시 찾기',37,WHITE,'ExtraBold','mt',350)
        source(d,['관광 소비와 해외 수요의 연결에 대한 해설',
                  '자료: 컨슈머뉴스, 2026.12.11'])

def preview(renderer,out_dir):
    out_dir.mkdir(parents=True,exist_ok=True)
    frames=[]
    for s in renderer.scenes:
        t=min(s['end']-.05,s['start']+max(.85,(s['end']-s['start'])*.52))
        frame=renderer.frame(t)
        filename=out_dir/f"018_v1_{s['id']}.jpg"
        frame.save(filename,quality=92)
        thumb=frame.resize((270,480),Image.Resampling.LANCZOS)
        frames.append((s['id'],t,thumb))
    contact=Image.new('RGB',(5*270,2*520),'#19202A')
    d=ImageDraw.Draw(contact)
    for i,(name,t,im) in enumerate(frames):
        x=(i%5)*270;y=(i//5)*520
        contact.paste(im,(x,y+40))
        text(d,(x+12,y+10),f'{name} · {t:.2f}s',19,WHITE,'SemiBold')
    target=out_dir/'018_v1_contact.jpg'
    contact.save(target,quality=93)
    print(target)

def video(renderer,output,audio=None):
    output.parent.mkdir(parents=True,exist_ok=True)
    fps=int(renderer.timeline['fps'])
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24',
         '-video_size',f'{W}x{H}','-framerate',str(fps),'-i','pipe:0']
    if audio:cmd+=['-i',str(audio)]
    cmd+=['-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-threads','4']
    if audio:cmd+=['-c:a','aac','-b:a','192k','-af','apad','-t',str(renderer.duration)]
    else:cmd+=['-an']
    cmd+=['-movflags','+faststart',str(output)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    count=math.ceil(renderer.duration*fps)
    try:
        for n in range(count):
            proc.stdin.write(renderer.frame(n/fps).tobytes())
            if n%150==0:print(f'{n}/{count} frames',flush=True)
        proc.stdin.close()
        result=proc.wait()
    except BaseException:
        proc.kill();raise
    if result:raise RuntimeError(f'ffmpeg exited {result}')
    print(output)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeline',type=Path,default=HERE/'timeline.json')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--preview-dir',type=Path,default=HERE.parent.parent/'미리보기')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--audio',type=Path)
    parser.add_argument('--frame',type=float)
    args=parser.parse_args()
    timeline=json.loads(args.timeline.read_text(encoding='utf-8'))
    renderer=Renderer(timeline)
    if args.frame is not None:
        target=args.output or HERE/'work/frame.png';target.parent.mkdir(parents=True,exist_ok=True)
        renderer.frame(args.frame).save(target);print(target)
    elif args.preview:preview(renderer,args.preview_dir)
    elif args.output:video(renderer,args.output,args.audio)
    else:parser.error('--preview, --frame or --output is required')

if __name__=='__main__':main()
