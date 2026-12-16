"""Rebuild in a clean workspace, leaving all published versions intact."""
import argparse, hashlib, subprocess, shutil, json, os, sys, tempfile
from urllib.request import urlopen, Request
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LANG=ROOT/'롱폼/L04_다이소가격/언어/ko-KR'
def run(*xs):
 subprocess.run(list(map(str,xs)),check=True)
def bootstrap(work):
 for name in ('longform_audio.json','audio_audit.py','video_audit.py'):
  shutil.copy(HERE.parent/'longform'/name,work/name)
 # 음향·속도 기준 도구도 같은 폴더 구조로 복사한다(audio_audit.py가 여기서 standard를 찾는다)
 (work/'audio/profiles').mkdir(parents=True,exist_ok=True)
 shutil.copy(HERE.parent/'audio'/'standard.py',work/'audio/standard.py')
 for name in ('shorts.json','long.json'):
  shutil.copy(HERE.parent/'audio'/'profiles'/name,work/'audio/profiles'/name)
 for name in ('plan.py','film.py','prep.py','score.py','mix.py','finish.sh','check.py'):
  shutil.copy(HERE/name,work/name)
 for i in range(4):shutil.copy(LANG/'내레이션'/f'L04-{i+1}.wav',work)
 shutil.copy(LANG/'편집/timeline_v1.json',work)
 for name,r in json.loads((HERE/'manifest.json').read_text()).items():
  dest=work/name
  dest.parent.mkdir(exist_ok=True)
  src=r['location']
  if not dest.is_file():
   if src.startswith('https://'):
    req=Request(src,headers={'User-Agent':'YojeumL04/1.0 (https://github.com/jeongminhui)'})
    with urlopen(req,timeout=80) as v: data=v.read()
   else:data=(ROOT/src).read_bytes()
   if hashlib.sha256(data).hexdigest()!=r['sha256']:raise ValueError('Changed upstream file '+src)
   dest.write_bytes(data)
  assert hashlib.sha256(dest.read_bytes()).hexdigest()==r['sha256'],src
def main():
 p=argparse.ArgumentParser()
 p.add_argument('work',type=Path,help='new, empty work directory outside the repository')
 p.add_argument('--prepare-only',action='store_true')
 arg=p.parse_args();work=arg.work.resolve()
 if work.is_relative_to(ROOT) or (work.exists() and any(work.iterdir())):raise SystemExit('Choose an empty working directory outside the repository')
 work.mkdir(exist_ok=True,parents=True);bootstrap(work);os.chdir(work)
 for key in ('glass','body','rim'):
  run('ffmpeg','-v','error','-i','raw/'+key+'.webm','-vn','-ar','48000','-ac','1','raw/'+key+'.wav')
 run(sys.executable,'plan.py')
 run(sys.executable,'video_audit.py','timeline_v2.json',HERE/'manifest.json')
 if arg.prepare_only:return
 run(sys.executable,'film.py','render')
 for name in ['score.py','mix.py']:run(sys.executable,name)
 run('bash','finish.sh');run(sys.executable,'check.py');run(sys.executable,'audio_audit.py','L04_ko-KR_v2.mp4')
if __name__=='__main__':main()
