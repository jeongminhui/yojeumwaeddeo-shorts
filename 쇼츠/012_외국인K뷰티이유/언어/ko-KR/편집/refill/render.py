from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2, numpy as np,math,sys,subprocess as sp
from functools import lru_cache
from jar import scene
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
cuts=[(0,2.8,'51177',1.8,.76,.5),(2.8,6.3,'51185',1.5,.5,.31),(6.3,8.77,'4719',1.8,.45,.5),(12.1,13.43,'50406',1.3,.19,.5),(13.43,16.4,'42129',3.0,.03,.5)]
caps=[(0,'해외에선 왜 한국 화장품에'),(1.6,'*지갑을 열까요?*'),(2.8,'비싼 브랜드에서 보던 *성분*을'),(4.57,'더 *부담 없이* 써 볼 수 있죠'),(6.3,'*신제품*도 빨라요'),(7.58,'국내 제조사에 맡기면'),(8.77,'출하까지 *석 달에서 여섯 달*이면'),(10.64,'되는 경우도 있어요'),(12.1,'*틱톡*에서 본 제품을'),(13.43,'*아마존*에서 바로\n살 수도 있고요'),(15.4,'처음엔'),(16.4,'“한국 화장품\n한번 *써 볼까?*”'),(18.58,'그러다 *바닥*이 보이면'),(19.97,'“아, 이거 *하나 더*\n사 놔야겠다”')]
def stamp(t):
 return '00:00:%02d,%03d'%divmod(round(round(t*30)*1000/30),1000)
open('cut/KBeauty_refill.srt','w',encoding='utf-8-sig').write('\n\n'.join(f"{i+1}\n{stamp(t)} --> {stamp(b)}\n{s.replace('*','')}" for i,((t,s),(b,_)) in enumerate(zip(caps,caps[1:]+[(22.4,'')]))))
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
  y0=523 if t<2.8 else 390
  H=1540-y0
  fac=max(1080/w,H/h)
  x=round((w-1080/fac)*cx); y=round((h-H/fac)*cy)
  patch=frame[y:y+round(H/fac),x:x+round(1080/fac)]
  layer=Image.fromarray(cv2.cvtColor(cv2.resize(patch,(1080,H),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB))
  im.paste(layer,(0,y0));break
shade=Image.fromarray(np.repeat((np.clip(np.linspace(0,1,480),0,1)**.70*250).astype('uint8')[:,None],1080,axis=1))
sky=Image.fromarray(np.tile(np.linspace([198,229,235],[247,248,239],810).astype('uint8')[:,None,:],(1,1080,1)))
def frame(n):
 t=n/30
 im=Image.new('RGB',(1080,1920),dark);d=ImageDraw.Draw(im)
 photo(im,t)
 if t<2.8:
  d.rounded_rectangle((430,167,650,234),radius=18,fill=ice)
  txt(im,(540,200),'해외',47,dark,'Black')
  txt(im,(540,315),'외국인들이 한국 화장품에',76,ice,'Black')
  txt(im,(540,428),'지갑 여는 진짜 이유',113,white,'Black')
 else:
  part=0 if t<6.3 else 1 if t<12.1 else 2 if t<15.4 else 3
  txt(im,(72,190),'해외   /   K-뷰티',43,ice,'Bold',anchor='lm')
  txt(im,(72,297),['부담을 낮춘 가격','신제품이 나오는 속도','보고 바로 살 수 있게',('첫 구매의 순간' if t<18.58 else '한 통을 다 쓸 때쯤')][part],74,white,'Black',910,'lm')
  if part<3:txt(im,(962,190),f'0{part+1}  /  03',39,'#B0C0CE','Bold',anchor='rm')
 if 8.77<=t<12.1:
  d.rectangle((0,390,1080,1540),'#13232F')
  txt(im,(520,575),'국내 화장품 전문 제조사 사례',53,'#CBECF8','Bold')
  txt(im,(520,795),'3~6개월',200,ice,'Black')
  d.rounded_rectangle((135,990,907,1010),10,'#315469')
  u=1-(1-min(1,(t-8.77)/.95))**3
  d.rounded_rectangle((135,990,round(135+772*u)+1,1010),10,ice)
  for i in range(7):
   x=round(135+i*772/6)
   d.ellipse((x-18,982,x+18,1018),ice if i<=u*6 else '#587580')
  txt(im,(135,1089),'의뢰',49);txt(im,(907,1089),'출하',49)
  txt(im,(521,1185),'한국경제  2026. 7. 1.',32,'#A6BBCB','SemiBold')
 elif t<16.4:
  im.paste(dark,(0,1060,1080,1540),shade)
  d.rounded_rectangle((45,552 if t<2.8 else 420,196,608 if t<2.8 else 476),10,'#162630')
  txt(im,(120,581 if t<2.8 else 449),'자료화면',32,'#E9F2F9','SemiBold')
  if 13.43<=t<15.4:
   d.rounded_rectangle((105,1010,900,1135),65,'#FBFAF7')
   d.ellipse((152,1040,201,1089),outline=teal,width=8);d.line((194,1083,220,1109),teal,9)
   txt(im,(263,1073),'Korean moisturizer'[:min(18,5+int((t-13.43)*21))],52,teal,'Bold',610,'lm')
 elif t>=16.4:
  im.paste(sky,(0,390));scene(im,t)
 line=next(s for a,s in reversed(caps) if a<=t)

 lines=line.split('\n')
 for j,s in enumerate(lines):
  txt(im,(509,1350+100*(j-(len(lines)-1)/2)),s,84 if t>=16.4 else 79,white,'Black',880)
 return im
if __name__=='__main__':
 if '--test' in sys.argv:
  grid=Image.new('RGB',(1080,1440))
  for i,t in enumerate([.6,3.6,5.1,7.2,9.9,12.8,14.5,15.7,17.2,19.1,20.7,21.5]):
   grid.paste(frame(round(t*30)).resize((270,480)),(i%4*270,i//4*480))
  grid.save('cut/sample.jpg',quality=92);sys.exit()
 proc=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i cut/mix.wav -c:v libx264 -threads 5 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart cut/KBeauty_refill.mp4'.split(),stdin=sp.PIPE)
 for n in range(672):proc.stdin.write(frame(n).tobytes())
 proc.stdin.close();assert proc.wait()==0
