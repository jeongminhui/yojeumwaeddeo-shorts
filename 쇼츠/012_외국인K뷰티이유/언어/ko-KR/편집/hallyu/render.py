from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2, numpy as np,math,sys,subprocess as sp
from functools import lru_cache

cv2.setNumThreads(1)
ice='#53D3FF';white='#FFFFFF';dark='#0B1016';teal='#086579'
@lru_cache(None)
def font(size,wt='ExtraBold'):
 return ImageFont.truetype('assets/Pretendard-'+wt+'.otf',size)
def txt(im,pos,copy,size,color=white,wt='ExtraBold',limit=925,anchor='mm'):
 d=ImageDraw.Draw(im)
 while d.textlength(copy.replace('*',''),font=font(size,wt))>limit:size-=1
 f=font(size,wt)
 if '*' not in copy:d.text(pos,copy,fill=color,font=f,anchor=anchor);return
 parts=copy.split('*'); x=pos[0]-sum(f.getlength(v) for v in parts)/2
 for i,v in enumerate(parts):
  d.text((x,pos[1]),v,font=f,fill=ice if i%2 else color,anchor='lm');x+=f.getlength(v)
cuts=[(0, 3.066666666666667, '51177', 1.8, 0.76, 0.5), (3.066666666666667, 6.6, '51185', 1.5, 0.5, 0.31), (6.6, 9.233333333333333, '4719', 1.8, 0.45, 0.5), (12.133333333333333, 13.4, '50406', 1.3, 0.19, 0.5), (13.4, 15.4, '42129', 3.0, 0.03, 0.5), (15.4, 16.833333333333332, '50410', 2.2, 0.001, 0.5), (16.833333333333332, 18.433333333333334, '50412', 1.2, 0.5, 0.5), (18.433333333333334, 21.8, '51177', 13.3, 0.73, 0.5)]
caps=[(0, '해외에선 왜 한국 화장품에'), (1.8, '*지갑을 열까요?*'), (3.066666666666667, '비싼 브랜드에서 보던 *성분*을'), (4.9, '더 *부담 없이* 써 볼 수 있죠'), (6.6, '*신제품*도 빨라요'), (7.966666666666667, '국내 제조사에 맡기면'), (9.233333333333333, '출하까지 *석 달에서 여섯 달*이면'), (11.0, '되는 경우도 있어요'), (12.133333333333333, '*틱톡*에서 본 제품을'), (13.4, '*아마존*에서 바로\n살 수도 있고요'), (15.4, '*한류*가 한국 화장품을'), (16.833333333333332, '궁금하게 만들었다면'), (18.433333333333334, '그 관심을 *실력으로*\n붙잡은 게'), (20.433333333333334, '*K뷰티*인 거죠')]
def stamp(t):
 return '00:00:%02d,%03d'%divmod(round(round(t*30)*1000/30),1000)
open('cut/KBeauty_hallyu.srt','w',encoding='utf-8-sig').write('\n\n'.join(f"{i+1}\n{stamp(t)} --> {stamp(b)}\n{s.replace('*','')}" for i,((t,s),(b,_)) in enumerate(zip(caps,caps[1:]+[(21.8,'')]))))
cl={}
def photo(im,t):
 for a,b,key,start,cx,cy in cuts:
  if not a<=t<b:continue
  if key not in cl:
   c=cv2.VideoCapture('assets/'+key+'.mp4');c.set(0,start*1000);cl[key]=[c,-1,None]
  cache=cl[key];c=cache[0]
  k=int((t-a)*c.get(5)+.0001)
  while cache[1]<k:
   ok,h=c.read();assert ok
   cache[1]+=1;cache[2]=h
  frame=cache[2];h,w=frame.shape[:2]
  y0=523 if t<3.066666666666667 else 390
  H=1540-y0
  fac=max(1080/w,H/h)
  x=round((w-1080/fac)*cx); y=round((h-H/fac)*cy)
  patch=frame[y:y+round(H/fac),x:x+round(1080/fac)]
  layer=Image.fromarray(cv2.cvtColor(cv2.resize(patch,(1080,H),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB))
  im.paste(layer,(0,y0));break
shade=Image.fromarray(np.repeat((np.clip(np.linspace(0,1,480),0,1)**.70*250).astype('uint8')[:,None],1080,axis=1))

def frame(n):
 t=n/30
 im=Image.new('RGB',(1080,1920),dark);d=ImageDraw.Draw(im)
 photo(im,t)
 if t<3.066666666666667:
  d.rounded_rectangle((430,167,650,234),radius=18,fill=ice)
  txt(im,(540,200),'해외',47,dark,'Black')
  txt(im,(540,315),'외국인들이 한국 화장품에',76,ice,'Black')
  txt(im,(540,428),'지갑 여는 진짜 이유',113,white,'Black')
 else:
  part=0 if t<6.6 else 1 if t<12.133333333333333 else 2 if t<15.4 else 3
  txt(im,(72,190),'해외   /   K-뷰티',43,ice,'Bold',anchor='lm')
  txt(im,(72,297),['부담을 낮춘 가격','신제품이 나오는 속도','보고 바로 살 수 있게',('한류가 만든 관심' if t<18.433333333333334 else '그 관심을 붙잡은 실력')][part],74,white,'Black',910,'lm')
  if part<3:txt(im,(962,190),f'0{part+1}  /  03',39,'#B0C0CE','Bold',anchor='rm')
 if 9.233333333333333<=t<12.133333333333333:
  d.rectangle((0,390,1080,1540),'#13232F')
  txt(im,(520,575),'국내 화장품 전문 제조사 사례',53,'#CBECF8','Bold')
  txt(im,(520,795),'3~6개월',200,ice,'Black')
  d.rounded_rectangle((135,990,907,1010),10,'#315469')
  u=1-(1-min(1,(t-9.233333333333333)/.95))**3
  d.rounded_rectangle((135,990,round(135+772*u)+1,1010),10,ice)
  for i in range(7):
   x=round(135+i*772/6)
   d.ellipse((x-18,982,x+18,1018),ice if i<=u*6 else '#587580')
  txt(im,(135,1089),'의뢰',49);txt(im,(907,1089),'출하',49)
  txt(im,(521,1185),'한국경제  2026. 7. 1.',32,'#A6BBCB','SemiBold')
 else:
  im.paste(dark,(0,1060,1080,1540),shade)
  d.rounded_rectangle((45,552 if t<3.066666666666667 else 420,196,608 if t<3.066666666666667 else 476),10,'#162630')
  txt(im,(120,581 if t<3.066666666666667 else 449),'자료화면',32,'#E9F2F9','SemiBold')
  if 13.4<=t<15.4:
   d.rounded_rectangle((105,1010,900,1135),65,'#FBFAF7')
   d.ellipse((152,1040,201,1089),outline=teal,width=8);d.line((194,1083,220,1109),teal,9)
   txt(im,(263,1073),'Korean moisturizer'[:min(18,5+int((t-13.4)*21))],52,teal,'Bold',610,'lm')
 line=next(s for a,s in reversed(caps) if round(a*30)<=n)

 lines=line.split('\n')
 for j,s in enumerate(lines):
  txt(im,(509,1350+100*(j-(len(lines)-1)/2)),s,89 if t>=20.433333333333334 else 79,white,'Black',880)
 return im
if __name__=='__main__':
 if '--test' in sys.argv:
  grid=Image.new('RGB',(1080,1440))
  for i,t in enumerate([0.6, 3.466666666666667, 5.1000000000000005, 6.92, 9.733333333333333, 12.433333333333334, 14.3, 15.85, 17.253333333333334, 18.683333333333334, 20.643333333333334, 21.57]):
   grid.paste(frame(round(t*30)).resize((270,480)),(i%4*270,i//4*480))
  grid.save('cut/sample.jpg',quality=92);sys.exit()
 proc=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i cut/mix.wav -c:v libx264 -threads 5 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart cut/KBeauty_hallyu.mp4'.split(),stdin=sp.PIPE)
 for n in range(654):proc.stdin.write(frame(n).tobytes())
 proc.stdin.close();assert proc.wait()==0
