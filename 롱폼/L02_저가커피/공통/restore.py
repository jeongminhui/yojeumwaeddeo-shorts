"""Retrieve original media with byte validation, without bundling stock footage in Git."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen
from urllib.parse import urlparse

root=Path(__file__).resolve().parent
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
for name,info in json.loads((root/'assets.json').read_text(encoding='utf-8')).items():
    if Path(name).name!=name or urlparse(info['src']).hostname not in ('assets.mixkit.co','raw.githubusercontent.com'):
        raise ValueError(name)
    target=dest/name
    if target.exists():
        data=target.read_bytes()
    else:
        req=Request(info['src'],headers={'User-Agent':'L02 source recovery/1.0'})
        with urlopen(req,timeout=60) as stream:
            data=stream.read()
    if hashlib.sha256(data).hexdigest()!=info['sha256']:
        raise RuntimeError('원본 변경 확인 필요 '+info['url'])
    if not target.exists():
        target.write_bytes(data)
    print(name,'OK')
