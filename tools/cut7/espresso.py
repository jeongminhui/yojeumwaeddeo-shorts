"""Re-edit L02 from the 6 original narration stems, v3 EDL and licensed clips."""
from pathlib import Path
import subprocess as sp,sys,math,json,os,hashlib,re,shutil
import numpy as np
from scipy.io import wavfile
from scipy import signal,ndimage
from credits import load,save
p=Path("out/L02")
co=Path("coffee")
mov=co/'L02_Coffee_ko-KR_v3.mp4'
file='L02_Coffee_ko-KR_v4.mp4'
rates=[1.116,1.093,1.079,1.093,1.083,1.061]
titles=['딱 20잔 더 팔았을 뿐인데','비 오는 날에도 월세는 나간다','201번째 커피부터 달라지는 계산','주문 창구가 밖에 있는 이유','원두 한 봉지, 두 개의 장부','오늘도 따뜻한 거죠?']
def init():
 from tempo import stretch
 a=load(co/'timeline.json')
 assert hashlib.sha256(mov.read_bytes()).hexdigest()==load(co/'post.json')['sha256']
 p.mkdir(exist_ok=True,parents=True)
 R=24000;chs=[];tracks=[];old=[]
 for i,c in enumerate(a['chapters']):
  sr,w=wavfile.read(co/'media'/c['file'])
  assert sr==R and w.ndim==1 and w.dtype==np.int16
  y=w[round(c['in']*R):round(c['out']*R)].astype('f')/32768
  y[:96]*=np.linspace(0,1,96);y[-180:]*=np.linspace(1,0,180)
  y=signal.sosfilt(signal.butter(2,63,'highpass',fs=R,output='sos'),y)
  y=stretch(y,rates[i])
  y*=.145/np.sqrt(np.mean(y*y))
  chs.append(dict(title=titles[i],time=sum(map(len,tracks))/R,tempo=rates[i]))
  old.append(c['time']); tracks.extend([y,np.zeros(round((.255 if i<5 else .80)*R),'f')])
 nf=round(sum(map(len,tracks))/800);D=nf/30
 y=np.concatenate(tracks);y=np.pad(y,(0,800))[:nf*800]
 def at(t):
  i=max(0,int(np.searchsorted(old,t,side='right'))-1)
  return round(30*(chs[i]['time']+(t-old[i])/rates[i]))
 cs=[]
 for k,c in enumerate(a['cues']):
  f=at(c['start'])
  cs.append(dict(frame=f,at=f/30,text=c['caption']))
 for k,c in enumerate(cs):c['end']=cs[k+1]['at'] if k+1<len(cs) else D
 step=240;v=np.sqrt(np.mean(np.pad(y,(0,(-len(y))%step)).reshape(-1,step)**2,axis=1))
 g=np.clip((.232/np.maximum(.08,ndimage.gaussian_filter1d(ndimage.maximum_filter1d(v,8),5)))**.54,.7,1.24)
 for k in (2,4,22,26,29,32,36,41,55,65,72,82,85):
  j=cs[k];s=round(j['at']*R/step);b=round(j['end']*R/step)
  g[s:b]*=1+.098*np.sin(np.linspace(0,math.pi,b-s))**.64
 y*=np.interp(np.arange(len(y))/step,np.arange(len(g)),g)
 y=np.tanh(y*.89)/.89
 wavfile.write(p/'voice.wav',R,np.round(np.clip(y,-.999,.999)*32767).astype('int16'))
 save(p/'timeline.json',dict(episode='L02',fps=30,duration=D,captions=cs,chapters=chs))
 print(nf,D,chs)
def sound():
 from mixdown import score,rms,db
 a=load(p/'timeline.json');caps=a['captions'];D=a['duration'];R=48000;N=round(D*R);score.D=D;score.N=N
 vo=signal.resample_poly(wavfile.read(p/'voice.wav')[1].astype('f')/32768,2,1)
 assert len(vo)==N
 rng=np.random.default_rng(121507)
 cues=[];notes=[]
 def sec(i):return caps[i]['at'] if i<len(caps) else D
 def note(t,c,n,d,v):
  if t<D:notes.extend([(t,c,n,int(v)),(min(t+d,D),c,n,0)])
 sections=[(0,114,5),(5,109,4),(13,106,5),(19,86,0),(23,108,6),(29,116,4),(33,120,5),(37,112,0),(40,94,6),(44,116,4),(51,95,0),(55,89,0),(60,113,5),(63,110,6),(68,99,4),(73,94,5),(77,91,4),(81,78,0)]
 chords=[[41,57,60,64,67],[45,55,59,60,64],[38,53,57,60,64],[43,55,59,62,65],[36,52,55,59,62],[40,55,59,62,67]]
 for j,(i,b,c) in enumerate(sections):
  start=sec(i)+.04;end=sec(sections[j+1][0]) if j+1<len(sections) else D
  t=start;beat=60/b;bar=0;quiet=i in (19,40,51,55,73,77,81)
  while t<end-.11:
   ch=chords[([0,1,2,3,4,5,0,3][(j+bar)%8] if end-t>1.7 or i!=81 else 4)]
   for k,n in enumerate(ch[1:]):
    note(t+.013*k,c,n,min(beat*(2.4 if quiet else 1.35),end-t),46+k*3)
    if not quiet and t+beat*2.5<end:note(t+beat*2.08,c,n,beat*.32,41)
   note(t,2,ch[0],beat*1.38,69)
   if t+beat*2.8<end:note(t+beat*2.58,2,ch[0]+7,beat*.48,51)
   if not quiet:
    for k in range(8):
     u=t+beat*.5*k+.026*(k%2)
     if u>end-.03:break
     if k in (0,5):note(u,9,36,.073,66)
     if k in (2,6):note(u,9,37,.076,46)
     if k%2:note(u,9,42,.05,32+(k==7)*7)
     if k in (3,7) and bar%2:note(u,3,ch[k%4+1]+12,.29,33)
   bar+=1;t+=beat*4
 bed=score.Synth().run(notes);bed*=db(-28.9)/rms(bed)
 fx=np.zeros_like(bed)
 def spot(k,kind,f=420,o=0):
  t=max(.001,sec(k)+o);s=round(t*R)
  dur=dict(chime=.76,turn=.34,pour=1.16,ring=.56,rain=4.2).get(kind,.22)
  x=np.arange(round(dur*R))/R
  n=signal.sosfilt(signal.butter(2,[290,4100],fs=R,output='sos',btype='bandpass'),rng.normal(size=len(x)))
  if kind in ('turn','rain','pour'):
   if kind=='turn':n=signal.sosfilt(signal.butter(2,1080,fs=R,output='sos'),n)
   w=n*np.sin(math.pi*x/dur)**1.7
   if kind=='pour':
    for st in rng.uniform(.05,.88,110):
     q=round(st*R);z=x[:1400]
     w[q:q+len(z)]+=.42*np.sin(6.283*rng.uniform(440,1450)*z*(1+5*z))*np.exp(-135*z)
  elif kind in ('ring','chime'):
   w=np.exp(-8*x)*(np.sin(math.tau*x*f)+.26*np.sin(math.tau*x*f*2.83))+.39*n*np.exp(-110*x)
  else:w=n*np.exp(-79*x)*2.2+np.sin(math.tau*x*f)*np.exp(-34*x)
  level=dict(rain=-33,turn=-24,pour=-25,chime=-22,ring=-21).get(kind,-18)
  w*=db(level)/max(abs(w))*np.minimum(x/.001,1)*np.clip((dur-x)/.015,0,1)
  fx[s:s+len(w),:]+=w[:,None];cues.append([round(t,3),kind,level])
 for k in [5,13,23,37,44,51,60,68,73,81]:spot(k,'turn',o=-.2)
 for k in [0,11,27]:spot(k,'pour',o=.14)
 for k in [1,2,9,12,14,15,17,21,26,28,31,33,35,38,39,40,45,46,48,53,55,57,59,63,64,66,71,74,77,78,79]:spot(k,'tick',470+(k%6)*60,.065)
 for k,n in [(4,622),(18,784),(29,523),(32,659),(36,784),(47,740),(65,659),(72,622),(82,784),(85,523)]:spot(k,'ring',n,.13)
 spot(19,'rain');spot(21,'rain',o=-.52);spot(36,'chime',988,.263)
 block=960;env=np.sqrt(np.mean(np.pad(vo,(0,(-N)%block)).reshape(-1,block)**2,axis=1))
 a0=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.minimum(1,env/.11),6),4)
 bed*=np.interp(np.arange(N)/block,np.arange(len(a0)),db(-3.1*a0)).astype('f')[:,None]
 for k in [4,21,29,36,41,55,59,65,72,82]:
  s=round(sec(k)*R);l=s-round(.29*R);r=s+round(.51*R)
  bed[l:r]*=(1-.86*np.sin(np.linspace(0,math.pi,r-l))**1.25)[:,None]
 bed[-R:]*=np.linspace(1.,0,R)[:,None]
 mix=vo[:,None]+bed+fx
 pk=np.max(abs(mix.reshape(-1,100,2)),axis=(1,2))
 lim=ndimage.gaussian_filter1d(np.minimum(1,.68/np.maximum(.02,ndimage.maximum_filter1d(pk,19))),3.)
 mix*=np.interp(np.arange(N)/100,np.arange(len(lim)),lim).astype('f')[:,None]
 wavfile.write(p/'master.wav',R,mix.astype('f'))
 save(p/'cue.json',dict(events=sorted(cues),score=sections,measures='seconds, dBFS / caption number, BPM, instrument'))
 print('voice, score, effects, master peak',*[round(float(20*np.log10(rms(y))),1) for y in (vo,bed,fx)],np.max(abs(mix)))


from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import multiprocessing as mp
def plan():
 a=load(p/'timeline.json');old=load(co/'timeline.json')['cues']
 caps=a['captions'];s=[]
 # All ranges end before the cue at the right edge. Adjacent captions on one camera stay together.
 new={0:('p08',.1,.5),1:('p17',3.4,.49),7:('p30',.22,.44),11:('p53',.85,.5),27:('p07',22.4,.5),31:('p15',.2,.5),13:('p50',3.25,.5),
      42:('p01',2.25,.5),44:('p11',1.4,.44),62:('p21',4,.5),66:('p05',.65,.44),
      73:('p57',7,.5),74:('p41',.16,.5),76:('p34',2.87,.55),80:('p33',2,.45),81:('p35',.15,.5)}
 starts=[0,1,2,5,7,9,11,13,14,15,16,19,21,23,27,28,30,31,32,33,37,38,40,42,44,45,49,50,51,53,54,56,58,59,60,62,63,66,68,69,71,73,74,76,77,80,81,83,85]
 animated={2,9,16,23,28,33,40,45,51,59,63,71,77}
 assets={};inks=set()
 def frame(i):return caps[i]['frame'] if i<len(caps) else round(30*a['duration'])
 for ix,(i,j) in enumerate(zip(starts,starts[1:]+[86])):
  start=frame(i);end=frame(j);kind='motion' if i in animated else 'clip'
  if i in new:
   name,at,cy=new[i];m=load(co/'media'/(name+'.json'))
   f=co/'media'/(name+'.mp4')
   assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
   assert float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))>at+(end-start)/30
   assets[name]=dict(m,at=at,to=round(at+(end-start)/30,4))
  elif i in animated:name='graph'+str(i);at=cy=0
  else:
   assert all(old[k]['clip']==old[i]['clip'] for k in range(i,j))
   name='mixkit-'+str(old[i]['clip']);at=old[i]['frame']/30;cy=0
   assert name not in assets
   assets[name]=dict(origin=mov.name,from_frame=old[i]['frame'],to_frame=old[j]['frame'] if j<86 else 8314,stock_id=old[i]['clip'],offset=old[i]['offset'])
  s.append(dict(i=ix,a=i,b=j,src=name,type=kind,start=start,end=end,duration=(end-start)/30,inpoint=at,center=cy))
 assert len(set(t['src'] for t in s))==len(s)
 a['shots']=s;save(p/'timeline.json',a);save(p/'assets.json',assets)
def encoder(fn,inp):
 return ['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-y']+inp+['-an','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','2','-preset','veryfast','-maxrate','3000k','-bufsize','5200k','-crf','19','-x264-params','bframes=2:keyint=60:scenecut=0','-pix_fmt','yuv420p','-r','30','-video_track_timescale','15360',str(fn)]
def target(j):return p/'cuts'/('%02d.mp4'%j['i'])
def legacy(j):
 c=load(co/'timeline.json')['cues'];a=load(p/'timeline.json');r=a['captions'];ranges=[]
 first=c[j['a']]['frame']
 for h in range(j['a'],j['b']):
  lo=c[h]['frame']-first;dn=c[h]['frames'];n=round((r[h]['end']-r[h]['at'])*30)
  assert n<=dn,(h,dn,n)
  ranges.append(f"between(n,{lo},{lo+dn-1})*gt(ceil((n+1-{lo})*{n}/{dn}),ceil((n-{lo})*{n}/{dn}))")
 vf="trim=end_frame="+str(lo+dn)+",select='"+"+".join(ranges)+"',setpts=N/(30*TB)"
 sp.run(encoder(target(j),['-ss',f'{first/30:.7f}','-i',str(mov),'-vf',vf+',setsar=1','-frames:v',str(j['end']-j['start'])]),check=True)
 n=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',target(j)]))
 assert n==j['end']-j['start'],(n,j)
def batch(group,only=None):
 (p/'cuts').mkdir(parents=True,exist_ok=True)
 a=load(p/'timeline.json');old=group=='legacy'
 todo=[j for j in a['shots'] if j['src'].startswith('mixkit')==old and (not only or j['a'] in only)]
 with mp.Pool(3) as pool:pool.map(legacy if old else animate,todo,chunksize=1)


import render as g
from render import R,txt,rect,circ,line,chip,glyph,poly,put,ease,ramp,lim,pop
from math import sin,cos,pi
ink='#102E2B';pine='#154941';mint='#79EFBD';buf='#FCF6E8';warm='#FFCB53';sky='#9CD5FF';red='#FF855A';white='#FFFFFF';grey='#B7D3CD'
def mark(x,y,v,fg=white,bg=ink):
 txt(x,y,v,23,fg,'lm')
def cup(x,y,h=42,c=warm,fill=pine,angle=0):
 w=h*.71;cx=x
 poly([(x-w*.53,y-h*.43),(x+w*.53,y-h*.43),(x+w*.40,y+h*.5),(x-w*.4,y+h*.5)],c)
 rect(x-w*.61,y-h*.50,w*1.22,h*.105,c,h*.03)
 if h>24:
  rect(x-w*.48,y-h*.11,w*.96,h*.34,fill,1)
  if h>78:circ(x,y+.061*h,h*.1,c)
def subtitle(t):
 w=31
 while glyph(t,w,white).width>R(1162):w-=1
 ww=glyph(t,w,white).width/1.5
 rect(640-ww/2-20,612,ww+40,62,'#071410',7)
 txt(640,642,t,w)
def logo(isfilm,context='가상 카페'):
 rect(50,40,122,38,'#FFD542',19)
 txt(111,58,'요즘왜떠',21,ink)
 if isfilm:txt(185,58,'자료 화면',18,white,'lm')
 else:txt(1223,58,context,21,grey,'rm')
@lru_cache(2)
def shade():
 x=np.arange(1920)/1920;y=np.arange(1080)/1080
 z=np.maximum((1-y[:,None]*4)*135,np.maximum((y[:,None]-.70)*455,np.interp(x,[0,.25,.54,.8,1],[196,159,58,0,0])[None,:]))
 return Image.fromarray(np.clip(z,0,255).astype('uint8'))
def shot(k,i,t,u,v):
 logo(True)
 labels={0:('어제','210잔'),1:('오늘','230잔'),7:('계산을 위한 가상 카페','한 잔 1,500원'),11:('2025년 기준','따뜻한 아메리카노'),27:('아침부터','쉴 새 없이'),31:('오늘의 고정비','이미 채웠어요'),13:('오늘의 메뉴','아메리카노'),42:('지금 인원으로','몇 잔 더?'),44:('주문과 수령','나눠 놓은 이유'),62:('점주와 본사 사이','원두 한 봉지'),66:('메가커피 운영사  ·  2025년 매출','상품 매출 약 94%'),73:('다시 첫 장면으로','그 20잔'),74:('출근길의 단골','매일 20명'),76:('그중 한 명이','나라면?'),80:('처음엔','가격표를 보고'),81:('어느 날, 먼저 건넨 한마디','“오늘도 따뜻한 거죠?”')}
 sm,big=labels[k]
 if k==11:sm='2025년  ·  따뜻한 아메리카노';big='컴포즈 1,500원' if i==11 else '메가 1,700원'
 if k==81 and i<82:big='';sm='주문하기도 전에'
 if k in [0,1]:
  txt(78,169,'아메리카노 한 잔 1,500원',24,white,'lm')
  txt(78,246,sm,44,white,'lm');txt(68,360,big,128,mint if k==1 else warm,'lm',s=.93+.07*ramp(t*3))
  rect(79,457,450,13,'#60736E',5);rect(79,457,450*(210 if not k else 230)/230*ramp(u*1.22),13,warm if not k else mint,5)
  txt(78,504,'가상 매장의 하루 판매량',23,white,'lm')
 elif k==11:
  txt(72,170,'따뜻한 아메리카노  /  2025년',30,white,'lm')
  for q in range(1+(i==12)):
   x=74;y=262+154*q
   txt(x,y,['컴포즈커피','메가커피'][q],36,white,'lm')
   txt(665,y,['1,500원','1,700원'][q],51,warm,'rm')
   f=lim(v*1.03) if i==q+11 else 1.
   rect(x,y+44,592,52,'#253F3A',11)
   rect(x,y+44,592*[15/17,1][q]*f,52,[mint,warm][q],11)
 elif k==27:
  txt(64,206,'아침부터 쉴 새 없이',41,white,'lm')
  txt(58,327,f'{int(1+199*u):,}잔',104,warm,'lm')
  for j0 in range(20):
   cup(92+58*(j0%10),454+74*(j0//10),53,mint if (j0+1)<=int(u*20.2) else '#586D65')
 elif k==66:
  txt(70,212,sm,30,white,'lm')
  txt(65,310,big,70,warm,'lm')
  rect(71,410,1120,38,'#344944',5)
  r=.94*(1-(1-lim(u/.77))**1.8)
  rect(71,410,1120*r,38,warm,5)
  txt(71,498,'상품 매출 6,082억 원   /   총매출 6,469억 원',27,white,'lm')
 else:
  txt(70,261,sm,30,white,'lm')
  if big:txt(66,357,big,63 if k!=81 else 52,warm,'lm',s=.955+.045*ramp(t*3))
  rect(71,437,86+125*u,7,mint,3)
def generate(j):
 a0=load(p/'timeline.json');cs=a0['captions'];k=j['a'];n=j['end']-j['start']
 stock=j['src'].startswith('p');rd=None
 if stock:
  f=co/'media'/(j['src']+'.mp4')
  filt=f"fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080:(iw-ow)/2:(ih-oh)*{j['center']},setsar=1"
  rd=sp.Popen(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-ss',str(j['inpoint']),'-i',str(f),'-vf',filt,'-frames:v',str(n),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
  tint=Image.new('RGB',(1920,1080),'#081716')
 else:back=g.field(True,ink)
 i=k
 try:
  for frame in range(n):
   now=j['start']+frame;t=frame/30;u=frame/(n-1)
   if i+1<j['b'] and now>=cs[i+1]['frame']:i+=1
   g.im=Image.frombytes('RGB',(1920,1080),rd.stdout.read(1920*1080*3)) if stock else back.copy()
   if stock:g.im.paste(tint,(0,0),shade())
   g.draw=ImageDraw.Draw(g.im)
   v=(now-cs[i]['frame'])/(round(cs[i]['end']*30)-cs[i]['frame'])
   if stock:shot(k,i,t,u,v)
   else:diagram(k,i,t,u,v)
   subtitle(cs[i]['text'])
   yield g.im
 finally:
  if rd:rd.stdout.close();rd.wait()
def animate(j):
 inp=['-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709,setsar=1']
 enc=sp.Popen(encoder(target(j),inp),stdin=sp.PIPE)
 try:
  for im in generate(j):enc.stdin.write(im.tobytes())
 finally:
  enc.stdin.close();rc=enc.wait()
 assert rc==0
 print(j['a'],flush=True)


def head(s,tag='가상 매장  /  계산 예시'):
 logo(False,tag);txt(62,126,s,45,buf,'lm')
def sheet(x,y,w,h):
 rect(x+6,y+7,w,h,'#081E1D',18);rect(x,y,w,h,buf,18)
def bar(x,y,w,h,c,pr):
 rect(x,y,w,h,'#D9DDCE',h/3);rect(x,y,w*lim(pr),h,c,h/3)
def dot(x,y,t):
 for q in range(3):
  z=(t*.48+q*.33)%1; a=x-26+q*26
  line([(a+6*sin(t*4+j*.43),y-z*32-j*2.7)for j in range(17)],buf,3)
def diagram(k,i,t,u,v):
 # 1280 × 720 safe coordinates. The time of each value is the line that says it.
 L=lim;white=buf
 if k==2:
  head('스무 잔 더 팔면, 얼마가 더 남을까?')
  for h in range(20):
   x=107+h%10*64;y=272+h//10*103;z=ramp((u*3.6-h*.041)*4)
   cup(x,y+(1-z)*35,66,mint if z>.34 else '#447169')
  txt(394,497,'한 잔 1,500원  ×  20잔',34,white)
  sheet(763,209,451,318)
  label,val=[('추가로 판 커피','20잔'),('매출 증가율','약 9.5%'),('남는 돈은','3배')][i-2]
  txt(988,271,label,33,pine);txt(988,373,val,79 if i!=3 else 68,ink,s=.91+.09*ramp(v*3))
  if i==4:
   for b0 in range(3):
    rect(818+117*b0,448,104*lim(3.38*v-b0),38,'#E3853A',6)
  elif i==3:
   rect(808,454,369,31,'#CBD9C9',5)
   rect(808,454,337,31,pine,5);rect(1145,454,32*v,31,'#F28644',5)
   txt(989,553,'20잔 ÷ 210잔',28,warm)
  else:bar(814,452,352,29,'#108965',v)
  if i==4:txt(998,564,'1만 원에서 3만 원으로',27,warm)
 elif k==9:
  head('컴포즈커피의 아이스 아메리카노','2025년 가격 발표 기준')
  sheet(72,191,1136,364)
  x=353;poly([(211,243),(495,243),(463,511),(243,511)],'#D0E5DE')
  a=245+round(112*(1-ramp(u*1.4)));r=(a-243)*.12
  poly([(224+r,a),(482-r,a),(455,502),(251,502)],'#62321F')
  for m in range(6):
   xx=x-95+(m%3)*70
   yy=a+19+(m//3)*50+sin(t*2+m)*13
   rect(xx,yy,49,45,'#C4986D',11,'#F8DFB6',4)
  rect(203,229,300,23,'#A4C9BD',10)
  txt(849,277,'아이스 한 잔',33,pine)
  txt(849,384,'1,800원',89,ink)
  bar(611,476,466,14,'#14765B',u)
 elif k==16:
  head('커피 한 잔을 팔 때마다')
  sheet(72,191,1136,363)
  names=['판매가','원두와 컵 등 한 잔 비용','고정비를 채우기 전']
  nums=['1,500원','−500원','1,000원']
  for m in range(3):
   if i<16+m:break
   yy=256+109*m;x=ramp((v if i==m+16 else 1)*3)
   txt(126,yy,names[m],32,ink,'lm');txt(1141,yy,nums[m],46,[ink,'#AC3E19','#087151'][m],'rm',s=.92+.08*x)
   rect(123,yy+36,1007,18,'#CCD6CA',5)
   rect(123,yy+36,1007*[1,1/3,2/3][m]*L(v if i==m+16 else 1),18,[pine,red,'#009469'][m],5)
 elif k==23:
  head('비가 와도 나가는 돈' if i<25 else '본전을 채우려면 몇 잔이 필요할까?')
  sheet(748,196,461,350)
  txt(978,267,'월세 + 직원 근무비',31,pine)
  txt(978,362,'하루 20만 원',58,ink)
  txt(978,468,'한 잔에 1,000원씩' if i<26 else '200잔 × 1,000원',30,'#127359')
  filled=int(200*L(u/.93))
  if i<26:
   rect(788,423,380,87,buf)
   txt(978,468,f'{filled}잔   ·   {filled*1000:,}원',28,'#127359')
  for h in range(200):
   x=80+h%20*32;y=213+h//20*35
   cup(x,y,26,mint if h<filled else '#436765')
  rect(64,570,629*u,7,warm,3)
 elif k==28:
  head('200번째 손님이 나간 다음')
  for m in range(5):
   x=168+m*236;y=343+9*sin(t*3+m)
   z=ramp(v*3) if m==4 and i==29 else 1
   if m==4 and i==28:z=.0
   cup(x,y,162+23*z,mint if m<4 else (warm if i==29 else '#406963'))
   if m==4 and i==29:dot(x,y-117,t)
   txt(x,487,f'{197+m}번째',28,white)
  rect(59,533,900,6,mint,3)
  txt(512,566,'여기까지 본전',26,mint)
  if i==29:txt(1110,565,'첫 이익',32,warm)
 elif k==33:
  head('본전을 넘기고 판 커피만 세어 보면')
  for m in range(2):
   x=72+588*m
   sheet(x,195,548,329)
   txt(x+38,251,['어제    210잔 − 200잔','오늘    230잔 − 200잔'][m],26,pine,'lm')
   z=L((u-.39*m)/(.21+.13*m))
   for q in range(30):
    if q<round(z*(10+20*m)):cup(x+51+q%10*49,313+q//10*44,34,'#14785E' if m else '#BB5429',buf)
   if i>=33+2*m:txt(x+36,471,('10잔' if m==0 else '30잔'),34,pine,'lm')
   if i>=34+m:txt(x+510,469,('1만 원' if m==0 else '3만 원'),44,ink,'rm')
  if i==36:
   txt(643,566,'추가 인건비가 없으면 이익은 3배',29,warm,s=.93+.07*ramp(v*1.22))
   for h in range(3):rect(984+h*67,552,58*lim(3.45*v-h),30,warm,5)
  elif i==34:
   bar(321,460,150,23,'#CA6537',v)
   txt(643,566,'10잔 × 1,000원',26,white)
  else:txt(643,566,'한 잔에 1,000원',26,white)
 elif k==40:
  head('점심에 직원 한 명을 더 쓴다면?')
  for m in [0,1]:
   x=71+590*m;sheet(x,205,546,277)
   txt(x+273,268,['20잔 더 팔아 남은 돈','추가 인건비'][m],30,pine)
   txt(x+273,359,['+20,000원','−20,000원'][m],60,['#097654','#B84D20'][m])
   f=L(u*1.9) if m==1 else (1 if i==40 else 1-v)
   bar(x+43,415,457,40,red if m else '#008661',f)
  if i==41:txt(640,549,'어제와 같은 이익 1만 원',40,warm)
 elif k==45:
  head('커피를 받는 동안 다음 주문이 들어온다','주문과 수령 동선  /  설명용 그림')
  rect(170,229,946,226,buf,4);rect(476,257,600,145,pine,5)
  for m in range(21):
   x=139+48*m;rect(x,190,48,71,warm if m%2==0 else buf,10)
  rect(218,277,197,152,ink,9);rect(239,292,154,101,grey,5)
  cup(315,345,75,ink,buf)
  rect(402,403,731,16,'#D6AE74',4)
  txt(313,485,'주문',29,white);txt(963,485,'수령',29,white)
  q=ease((u-.045)/.57)
  if u>.18:
   xx=623+336*ease((u-.23)/.34)
   cup(xx,349,98,warm)
  for n in range(2):
   v0=ease((u-.50)/.32) if n else q
   xx=315+648*v0 if not n else -90+405*v0
   circ(xx,547,33,mint if n else warm);txt(xx,546,['1','2'][n],30,ink)
  if i==48:
   xx=623+166*ease(v)
   cup(xx,347,99,mint)
   rect(318-45*v,327,95*v,20,warm,4)
  if i>=46:line([(376,536),(885,536),(868,525)],grey,3)
 elif k==51:
  head('길 건너에도 카페가 생기면?','상권 변화  /  설명용 그림')
  rect(511,210,255,347,'#385B55',5)
  for h in range(10):
   y=216+h*34
   rect(530,y,214,17,'#CDE4D7',2)
  for j in [0,1]:
   x=76+744*j;y=258+(1-ease((u-.05)*2.4))*356*j
   if y>510:continue
   rect(x,y,379,243,buf,12)
   rect(x+39,y+84,302,120,ink,7)
   for h in range(9):rect(x-4+43*h,y-27,43,89,warm if not j else mint,7) if h%2==0 else rect(x-4+43*h,y-27,43,89,buf,7)
   cup(x+189,y+141,93,mint if j else warm)
  for n in range(4):
   z=(u*1.5+n*.3)%1
   circ(507+265*(z if n%2 else 1-z),265+n*79,19,[warm,mint][n%2],ink,3)
 elif k==59:
  head('점주가 한 달에 가져간 돈','이투데이  /  서울 동작구 한 매장  /  2023년')
  sheet(68,196,1144,353)
  for m in [0,1]:
   yy=288+161*m
   txt(127,yy,['이전','이후'][m],35,ink,'lm')
   rect(239,yy-33,664*L(u*2.6 if m==0 else 1-.5*L((u-.28)/.68)),66,'#0C795E' if not m else '#F18454',7)
   txt(1150,yy,['약 400만 원','약 200만 원'][m],36,ink,'rm')
 elif k==63:
  head('거래는 한 번, 장부는 두 개','원두 공급 거래  /  설명용 그림')
  for m in range(2):
   x=72+682*m;sheet(x,207,453,299)
   txt(x+225,267,['가맹점','본사'][m],32,pine)
   txt(x+225,357,['원두 구입','원두 공급'][m] if i<64+m else ['재료비','상품 매출'][m],51,ink)
   if i>=64+m:bar(x+62,440,329,14,'#E76839' if not m else '#07845B',v if i==64+m else 1)
  x=708-136*ease(t/3.0)
  line([(711,300),(552,300),(567,288)],mint,5)
  rect(x-34,323,68,91,'#E9C088',6);rect(x-31,330,62,8,'#A9783B')
  circ(x,369,18,ink);line([(x-6,354),(x+5,368),(x-4,384)],buf,3)
  if i>=64:
   line([(566,480),(716,480),(703,468)],warm,5)
   x=570+136*ease((u-.315)/.66)
   circ(x,461,29,warm);txt(x,461,'원',24,ink)
  if i>=65:txt(640,559,'이 매출에서 본사의 비용도 빠집니다',29,mint)
 elif k==71:
  head('한 잔에 드는 비용이 100원만 올라도')
  for m in range(2):
   x=75+586*m
   sheet(x,197,541,351)
   txt(x+268,266,['1,500원 − 500원','1,500원 − 600원'][m],32,pine)
   txt(x+268,354,['1,000원','900원'][m],59,ink)
   bar(x+54,435,430,13,'#008059' if not m else '#D64F24',L(1.7*u)*(1-.10*m))
   if i==72:txt(x+268,489,['본전 200잔','본전 223잔'][m],37,ink,s=.88+.12*ramp(v*3))
  if i==72:
   z=200+round(23*L(v*1.35))
   txt(640,580,f'{z}잔 × 900원 = {z*900:,}원',25,warm)
 elif k==77:
  head('한 사람이 매일 한 잔씩')
  sheet(73,194,1134,354)
  txt(130,274,'한 잔에 1,500원',39,ink,'lm')
  if i>=78:txt(130,356,'한 달에 스무 번',34,pine,'lm')
  if i==79:txt(124,461,'3만 원',70,ink,'lm',s=.88+.12*ramp(v*4))
  for q in range(20):
   x=633+(q%5)*114;y=247+q//5*82;z=ease((u*22-q)*.72)
   circ(x,y,34,'#DCE6DD')
   if z>0:circ(x,y,34*z,pine);cup(x,y,43*z,warm)


def check_full(movie,shots):
 # Check the final decoded 1920x1080 luma. A graph settles after its last value appears.
 q=sp.Popen(['ffmpeg','-v','error','-nostdin','-xerror','-threads','4','-filter_threads','1','-i',str(movie),'-an','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
 last=None;span=0;index=0;nr=0
 maxima={'motion':0,'clip':0};alerts=[]
 while True:
  frame=q.stdout.read(1920*1080)
  if not frame:break
  assert len(frame)==1920*1080
  if nr==shots[index]['end']:index+=1
  k=shots[index]['type'];span=span+1 if frame==last else 0;last=frame
  maxima[k]=max(maxima[k],span)
  if span==4:alerts.append({'start':nr-4,'end':nr,'src':shots[index]['src']})
  elif span>4:alerts[-1]['end']=nr
  nr+=1
 assert q.wait()==0 and nr==shots[-1]['end']
 assert maxima['clip']<=3 and maxima['motion']<12,(maxima,alerts)
 pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',movie]))['packets']
 assert len(pts)==nr
 assert np.max(abs(np.sort([float(t['pts_time']) for t in pts])-np.arange(nr)/30))<.00001
 return dict(full_hd_repeated_frames=maxima,reviewed_holds=alerts,continuous_30fps=True)
def record():
 from audit import scan
 a=load(p/'timeline.json');qa=load(p/'qa.json');assets=load(p/'assets.json')
 n,hold,delta=scan(p/file,30)
 assert n==qa['frames']==a['shots'][-1]['end']
 full=check_full(p/file,a['shots'])
 assert len(assets)==len(set(x.get('sha256') or str(x['stock_id']) for x in assets.values()))
 assert all(j['start']==(a['shots'][k-1]['end'] if k else 0) and j['end']>j['start'] for k,j in enumerate(a['shots']))
 assert len(a['captions'])==len(load(co/'timeline.json')['cues'])
 assert -16<=qa['integrated_lufs']<=-13 and qa['true_peak_dbtp']<=-1.
 lows=[]
 for s in qa['scan']:
  if 'freeze_start' in s:lo=round(float(s.split(': ')[1])*30)
  if 'freeze_end' in s:
   hi=round(float(s.split(': ')[1])*30)
   sections=[j['src'] for j in a['shots'] if j['start']<hi and j['end']>lo]
   lows.append(dict(start=lo,end=hi,sources=sections,changed_frames=sum(d>0 for d in delta[lo:hi]),total=hi-lo))
 assert not any('black_start' in s or 'silence_start' in s for s in qa['scan'])
 review=dict(decoded_frames=n,small_preview_repeated_frames=hold,low_motion_reviews=lows,**full)
 save(p/'decoded.json',review)
 m=load(co/'post.json')
 stamps='\n'.join(f"{int(x['time'])//60:02d}:{int(x['time'])%60:02d} {x['title']}" for x in a['chapters'])
 d=re.sub(r'(?:\d\d:\d\d .*?\n)+',stamps+'\n',m['description']).replace('Mixkit에서','Mixkit과 Pexels에서')
 m.update(description=d,file='../영상/'+file,version='v4',sha256=qa['sha256'],duration=qa['duration'],visibility=None,status='렌더 완료')
 assert m['privacy']==m['target']=='private' and m['channel_id']=='UCj7OIquSSLtTcwTVxcYHyNw' and m['video_id'] is None
 assert hashlib.sha256((p/file).read_bytes()).hexdigest()==qa['sha256']
 save(p/'post.json',m)
 print(n,hold,len(lows),len(assets),set(k for x in lows for k in x['sources'] if 'graph' not in k))
def prep(work,cache):
 from rebuild import REPO,fetch
 if work.is_relative_to(REPO) or (work.exists() and any(work.iterdir())):raise ValueError('저장소 밖의 빈 경로를 지정하세요.')
 lang=REPO/'롱폼/L02_저가커피/언어/ko-KR'
 work.mkdir(parents=True,exist_ok=True);os.chdir(work)
 (co/'media').mkdir(parents=True);Path('source/L04').mkdir(parents=True)
 shutil.copy(REPO/'tools/dec15/sound.py','source')
 for name in ['plan.py','score.py']:shutil.copy(REPO/'tools/l04v2'/name,'source/L04')
 shutil.copy(REPO/'tools/longform/longform_audio.json','source/L04')
 shutil.copy(REPO/'롱폼/L04_다이소가격/언어/ko-KR/편집/timeline_v1.json','source/L04')
 shutil.copy(lang/'영상'/mov.name,mov)
 shutil.copy(lang/'편집/timeline_v3.json',co/'timeline.json')
 shutil.copy(lang/'게시/youtube_v3.json',co/'post.json')
 for file0 in (lang/'내레이션').glob('ch0?.wav'):shutil.copy(file0,co/'media')
 for name,row in load(lang/'편집/assets_v4.json').items():
  if not name.startswith('p'):continue
  fetch(row,co/'media'/(name+'.mp4'),cache)
  save(co/'media'/(name+'.json'),row)
if __name__=='__main__':
 import argparse,package
 cli=argparse.ArgumentParser();cli.add_argument('work',type=Path);cli.add_argument('--cache',type=Path)
 args=cli.parse_args();prep(args.work.resolve(),args.cache.resolve() if args.cache else None)
 init();plan();sound();batch('legacy');batch('fresh');package.mux('L02',file);record()

