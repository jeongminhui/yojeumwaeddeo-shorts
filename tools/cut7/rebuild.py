"""Recover only the verified inputs and render into a new working directory."""
from pathlib import Path
from urllib.request import Request,urlopen
import shutil,subprocess as sp,os,sys,json,hashlib,argparse
from credits import root,ver,save,load
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
def call(*args):sp.run([str(v) for v in args],check=True)
def fetch(asset,target,cache):
 target.parent.mkdir(exist_ok=True,parents=True)
 upstream=asset['url']
 if cache and (cache/asset['sha256']).is_file():src=(cache/asset['sha256']).read_bytes()
 elif upstream.startswith('https://'):
  req=Request(upstream,headers={'User-Agent':'Mozilla/5.0 (compatible; Yojeum/1.0)','Referer':asset['page']})
  with urlopen(req,timeout=90) as f:src=f.read()
 else:src=(REPO/upstream).read_bytes()
 if hashlib.sha256(src).hexdigest()!=asset['sha256']:raise ValueError('원본 확인 필요 '+asset['page'])
 target.write_bytes(src)
def main():
 cli=argparse.ArgumentParser()
 cli.add_argument('work',type=Path);cli.add_argument('--cache',type=Path);cli.add_argument('--prepare',action='store_true')
 args=cli.parse_args();work=args.work.resolve();cache=args.cache.resolve() if args.cache else None
 if work.is_relative_to(REPO) or (work.exists() and any(work.iterdir())):raise ValueError('저장소 밖의 새 폴더를 지정하세요.')
 work.mkdir(exist_ok=True,parents=True);os.chdir(work)
 for sub in ['source','raw','out'] : Path(sub).mkdir(exist_ok=True)
 shutil.copyfile(REPO/'tools/dec15/sound.py','source/sound.py')
 da=Path('source/L04');da.mkdir(exist_ok=True);(da/'raw').mkdir(exist_ok=True)
 for k in ['mix.py','plan.py','score.py','film.py','prep.py','manifest.json']:shutil.copy(REPO/'tools/l04v2'/k,da)
 shutil.copy(REPO/'tools/longform/longform_audio.json',da)
 extr=[];urls={}
 for e,home in root.items():
  lang=REPO/home/'언어/ko-KR';p=Path('source')/e;p.mkdir(exist_ok=True)
  v=ver(e);prev=v-1
  for src in sorted((lang/'내레이션').glob(e+'-?.wav')):shutil.copy(src,p)
  assert len(list(p.glob(e+'-?.wav')))==(4 if e.startswith('L') else 1)
  for name in sorted(set([1,prev])):shutil.copy(lang/'편집'/f'timeline_v{name}.json',p)
  shutil.copy(lang/'게시'/f'youtube_v{prev}.json',p)
  shutil.copy(REPO/home/'공통'/f'라이선스_출처_v{prev}.md',p)
  if e!='L04':shutil.copy(REPO/home/'공통/장면재현_v1.png',p)
  for k,asset in load(lang/'편집'/f'assets_v{v}.json').items():
   if k.startswith('A'):continue
   target=((da if e=='L04' else Path('.'))/asset['file']).resolve()
   if not target.is_relative_to(work):raise ValueError(target)
   fetch(asset,target,cache)
   if k.startswith('p') and k[1:].isdigit():
    extr.append(dict(id=int(k[1:]),url=asset['url'],sha256=asset['sha256']));urls[k[1:]]=asset['page']
   if target.parent==work/'raw' and target.suffix=='.mp4':
    save(target.with_suffix('.json'),{key:asset[key] for key in ['sha256','page','url','id','license'] if key in asset})
 save(da/'raw/pexels.json',extr);save(da/'raw/pextra.json',[]);save(da/'urls.json',urls)
 if args.prepare:return
 os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 os.chdir(da)
 for k in ['body','rim','glass']:call('ffmpeg','-v','error','-i',f'raw/{k}.webm','-vn','-ar',48000,'-ac',1,f'raw/{k}.wav')
 for py in ['score.py','mix.py']:call(sys.executable,py)
 os.chdir(work)
 for script in ('tempo','story','daiso','mixdown'):call(sys.executable,HERE/(script+'.py'))
 call(sys.executable,HERE/'render.py','full',*list(root)[:-1])
 call(sys.executable,HERE/'package.py',*root)
 for script in ['credits','audit']:call(sys.executable,HERE/(script+'.py'))
if __name__=='__main__':main()

