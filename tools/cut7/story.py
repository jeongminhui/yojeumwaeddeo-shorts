"""A point marked with a decimal offsets a shot within a line of dialogue.
Each occurrence declares a distinct master, never a replay or a hold frame."""
from pathlib import Path
import math,json,hashlib,subprocess as sp
titles={
'023':('이 바나나 라떼','어느 카페일까?'),
'024':('동묘에선 2만 원대','러시아에선 얼마?'),
'025':('친구 딱 한 명 오는데','치즈를 다섯 팩씩?'),
'026':('고추참치 한 캔','카디비는 이렇게!'),
'027':('한국에서 산 크림','다 쓴 날엔?')}
# caption index, master, in, playback speed, crop centre x/y, zoom, graphic/label
S={
'023':[
(0,'coffee1',4.8,2.47,.52,.52,1.03,''),
(2,'d00',0,1,.47,.48,1.05,'한국 편의점'),
(3,'ice2',1.5,2.06,.48,.50,1.01,'얼음컵부터'),
(3.61,'A1',0,1,.50,.55,1,'바나나우유'),
(5,'coffee2',2.35,2.15,.5,.63,1.32,'커피를 부으면'),
(6,'phone3',1.3,1.3,.5,.46,1.34,''),
(7,'market2',8.5,1.08,.5,.49,1,''),
(9,'cash2',3.86,1.21,.58,.51,1,'11월 외국인 매출'),
(10,'#sales'),(14,'shelf5',2.45,1.37,.52,.44,1.08,''),
(15,'play3',.8,1.05,.56,.75,1.29,'저장한 레시피'),
(16.46,'A2',0,1,.52,.56,1,''),
(17,'A3',0,1,.52,.59,1,'한 잔 완성')],
'024':[
(0,'A0',0,1,.53,.52,1,'@price'),
(2,'A2',0,1,.51,.54,1,'@rub'),
(4,'rack1',.32,1.65,.49,.48,1,'빈티지숍'),
(6,'c10',0,1,.46,.53,1,'서울 동묘'),
(7.3,'A1',0,1,.53,.50,1,''),
(9,'mount12',6,1.48,.48,.5,1,''),
(10.3,'mount10',1.1,1.21,.29,.5,1,'원정용 등산복'),
(12,'garment4',2.22,1.44,.54,.5,1.72,'커다란 후드'),
(13,'coat5',1.05,1.3,.5,.47,1.22,''),
(14,'mount7',5.22,1.72,.53,.50,1.04,''),
(15,'A3',0,1,.51,.54,1,'모스크바 거리 재현'),
(17,'usb0',2.2,1.37,.52,.46,1,'')],
'025':[
(0,'pal0',1.25,1.22,.5,.49,1.08,''),
(2,'cheese1',3.8,1.36,.35,.54,1,''),
(4,'knife1',.74,1.2,.50,.51,1,'한 팩씩?'),
(5,'wrap1',13,1.72,.5,.48,1.06,''),
(6,'A1',0,1,.44,.55,1,''),
(7,'cheese6',3.56,1.54,.55,.54,1,''),
(9,'A0',0,1,.51,.51,1,'둘이 먹을 만큼'),
(10,'c24',0,1,.49,.49,1,'CU 플래터 전체'),
(11,'#plates'),
(13,'friend0',1.7,1.05,.54,.5,1.07,'외식비'),
(14,'cheese0',1.4,1.38,.38,.53,1,''),
(16,'A2',0,1,.50,.60,1,''),
(17,'#five'),
(18,'A3',0,1,.51,.55,1,'딱 한 접시')],
'026':[
(0,'can1',2.0,1.34,.5,.5,1.73,''),
(1,'nori1',2.5,1.63,.49,.5,1,'김 한 장'),
(2,'market3',8.8,1.47,.5,.48,1,'미국 한인 마트 이야기'),
(3.95,'A2',0,1,.45,.48,1,''),
(5,'A1',0,1,.53,.46,1,'@sauce'),
(7,'#fold'),
(8,'mix4',3.2,1.37,.5,.53,1,'밥 한 그릇'),
(10,'A0',0,1,.51,.52,1.01,'양념까지 한 번에'),
(12,'cargo3',1,2.04,.42,.5,1,'미국 수출액'),
(13.78,'#export'),
(16,'cupboard1',4.42,1.52,.55,.48,1,''),
(18,'A3',0,1,.51,.49,1,'고추참치 김쌈')],
'027':[
(0,'cream0',.18,1.18,.55,.52,1,''),
(2,'delivery2',2.,1.25,.53,.5,1,''),
(3,'cart6',3.25,1.3,.5,.48,1.24,''),
(5,'c40',0,1,.51,.48,1,'대만에서 만난 K뷰티'),
(6,'#route'),
(7,'cargo1',7.35,1.87,.43,.54,1,'대만에 미리 도착'),
(8,'warehouse2',1.2,1.45,.5,.54,1.26,'먼저 매입'),
(9,'warehouse3',4.5,1.6,.48,.54,1,'현지에 보관'),
(10,'beauty0',1.65,1.22,.5,.5,1,'한국 뷰티 브랜드'),
(11.5,'#brands'),
(14,'A0',0,1,.51,.51,1,'여행 기념품'),
(16,'cart0',4.5,1.34,.5,.57,1.13,''),
(17.56,'A3',0,1,.5,.54,1.09,''),
(18.24,'beauty5',5.8,1.24,.52,.5,1,'매일 쓰는 크림')]}
# L03 retains the numbering of the original lines, including the two parts of line 2.
L=[
(0,'open7',7.25,1.48),(1,'#unwrap'),(2,'page1',1.8,1.57),(2.61,'#slide'),
(3,'print6',.74,1.32),(4,'#flip'),(5,'night3',2.,1.22),(6,'cd2',.9,1.18),
(7,'head3',5.1,1.4,.50,.42),(8,'A0'),(9,'delivery0',3.1,1.11,.52,.51),
(10,'vinyl1',3,1.11,.49,.48,1,'돈을 낸 이유는?'),(11,'shop3',4.6,1.32),(12,'#cover'),
(13,'#first'),(14,'#sum'),(16,'#buyers'),
(18,'c60',0,1,.50,.5,1,'일본 음반 매장'),(19.28,'kiosk1',.03,1,.50,.5,1,'음반 매대'),(20,'#cases'),(22,'#twelve'),(24,'#pick'),
(26,'A1'),(27,'#four'),(28,'#two'),(29,'A2'),(30,'#open'),
(31,'friend3',.5,1.06),(32,'pal3',.25,1.21,.5,.49,1,'친구가 뽑은 사진이 더 좋다면?'),(33,'phot0',2.6,1.3,.49,.55,1,'교환하는 순간'),(34,'snap1',5.3,1.20),
(35,'print3',2.1,1.14),(36,'mail3',3.63,1.02),(37,'#serial'),(38,'tickets3',3.1,1.2,.5,.5,1,'어디에 쓰는 번호일까?'),(39,'show3',1,1.2),
(40,'hit3',3.63,1.05),(41,'#places'),(43,'show0',3.,1.33),(44,'#draw'),
(45,'text0',.38,1.1,.54,.54,1,'행사 안내의 다음 줄'),(46,'text1',.95,1.05,.49,.61),(47,'#again'),
(48,'cd4',.48,1.1),(49,'#copy'),(51,'#odds'),
(52,'print8',.5,1.05,.5,.44),(53,'showb3',1.3,1.7,.46,.5,1,'응모하지 않는 사람도 있어요'),
(54,'c64'),(55,'#eight'),(56,'#one'),(57,'#equal'),(58,'#receipt'),
(60,'snap0',1.35,1.03),(61,'c61',0,1,.5,.49,1,'도쿄 음반 매장 자료'),
(62,'#japan'),(63,'#disc'),(64,'showb6',1.05,1.11,.56,.54),(65,'night5',4.5,1.13,.55,.42),(66,'date2',2.,1.07),
(67,'A3'),(68,'date0',.8,1.17),(69,'friend2',4.0,1.39,.44,.43),(70,'reco3',3.6,1.32,.51,.50),
(71,'print2',1.1,1.25),(72,'#memory')]
def make(e):
 p=Path('out')/e/'timeline.json';a=json.loads(p.read_text());cs=a['captions'];dur=a['duration'];ls=[]
 for k,row in enumerate(L if e=='L03' else S[e]):
  i,s,*v=row;at=int(i);frac=i-at
  if e=='L03':
   if at>=3:at+=1
   elif i==2.61:at=3;frac=0
  b=cs[at];f=round((b['at']+frac*(b['end']-b['at']))*30)
  ins,speed,x,y,z,tag=v+[0,1,.5,.5,1,''][len(v):]
  if s in ['c64','c60','c61','d00','c10','c12','c24','c40']:kind='photo';path=f'raw/{s}.jpg'
  elif s.startswith('#'):kind='motion';path=''
  elif s.startswith('A'):kind='photo';path=f'source/{e}/장면재현_v1.png'
  else:kind='clip';path=('source/L04/raw/' if s.startswith('p') and s[1:].isdigit() else 'raw/')+s+'.mp4'
  if kind=='clip':
   length=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path]))
  else:length=None
  ls.append(dict(i=k+1,src=s,type=kind,start=f,at=round(f/30,4),file=path,ins=ins,speed=speed,x=x,y=y,zoom=z,label=tag,length=length))
 for i,j in enumerate(ls):
  j['end']=ls[i+1]['start'] if i+1<len(ls) else round(dur*30)
  t=j['duration']=(j['end']-j['start'])/30;assert t>.40,(e,j)
  if j['type']=='clip':
   if j['ins']+t*j['speed']>j['length']-.13:j['ins']=max(0,j['length']-.2-t*j['speed'])
   j['speed']=min(j['speed'],(j['length']-j['ins']-.12)/t)
   j['out']=j['ins']+t*j['speed'];assert j['speed']>.83,j
  j['line']=' '.join(c['text'] for c in cs if j['at']-.025<=c['at']<(j['end']-.5)/30)
 assert len(set(j['src'] for j in ls))==len(ls)
 a['shots']=ls;p.write_text(json.dumps(a,ensure_ascii=False,indent=1))
 print(e,len(ls),{m:round(sum(j['duration'] for j in ls if j['type']==m),1) for m in ('clip','photo','motion')})
if __name__=='__main__':
 for e in [*S,'L03']:make(e)

