from plan import *
import subprocess as sp,sys,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
def base(j,start=None,pr=False):
 w,h=(352,198) if pr else (1920,1080)
 z=j['zoom']
 vf=f"scale={int(w*z*.5)*2}:{int(h*z*.5)*2}:force_original_aspect_ratio=increase,crop={w}:{h}:max(0\\,min(iw-ow\\,iw*{j['x']}-ow/2)):max(0\\,min(ih-oh\\,ih*{j['y']}-oh/2)),setsar=1"
 if j['src'] in ['rim','glass','body']:
  vf+=',eq=gamma=1.53:contrast=1.055:saturation=1.19:brightness=0.035'
 else:vf+=',eq=saturation=1.05:contrast=1.035:brightness=0.006'
 a=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','1','-ss',str(j['ins'] if start==None else start),'-i',j['file'],'-an']
 if pr:return a+['-vf',vf,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
 n=j['end']-j['start']
 return a+['-vf',f"setpts=(PTS-STARTPTS)/{j['speed']},fps=30,"+vf+',tpad=stop_mode=clone:stop_duration=0.12','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-']
def still(j):
 if j['type']=='clip':
  b=sp.check_output(base(j,j['ins']+(j['out']-j['ins'])*.46,True))
  im=Image.frombytes("RGB",(352,198),b)
 else:im=Image.open(j['file']).resize((352,198))
 return im
if __name__=='__main__':
 clips=[j for j in shots if j['file']]
 out=Image.new('RGB',(225*5,146*math.ceil(len(clips)/5)))
 with ThreadPoolExecutor(4) as e:
  for i,im in enumerate(e.map(still,clips)):
   x=i%5*225;y=i//5*146
   out.paste(im.resize((224,126)),(x,y+16))
   ImageDraw.Draw(out).text((x,y),clips[i]['name']+' '+str(clips[i]['at']),fill='white')
 out.save('rawboard.jpg',quality=90)
