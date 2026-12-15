"""Rebuild the reviewed version with the same inputs. External originals stay local."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
from time import sleep

def fetch(file, source):
    if file.exists():
        data=file.read_bytes()
    else:
        for attempt in range(3):
            try:
                req=Request(source['url'],headers={'User-Agent':'Yojeumwaeddeo/1.0 (018 editorial source check)'})
                with urlopen(req,timeout=45) as r:
                    data=r.read()
                break
            except OSError:
                if attempt==2:
                    raise
                sleep(1+attempt)
    if hashlib.sha256(data).hexdigest()!=source['sha256']:
        raise ValueError(f'{file} 원본이 변경되었습니다. 자료와 이용 조건을 확인하세요.')
    if not file.exists():
        file.write_bytes(data)

if __name__=='__main__':
    Path('assets').mkdir(exist_ok=True)
    for name,source in json.loads(Path('assets.json').read_text()).items():
        fetch(Path('assets')/name,source)
