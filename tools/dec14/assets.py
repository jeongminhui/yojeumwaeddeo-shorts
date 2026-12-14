"""Collect documented photo references for the private review cut, checking identity."""
from pathlib import Path
from urllib.request import urlopen
import hashlib
folder=Path(__file__).parent
for row in (folder/'assets.tsv').read_text(encoding='utf-8').splitlines():
 if not row.strip():continue
 name,h,url=row.split('\t')
 target=folder/'assets'/name
 if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==h:continue
 data=urlopen(url,timeout=50).read()
 if hashlib.sha256(data).hexdigest()!=h:raise ValueError(f'원본 변경 확인 필요: {url}')
 target.parent.mkdir(exist_ok=True)
 target.write_bytes(data)
