import json
from pathlib import Path
# All boundaries in frames. Each row also drives the renderer and attribution.
rows=[
(0,'실물','비쵸비가 가장 많이 팔린 곳','코리아 에디션 상자 식별','K F','포장 사진  롯데마트 제타 · 오리온'),
(50,'실물','1위는 서울역이에요','판매처 1위 서울역 외관','S F','서울역  LERK · CC BY-SA 4.0'),
(99,'실물','그런데 2위가…','두 번째 판매처 외관부터 공개','J F','자갈치시장  Mobius6 · CC BY-SA 4.0'),
(135,'실물','부산 자갈치시장이래요','자갈치시장과 순위 확인','J F','자갈치시장  Mobius6 · CC BY-SA 4.0'),
(193,'실물','이 과자가 왜|여행 기념품이 됐을까요?','출시 당시 원래 제품과 낱개 포장','P','출시 당시 모습  오리온 · 2022'),
(277,'실물','비스킷 사이에|통초콜릿이 쏙 들어간 비쵸비','통초콜릿 층이 드러나는 단면','C','제품 단면  오리온'),
(361,'실물','일반판이랑 코리아 에디션을|한번 비교해 보세요','동일 폭으로 두 포장 앞면 비교','N K','제품 사진  오리온 · 롯데마트 제타'),
(443,'실물','상자만 바뀐 줄 알았는데','바깥 포장의 그림 비교','N K','제품 사진  오리온 · 롯데마트 제타'),
(483,'실물','뜯어보면 봉지마다|한복을 입고 있어요','한복을 입은 낱개 포장 디자인 예시','H','낱개 포장 예시  오리온'),
(563,'해설','실제로 매출 상위 10곳은','판매처 분포를 지역별로 묶은 지도','G F','오리온 · 2026. 9. 10.   /   Natural Earth'),
(610,'해설','모두 관광지나 교통 거점이었고','수도권 6곳과 부산 3곳, 제주 1곳','G F','오리온 · 2026. 9. 10.   /   Natural Earth'),
(675,'해설','올해 8월까지 매출은','제품 전체 동일 기간 매출지수','F','자료  오리온 · 2026. 9. 10.'),
(711,'해설','작년 같은 기간보다','비교 기준 2025년 1~8월을 100으로 표시','F','자료  오리온 · 2026. 9. 10.'),
(746,'해설','53% 늘었어요','증가율과 비교기간을 함께 유지','F','자료  오리온 · 2026. 9. 10.'),
(799,'실물','한 상자에 다섯 봉지','125g 구성과 포장 5개 예시','H K','포장 예시  오리온 · 수량  롯데마트 제타'),
(840,'실물','하나씩 나눠 줘도','분리해도 남는 한국적 디자인','H K','포장 예시  오리온 · 수량  롯데마트 제타'),
(871,'실물','어디 다녀왔는지 딱 보이죠','낱개로 전달되는 기념품의 특징','H K','포장 예시  오리온 · 수량  롯데마트 제타')]
end=935
sources={
'K':('인용 검토','해당 편 인용 검토 완료','https://lottemartzetta.com/products/OS8801117195014/details'),
'N':('인용 검토','해당 편 인용 검토 완료','https://www.orionworld.com/goods/view/38?goodsno=102&page=1'),
'C':('인용 검토','해당 편 인용 검토 완료','https://www.orionworld.com/goods/view/38?goodsno=102&page=1'),
'P':('인용 검토','해당 편 인용 검토 완료','https://www.orionworld.com/board/view/87?boardno=1173'),
'H':('인용 검토','해당 편 인용 검토 완료','https://www.orionworld.com/board/view/87?boardno=1307'),
'F':('사실','원문 확인','https://www.orionworld.com/board/view/87?boardno=1424&page=1'),
'G':('공개 라이선스','조건 확인','https://www.naturalearthdata.com/about/terms-of-use/'),
'S':('공개 라이선스','조건 확인','https://commons.wikimedia.org/wiki/File:Seoul-station-20181122-072342.jpg'),
'J':('공개 라이선스','조건 확인','https://commons.wikimedia.org/wiki/File:Jagalchi_Market_20200523_019.jpg')}
def ts(n):
    ms=round(n*1000/30)
    return f'00:00:{ms//1000:02d},{ms%1000:03d}'
cuts=[]
srt=''
for i,(a,k,line,detail,ids,credit) in enumerate(rows):
    b=rows[i+1][0] if i+1<len(rows) else end
    cuts.append(dict(start=a,end=b,kind=k,line=line,visual=detail,ids=ids.split(),credit=credit))
    srt+=f'{i+1}\n{ts(a)} --> {ts(b)}\n'+line.replace('|','\n')+'\n\n'
Path('v4.srt').write_text(srt,encoding='utf8')
Path('shots.json').write_text(json.dumps(dict(fps=30,frames=end,platform='공통',sources={k:dict(basis=a,status=b,url=c,**({'review':'검토.md#'+k.lower()} if a=='인용 검토' else {})) for k,(a,b,c) in sources.items()},cuts=cuts),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
