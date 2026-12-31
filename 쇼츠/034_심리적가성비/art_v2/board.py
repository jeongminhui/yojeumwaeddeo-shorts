"""Four approved cels, sixteen story beats. Detail windows are for review only."""
import os
from split import ROOT, STILLS, sha, compose, json, Image, ImageDraw
from PIL import ImageFont
data=json.loads((ROOT/'layers.json').read_text(encoding='utf-8'))
keys=list(data)
def names(n):return [a['name'] for a in data[keys[n-1]]]
card=['spark_small','spark_big','swipe','card']
right=[k for k in names(2) if k.startswith(('deopseok','spark')) or k in ['tail','plate','perfume','paper_edge']]
first=[k for k in names(2) if k.startswith('waekong') or k=='lunch']
split=['divider','divider_low']
money=['coin_trail','coin_1','coin_2','spark_1','spark_2','spark_3','rays']
beats=[
(0,1,'점심값 앞에서','딱지의 눈썹이 처진다.','brows',(345,447,748),card+['sweat_1','sweat_2','surprise','tremble'],{'brows':[0,-12]}),
(1.5,1,'500원에 덜덜','동전을 쥔 손에 떨림선이 붙는다.','coin',(237,464,456),card+['sweat_2'],{}),
(3.2,1,'그런데 딱 하나엔','땀방울이 맺히고 카드가 들어온다.','card',(548,447,959),['spark_big','spark_small','swipe'],{'card':[73,-35]}),
(4.8,1,'10만 원도 1초 만에','카드가 휙 지나가며 빛난다.','swipe',(500,502,1040),[],{}),
(6.5,2,'점심은 도시락','왜콩이 직접 싼 도시락을 내민다.','lunch',(265,487,718),right+split,{}),
(9.0,2,'저녁은 파인다이닝','덥석의 앞발과 접시에 시선을 모은다.','plate',(684,646,410),['spark_1','spark_2','spark_3'],{}),
(11.8,2,'강아지 향수까지','금빛 병의 발바닥과 뼈 모양 뚜껑.','perfume',(820,459,402),['spark_1'],{}),
(14.3,2,'둘 다 진심인 표정','도시락과 향수를 한 화면에 놓는다.','deopseok_eye_L',(485,491,995),[],{}),
(17,2,'열에 여덟은 가성비','도시락 위에 가성비 응답을 표시한다.','waekong',(261,661,473),right+split+['waekong_exclaim'],{}),
(21,2,'비싼 브랜드를 보는 시선','절반 가까이는 경제력의 표시로 본다.','deopseok',(722,480,711),first+split,{}),
(25,3,'다른 지출부터 싹둑','가위가 영수증을 자르는 손에 집중.','scissors',(356,518,562),money+['focus','snip_1','snip_2','snip_3'],{}),
(27.6,3,'아낀 돈이 향하는 곳','잘린 조각과 동전의 궤적이 이어진다.','coin_1',(611,610,700),['rays','spark_1','spark_2','spark_3','snip_3'],{}),
(30,3,'딱 하나에 모인다','선물 상자 위로 빛이 번진다.','gift',(496,506,1040),[],{}),
(33,4,'다시 점심시간','같은 도시락이 책상에 돌아온다.','lunch',(328,696,578),['pad'],{}),
(35,4,'나란히 눈웃음','왜콩과 덥석이 눈을 감고 웃는다.','deopseok_mouth',(484,392,886),['pad'],{}),
(36.8,4,'지키고 싶은 딱 하나는?','빈 도장 패드를 남기고 마무리한다.','pad',(495,505,1032),[],{})]
story=ROOT.parent/'story_v2.json'
assert sha(story)=='8973c4407079912be6c7aeafe26478d72cb2e04087a24c8c4f745830d61105ee'
end=json.loads(story.read_text(encoding='utf-8'))['seconds']
ink='#2B2621'
rust='#B64527'
paper='#FBF4E6'
sheet=Image.new('RGB',(2040,2770),'#F7EFE0')
draw=ImageDraw.Draw(sheet)
def label(x,y,s,size,color=ink,bold=False,anchor='lt',maxw=1900):
    font_path=os.getenv('FONT_KR_BOLD' if bold else 'FONT_KR','/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc')
    f=ImageFont.truetype(font_path,size,index=int(os.getenv('FONT_INDEX','1')))
    assert draw.textlength(s,font=f)<maxw,s
    draw.text((x,y),s,font=f,anchor=anchor,fill=color)
label(66,58,'요즘왜떠    /    034',31,rust,True)
label(62,119,'점심 500원은 아끼면서, 딱 하나엔 10만 원',58,ink,True)
label(1974,61,'4A     ·     16컷 장면표',29,ink,True,'rt')
label(1974,135,'38초 대본 기준    /    검수용 확대 보기',24,'#65594E',False,'rt')
plan=[]
for j,(t,n,title,action,focus,detail,hide,moves) in enumerate(beats):
    stop=beats[j+1][0] if j+1<len(beats) else end
    assert t<stop and set([focus]+hide+list(moves))<=set(names(n))
    result=compose(data[keys[n-1]],hide,moves)
    if j in (3,7,12,15):assert result.tobytes()==Image.open(STILLS[n-1]).convert('RGB').tobytes()
    cx,cy,w=detail
    left=min(1080-w,max(0,cx-w//2))
    top=500+cy-w//2
    area=[left,top,left+w,top+w]
    plan.append(dict(cut=j+1,start=t,end=stop,source=keys[n-1],title=title,action=action,focus=focus,hidden=hide,offset=moves,detail_on_board=area))
    x=66+(j%4)*482
    y=232+(j//4)*606
    draw.line((x,y,x+462,y),fill='#A79682',width=2)
    label(x,y+17,'%02d'%(j+1),29,rust,True)
    label(x+460,y+19,f'{t:04.1f} – {stop:04.1f}초',24,'#584F49',False,'rt')
    sheet.paste(result.crop(area).resize((462,462),Image.Resampling.LANCZOS),(x,y+56))
    label(x+2,y+531,title,28,ink,True,maxw=460)
    label(x+2,y+571,action,21,'#51473E',maxw=460)
draw.line((66,2676,1974,2676),fill='#A79682',width=2)
label(66,2702,'원화 4장     /     레이어 합성 16컷     /     장면표의 확대 영역과 설명은 영상에 포함되지 않습니다.',24,'#65594E')
label(1974,2702,'034     ·     v2',24,rust,True,'rt')
sheet.save(ROOT/'034_storyboard_4x4_v2.jpg',quality=95,subsampling=0)
(ROOT/'beats.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
