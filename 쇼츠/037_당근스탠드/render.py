from pathlib import Path
import sys, math, wave, subprocess, random, hashlib, json, zipfile, shutil
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import ctypes as ct
import os
D=Path(__file__).parent; out=Path(os.environ.get('RENDER_OUT', str(D/'out')));out.mkdir(parents=True,exist_ok=True)
GAEGU=os.environ.get('GAEGU_FONT',str(D/'Gaegu.ttf'))
NOTO=os.environ.get('NOTO_CJK_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
W,H=540,960
ink="#302522"; paper="#f7ebd7"; white="#fff3dc"; blue="#2b468b"; navy="#243975"; gold="#ffd15b"; red="#df704e"; pink="#e7a393"; plum="#614450"; cool="#aac0cd"
def p(d,f='none',s=ink,w=6,o=1):
 return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" opacity="{o}"/>'
def el(x,y,rx,ry,f,s='none',w=0,o=1):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}" stroke-width="{w}" opacity="{o}"/>'
def gr(a,x=0,y=0,s=1,r=0,o=1):
 return f'<g transform="translate({x} {y}) rotate({r}) scale({s})" opacity="{o}">{a}</g>'
def s(x):return max(0,min(1,x))
def e(x):x=s(x);return x*x*(3-2*x)
def L(a,b,c):return a+(b-a)*c
def ramp(t,a,b):return e((t-a)/(b-a))
def clr(a,b,t):return '#'+''.join(f'{round(L(int(a[i:i+2],16),int(b[i:i+2],16),t)):02x}' for i in (1,3,5))
def star(r,f=gold):
 return p(f'M0 {-r}Q{r*.21} -{r*.20} {r} 0Q{r*.20} {r*.20} 0 {r}Q{-r*.18} {r*.27} {-r} 0Q{-r*.17} -{r*.19} 0 {-r}Z',f,'none')
def irregular(x,y,r,col):
 return gr(p('M-11 0C-11-6-5-11 0-11C9-12 12-5 12 1C11 9 7 12 0 11C-8 11-13 7-11 0Z',col,'none'),x,y,r/11.0)

def bind(lib,k,x,y): h=getattr(lib,k);h.argtypes=x;h.restype=y;return h
rs=ct.CDLL('librsvg-2.so.2');cr=ct.CDLL('libcairo.so.2');gb=ct.CDLL('libgobject-2.0.so.0')
P=ct.c_void_p
class View(ct.Structure):_fields_=[(k,ct.c_double) for k in ('x','y','w','h')]
new=bind(rs,'rsvg_handle_new_from_data',[ct.c_char_p,ct.c_size_t,P],P)
mk=bind(cr,'cairo_image_surface_create',[ct.c_int,ct.c_int,ct.c_int],P)
cs=bind(cr,'cairo_create',[P],P)
vr=bind(rs,'rsvg_handle_render_document',[P,P,ct.POINTER(View),P],ct.c_int)
buf=bind(cr,'cairo_image_surface_get_data',[P],P)
flush=bind(cr,'cairo_surface_flush',[P],None)
cd=bind(cr,'cairo_destroy',[P],None);sd=bind(cr,'cairo_surface_destroy',[P],None);un=bind(gb,'g_object_unref',[P],None)
rng=np.random.default_rng(61)
grain=rng.choice([-2,-1,0,1,2],(H,W,1),p=[.10,.22,.36,.22,.10]).astype(np.int16)
def render(svg):
 obj=new(svg,len(svg),None); im=mk(0,W,H); co=cs(im);assert vr(obj,co,ct.byref(View(0,0,W,H)),None)
 flush(im)
 a=np.frombuffer(ct.string_at(buf(im),H*W*4),dtype=np.uint8).reshape(H,W,4)
 b=np.clip(a[:,:,2::-1].astype(np.int16)+grain,0,255).astype(np.uint8)
 cd(co);sd(im);un(obj)
 return b

# Authored fixed roughness and changing pressure: no frame-to-frame wobble.
def pencil(coords,width=5,color=ink,seed=32,loop=False,op=1):
 rr=random.Random(seed); src=list(coords)
 if loop:src.append(src[0])
 mid=[]
 for i in range(len(src)-1):
  x,y=src[i]; x2,y2=src[i+1]
  n=max(1,math.ceil(math.hypot(x2-x,y2-y)/7))
  for j in range(n):
   v=j/n; mid.append((L(x,x2,v),L(y,y2,v)))
 mid.append(src[-1]); a=[];b=[]
 for i,(x,y) in enumerate(mid):
  j=max(0,i-1); k=min(len(mid)-1,i+1);dx=mid[k][0]-mid[j][0];dy=mid[k][1]-mid[j][1]; ln=math.hypot(dx,dy) or 1
  u=i/max(1,len(mid)-1); bend=rr.uniform(-.58,.58)
  w=width*(.62+.29*math.sin(3.4+u*13)+.18*rr.random())
  if not loop:w*=.29+.71*min(1,i/3,(len(mid)-1-i)/3)
  a.append((x-dy/ln*(w+bend),y+dx/ln*(w+bend)))
  b.append((x+dy/ln*(w-bend),y-dx/ln*(w-bend)))
 d='M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in a+b[::-1])+'Z'
 return p(d,color,'none',o=op)
def poly(pts,col):
 return p('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in pts)+'Z',col,'none')
def obj(pts,f,width=3.8,seed=2):
 return poly(pts,f)+pencil(pts,width,seed=seed,loop=True)
def lamp():
 pts=[(-37,-10),(-28,-52),(-16,-75),(18,-73),(27,-52),(37,-11),(14,-5),(-15,-6)]
 shade=obj(pts,red,3.4,130)
 stem=pencil([(1,-8),(1,12),(-1,34),(-1,51)],3.4,seed=122)
 base=obj([(-29,58),(-21,49),(14,49),(27,53),(30,60),(19,63),(-23,64)],gold,3.4,49)
 lines=pencil([(-30,-15),(-23,-43),(-17,-57)],1.05,paper,seed=67,op=.88)+pencil([(11,-67),(19,-53),(23,-32)],1.08,ink,seed=35,op=.5)
 rim=p('M-34-12Q-15-20 0-18Q22-17 34-12Q20 0 1 0Q-18 1-34-12Z',gold,ink,3.1)
 return stem+shade+rim+base+lines
L_BODY=[(-39,-13),(-29,-52),(-15,-75),(20,-72),(37,-13),(36,14),(26,54),(-25,57),(-37,34)]
B_BODY=[(-43,-21),(-38,-44),(1,-60),(42,-46),(48,-30),(49,8),(32,37),(-38,29),(-48,1)]
def parcel(t):
 pts=[(L(x,u,t),L(y,v,t)) for (x,y),(u,v) in zip(L_BODY,B_BODY)]
 a=obj(pts,clr(red,'#e7ba80',t),3.1,33)
 if t>.02:
  a+=gr(poly([(-14,-52),(0,-58),(13,-55),(13,30),(0,34),(-13,33)],'#f4d999')+pencil([(-42,-26),(-12,-8),(23,-15),(47,-30)],1.85,seed=19)+pencil([(1,-56),(1,-18),(0,32)],1.5,seed=35,op=.75)+pencil([(-34,11),(-19,16)],1.7,blue,seed=81),o=t)
 return a
def seal(t):
 # Golden plane, not blur: a hand-cut beam.
 u=ramp(t,4.15,4.34)
 if u<=0:return ''
 b=poly([(-31,-17),(31,-16),(L(32,108,u),58),(L(-30,-103,u),54)],'#ffd25d')+pencil([(-58,33),(-65,46),(-70,52)],1.2,red,seed=14,op=.65)
 return gr(b,o=u*.98)
def bez(v):
 a=1-v
 return (a*a*a*164+3*a*a*v*233+3*a*v*v*273+v*v*v*377,a*a*a*482+3*a*a*v*484+3*a*v*v*615+v*v*v*608)
def label(texts,x,y,val,sz,c=ink):texts.append((x,y,val,sz,c))
def labeldraw(im,texts):
 d=ImageDraw.Draw(im)
 for x,y,t,sz,c in texts:d.text((x,y),t,font=ImageFont.truetype(GAEGU,sz),fill=c,anchor='mm')
 return im
def scene(t):
 words=[]
 a=p('M0 0H540V960H0Z',paper,'none')
 a+=poly([(46,324),(95,297),(168,288),(224,306),(310,276),(426,303),(493,340),(471,417),(487,478),(459,541),(486,620),(438,688),(364,706),(303,673),(234,695),(173,662),(110,672),(65,616),(73,532),(35,462)],blue)
 a+=pencil([(46,324),(95,299),(169,291),(225,308),(312,279),(426,305),(492,341)],1.45,navy,seed=19,op=.8)
 a+=pencil([(48,447),(92,467),(128,458),(176,466),(228,510),(266,494),(334,515),(388,477),(473,485)],1.2,'#8498c1',seed=58,op=.43)
 a+=pencil([(78,593),(135,574),(204,592),(281,554),(333,569),(417,560),(470,587)],1.0,'#b7bfd2',seed=28,op=.36)
 for x,y in [(73,473),(217,432),(462,462),(123,590),(294,566),(422,641),(451,445)]:
  a+=el(x,y,2.2,2.6,'#98a7c4',o=.55)
 a+=p('M69 234Q104 225 143 230Q182 226 208 230L214 250Q210 263 196 267L81 265Q63 263 63 250Z','#fbf1df','none')
 a+=pencil([(69,234),(108,231),(143,232),(192,228),(207,230),(214,250),(207,265),(169,266),(108,264),(74,265),(64,255),(65,239)],1.7,seed=64,loop=True)
 a+=pencil([(80,251),(86,256),(99,242)],2.25,red,seed=31)
 label(words,152,249,'동네 인증',28)
 for i in range(1,15):
  v=i/15; x,y=bez(v);x2,y2=bez(min(1,v+.034))
  reveal=ramp(t,1.05+v*.61,1.27+v*.61)
  if reveal:a+=pencil([(x,y),(x2,y2)],2.0,paper if v<=s((t-1.34)/2.15) else '#b7bfd2',seed=i,op=.85*reveal)
 a+=el(164,482,6,6,red,white,2)+el(377,608,5,5,gold,white,1.9,o=ramp(t,1.45,1.7))
 label(words,128,508,'우리 동네',21,white)
 if t>2.72:label(words,406,644,'부산',26,white)
 if t<1.09:
  settle=math.sin(math.pi*min(1,t/.36))*.07
  a+=gr(lamp(),165,411,1.04+settle,-5)
 elif t<1.54:
  q=ramp(t,1.09,1.5)
  a+=gr(parcel(q),165,L(411,447,q),L(1.04,.57,q),L(-5,-15,q))
 elif t<3.68:
  u=ramp(t,1.54,3.65); xx,yy=bez(u)
  a+=gr(parcel(1),xx,yy-25,.58,-14+u*19+math.sin(u*math.pi)*11)
 elif t<4.15:
  q=ramp(t,3.68,4.14)
  a+=gr(parcel(1-q) if q<.96 else lamp(),377,L(583,544,q),L(.58,.82,q),L(5,-5,q))
 else:
  a+=gr(seal(t)+lamp(),377,544,.82,-5)
  if t>4.35:
   label(words,421,581,'잘 쓰세요',20,ink)
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960"><g stroke-linecap="round" stroke-linejoin="round">{a}</g></svg>'.encode(), words

D=Path(__file__).parent
FPS=15;N=430; sec=N/FPS
INK=ink; deep='#192d64'; wash='#e0b998'; tan='#dec198'; shade='#9d89a4'; peach='#e79879'; green='#487d77'
def fill(f=paper):return p('M0 0H540V960H0Z',f,'none')
def block(x,y,w,h,c,sw=2.8,seed=5):
 return obj([(x+3,y),(x+w-2,y+1),(x+w,y+5),(x+w-1,y+h-7),(x+w-6,y+h),(x+1,y+h-2),(x,y+h-7),(x+1,y+3)],c,sw,seed)
def shape(d,c,ln=ink,s=3):return p(d,c,ln,s)
def chatbubble(x,y,w,h,c,side=1):
 return shape(f'M{x+11} {y} Q{x+w*.5} {y-3} {x+w-8} {y} Q{x+w} {y+2} {x+w} {y+12} L{x+w} {y+h-11} Q{x+w-2} {y+h} {x+w-12} {y+h} L{x+33} {y+h} L{x+18} {y+h+11*side} L{x+17} {y+h-1} Q{x} {y+h} {x} {y+h-11} L{x+1} {y+12} Q{x+1} {y+1} {x+11} {y}Z',c,ink,3)
def roundshade(x,y,rx):
 return shape(f'M{x-rx} {y}Q{x-rx*.86} {y-9} {x} {y-8}Q{x+rx*.95} {y-6} {x+rx} {y+2}Q{x+rx*.71} {y+10} {x} {y+9}Q{x-rx*.9} {y+10} {x-rx} {y}Z','#b4927a','none')
def dot(x,y,r,f=red):return gr(poly([(-r*.8,r*.51),(-r,r*.03),(-r*.65,-r*.68),(-.08*r,-r),(r*.72,-r*.64),(r,0),(r*.54,r*.8),(-.18*r,r)],f),x,y)
def tick(c=green):return pencil([(-11,0),(-4,7),(11,-10)],2.7,c,seed=83)
def currency(x,y,z=1):
 return gr(block(-27,-15,54,29,'#8cb9a4',2.25,72)+pencil([(-20,-9),(-10,-10),(-14,7),(-21,7)],1.5,ink,seed=9)+el(0,-1,8,7,'#eaf0d7',ink,1.8)+pencil([(14,-8),(20,-7),(19,5),(13,7)],1.4,ink,seed=5),x,y,z)
def receipt(x,y,z=1):
 a=obj([(-26,-31),(24,-33),(26,-21),(24,28),(16,24),(7,31),(0,25),(-9,30),(-16,24),(-25,29)],white,2.3,53)
 a+=pencil([(-14,-18),(10,-19),(15,-18)],1.8,blue,seed=18)+pencil([(-13,-7),(9,-6),(15,-7)],1.5,blue,seed=19)+pencil([(-11,7),(2,7),(14,6)],1.3,red,seed=28)
 return gr(a,x,y,z)
def pocket(x,y,flap=0,opened=False):
 a=obj([(-73,-34),(74,-34),(73,49),(58,54),(-66,52),(-75,41)],'#bfced3',3.2,132)
 b=pencil([(-70,-25),(-31,8),(1,29),(37,6),(67,-25)],2.0,blue,seed=51)
 f=obj([(-74,-34),(1,-34-38*flap),(74,-34),(5,(7 if not opened else -11)-46*flap)],'#dce2d2',2.2,94)
 return gr(a+b+f,x,y)
def tags(words,x,y,msg,fc=ink,bg=white):
 label(words,x,y+1,msg,24,fc)
 return chatbubble(x-91,y-22,182,44,bg,side=0)
def map_art():
 m=poly([(46,324),(95,297),(168,288),(224,306),(310,276),(426,303),(493,340),(471,417),(487,478),(459,541),(486,620),(438,688),(364,706),(303,673),(234,695),(173,662),(110,672),(65,616),(73,532),(35,462)],blue)
 m+=pencil([(46,324),(95,299),(169,291),(225,308),(312,279),(426,305),(492,341)],1.45,navy,seed=19,op=.8)
 m+=pencil([(48,447),(92,467),(128,458),(176,466),(228,510),(266,494),(334,515),(388,477),(473,485)],1.2,'#8498c1',seed=58,op=.43)
 m+=pencil([(78,593),(135,574),(204,592),(281,554),(333,569),(417,560),(470,587)],1,'#b7bfd2',seed=28,op=.36)
 return m
def pathseg(vlim,cut=0):
 b=''
 for i in range(1,16):
  v=i/16
  if v>vlim:break
  x,y=bez(v); x1,y1=bez(min(1,v+.029))
  b+=pencil([(x,y-cut),(x1,y1-cut)],1.85,white if i%3!=2 else '#b9c6dd',seed=i,op=.83)
 return b
def phone_body():
 a=block(128,254,263,402,'#2b4787',4,21)+block(141,269,237,365,white,1.45,78)
 a+=pencil([(239,645),(273,645)],2,white,seed=61)
 return a
def door(x,y,z,c):
 a=shape('M-52 90L-52-37Q-49-52-37-53L39-54Q53-52 54-43L54 90Z',c,ink,4)
 a+=pencil([(-42,80),(-42,-36),(40,-40),(41,81)],1.4,ink,seed=10,op=.57)+dot(30,20,5,gold)
 a+=pencil([(-63,91),(28,92),(65,90)],2.7,ink,seed=23)
 return gr(a,x,y,z)
def e1(t):
 words=[];bg=fill()+map_art();mid='';fore='';marks=''
 mid+=block(67,226,156,39,white,1.65,71)+gr(tick(red),85,246,.69,0)
 label(words,149,245,'동네 인증',28)
 xx=164;yy=482;xx2=377;yy2=608
 marks+=dot(xx,yy,7,red)+el(xx,yy,9,9,'none',white,2)
 label(words,132,508,'우리 동네',23,white)
 goal=ramp(t,2.16,2.55)
 if goal>0:
  marks+=gr(dot(0,0,7,gold)+el(0,0,9,9,'none',white,2),xx2,yy2,goal)
  label(words,404,642,'부산',26,white)
 marks+=pathseg(ramp(t,2.09,3.14))
 if t<1.18:
  fore+=gr(lamp(),164,412,1.07,-5)
 elif t<1.6:
  h=ramp(t,1.18,1.60)
  fore+=gr(parcel(h),164,415+31*h,1.02-.38*h,-5-11*h)
 else:
  u=ramp(t,1.6,3.31)
  x,y=bez(u)
  fore+=gr(parcel(1),x,y-25,.64,-13+17*u+10*math.sin(math.pi*u))
 if 4<t<5.95:
  land=ramp(t,4.03,4.42)
  marks+=gr(pencil([(-20,0),(-14,-5),(-10,0),(-6,-6)],1.8,red,seed=61),230,244,land)
 return [bg,mid,fore,marks],words
def e2(t):
 words=[];bg=fill()+poly([(42,304),(158,241),(293,264),(467,242),(462,654),(321,688),(192,660),(66,696)],'#e4c2a8')
 mid=phone_body(); fore=''; marks=''
 mid+=block(165,317,186,226,'#e9d5bd',1.6,61)
 fore+=gr(lamp(),256,445,1.24,-6)
 label(words,253,303,'스탠드',31)
 active=ramp(t,7.80,8.17)
 mid+=block(179,566,162,45,clr('#f4debf',blue,active),2,12)
 label(words,260,588,'바로구매',26,white if active>.50 else ink)
 if active>.05:
  marks+=gr(pencil([(-15,0),(-5,0)],2.2,red,seed=6)+pencil([(0,-10),(0,-21)],2.15,red,seed=16)+pencil([(6,-8),(13,-17)],2.05,red,seed=26),346,588,active,o=1-ramp(t,8.4,8.72))
 paid=ramp(t,9.28,9.64)
 if paid>0:
  fore+=gr(chatbubble(-74,-25,148,50,gold)+gr(tick(ink),-49,1,.64),365,383,.88+.12*paid,-5+4*paid,paid)
  if paid>.5:label(words,378,383,'결제 완료',25)
 return [bg,mid,fore,marks],words
def e3(t):
 words=[];bg=fill()+poly([(46,240),(453,230),(471,343),(442,431),(467,491),(63,499),(45,402)],blue)+poly([(70,526),(447,509),(465,665),(409,699),(75,691),(54,594)],'#ead0b0')
 mid='';fore='';marks=''
 origin=(119,413);destination=(426,414)
 mid+=door(405,322,.53,'#e0a180')+dot(*origin,6,red)+dot(*destination,6,gold)
 label(words,134,463,'스탠드',23,white);label(words,411,464,'부산',25,white)
 u=ramp(t,10.52,12.37)
 for j in range(14):
  c=j/13; x,y=L(origin[0],destination[0],c),L(origin[1],destination[1],c)-32*math.sin(math.pi*c)
  if c<=u+.045:marks+=pencil([(x-4,y),(x+5,y)],1.8,white,seed=11+j)
 x,y=L(origin[0],395,u),L(origin[1]-25,395,u)-49*math.sin(math.pi*u)
 fore+=gr(parcel(1),x,y,.64,-11+u*10)
 label(words,128,562,'판매대금',23)
 h=ramp(t,12.6,13.20);rel=ramp(t,14.86,15.41)
 mx=L(130,265,h) if rel<.01 else L(264,373,rel); my=L(576,603,h) if rel<.01 else L(605,575,rel)
 fore+=currency(mx,my,.93)
 fore+=pocket(263,607,flap=(1-h*.84) if rel<.05 else rel,opened=h>.8)
 if h>.91 and rel<.48:
  marks+=block(244,609,36,27,blue,1.65,24)+p('M251 609v-8Q252 591 261 591Q271 591 272 602v7','none',ink,3)
  marks+=el(262,619,2.9,4.2,gold)
 if t>14.46:
  label(words,397,641,'구매 확정',24)
  marks+=gr(tick(green),399,611,1.04)
 if t>15.42:
  q=ramp(t,15.43,15.78)
  fore+=gr(receipt(0,0,.68),137,616+22*(1-q),q,7,q)
  label(words,136,654,'결제 이용료',20,ink)
 return [bg,mid,fore,marks],words
def e4(t):
 words=[];bg=fill();mid='';fore='';marks=''
 switch=ramp(t,20.29,20.66)
 # Same two door shapes, changed action: two meeting marks versus a solitary parcel.
 bg+=poly([(52,295),(255,273),(256,654),(83,686),(48,542)],clr('#e5c4ae','#e4b4a5',switch))
 bg+=poly([(280,282),(465,300),(483,571),(456,688),(277,652)],clr('#f2d9b5','#9ab0c9',switch))
 mid+=door(151,460,1.03,'#d27757')+door(375,470,1.03,blue)
 if switch<.82:
  v=ramp(t,17.83,18.23)
  if v>0:fore+=gr(chatbubble(-78,-24,157,48,white),152,354,.95,0,v)
  if v>.7:label(words,152,352,'어디서 볼까요?',27)
  if t>18.76:
   q=ramp(t,18.77,19.05)
   fore+=gr(chatbubble(-77,-24,155,48,gold),377,345,.94,-2,q)
   if q>.54:label(words,376,343,'역 앞이요',27)
  if t>=19.12:
   for x in range(172,356,16):marks+=dot(x,581-12*math.sin((x-170)*.017),2.6,red)
 else:
  u=ramp(t,20.66,21.81)
  for x in range(167,366,14):
   if x<=L(167,369,u)+12:marks+=dot(x,586-18*math.sin((x-167)*.014),2.8,ink)
  fore+=gr(parcel(1),L(156,366,u),581-31*math.sin(u*math.pi),.59,-8+u*14)
  if t>21.82:marks+=gr(tick(green),391,583,.8)
 return [bg,mid,fore,marks],words
def e5(t):
 words=[]; on=ramp(t,27.62,27.81)
 bg=fill(clr('#e6d9c3','#f7e9c9',on))+poly([(48,277),(421,258),(471,296),(484,653),(420,702),(91,698),(58,645)],clr('#7485a7','#ac88a3',on))
 mid=shape('M81 330L183 335L187 473L83 476Z',deep,ink,3)
 mid+=pencil([(135,342),(133,467)],2.2,white,seed=28,op=.57)+pencil([(87,398),(182,402)],1.9,white,seed=89,op=.54)
 mid+=gr(poly([(-1,-16),(2,-4),(15,0),(4,3),(0,17),(-4,5),(-16,0),(-4,-4)],gold),149,365,.63)
 mid+=p('M87 470L192 469L194 481L84 483Z',tan,ink,2.8)
 mid+=shape('M83 615Q208 605 426 607L436 626Q268 640 70 632Z',clr('#bb8e79','#bd7058',on),ink,3.5)
 mid+=pencil([(112,632),(106,694)],4.0,seed=90)+pencil([(397,632),(405,690)],4.0,seed=91)
 fore=''; marks=''
 if on>.001:fore+=gr(poly([(-35,-49),(35,-47),(108,56),(-99,56)],gold),331,554,1,0,on)
 fore+=gr(lamp(),332,546,1.15,-6)
 unpack=ramp(t,23.45,24.11)
 box=parcel(1)
 fore+=gr(box,171,582,.82,-6)
 # Note lifts out over the front of the box, then comes to rest.
 if unpack>.01:
  show=ramp(t,24.62,25.22)
  xx=L(176,201,unpack); yy=L(578,510,unpack)
  fore+=gr(obj([(-63,-27),(55,-28),(61,-13),(59,30),(7,26),(-57,31)],white,2.1,seed=47)+poly([(-14,-30),(13,-29),(11,-20),(-14,-21)],'#e6c48d'),xx,yy,unpack,-9+4*unpack)
  if show>.24:label(words,xx,yy+1,'잘 쓰세요',29,ink)
 if on>.01:
  marks+=gr(pencil([(-9,-5),(-17,-13)],2.1,red,seed=93)+pencil([(0,-8),(1,-19)],2.3,red,seed=94)+pencil([(9,-5),(18,-16)],2.1,red,seed=94),337,444,on,o=.9)
 return [bg,mid,fore,marks],words
CAP=[
(.00,2.10,'당근에 스탠드 하나를 올렸는데,'),
(2.26,3.54,'부산에서 샀어요.'),
(4.02,5.89,'동네를 잘못 찍은 건 아니고요.'),
(6.48,8.00,'‘바로구매’를 켜둔 물건은'),
(8.00,10.37,'만날 약속 대신\n결제 알림이 와요.'),
(10.43,12.29,'스탠드는 먼저 부산으로 가고,'),
(12.57,15.11,'돈은 구매가 확정될 때까지\n당근에 남아요.'),
(15.45,17.18,'그 결제엔 이용료가 붙어요.'),
(17.67,20.01,'예전엔 당근이\n만날 사람을 찾아줬죠.'),
(20.31,22.49,'이젠 안 만나도\n거래가 끝나게 해줘요.'),
(22.93,24.52,'건네면서 하던 말 있잖아요.'),
(24.69,25.66,'‘잘 쓰세요.’'),
(25.86,27.66,'이번엔 상자에 적었어요.')]
def art(t):
 return (e1 if t<6.40 else e2 if t<10.45 else e3 if t<17.72 else e4 if t<22.90 else e5)(t)
head='<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960"><g stroke-linecap="round" stroke-linejoin="round">'
tail='</g></svg>'
def svg(s):return (head+s+tail).encode()
font=ImageFont.truetype(NOTO,28,index=1)
def caption(im,t):
 tt=next((s for start,end,s in CAP if start<=t<end),None)
 if not tt:return im
 dd=ImageDraw.Draw(im)
 for i,s in enumerate(tt.split('\n')):
  f=font
  if dd.textlength(s,font=f)>410:
   f=ImageFont.truetype(NOTO,max(20,int(28*409/dd.textlength(s,font=f))),index=1)
  dd.text((252,752+i*38),s,font=f,fill=white,stroke_width=3,stroke_fill='#302522',anchor='mm')
 return im
def raw_rgba(body):
 obj=new(svg(body),len(svg(body)),None)
 im=mk(0,W,H); co=cs(im);assert vr(obj,co,ct.byref(View(0,0,W,H)),None);flush(im)
 a=np.frombuffer(ct.string_at(buf(im),H*W*4),dtype=np.uint8).reshape(H,W,4).copy()
 alpha=a[:,:,3]
 rgb=np.clip(np.rint(a[:,:,2::-1].astype('float32')*255/np.maximum(1,alpha[:,:,None])),0,255).astype('uint8')
 b=np.dstack([rgb,alpha])
 cd(co);sd(im);un(obj)
 return Image.fromarray(b,'RGBA')
def frame(t,caps=True):
 a,b=art(t)
 im=labeldraw(Image.fromarray(render(svg(''.join(a)))),b)
 if caps:caption(im,t)
 return im
SOURCE=Path(sys.argv[1])
def audio():
 sr=48000
 signal=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(SOURCE),'-ac','1','-ar',str(sr),'-f','f32le','-']),dtype=np.float32)
 total=round(sec*sr); out=np.zeros(total,dtype=np.float64)
 out[:len(signal)]=signal*.92
 rnd=np.random.default_rng(21)
 def tap(at,f,gain,length,noise=.45):
  nn=round(length*sr); t=np.arange(nn)/sr
  snd=(np.sin(f*2*np.pi*t)*(1-noise)+rnd.normal(0,noise,nn))*np.exp(-t*(8/length))*(1-np.exp(-t*4300))*gain
  ix=round(at*sr);out[ix:ix+nn]+=snd
 def paper(at,gain,duration):
  nn=round(duration*sr); snd=np.convolve(rnd.normal(0,1,nn),np.ones(7)/7,'same')*np.hanning(nn)*gain
  ix=round(at*sr);out[ix:ix+nn]+=snd
 paper(1.22,.105,.19);tap(3.31,162,.11,.10);tap(8.15,690,.055,.10)
 tap(9.50,735,.06,.17);tap(12.36,163,.126,.13);paper(13.12,.055,.16)
 tap(14.96,570,.072,.17);tap(21.82,160,.12,.15);paper(24.28,.095,.24);tap(27.66,870,.14,.16)
 mix=D/'mix.wav'
 with wave.open(str(mix),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((np.clip(out,-.98,.98)*32767).astype('<i2').tobytes())
 return mix
def produce():
 af=audio(); target=out/'당근스탠드_우리동네에서부산까지_검수본.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','540x960','-framerate',str(FPS),'-i','-','-i',str(af),'-vf','scale=1080:1920:flags=lanczos,fps=30','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','144k','-af','loudnorm=I=-15:TP=-1.4:LRA=10','-ar','48000','-ac','2','-t',str(sec),'-movflags','+faststart',str(target)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(N):proc.stdin.write(frame(i/FPS).tobytes())
 proc.stdin.close(); assert proc.wait()==0
 return target
times=[.66,2.71,3.53,5.21, 6.99,8.23,9.83,11.22, 12.79,14.09,15.32,16.44, 18.86,21.49,25.25,28.22]
anchors=[2.92,9.84,14.44,28.21]
stems=['01_도입','02_결제','03_보관','04_불켜짐']
def assets():
 sheet=Image.new('RGB',(1160,1736),'#eaddc5');draw=ImageDraw.Draw(sheet)
 f=ImageFont.truetype(GAEGU,28)
 for i,t in enumerate(times):
  x=17+(i%4)*288;y=12+(i//4)*428
  im=frame(t).crop((20,207,515,822)).resize((268,332),Image.Resampling.LANCZOS)
  draw.rounded_rectangle((x,y,x+268,y+398),radius=10,fill=paper)
  sheet.paste(im,(x,y+15))
  draw.text((x+16,y+359),f'{i+1:02d}   {t:05.2f}s',font=f,fill=ink)
 sheet.save(out/'당근스탠드_4x4_장면표.jpg',quality=92,optimize=True)
 folder=out/'stills';folder.mkdir(exist_ok=True)
 for stem,t in zip(stems,anchors):
  layers,words=art(t)
  s=folder/stem;s.mkdir(exist_ok=True)
  frame(t,caps=False).resize((1080,1920),Image.Resampling.LANCZOS).save(s/'스틸.png',optimize=True)
  for i,part in enumerate(layers):
   im=raw_rgba(part).resize((1080,1920),Image.Resampling.LANCZOS)
   assert im.size==(1080,1920)
   if i>0:assert im.getchannel('A').getextrema()[0]==0
   im.save(s/(f'L{i+1}.png'),optimize=True)
  tex=labeldraw(Image.new('RGBA',(W,H)),words).resize((1080,1920),Image.Resampling.LANCZOS)
  tex.save(s/'L5_화면글자.png',optimize=True)
 b=fill()+map_art()+pathseg(1)+dot(164,482,7,red)+dot(377,608,7,gold)+gr(lamp(),164,405,1.1,-6)+gr(parcel(1),363,530,.93,9)+poly([(385,530),(386,553),(425,553),(423,526)],gold)
 im=Image.fromarray(render(svg(b)))
 labeldraw(im,[(258,157,'동네 밖의 당근',55,ink),(252,213,'약속 없이 결제부터',30,blue),(148,515,'동네',26,white),(403,643,'부산',28,white)])
 im.resize((1080,1920),Image.Resampling.LANCZOS).save(out/'당근스탠드_표지.jpg',quality=95,optimize=True)
 notes="""# 당근 스탠드 · 본편 작화 자료
이야기는 가상의 거래를 그린 재연입니다. 앱 UI는 설명용으로 단순화했습니다.
그림 4장(도입/결제/정산/끝)과 16개 장면표. 개별 PNG는 전체 캔버스/동일 좌표.
L1 고정 배경, L2 공간·기기, L3 움직이는 원화, L4 지도선·접촉 기호, L5 화면 글자. 배경 외에는 RGBA.
완성 스틸은 작화마다 고정한 종이 질감이 합성된 검수본입니다.
음성: 승인한 Leda 28.27초, 1.0배. 완성본에는 접촉 소리 및 엔딩 여백만 추가.
근거: 당근 바로구매 도입 및 전국 확대 보도자료. 전국 판매는 바로구매 표시 매물에 한하고, 판매금은 구매 확정 후 정산. 프로모션별 실제 이용료율은 영상에서 표시하지 않습니다.
유튜브 업로드·GitHub 푸시 없음.
"""
 (out/'작화_레이어_안내.md').write_text(notes,encoding='utf-8')
 print('assets ready',flush=True)
def pack():
 archive=out/'당근스탠드_작화와레이어.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for f in sorted((out/'stills').rglob('*.png')):z.write(f,f.relative_to(out))
  for f in [out/'당근스탠드_4x4_장면표.jpg',out/'당근스탠드_표지.jpg',out/'작화_레이어_안내.md']:z.write(f,f.name)
 with zipfile.ZipFile(archive) as z:assert z.testzip() is None
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
  job=ex.submit(produce)
  assets();pack()
  print(job.result(),flush=True)
