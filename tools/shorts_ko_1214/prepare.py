"""저장소 루트에서 python tools/shorts_ko_1214/prepare.py 실행. 작업 원본 브랜치를 먼저 fetch한다."""
from pathlib import Path
import json,subprocess,shutil
work=Path(__file__).resolve().parent
root=work.parents[1]
for folder in ('voice','transfer','shots'):
    (work/folder).mkdir(exist_ok=True)
for k,item in json.loads((work/'inputs.json').read_text()).items():
    video=subprocess.check_output(['git','cat-file','blob',item['source']],cwd=root)
    (work/'transfer'/f'{k}.mp4').write_bytes(video)
    shutil.copyfile(root/item['voice'],work/'voice'/f'{k}.wav')
