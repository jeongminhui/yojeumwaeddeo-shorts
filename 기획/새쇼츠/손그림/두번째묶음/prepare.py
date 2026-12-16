"""저장소의 기존 무배경 음성과 자막을 렌더 폴더에 복사한다."""
from pathlib import Path
import shutil
import hashlib,json
root=Path(__file__).resolve().parents[4]
for n in [23,24,25,27]:
    ep,=list((root/'쇼츠').glob(f'0{n}_*'))
    ko=ep/'언어'/'ko-KR'
    v=2 if n==27 else 3
    wav=ko/'내레이션'/f'0{n}_ko-KR_편집음성_v{v}.wav'
    expected=json.loads((ko/'손그림'/'qa.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(wav.read_bytes()).hexdigest()==expected['voice_sha256']
    shutil.copyfile(wav, f'{n}.wav')
    shutil.copyfile(ko/'자막'/f'0{n}_ko-KR_v{v}.srt',f'{n}.srt')
