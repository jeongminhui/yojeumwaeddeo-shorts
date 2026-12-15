"""The cafe's price board, sales ledger and loyalty card. Coordinates use a 1280 × 720 grid."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 1.5
SIZE = (1920,1080)
PAPER = '#faf4e6'
WHITE = '#fffdf6'
INK = '#192426'
YELLOW = '#ffda35'
MINT = '#73e6bf'
GRAY = '#b7c6c4'
COFFEE = '#512e24'
ORANGE = '#ef643d'
GREEN = '#126552'
FONTS = None


def px(x):
    return round(x*S)


@lru_cache(None)
def font(size, bold):
    name = 'ExtraBold' if bold else 'SemiBold'
    return ImageFont.truetype(str(FONTS / f'Pretendard-{name}.otf'),px(size))


def rectangle(d, box, color, radius=0):
    d.rounded_rectangle(tuple(map(px,box)),radius=px(radius),fill=color)


def segment(d, coords, fill, width=2):
    d.line(tuple(map(px,coords)),fill=fill,width=px(width))


def label(d,x,y,message,size,color=WHITE,anchor='lm',limit=1130,bold=True):
    while font(size,bold).getlength(message)>px(limit):
        size-=1
    f=font(size,bold)
    bb=d.textbbox((px(x),px(y)),message,font=f,anchor=anchor)
    if bb[0]<0 or bb[2]>SIZE[0] or bb[1]<0 or bb[3]>SIZE[1]:
        raise ValueError((message,bb))
    d.text((px(x),px(y)),message,font=f,fill=color,anchor=anchor)


def cup(d,x,y,w,body=PAPER,lid=INK):
    points=[(x-.43*w,y-.35*w),(x+.43*w,y-.35*w),(x+.32*w,y+.55*w),(x-.32*w,y+.55*w)]
    d.polygon([(px(a),px(b)) for a,b in points],fill=body)
    rectangle(d,(x-.5*w,y-.5*w,x+.5*w,y-.36*w),lid,.035*w)
    rectangle(d,(x-.39*w,y-.59*w,x+.39*w,y-.47*w),lid,.04*w)


@lru_cache(None)
def shade(kind):
    y,x=np.mgrid[0:720,0:1280]
    vignette=np.clip((y-470)/180,0,1)*.54+np.clip((145-y)/155,0,1)*.46
    if kind=='left':
        vignette=np.maximum(vignette,.80*np.clip((1040-x)/630,0,1))
    if kind=='all':
        vignette=np.maximum(vignette,.68)
    if kind=='table':
        vignette=np.maximum(vignette,.84)
    canvas=Image.new('RGBA',(1280,720),(8,17,17,255))
    canvas.putalpha(Image.fromarray(np.uint8(255*vignette)))
    return canvas.resize(SIZE)


def header(d,light,source):
    textcolor=INK if light else WHITE
    rectangle(d,(57,39,108,67),YELLOW,4)
    label(d,82,53,'국내',17,INK,'mm')
    label(d,120,53,'요즘왜떠',23,textcolor)
    label(d,1220,53,source,17,textcolor,'rm',900,False)


def caption(d,text,light):
    if not text:
        return
    f=font(34,True)
    mid=640
    width=f.getlength(text)/S
    if width<1110:
        rows=[text]
    else:
        words=text.split()
        k=min(range(1,len(words)), key=lambda i:abs(len(' '.join(words[:i]))-len(' '.join(words[i:]))))
        rows=[' '.join(words[:k]),' '.join(words[k:])]
    for i,row in enumerate(rows):
        y=643-45*(len(rows)-1-i)
        half=f.getlength(row)/S/2+15
        rectangle(d,(mid-half,y-23,mid+half,y+23),(15,20,21,242) if light else (7,11,12,208),5)
        label(d,mid,y-1,row,34,WHITE,'mm')


def title(d,top,answer,meta='',accent=YELLOW):
    if meta:
        label(d,78,193,meta,23,WHITE,bold=False)
    label(d,74,277,top,59,WHITE,limit=780)
    label(d,70,378,answer,96,accent,limit=810)


def ledger(d,mode):
    rectangle(d,(0,0,1280,720),PAPER)
    label(d,640,150,'원두 한 봉지를 사는 순간',48,INK,'mm')
    for x,name,word,fill,txt in [(310,'가맹점','재료비',INK,WHITE),(970,'본사','상품 매출',GREEN,WHITE)]:
        rectangle(d,(x-215,226,x+215,486),fill,7)
        label(d,x,284,name,30,txt,'mm')
        segment(d,(x-170,330,x+170,330),'#6d9383')
        visible = mode=='ledger3' or (mode=='ledger2' and x==310)
        label(d,x,400,word if visible else '?',57,YELLOW if visible else txt,'mm')
    label(d,640,326,'원두 대금',24,INK,'mm')
    segment(d,(552,366,726,366),INK,4)
    segment(d,(702,345,726,366,702,387),INK,4)


def store(d,phase):
    rectangle(d,(0,0,1280,720),PAPER)
    label(d,640,134,'가게 밖에서 주문하고, 바로 옆에서 받기',42,INK,'mm')
    rectangle(d,(153,207,1127,469),INK,5)
    for i in range(20):
        x=144+i*49.6
        c=YELLOW if i%2==0 else '#F7EED5'
        rectangle(d,(x,193,x+50,249),c)
        d.pieslice(tuple(map(px,(x,222,x+50,270))),0,180,fill=c)
    rectangle(d,(247,286,395,462),WHITE,7)
    rectangle(d,(257,295,385,420),GREEN,3)
    cup(d,321,355,67,YELLOW,WHITE)
    rectangle(d,(295,438,347,446),INK,2)
    rectangle(d,(515,285,1063,440),'#476459',4)
    rectangle(d,(551,312,688,374),INK,5)
    rectangle(d,(568,381,683,393),INK)
    cup(d,603,418,38)
    cup(d,656,418,38)
    rectangle(d,(493,437,1090,451),YELLOW)
    if phase>=2:
        cup(d,923,399,68,WHITE,COFFEE)
    label(d,321,518,'주문',32,GREEN,'mm')
    if phase>=2:
        label(d,923,518,'수령',32,GREEN,'mm')
        segment(d,(424,518,818,518),GREEN,4)
        segment(d,(800,503,818,518,800,533),GREEN,4)
    if phase==3:
        label(d,321,559,'다음 손님',22,INK,'mm')
        label(d,923,559,'첫 손님',22,INK,'mm')


def loyalty(d,number):
    rectangle(d,(0,0,1280,720),PAPER)
    label(d,96,178,'늘 마시던 한 잔',44,INK)
    label(d,94,288,'1,500원',76,GREEN)
    label(d,96,370,f'×  {number}번',44,INK)
    if number==20:
        segment(d,(96,421,473,421),INK)
        label(d,95,492,'30,000원',65,INK)
    for n in range(20):
        x=615+114*(n%5)
        y=178+109*(n//5)
        d.ellipse(tuple(map(px,(x-44,y-44,x+44,y+44))),fill=GREEN if n<number else '#e9e0cf')
        if n<number:
            cup(d,x,y+1,42,PAPER,YELLOW)
        else:
            label(d,x,y,str(n+1),24,'#877b69','mm')


def comparison(d,mode):
    final=mode=='bar3'
    label(d,90,157,'이익이 세 배가 된 이유' if final else '본전을 넘긴 뒤 팔린 커피',49)
    for i,(day,qty,cups,money) in enumerate([('어제',210,10,'1만 원'),('오늘',230,30,'3만 원')]):
        if i and mode=='bar1':
            continue
        y=281+i*145
        label(d,92,y,f'{day}  {qty}잔',30)
        rectangle(d,(308,y-34,462,y+34),'#45504d',3)
        label(d,385,y,'본전 200잔',22,WHITE,'mm')
        width=18*cups
        rectangle(d,(472,y-34,472+width,y+34),MINT if i==0 else YELLOW,3)
        label(d,487+width,y,money,36,MINT if i==0 else YELLOW)
        label(d,476,y+61,f'{cups}잔 × 1,000원',22,GRAY,bold=False)
    label(d,92,533,'하루 고정비 20만 원   /   추가 인건비가 없을 때',21,GRAY,bold=False)


def graphic(cue, count=0):
    mode=cue['mode']
    light=mode.startswith(('store','card','ledger','raise')) or mode=='compare'
    kind='left'
    if mode=='clean': kind='plain'
    if mode in ('profit','revenue','rain','visitor','day1','day2','day3','hello','rival','gain','question'): kind='all'
    if mode.startswith('bar') or mode in ('unit','cost','margin','goods'): kind='table'
    img=Image.new('RGBA',SIZE,PAPER) if light else shade(kind).copy()
    d=ImageDraw.Draw(img)
    source='자료화면'
    if 105<=cue['id']<=109 or 201<=cue['id']<=307 or 311<=cue['id']<=312:
        source='가상 매장  ·  세금 등 생략'
    facts={
      'intro':('아메리카노','1,500원',''),
      'open':('딱 이틀만','카페 사장님',''),
      'sim':('아메리카노 한 잔','1,500원','계산을 위한 가상 매장'),
      'menu':('오늘의 메뉴','아메리카노','한 잔 1,500원'),
      'rent':('하루 고정비','20만 원','월세 + 미리 정해 둔 인건비 등'),
      'base':('한 잔에 1,000원씩','몇 잔이면 될까?','하루 고정비 20만 원'),
      'even':('20만 원 ÷ 1,000원','200잔','하루 손익분기점'),
      'filled':('200잔을 팔면','이익 0원','하루 고정비를 채우는 순간'),
      'crowd':('손님이 몰리면','더 좋을까?',''),
      'staff':('두 시간 더 일하면','비용 +2만 원','추가 인건비 가정'),
      'cancel':('2만 원 − 2만 원','추가 이익 0원','20잔 더 팔고 1명 더 쓴 날'),
      'report':('서울 동작구','한 테이크아웃 매장','이투데이  ·  2023년 5월 취재'),
      'drop1':('근처에 새로 생긴','커피점 두 곳','서울 동작구 매장 사례'),
      'drop2':('이 가게 매출은','약 35% 감소','서울 동작구 매장 사례'),
      'fixed':('그대로인 월세','월 250만 원','서울 동작구 매장 사례'),
      'hq':('그런데 본사는','어떻게 벌까?',''),
      'bean':('두 장부에 찍힌','원두 한 봉지',''),
      'twenty':('처음으로 돌아가서','그 20잔',''),
      'regular':('매일 들르는 20명','아침마다 20잔','한 사람당 한 잔씩 가정'),
      'end':('어느새','단골이 됐어요.','')}
    if mode in facts:
        title(d,*facts[mode])
    elif mode in ('cold','warm','mega'):
        source='연합뉴스  ·  2025년 2월, 3월 가격 발표'
        info={'cold':('컴포즈커피','아이스 1,800원','2025년 2월 가격 조정'),
              'warm':('컴포즈커피','따뜻한 커피 1,500원','2025년 2월 가격 유지'),
              'mega':('메가커피','따뜻한 커피 1,700원','2025년 4월 가격 인상')}
        title(d,*info[mode])
    elif mode in ('question','rain','rival','visitor','gain','hello'):
        text={'question':'이거 팔아서 대체 얼마가 남지?','rain':'비 오는 날은 월세도 쉴까?',
              'rival':'길 건너에도 카페가 생긴다면?','visitor':'201번째 손님',
              'gain':'오늘 이익  +1,000원','hello':'“오늘도 따뜻한 거죠?”'}[mode]
        label(d,640,337,text,74,YELLOW if mode in ['gain','visitor','hello'] else WHITE,'mm')
    elif mode.startswith('day'):
        for i,(word,qty) in enumerate([('어제','210잔'),('오늘','230잔')]):
            x=349+i*582
            label(d,x,195,word,31,WHITE,'mm')
            label(d,x,324,qty if i==0 or mode!='day1' else '?',116,WHITE if not i else YELLOW,'mm')
        segment(d,(640,178,640,397),GRAY,1)
        if mode=='day3':
            label(d,640,489,'딱 20잔 차이',43,YELLOW,'mm')
    elif mode in ('revenue','profit'):
        label(d,640,215,'매출은 약 9.5% 증가',51,WHITE,'mm')
        label(d,640,359,'이익은 세 배' if mode=='profit' else '이익은?',99,YELLOW,'mm')
    elif mode in ('cost','margin','unit'):
        label(d,99,160,'한 잔을 팔면',47)
        for i,(name,amt) in enumerate([('판매가','1,500원'),('한 잔당 비용','− 500원'),('고정비를 채울 돈' if mode!='unit' else '고정비를 다 채운 뒤','1,000원')]):
            if i==2 and mode=='cost': break
            y=[270,360,482][i]
            label(d,103,y,name,35,WHITE)
            label(d,1164,y,amt,59,YELLOW if i==2 else WHITE,'rm')
        segment(d,(101,416,1165,416),GRAY)
    elif mode.startswith('bar'):
        comparison(d,mode)
    elif mode.startswith('store'):
        store(d,int(mode[-1]))
        source='매경이코노미  ·  2024. 5. 30.  /  동선 예시'
    elif mode=='compare':
        label(d,88,163,'점주가 한 달에 가져간 돈',50,INK)
        for i,(day,money) in enumerate([('이전','약 400만 원'),('이후','약 200만 원')]):
            y=279+i*146
            label(d,90,y,day,30,INK)
            rectangle(d,(210,y-39,210+(620 if not i else 310),y+39),GREEN if i==0 else ORANGE,3)
            label(d,855 if i==0 else 545,y,money,43,INK)
        label(d,90,531,'직원 수를 줄이고 점주가 더 오래 근무한 뒤의 변화',24,GREEN,bold=False)
    elif mode.startswith('ledger'):
        ledger(d,mode)
        source='가맹점과 본사의 거래 예시'
    elif mode=='goods':
        source='엠지씨글로벌 2025년 실적  ·  뉴스후플러스, 월요신문'
        label(d,85,178,'메가커피 운영사의 2025년 매출',36)
        label(d,80,310,'상품매출 약 94%',84,YELLOW)
        rectangle(d,(86,411,1194,444),'#6f7874',4)
        rectangle(d,(86,411,86+1108*6082/6469,444),YELLOW,4)
        label(d,86,500,'상품매출 6,082억 원   /   총매출 6,469억 원',27,WHITE,bold=False)
    elif mode.startswith('raise'):
        source='가상 매장  ·  하루 고정비 20만 원'
        label(d,84,145,'한 잔에 드는 비용이 100원 오르면?',48,INK)
        for i,(c,v,n) in enumerate([(500,'1,000','200잔'),(600,'900','223잔')]):
            x=349+i*582
            label(d,x,252,f'한 잔당 비용 {c}원',29,INK,'mm')
            label(d,x,328,f'20만 원 ÷ {v}원',35,GREEN,'mm')
            label(d,x,443,n if not i or mode=='raise2' else '?',90,INK if not i else ORANGE,'mm')
        segment(d,(640,235,640,512),'#c0bcac')
        label(d,640,548,'비용을 모두 충당할 수 있는 최소 판매량',21,GREEN,'mm',bold=False)
    elif mode.startswith('card'):
        loyalty(d,count or {'card1':1,'card2':10,'card3':20}[mode])
        source='한 달에 스무 번 들른다면'
    elif mode!='clean':
        raise ValueError(mode)
    if 410<=cue['id']<=416: source='이투데이  ·  2023. 5. 19.  /  개별 매장 사례  ·  자료화면'
    if mode not in ('hello','end'):
        header(d,light,source)
    if mode not in ('hello','end','visitor','gain','question'):
        caption(d,cue['caption'],light)
    return img
