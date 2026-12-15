"""Restore approved footage and type. Verify hashes before rendering."""
from pathlib import Path
import subprocess as sp, os, hashlib, shutil, json, concurrent.futures
os.chdir(Path(__file__).resolve().parent)
bank=Path('assets')
bank.mkdir(exist_ok=True)
for d in ['자막','미리보기','영상']:Path('..',d).mkdir(exist_ok=True)
def fetch(row):
    name,spec=row
    path=bank/name
    if not path.exists():
        tmp=path.with_suffix('.part')
        if 'local' in spec:
            shutil.copyfile(Path('../../../렌더소스/src/mixkit/audio')/name,tmp)
        else:
            sp.run(['curl','-fsSL','--retry','2',spec['url'],'-o',str(tmp)],check=True)
        if hashlib.sha256(tmp.read_bytes()).hexdigest()!=spec['sha256']:
            raise ValueError(f'{name} changed. Recheck the original before using it.')
        tmp.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=spec['sha256']:raise ValueError(name)
    if name.endswith('.otf'):dst=Path('v2/assets')/name
    elif name.endswith('.mp4'):dst=Path('v2/src/mixkit/hd')/name
    else:return
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.resolve()!=path.resolve():shutil.copyfile(path,dst)
assets=json.loads(Path('assets.json').read_text(encoding='utf-8'))
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,assets.items()))
print(len(assets),'verified assets')
