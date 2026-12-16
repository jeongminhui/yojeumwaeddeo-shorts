"""Run against encoded files, not timeline previews."""
import sys,json,os,subprocess,re,hashlib
from PIL import Image
from pathlib import Path
from io import BytesIO
import numpy as np
import make
import argparse
from cover_check_v2 import load_cover, check_frames
ff=make.F
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("episodes", nargs="+", type=int)
parser.add_argument("--cover-version", type=int, default=2)
args = parser.parse_args()
for n in args.episodes:
    cover, cover_sha, preview = load_cover(n, args.cover_version)
    make.prep(n)
    p=Path(f'0{n}_ink_v1.mp4')
    a=subprocess.run([ff,'-hide_banner','-i',str(p),'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,check=True).stderr.decode('utf-8','ignore')
    stat=json.loads(a[a.rindex('{'):a.rindex('}')+1]);dur=make.frames/15
    assert '1080x1920' in a and '30 fps' in a and '48000 Hz' in a and 'stereo' in a and 'h264' in a
    assert -15.35<float(stat['input_i'])<-13.65 and float(stat['input_tp'])<=-1.1,stat
    f=subprocess.check_output([ff,'-v','error','-xerror','-i',str(p),'-vf','scale=135:240','-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(f,'uint8').reshape(-1,240,135,3)
    assert len(frames)==make.frames*2
    check_frames(preview, frames)
    assert frames.std(axis=(1,2,3)).min()>18
    delta=np.abs(np.diff(frames[::2].astype(np.int16),axis=0)).mean(axis=(1,2,3))
    assert max([len(x) for x in ''.join(['0' if f<.065 else '1' for f in delta]).split('1')])<15
    assert all(0<=b<e<=dur for b,e,c in make.script)
    assert all(make.script[i+1][0]>=e for i,(b,e,c) in enumerate(make.script[:-1]))
    pts=[0,.37,1.5,2.5,3.5,4.5,5.5,6.5]+list(np.linspace(7,dur-.13,16))
    Image.fromarray(np.vstack([np.hstack([frames[int(k*30)] for k in pts[i:i+6]]) for i in range(0,len(pts),6)])).save(f'0{n}_qa_cover_v{args.cover_version}.jpg',quality=92)
    result=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),seconds=round(dur,3),width=1080,height=1920,fps=30,frames=len(frames),lufs=float(stat['input_i']),dBTP=float(stat['input_tp']),captions=len(make.script),voice_sha256=hashlib.sha256(Path(f'{n}.wav').read_bytes()).hexdigest(),cover=cover.name,cover_sha256=cover_sha)
    print(n,result,flush=True);Path(f'{n}qa_cover_v{args.cover_version}.json').write_text(json.dumps(result,indent=2))
