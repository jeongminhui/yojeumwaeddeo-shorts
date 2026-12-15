from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, math
from functools import lru_cache
@lru_cache(None)
def jar(empty=False):
 im=Image.new('RGBA',(840,790))
 g=ImageDraw.Draw(im)
 def glass(y1,y2,ry,stops,w=358):
  X=np.arange(-w,w)/w
  Y=np.arange(y1-ry,y2+ry+1)[:,None]
  cx=np.sqrt(np.maximum(0,1-X**2))
  z=(Y-y1-ry*cx)/(y2-y1)
  ok=(z<=1)&(Y>=y1-ry*cx)
  cols=np.array([[int(s[i:i+2],16) for i in [0,2,4]] for _,s in stops])
  c=np.array([np.interp(X,[v for v,s in stops],k) for k in cols.T]).T
  mult=(1-.17*np.clip(z,0,1)+.13*np.exp(-((z-.88)/.032)**2)-.18*np.exp(-((z-.81)/.022)**2)+.11*np.exp(-((z-.1)/.06)**2))
  arr=np.dstack([np.clip(mult[:,:,None]*c,0,255),ok*255]).astype('uint8')
  im.alpha_composite(Image.fromarray(arr),(420-w,y1-ry))
 glass(300,541,154,[(-1,'317786'),(-.97,'99e2e7'),(-.93,'4093a4'),(-.85,'77cede'),(-.7,'c6faf9'),(-.65,'a9e7ee'),(-.56,'f9ffff'),(-.42,'bcf2f6'),(-.16,'aee7ed'),(.4,'73c8d8'),(.72,'5bb0c0'),(.91,'2c7888'),(.97,'9fe5f0'),(1,'377085')])
 g.ellipse((62,146,778,454),'#d7f9fc','#ecffff',6)
 for i,col in enumerate(['#70bdc8','#e9ffff','#7fc3cd','#bff6f9','#d8feff']):
  g.ellipse((82,119-i*8,758,415-i*8),col,outline='#bceef4',width=2)
 g.ellipse((100,102,740,374),'#75a8b0',outline='white',width=4)
 for i in range(50):
  c=(110+i*2,164+i,177+i)
  g.ellipse((104+i//4,108+i,736-i//4,370),c)
 if empty:
  g.ellipse((127,161,713,363),'#abdce0',outline='#78bac7',width=7)
  g.ellipse((144,167,696,348),'#c7e9e7',outline='#ddffff',width=9)
  g.arc((155,169,685,346),6,130,'#fffef3',24)
  g.arc((151,166,689,340),173,217,'#fffff8',14)
  g.ellipse((586,281,616,295),'#fffff9')
 else:
  g.ellipse((108,120,732,370),'#fffef2')
  for i in range(110):
   t=i/110
   col=tuple(round(u+t*(v-u)) for u,v in zip((218,225,219),(255,255,250)))
   g.ellipse((120+152*t,131-34*t,719-87*t,354-66*t),col)
  for i in range(89):
   t=i/89
   col=tuple(round(u+t*(v-u)) for u,v in zip((226,231,220),(255,255,251)))
   g.ellipse((244+t*169,131-88*t,619-192*t,283-230*t),col)
  g.arc((152,134,671,321),10,143,'#fffffb',7)
 f=ImageFont.truetype('assets/Pretendard-SemiBold.otf',33)
 g.text((420,527),'CREAM',font=f,anchor='mm',fill='#216577')
 return im
def scene(im,t):
 g=ImageDraw.Draw(im)
 def ease(x):
  x=min(1,max(0,x));return x*x*(3-2*x)
 a=ease((t-19.81)/.45); b=ease((t-20.36)/.32)
 for x,y,w,empty in [(510-223*a,847+28*a,706-270*a,t>=18.58),(725,880-225*(1-b),454,False)]:
  if x==725 and t<20.36:continue
  wd=int(w); ht=int(w*790/840)
  shade=Image.new('RGBA',(wd,130)); s=ImageDraw.Draw(shade)
  s.ellipse((wd*.10,31,wd*.9,94),(27,95,104,round(65*(b if x==725 else 1))))
  im.paste(shade.filter(ImageFilter.GaussianBlur(15)),(int(x-wd/2),int(880+ht*.36)-61),shade.filter(ImageFilter.GaussianBlur(15)))
  obj=jar(empty).resize((wd,ht),Image.Resampling.LANCZOS)
  im.paste(obj,(int(x-wd/2),int(y-ht/2)),obj)
 if t>20.58:
  for dx,dy,size,dt in [(828,617,44,0),(890,670,23,.08),(639,682,24,.21)]:
   s=size*ease((t-20.58-dt)/.15)*(.86+.14*math.cos(8*(t-dt)))
   pts=[(dx+s*math.cos(i*math.pi/4)*(.26 if i%2 else .87),dy+s*math.sin(i*math.pi/4)*(.26 if i%2 else 1.16)) for i in range(8)]
   g.polygon(pts,fill='#007f9a')
