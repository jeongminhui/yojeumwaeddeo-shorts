"""Dedicated covers and pixel comparison against every encoded frame."""
from art import *
import art, subprocess, numpy as np, json, hashlib
from align import F,save
from pathlib import Path
def cover(n):
    top,first,last,col,kind,bg={7:('헬스장 24번','똑같이 갔는데','30만 원 더?',R,'button','burst'),8:('헬스장 2주 결석','회비 다 냈는데','위험 회원?',R,'shock','worry'),9:('헬스장 실험','개근상보다','탐나는 상?',G,'prize','data')}[n]
    art.t=.65;art.short=True;k.begin(.65,2)
    decor(bg)
    badge(270,145,290,top,N,35)
    txt(270,250,first,65,I,490,True,5,W)
    txt(270,348,last,88,col,490,False,7,W)
    curve([(84,415),(270,398),(461,411)],9,Y if n!=7 else G)
    if n==7:
        with at(332,622,.93):calc(0,0,1,'300,000')
        hero(142,647,1.04,'huh',False,-7,((-97,37),(80,-5)),0,0)
        coin(93,487,1.15,-.35);coin(445,780,1,.35)
    if n==8:
        with at(279,644,1.56):hero(0,0,1,'huh',False,-4,((-102,6),(95,3)),0,0)
        txt(95,505,'!',100,R,100,False,6,W)
        txt(436,477,'?',90,N,100,False,6,W)
        badge(274,793,323,'14일 미출석',R,38)
    if n==9:
        with at(264,626,1.05):paint('prize',.7)
        spark(110,479,26);spark(412,806,26);spark(311,498,21)
    return k.img
def verify(n,fn,im):
    ref=np.asarray(im.resize((135,240)),dtype='float32')
    p=subprocess.Popen([F,'-loglevel','error','-i',fn+'.mp4','-vf','scale=135:240','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    dist=[];last=None;fixed=0;longest=0
    while True:
        raw=p.stdout.read(135*240*3)
        if not raw:break
        frame=np.frombuffer(raw,np.uint8).reshape(ref.shape).astype('float32')
        dist.append(np.abs(frame-ref).mean())
        if last is not None and np.abs(frame-last).mean()<.025:fixed+=1
        else:fixed=0
        longest=max(longest,fixed);last=frame
    assert p.wait()==0 and min(dist)>6
    return dict(min_cover_difference=round(float(min(dist)),2),comparison_frames=len(dist),longest_near_still_seconds=round(longest/30,3))
if __name__=='__main__':
    sheet=Image.new('RGB',(810,480))
    for n in (7,8,9):
        name=f'{n+22:03d}';p=Path('poster'+str(n)+'.jpg');im=cover(n);im.save(p,quality=94)
        im=Image.open(p).convert('RGB');sheet.paste(im.resize((270,480)),((n-7)*270,0))
        stats=verify(n,name,im);stats['cover_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        print(name,stats);save(name+'_cover.json',stats)
    sheet.save('posters.jpg',quality=90)
